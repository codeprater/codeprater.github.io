-- Wink One room: Supabase setup for praterapps.com/winkone/room/
-- Run once in Supabase: SQL Editor > New query > paste all of this > Run.
-- (Folders starting with "_" are not published by GitHub Pages, so this file is not on the website.)
--
-- How it is locked down:
--   * Nobody can read or write the tables directly (row level security on, no policies).
--   * The web page and the app go through the functions below, which need the venue's room key
--     from the QR code. Without the right key a venue returns nothing.
--   * Beacons expire on their own (4 hours at most) and a cleanup job deletes them.
--
-- What a beacon may contain (payload JSON, at most 4 KB). No names, no photos, no faces:
--   { "kind": "pro" | "fit" | "item",
--     "title": "Hiring iOS developers", "company": "Prater Apps",
--     "badges": ["I'm Hiring", "Open to Work"],
--     "offering": "Ladder for loan", "looking_for": "Drill", "fit": "Denim jacket" }

create extension if not exists pgcrypto;

-- Events. Add one row per event (the QR script prints the insert for you).
create table if not exists public.wink_venues (
  id        text primary key check (id ~ '^[a-z0-9-]{2,40}$'),
  name      text not null,
  room_key  text not null,
  opens_at  timestamptz not null default now(),
  closes_at timestamptz not null
);

-- Beacons that are on right now.
create table if not exists public.wink_presence (
  id         uuid primary key default gen_random_uuid(),
  venue_id   text not null references public.wink_venues(id) on delete cascade,
  token      text not null,   -- random token the app makes for each beacon session; never shown on the web
  payload    jsonb not null check (octet_length(payload::text) <= 4096),
  created_at timestamptz not null default now(),
  expires_at timestamptz not null,
  unique (venue_id, token)
);
create index if not exists wink_presence_live on public.wink_presence (venue_id, expires_at);

alter table public.wink_venues   enable row level security;
alter table public.wink_presence enable row level security;
revoke all on public.wink_venues, public.wink_presence from anon, authenticated;

-- Room name and whether it is open. Used by the web page. Returns null for a wrong key.
create or replace function public.wink_room(p_venue text, p_key text)
returns json language sql stable security definer set search_path = public, extensions as $$
  select json_build_object('name', v.name,
                           'open', now() between v.opens_at and v.closes_at,
                           'closes_at', v.closes_at)
  from wink_venues v
  where v.id = p_venue and v.room_key = p_key;
$$;

-- Beacons that are on in an open room. Used by the web page.
-- Returns a short id instead of the beacon token, so nobody can turn someone else's beacon off.
create or replace function public.wink_roster(p_venue text, p_key text)
returns table (id text, payload jsonb, created_at timestamptz)
language sql stable security definer set search_path = public, extensions as $$
  select left(encode(digest(p.token, 'sha256'), 'hex'), 12), p.payload, p.created_at
  from wink_presence p
  join wink_venues v on v.id = p.venue_id
  where v.id = p_venue and v.room_key = p_key
    and now() between v.opens_at and v.closes_at
    and p.expires_at > now()
  order by p.created_at desc
  limit 500;
$$;

-- Turn a beacon on, or refresh it. For the Wink One app (2.1), never called by the web page.
-- The app must not call this in Ghost Mode.
create or replace function public.wink_beacon_on(p_venue text, p_key text, p_token text,
                                                 p_payload jsonb, p_minutes int default 60)
returns boolean language plpgsql security definer set search_path = public, extensions as $$
begin
  if not exists (select 1 from wink_venues v where v.id = p_venue and v.room_key = p_key
                 and now() between v.opens_at and v.closes_at) then
    return false;
  end if;
  if length(p_token) < 16 or length(p_token) > 128 then
    return false;
  end if;
  if (select count(*) from wink_presence where venue_id = p_venue and expires_at > now()) >= 1000 then
    return false;
  end if;
  insert into wink_presence (venue_id, token, payload, expires_at)
  values (p_venue, p_token, p_payload, now() + make_interval(mins => least(greatest(p_minutes, 5), 240)))
  on conflict (venue_id, token) do update
    set payload = excluded.payload, expires_at = excluded.expires_at;
  return true;
end $$;

-- Turn a beacon off right away (Ghost Mode, beacon timer ended, app closed). For the app.
create or replace function public.wink_beacon_off(p_venue text, p_key text, p_token text)
returns void language sql security definer set search_path = public, extensions as $$
  delete from wink_presence p
  using wink_venues v
  where v.id = p.venue_id and v.id = p_venue and v.room_key = p_key and p.token = p_token;
$$;

revoke all on function public.wink_room(text, text), public.wink_roster(text, text),
  public.wink_beacon_on(text, text, text, jsonb, int), public.wink_beacon_off(text, text, text) from public;
grant execute on function public.wink_room(text, text), public.wink_roster(text, text),
  public.wink_beacon_on(text, text, text, jsonb, int), public.wink_beacon_off(text, text, text) to anon;

-- Cleanup every 15 minutes. First turn on pg_cron: Database > Extensions > pg_cron > Enable.
-- Then run this line by itself:
-- select cron.schedule('wink-cleanup', '*/15 * * * *', $$delete from public.wink_presence where expires_at < now()$$);
