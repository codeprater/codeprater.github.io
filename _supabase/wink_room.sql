-- Wink One event pages: Supabase setup for praterapps.com/winkone/room/
-- Run in Supabase: SQL Editor > New query > paste all of this > Run. Safe to run again.
-- (Folders starting with "_" are not published by GitHub Pages, so this file is not on the website.)
--
-- How it is locked down:
--   * Nobody can read or write the tables directly (row level security on, no policies).
--   * Every event has TWO keys. The shopper key (on the sign) can only look and count taps.
--     The vendor key (given to vendors) is needed to put a card on the page.
--   * Cards are rebuilt field by field here, so a changed app can't add anything extra.
--   * Cards expire when the vendor's beacon timer ends (4 hours at most).
--   * Tap counts hold a random visitor number from the browser tab. No IP address, no cookie.

create extension if not exists pgcrypto with schema extensions;

create table if not exists public.wink_venues (
  id         text primary key check (id ~ '^[a-z0-9-]{2,40}$'),
  name       text not null,
  room_key   text not null,
  vendor_key text,
  opens_at   timestamptz not null default now(),
  closes_at  timestamptz not null
);
alter table public.wink_venues add column if not exists vendor_key text;

create table if not exists public.wink_presence (
  id         uuid primary key default gen_random_uuid(),
  venue_id   text not null references public.wink_venues(id) on delete cascade,
  token      text not null,   -- SHA-256 of a secret the app makes for each event; never shown on the web
  payload    jsonb not null check (octet_length(payload::text) <= 16384),
  hidden     boolean not null default false,
  created_at timestamptz not null default now(),
  expires_at timestamptz not null,
  unique (venue_id, token)
);
alter table public.wink_presence add column if not exists hidden boolean not null default false;
create index if not exists wink_presence_live on public.wink_presence (venue_id, expires_at);

-- One row per visitor, per thing counted. Kept apart from the card so counts outlive the beacon.
create table if not exists public.wink_taps (
  venue_id text not null references public.wink_venues(id) on delete cascade,
  token    text not null,
  kind     text not null check (kind in ('seen', 'tap', 'store')),
  item     text not null default '',
  visitor  text not null,
  at       timestamptz not null default now(),
  primary key (venue_id, token, kind, item, visitor)
);

alter table public.wink_venues   enable row level security;
alter table public.wink_presence enable row level security;
alter table public.wink_taps     enable row level security;
revoke all on public.wink_venues, public.wink_presence, public.wink_taps from anon, authenticated;

-- Older versions of these functions, if they were ever installed.
drop function if exists public.wink_beacon_on(text, text, text, jsonb, int);
drop function if exists public.wink_roster(text, text);

create or replace function public.wink_hash(p text) returns text
language sql immutable set search_path = public, extensions as
$$ select encode(digest(p, 'sha256'), 'hex') $$;

-- Keeps only the fields the page knows, cut to length. Links must be https.
create or replace function public.wink_clean(p jsonb) returns jsonb
language sql immutable set search_path = public, extensions as $$
  select jsonb_build_object(
    'business', left(coalesce(p->>'business', ''), 60),
    'about',    left(coalesce(p->>'about', ''), 120),
    'badges',   coalesce((select jsonb_agg(left(b, 24)) from (
                  select b from jsonb_array_elements_text(
                    case when jsonb_typeof(p->'badges') = 'array' then p->'badges' else '[]'::jsonb end) b limit 4) s), '[]'::jsonb),
    'items',    coalesce((select jsonb_agg(jsonb_build_object(
                    'id',       left(regexp_replace(coalesce(i->>'id', ''), '[^A-Za-z0-9-]', '', 'g'), 36),
                    'title',    left(i->>'title', 80),
                    'brand',    left(coalesce(i->>'brand', ''), 40),
                    'price',    left(coalesce(i->>'price', ''), 20),
                    'currency', left(coalesce(i->>'currency', ''), 3),
                    'worn',     coalesce(i->>'worn', '') = 'true',
                    'url',      case when i->>'url' ~ '^https://[^[:space:]"<>]+$' and length(i->>'url') <= 1000 then i->>'url' else '' end))
                  from (select i from jsonb_array_elements(
                    case when jsonb_typeof(p->'items') = 'array' then p->'items' else '[]'::jsonb end) i
                    where coalesce(i->>'title', '') <> '' and coalesce(i->>'id', '') <> '' limit 12) s), '[]'::jsonb))
$$;

-- FOR THE WEB PAGE (shopper key) --------------------------------------------------

-- Event name and whether it is open. Null for a wrong key.
create or replace function public.wink_room(p_venue text, p_key text)
returns json language sql stable security definer set search_path = public, extensions as $$
  select json_build_object('name', v.name, 'open', now() between v.opens_at and v.closes_at, 'closes_at', v.closes_at)
  from wink_venues v where v.id = p_venue and v.room_key = p_key;
$$;

-- Cards that are on. The id is a short scramble of the token, so nobody can use it to change a card.
create or replace function public.wink_roster(p_venue text, p_key text)
returns table (id text, payload jsonb, created_at timestamptz)
language sql stable security definer set search_path = public, extensions as $$
  select left(wink_hash(p.token), 16), p.payload, p.created_at
  from wink_presence p join wink_venues v on v.id = p.venue_id
  where v.id = p_venue and v.room_key = p_key and now() between v.opens_at and v.closes_at
    and p.expires_at > now() and not p.hidden
  order by p.created_at limit 300;
$$;

-- Counts one look, tap or store visit. The same visitor counts once per thing.
create or replace function public.wink_tap(p_venue text, p_key text, p_card text, p_kind text, p_item text, p_visitor text)
returns void language plpgsql security definer set search_path = public, extensions as $$
declare t text;
begin
  if p_kind not in ('seen', 'tap', 'store') or length(coalesce(p_visitor, '')) not between 16 and 64 then return; end if;
  select p.token into t from wink_presence p join wink_venues v on v.id = p.venue_id
   where v.id = p_venue and v.room_key = p_key and now() between v.opens_at and v.closes_at
     and p.expires_at > now() and not p.hidden and left(wink_hash(p.token), 16) = p_card
     and (p_kind = 'seen' or exists (select 1 from jsonb_array_elements(p.payload->'items') i where i->>'id' = p_item));
  if t is null then return; end if;
  -- A flood of made-up visitors stops here.
  if (select count(*) from wink_taps where venue_id = p_venue and token = t) >= 20000 then return; end if;
  insert into wink_taps (venue_id, token, kind, item, visitor)
  values (p_venue, t, p_kind, case when p_kind = 'seen' then '' else p_item end, wink_hash(p_visitor))
  on conflict do nothing;
end $$;

-- FOR THE WINK ONE APP (vendor key) ------------------------------------------------

-- Checks a vendor code. Also gives the page's shopper key, so vendors can look at their own card.
create or replace function public.wink_vendor_room(p_venue text, p_key text)
returns json language sql stable security definer set search_path = public, extensions as $$
  select json_build_object('name', v.name, 'open', now() between v.opens_at and v.closes_at,
                           'opens_at', v.opens_at, 'closes_at', v.closes_at, 'page_key', v.room_key)
  from wink_venues v where v.id = p_venue and v.vendor_key = p_key;
$$;

-- Puts a card on the page, or updates it. Never called in Ghost Mode.
create or replace function public.wink_beacon_on(p_venue text, p_key text, p_token text, p_payload jsonb, p_seconds int)
returns boolean language plpgsql security definer set search_path = public, extensions as $$
declare c jsonb := wink_clean(p_payload);
        ends timestamptz := now() + make_interval(secs => least(greatest(p_seconds, 30), 14400));
begin
  if not exists (select 1 from wink_venues v where v.id = p_venue and v.vendor_key = p_key
                 and now() between v.opens_at and v.closes_at) then return false; end if;
  if length(coalesce(p_token, '')) not between 32 and 128 or c->>'business' = '' then return false; end if;
  if (select count(*) from wink_presence where venue_id = p_venue and expires_at > now() and token <> wink_hash(p_token)) >= 300
    then return false; end if;
  insert into wink_presence (venue_id, token, payload, expires_at) values (p_venue, wink_hash(p_token), c, ends)
  on conflict (venue_id, token) do update set payload = excluded.payload, expires_at = excluded.expires_at;
  return true;
end $$;

-- Takes the card down right away. Works even after the event closed. A hidden card stays hidden.
create or replace function public.wink_beacon_off(p_venue text, p_key text, p_token text)
returns void language sql security definer set search_path = public, extensions as $$
  update wink_presence p set expires_at = now(), payload = '{}'::jsonb
  from wink_venues v
  where v.id = p.venue_id and v.id = p_venue and v.vendor_key = p_key and p.token = wink_hash(p_token);
$$;

-- A vendor's own counts. Needs the secret that only their phone has.
create or replace function public.wink_my_counts(p_venue text, p_token text)
returns json language sql stable security definer set search_path = public, extensions as $$
  with mine as (select * from wink_taps where venue_id = p_venue and token = wink_hash(p_token))
  select json_build_object(
    'seen',  (select count(*) from mine where kind = 'seen'),
    'tap',   (select count(*) from mine where kind = 'tap'),
    'store', (select count(*) from mine where kind = 'store'),
    'items', coalesce((select json_agg(json_build_object('id', item, 'tap', t, 'store', s) order by t desc)
              from (select item, count(*) filter (where kind = 'tap') t, count(*) filter (where kind = 'store') s
                    from mine where kind <> 'seen' group by item) x), '[]'::json));
$$;

revoke all on function public.wink_hash(text), public.wink_clean(jsonb), public.wink_room(text, text),
  public.wink_roster(text, text), public.wink_tap(text, text, text, text, text, text),
  public.wink_vendor_room(text, text), public.wink_beacon_on(text, text, text, jsonb, int),
  public.wink_beacon_off(text, text, text), public.wink_my_counts(text, text) from public, anon, authenticated;
grant execute on function public.wink_room(text, text), public.wink_roster(text, text),
  public.wink_tap(text, text, text, text, text, text), public.wink_vendor_room(text, text),
  public.wink_beacon_on(text, text, text, jsonb, int), public.wink_beacon_off(text, text, text),
  public.wink_my_counts(text, text) to anon;

-- CLEANUP. Turn on pg_cron first (Database > Extensions > pg_cron), then run these two lines by themselves:
-- select cron.schedule('wink-cards', '*/15 * * * *', $$delete from public.wink_presence where expires_at < now() and not hidden$$);
-- select cron.schedule('wink-events', '20 4 * * *', $$delete from public.wink_venues where closes_at < now() - interval '90 days'$$);
--
-- TO TAKE DOWN A REPORTED CARD (the id is in the report email):
-- update public.wink_presence set hidden = true where left(public.wink_hash(token), 16) = 'THE-ID';
