#!/usr/bin/env python3
"""The Prater flagship page: apps/prater/index.html.

Built from Apple's own marketing toolkits:
- the official "Download on the App Store" badge, served by Apple Marketing Tools
- an App Store QR code (prater-qr.svg, made from the App Store link)
- the real App Store screenshots, shown in iPhone frames
- the Smart App Banner (apple-itunes-app meta tag)
- the system font stack, so Apple devices show San Francisco without embedding it

Keeps the site's shared header and footer from the generated page and replaces the rest.
Run on its own (python3 prater_page.py) or from build.py after the app pages are built.
Every feature carries an honest status: Available now, Next update, In development or Planned.
"""
import html, os, re

GEN = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(GEN)
PAGE = f"{OUT}/apps/prater/index.html"
E = html.escape

APP_ID = 6811483796
STORE = f"https://apps.apple.com/us/app/prater/id{APP_ID}"
BADGE = "https://toolbox.marketingtools.apple.com/api/v2/badges/download-on-the-app-store/black/en-us"
SHOT = "https://is1-ssl.mzstatic.com/image/thumb/{}/600x1300bb.jpg"
SHOTS = [
    ("PurpleSource221/v4/9e/e7/3e/9ee73e1b-0620-89d7-d831-28ae458ddf51/iphone63_1.png", "Prater game screen on iPhone"),
    ("PurpleSource221/v4/1b/61/a5/1b61a55b-1e2c-26b9-fb56-5036e5e587a9/iphone63_2.png", "Prater screenshot 2"),
    ("PurpleSource211/v4/a9/29/d3/a929d3ed-2036-1d09-5d0a-553afa17bb6a/iphone63_3.png", "Prater screenshot 3"),
    ("PurpleSource211/v4/05/5a/a5/055aa561-592b-eefa-eb51-ca6fea6b9aa3/iphone63_4.png", "Prater screenshot 4"),
    ("PurpleSource211/v4/bd/c2/43/bdc2437b-357e-8f26-283a-6bada0dc49bb/iphone63_5.png", "Prater screenshot 5"),
    ("PurpleSource211/v4/3f/8a/d4/3f8ad43c-cf28-37ca-3d8a-5226f2875c5b/iphone63_6.png", "Prater screenshot 6"),
    ("PurpleSource211/v4/a0/07/3b/a0073b8d-c410-5037-d0f2-6168be8c9d88/iphone63_7.png", "Prater screenshot 7"),
]

NOW, NEXT, DEV, PLAN = "now", "next", "dev", "plan"
LABEL = {NOW: "Available now", NEXT: "Next update", DEV: "In development", PLAN: "Planned"}

# Devices: status follows the App Store listing (iPhone, iPad, Apple Watch, Apple silicon Mac, Apple TV and AirPods today).
DEVICES = [
    ("iPhone", "AR camera, game host and controller.", NOW, "phone"),
    ("iPad", "A bigger window into the same game.", NOW, "ipad"),
    ("Apple Watch", "Your team and score on your wrist.", NOW, "watch"),
    ("Mac", "Runs Prater on Apple silicon Macs.", NOW, "mac"),
    ("AirPods", "Egg sounds in your ears, nod to repeat a quest.", NOW, "airpods"),
    ("Apple TV", "The family scoreboard on the big screen.", NOW, "tv"),
    ("HomePod", "Countdowns and announcements for the room.", PLAN, "homepod"),
]

GAMES = [
    ("Egg Hunt", "AR eggs hide on your real floor, tables and couch. Find them all and beat your best time.", NOW),
    ("Invasion", "Grab the eggs before the villains catch you. Stun them, break free and claim the treasure.", NOW),
    ("Hide & Seek", "Hide anywhere in the house. Seekers follow the clues; hiders feel the seeker getting close.", NOW),
    ("Tag and Duck, Duck, Goose", "The classics, with your phone calling the tags. Friendly bots join when you play solo.", NOW),
    ("Sound & motion games", "Play with your ears and hands: react to sounds, tilt, count and race the clock.", NOW),
    ("Practice arena", "Watch computer heroes and villains play a full round before you start.", NOW),
    ("Egg Hunt after dark", "A flashlight switch, glowing eggs and a home map so eggs never land in the same spot twice.", NEXT),
    ("Lift quests", "Lift something real, like the book on the table, and an egg pops out from under it.", NEXT),
    ("Freeze Tag", "Team play with freezes and rescues.", DEV),
    ("Villain Hunt", "Cooperative missions against virtual villains.", DEV),
]

NEXT_UPDATE = [
    "Room codes: players type the host's 4-digit code or scan its QR code, and nearby devices without it are kept out.",
    "Apple TVs, Macs and other iPhones or iPads only show a game after the host taps Allow.",
    "Camera sharing and watching from another device start off until you turn them on.",
    "Tap an egg to grab it, or scoop your wrist on Apple Watch, with hot and cold taps as you get close.",
    "Watch a game live on another iPhone or iPad, and Handoff between devices.",
    "Delete all Prater data in Settings. Your home map stays on your phone, out of iCloud and backups.",
]

ROADMAP = [
    ("Prater Studio for Mac", "Host from your Mac, record games, make highlight reels and put the scoreboard on any browser at home.", DEV),
    ("Prater Home", "Game lighting with Apple Home lights you choose, like a blue glow for Freeze Tag.", PLAN),
    ("Prater Find", "Help finding your own family's devices around the house, where Apple's hardware supports it.", PLAN),
    ("Prater Away", "Varied Apple Home lighting schedules while you're out, with one button to stop everything.", PLAN),
]

ICONS = {   # simple line drawings, 24x24, currentColor
    "phone": '<rect x="7" y="2.5" width="10" height="19" rx="2.6"/><path d="M10.5 5h3"/>',
    "ipad": '<rect x="4" y="2.5" width="16" height="19" rx="2.4"/><circle cx="12" cy="18.6" r=".6"/>',
    "watch": '<rect x="6.5" y="6" width="11" height="12" rx="3"/><path d="M9 6l.6-3h4.8l.6 3M9 18l.6 3h4.8l.6-3"/>',
    "mac": '<rect x="3" y="4" width="18" height="12" rx="1.6"/><path d="M1.5 19.5h21"/>',
    "airpods": '<path d="M8 4a3 3 0 0 0-3 3v1a3 3 0 0 0 3 3v8.5M16 4a3 3 0 0 1 3 3v1a3 3 0 0 1-3 3v8.5"/>',
    "tv": '<rect x="2.5" y="4" width="19" height="12.5" rx="1.6"/><path d="M8 20.5h8"/>',
    "homepod": '<path d="M6 8c0-3 2.7-4.5 6-4.5S18 5 18 8v9c0 2.5-2.7 3.5-6 3.5S6 19.5 6 17z"/><ellipse cx="12" cy="5.6" rx="3" ry="1"/>',
}


ROAD_LINKS = {"Prater Studio for Mac": "/apps/prater/studio/"}


def link_to(name):
    url = ROAD_LINKS.get(name)
    return f'<a href="{url}" style="color:#fff">{E(name)} ›</a>' if url else E(name)


def tag(status):
    return f'<span class="st st-{status}">{LABEL[status]}</span>'


def icon(name):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def phone(i, eager=False):
    src, alt = SHOTS[i]
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<figure class="iphone"><div class="screen"><img src="{SHOT.format(src)}" alt="{E(alt)}" '
            f'width="600" height="1300" {load}></div></figure>')


def badge(size="lg"):
    return (f'<a class="badge badge-{size}" href="{STORE}" target="_blank" rel="noopener">'
            f'<img src="{BADGE}" alt="Download on the App Store" height="{56 if size == "lg" else 44}"></a>')


CSS = """
.pr{--bg:#0C101C;--panel:#141a2b;--line:rgba(255,255,255,.09);--ink:#f5f7fa;--soft:#b9c3d3;--cyan:#1CC8E6;--cyan2:#70e5f7;
  --sys:-apple-system,BlinkMacSystemFont,"SF Pro Display","SF Pro Text","Helvetica Neue",Helvetica,Arial,sans-serif;
  background:var(--bg);color:var(--ink);font-family:var(--sys);overflow:hidden}
.pr a{color:inherit}
.pr .wrap{max-width:1120px}
.pr h1,.pr h2,.pr h3{font-family:var(--sys);letter-spacing:-.022em;margin:0;color:#fff}
.pr .eyebrow{font-size:13px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--cyan2);margin:0 0 14px}
.pr .lede{font-size:clamp(19px,2.2vw,23px);line-height:1.45;color:var(--soft);margin:18px 0 0;max-width:34ch}
.pr section{padding:clamp(64px,9vw,120px) 0}
.pr section+section{border-top:1px solid var(--line)}
.pr .h2{font-size:clamp(34px,5vw,56px);font-weight:700;line-height:1.05}
.pr .sub{color:var(--soft);font-size:19px;line-height:1.5;max-width:56ch;margin:16px 0 0}
/* hero */
.pr-hero{position:relative;padding-top:clamp(48px,7vw,96px)!important}
.pr-hero:before{content:"";position:absolute;inset:-20% -10% auto auto;width:900px;height:900px;pointer-events:none;
  background:radial-gradient(closest-side,rgba(28,200,230,.28),transparent 70%)}
.pr-hero .wrap{position:relative;display:grid;grid-template-columns:1.1fr .9fr;gap:40px;align-items:center}
.pr-hero .appicon{width:96px;height:96px;border-radius:22.5%;box-shadow:0 12px 30px -8px rgba(0,0,0,.6);margin-bottom:26px}
.pr-hero h1{font-size:clamp(56px,9vw,104px);font-weight:800;line-height:.95}
.pr-hero h1 span{display:block;font-size:.42em;font-weight:700;letter-spacing:-.015em;color:var(--cyan2);margin-top:14px;line-height:1.1}
.pr-hero .cta{display:flex;align-items:center;gap:22px;margin-top:34px;flex-wrap:wrap}
.pr .badge img{display:block;width:auto}
.pr .badge-lg img{height:56px}.pr .badge-sm img{height:44px}
.pr .qr{display:flex;align-items:center;gap:12px;color:var(--soft);font-size:14px;line-height:1.3}
.pr .qr svg{width:84px;height:84px;background:#fff;border-radius:12px;padding:6px}
.pr .facts{display:flex;gap:8px;flex-wrap:wrap;margin-top:24px}
.pr .facts span{font-size:13px;font-weight:600;color:var(--soft);border:1px solid var(--line);border-radius:999px;padding:5px 12px}
.pr-hero .stage{display:flex;justify-content:center}
.pr-hero .iphone{width:min(310px,72vw);transform:rotate(-3deg)}
/* iPhone frame, drawn in CSS */
.pr .iphone{margin:0;aspect-ratio:600/1300;border-radius:15%/7%;padding:3.4%;flex:none;
  background:linear-gradient(145deg,#3b4253,#11151f 45%,#2a3040);box-shadow:0 0 0 1.5px #555c6c inset,0 40px 80px -30px rgba(0,0,0,.8)}
.pr .iphone .screen{position:relative;height:100%;border-radius:12.5%/5.8%;overflow:hidden;background:#000}
.pr .iphone .screen:after{content:"";position:absolute;top:2.2%;left:50%;width:31%;height:3.6%;transform:translateX(-50%);background:#000;border-radius:99px}
.pr .iphone img{width:100%;height:100%;object-fit:cover}
/* status tags */
.pr .st{display:inline-block;font-size:11.5px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;border-radius:999px;padding:4px 10px;white-space:nowrap}
.pr .st-now{background:rgba(52,199,89,.16);color:#6fe08c}
.pr .st-next{background:rgba(28,200,230,.16);color:var(--cyan2)}
.pr .st-dev{background:rgba(255,159,10,.16);color:#ffc164}
.pr .st-plan{background:rgba(255,255,255,.08);color:#c9cfda}
.pr .legend{display:flex;gap:8px;flex-wrap:wrap;margin-top:26px}
/* devices */
.pr .devices{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin-top:44px}
.pr .dev{background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:22px}
.pr .dev svg{width:34px;height:34px;color:var(--cyan2)}
.pr .dev h3{font-size:20px;margin:14px 0 6px}
.pr .dev p{margin:0 0 14px;color:var(--soft);font-size:15px;line-height:1.45}
/* screenshots */
.pr .shots{display:flex;gap:22px;overflow-x:auto;scroll-snap-type:x mandatory;padding:44px 22px 30px;margin:0 -22px;scrollbar-width:none}
.pr .shots::-webkit-scrollbar{display:none}
.pr .shots .iphone{width:250px;scroll-snap-align:center}
/* games */
.pr .games{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px;margin-top:44px}
.pr .game{background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:24px;display:flex;flex-direction:column;gap:10px}
.pr .game h3{font-size:21px}
.pr .game .st{align-self:flex-start}
.pr .game p{margin:0;color:var(--soft);font-size:15.5px;line-height:1.5;flex:1}
/* next update + roadmap */
.pr .split{display:grid;grid-template-columns:1fr 1fr;gap:clamp(30px,5vw,70px);margin-top:44px}
.pr .list{list-style:none;margin:0;padding:0}
.pr .pr-promo{width:100%;max-width:1100px;aspect-ratio:16/9;border-radius:24px;background:#1A0F2E;display:block;margin:24px auto 0}
.pr .list li{padding:16px 0;border-bottom:1px solid var(--line);color:var(--soft);line-height:1.5}
.pr .list li b{display:flex;justify-content:space-between;gap:12px;align-items:center;color:#fff;font-size:18px;margin-bottom:4px}
.pr .note{font-size:13.5px;color:#8792a6;line-height:1.5;margin-top:22px;max-width:70ch}
/* trust */
.pr .trust{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:44px}
.pr .trust div{border-top:2px solid var(--cyan);padding-top:16px}
.pr .trust b{display:block;font-size:20px;color:#fff;margin-bottom:6px}
.pr .trust span{color:var(--soft);font-size:15px;line-height:1.5}
/* closing */
.pr-close{text-align:center}
.pr-close .appicon{width:84px;height:84px;border-radius:22.5%;margin:0 auto 22px}
.pr-close .cta{display:flex;justify-content:center;align-items:center;gap:22px;margin-top:30px;flex-wrap:wrap}
.pr-close dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:18px;max-width:820px;margin:56px auto 0;text-align:left}
.pr-close dt{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#8792a6}
.pr-close dd{margin:4px 0 0;font-weight:600}
.pr-close .links{display:flex;justify-content:center;gap:22px;flex-wrap:wrap;margin-top:36px;font-size:15px}
.pr-close .links a{color:var(--cyan2);text-decoration:none}
@media (max-width:860px){
  .pr-hero .wrap{grid-template-columns:1fr}
  .pr-hero .iphone{width:min(260px,66vw)}
  .pr .split{grid-template-columns:1fr}
  .pr .trust{grid-template-columns:1fr 1fr}
  .pr .devices{grid-template-columns:1fr 1fr;gap:10px}
  .pr .dev{padding:16px}
  .pr .dev h3{font-size:17px}
  .pr .qr{display:none}
}
@media (prefers-reduced-motion:reduce){.pr-hero .iphone{transform:none}}
"""


def main_html(qr):
    devices = "".join(f'<div class="dev">{icon(ic)}<h3>{E(n)}</h3><p>{E(d)}</p>{tag(s)}</div>' for n, d, s, ic in DEVICES)
    games = "".join(f'<article class="game">{tag(s)}<h3>{E(n)}</h3><p>{E(d)}</p></article>' for n, d, s in GAMES)
    nxt = "".join(f"<li>{E(t)}</li>" for t in NEXT_UPDATE)
    road = "".join(f"<li><b>{link_to(n)} {tag(s)}</b>{E(d)}</li>" for n, d, s in ROADMAP)
    shots = "".join(phone(i) for i in range(len(SHOTS)))
    legend = "".join(tag(s) for s in (NOW, NEXT, DEV, PLAN))
    return f"""<main id="main" class="pr">
  <section class="pr-hero" id="top">
    <div class="wrap">
      <div>
        <img class="appicon" src="/assets/apps/prater/icon.jpg" alt="Prater app icon" width="96" height="96">
        <p class="eyebrow">Family games for your real home</p>
        <h1>Prater<span>Your home is the console. Your Apple devices are the controllers.</span></h1>
        <p class="lede">Hide eggs on your real couch, run from villains in your real hallway, and play hide and seek with your iPhone as the referee.</p>
        <div class="cta">{badge()}<div class="qr" aria-hidden="true">{qr}<span>Scan with your<br>iPhone camera</span></div></div>
        <div class="facts"><span>Free</span><span>No ads</span><span>No accounts</span><span>Ages 9+</span><span>iOS 26 or later</span></div>
      </div>
      <div class="stage">{phone(0, eager=True)}</div>
    </div>
  </section>

  <section id="video" aria-labelledby="vd">
    <div class="wrap">
      <p class="eyebrow">Watch</p>
      <h2 class="h2" id="vd">Your house is the game board.</h2>
      <p class="sub">45 seconds of Egg Hunt, the family race and lights-out Hide &amp; Seek.</p>
      <video class="pr-promo" src="/media/prater-promo.mp4" poster="/media/prater-promo.jpg" controls playsinline preload="metadata"
        aria-label="45-second Prater video: AR Egg Hunt, family race, Hide and Seek in the dark, scare level by age, and family-safe privacy"></video>
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:28px;margin:32px auto 0;max-width:1100px">
        <video src="/media/prater-console-short.mp4" poster="/media/prater-console-short.jpg" controls playsinline preload="none"
          style="width:min(100%,300px);aspect-ratio:9/16;border-radius:24px;background:#1A0F2E;display:block"
          aria-label="42-second vertical Prater video: your iPhone, Apple Watch, AirPods and Apple TV become one family game console"></video>
        <div style="flex:1;min-width:240px"><h3 style="margin:0 0 8px">You already own a game console.</h3>
          <p class="sub" style="margin:0">Your iPhone is the AR camera and controller, your Apple Watch keeps score, your AirPods play the egg sounds and your Apple TV becomes the family scoreboard. 42 seconds.</p></div>
      </div>
    </div>
  </section>

  <section id="devices" aria-labelledby="dv">
    <div class="wrap">
      <p class="eyebrow">Works with what you have</p>
      <h2 class="h2" id="dv">One iPhone is enough.<br>Every device adds more.</h2>
      <p class="sub">Start with a single iPhone. Prater notices the Apple devices your family already owns and gives each one a job. You never need to buy anything new to play.</p>
      <div class="legend">{legend}</div>
      <div class="devices">{devices}</div>
    </div>
  </section>

  <section id="screens" aria-labelledby="sc">
    <div class="wrap">
      <p class="eyebrow">See it</p>
      <h2 class="h2" id="sc">Straight from the App Store.</h2>
      <p class="sub">These are the real screens from Prater 1.0. Swipe to see more.</p>
      <div class="shots" tabindex="0" aria-label="Prater screenshots">{shots}</div>
    </div>
  </section>

  <section id="games" aria-labelledby="gm">
    <div class="wrap">
      <p class="eyebrow">Stop sitting. Start playing.</p>
      <h2 class="h2" id="gm">Games played in your own rooms.</h2>
      <p class="sub">Every game has a clear start, middle and finish, so a round is easy to begin and easy to end.</p>
      <div class="games">{games}</div>
    </div>
  </section>

  <section id="next" aria-labelledby="nx">
    <div class="wrap">
      <p class="eyebrow">What's coming</p>
      <h2 class="h2" id="nx">Built in the open.</h2>
      <p class="sub">Here's exactly what's shipped, what's in the next update, and what we're still building, so you always know what you're getting.</p>
      <div class="split">
        <div><h3 style="font-size:24px">In the next update {tag(NEXT)}</h3><ul class="list">{nxt}</ul></div>
        <div><h3 style="font-size:24px">Further out</h3><ul class="list">{road}</ul></div>
      </div>
      <p class="note">Features in development or planned can change before release and depend on compatible hardware, permissions and Apple's software. Prater Away and Prater Home are family conveniences, not security systems. The App Store listing shows what's available today.</p>
    </div>
  </section>

  <section id="trust" aria-labelledby="tr">
    <div class="wrap">
      <p class="eyebrow">The Prater standard</p>
      <h2 class="h2" id="tr">Simple. Trustworthy. Smart. Connected.</h2>
      <div class="trust">
        <div><b>Simple</b><span>Pick a game and play. Phones on the same Wi-Fi join in seconds.</span></div>
        <div><b>Trust</b><span>No ads, no accounts, no data collected. Coins are for fun only, never real money.</span></div>
        <div><b>Intelligence</b><span>Prater adapts the game to the players and devices in the room.</span></div>
        <div><b>Connectivity</b><span>Your Apple devices work together as one game instead of separate apps.</span></div>
      </div>
    </div>
  </section>

  <section class="pr-close" id="info" aria-labelledby="gt">
    <div class="wrap">
      <img class="appicon" src="/assets/apps/prater/icon.jpg" alt="" width="84" height="84">
      <h2 class="h2" id="gt">Your family is the game.</h2>
      <div class="cta">{badge()}</div>
      <dl>
        <div><dt>Developer</dt><dd>Prater Apps LLC</dd></div>
        <div><dt>Category</dt><dd>Games</dd></div>
        <div><dt>Price</dt><dd>Free</dd></div>
        <div><dt>Age rating</dt><dd>9+</dd></div>
        <div><dt>Requires</dt><dd>iOS 26 or later</dd></div>
      </dl>
      <div class="links">
        <a href="{STORE}" target="_blank" rel="noopener">View on the App Store ↗</a>
        <a href="/prater/support/">Get support ›</a>
        <a href="/prater/privacy.html">Privacy Policy ›</a>
      </div>
    </div>
  </section>
</main>
"""


def build():
    page = open(PAGE).read()
    qr = open(f"{GEN}/prater-qr.svg").read()
    qr = re.sub(r"<\?xml[^>]*>\s*", "", qr)
    # head: drop the old inline Prater styles, keep the Smart App Banner, add ours
    page = re.sub(r"\s*<style>.*?</style>", "", page, count=1, flags=re.S)
    if 'name="apple-itunes-app"' not in page:
        page = page.replace("</head>", f'<meta name="apple-itunes-app" content="app-id={APP_ID}">\n</head>', 1)
    page = page.replace("</head>", f'<link rel="preconnect" href="https://is1-ssl.mzstatic.com">\n<style>{CSS}</style>\n</head>', 1)
    # body: drop the per-app sticky bar, replace <main>
    page = re.sub(r'<div class="appnav">.*?</div>\s*</div>\s*', "", page, count=1, flags=re.S)
    page, n = re.subn(r"<main id=\"main\".*?</main>\s*", lambda m: main_html(qr), page, count=1, flags=re.S)
    assert n == 1, "no <main> found"
    open(PAGE, "w").write(page)
    print("prater page:", PAGE)
    build_join(page)
    build_studio(page)


# ---------- praterapps.com/join/ : the link a Prater host's QR code points to ----------
# With Prater installed, iOS opens the app straight from the link (Universal Links, see
# /.well-known/apple-app-site-association) and this page is never shown. Without it, or
# on a computer, this page says how to join. The room code rides after the # so it never
# reaches the web server; the game name is the only thing in the query.
GAME_TITLES = {"eggHunt": "Egg Hunt", "invasion": "Invasion", "hideAndSeek": "Hide & Seek",
               "tag": "Tag", "duckDuckGoose": "Duck, Duck, Goose"}

JOIN_MAIN = """<main id="main" class="pr">
  <section class="pr-close pr-join">
    <div class="wrap">
      <img class="appicon" src="/assets/apps/prater/icon.jpg" alt="Prater app icon" width="84" height="84">
      <p class="eyebrow">You're invited</p>
      <h1 class="h2" id="jt">Join a Prater game</h1>
      <p class="sub" id="jd" style="margin-left:auto;margin-right:auto">Someone nearby is hosting a game. Open Prater on your iPhone or iPad to join.</p>
      <p class="code" id="jc" hidden>Room code <b></b></p>
      <div class="cta">
        <a class="open" id="jo" href="prater://join">Open in Prater</a>
        __BADGE__
      </div>
      <ol class="steps">
        <li>Be on the same Wi-Fi as the person hosting.</li>
        <li>Open Prater. If you came from a QR code, the game opens by itself.</li>
        <li>Type the 4-digit room code from the host's screen if Prater asks for it.</li>
      </ol>
      <p class="note" style="margin:30px auto 0">Prater joins over your home Wi-Fi. No account, and nothing about the game is sent to this website.</p>
    </div>
  </section>
</main>
<script>
(function(){
  var T=__TITLES__, q=new URLSearchParams(location.search), g=q.get("game"), c=(location.hash.match(/\\d{4}/)||[])[0];
  if(!T[g]) g=null;
  if(g){document.getElementById("jt").textContent="Join "+T[g];}
  if(c){var e=document.getElementById("jc");e.hidden=false;e.querySelector("b").textContent=c;}
  var u="prater://join"+(g?"?game="+g+(c?"&code="+c:""):"");
  document.getElementById("jo").href=u;
  if(!/iPhone|iPad|Macintosh/.test(navigator.userAgent)||!("ontouchend" in document)){
    document.getElementById("jd").textContent="Open this link on the iPhone or iPad you want to play on, or scan the host's QR code with its camera.";
  }
})();
</script>
"""

JOIN_CSS = """
.pr-join{min-height:70vh;padding-top:clamp(56px,9vw,110px)!important}
.pr-join .code{font-size:20px;color:var(--soft);margin:22px 0 0}
.pr-join .code b{font:700 34px/1 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.18em;color:#fff;margin-left:10px}
.pr-join .open{display:inline-flex;align-items:center;height:56px;padding:0 26px;border-radius:14px;background:var(--cyan);color:#06121a;font-weight:700;font-size:18px;text-decoration:none}
.pr-join .steps{max-width:520px;margin:44px auto 0;text-align:left;color:var(--soft);line-height:1.6;padding-left:22px}
.pr-join .steps li{margin:8px 0;padding:0;background:none;border:0;box-shadow:none;border-radius:0;color:var(--soft);list-style:decimal;font-size:17px;display:list-item}
.pr-join .steps li:before{content:none}
"""


def build_join(prater_page):
    import json
    page = prater_page
    page = re.sub(r"<title>.*?</title>", "<title>Join a Prater game</title>", page, count=1)
    page = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', r"\1Someone nearby invited you to a Prater game. Open it in Prater on your iPhone or iPad.", page)
    page = re.sub(r'(<meta property="og:title" content=")[^"]*', r"\1Join a Prater game", page)
    page = page.replace('href="https://praterapps.com/apps/prater/"', 'href="https://praterapps.com/join/"')
    page = page.replace("</style>", JOIN_CSS + "</style>", 1)
    page = page.replace("</head>", '<meta name="robots" content="noindex">\n</head>', 1)
    main = JOIN_MAIN.replace("__BADGE__", badge("sm")).replace("__TITLES__", json.dumps(GAME_TITLES))
    page, n = re.subn(r"<main id=\"main\".*?</main>\s*", lambda m: main, page, count=1, flags=re.S)
    assert n == 1
    os.makedirs(f"{OUT}/join", exist_ok=True)
    open(f"{OUT}/join/index.html", "w").write(page)
    print("join page:", f"{OUT}/join/index.html")



# ---------- praterapps.com/apps/prater/studio/ : Prater Studio for Mac (in development) ----------
STUDIO_FEATURES = [
    ("Host from your Mac", "Your Mac runs Hide & Seek: it counts out loud, keeps the clock and shows the room code and QR code to join."),
    ("Live board", "Follow every player and the clock on a big screen while the game runs."),
    ("Scoreboard on any browser", "Turn it on and Studio shows a link and QR code. Any browser on your Wi-Fi can open the clock and scores: a Chromebook, a smart TV, Grandma's laptop. It shows names and scores only, never where anyone is hiding."),
    ("Replays and highlights", "Studio records the game only if you turn recording on, then turns it into replays and highlight reels you can export."),
    ("Player stats, achievements and tournaments", "Wins, points, finds and best rounds for everyone in the family, game after game."),
    ("Your data stays home", "Studio talks to the phones over your Wi-Fi. Old recordings delete themselves after the number of days you choose."),
]

STUDIO_MAIN = """<main id="main" class="pr">
  <section class="pr-hero" id="top">
    <div class="wrap" style="grid-template-columns:1fr">
      <div>
        <img class="appicon" src="/assets/apps/prater/icon.jpg" alt="Prater app icon" width="96" height="96">
        <p class="eyebrow">Prater Studio for Mac · __DEV__</p>
        <h1>Prater Studio<span>The game master's station for family game night.</span></h1>
        <p class="lede" style="max-width:46ch">Your Mac hosts the game, keeps the score and puts the scoreboard on any screen in the house. Everything runs over your own Wi-Fi.</p>
        <div class="cta"><a class="open-mail" href="mailto:courtney@praterapps.com?subject=Tell%20me%20when%20Prater%20Studio%20launches">Tell me when it launches</a></div>
        <div class="facts"><span>Mac</span><span>Works with Prater on iPhone and iPad</span><span>No accounts</span><span>Stays on your Wi-Fi</span></div>
      </div>
    </div>
  </section>
  <section aria-labelledby="sf">
    <div class="wrap">
      <p class="eyebrow">What it does</p>
      <h2 class="h2" id="sf">Run the game from the couch.</h2>
      <p class="sub">Prater Studio is still being built. Here's what it does in our development builds, so you know what's coming.</p>
      <div class="games">__FEATURES__</div>
    </div>
  </section>
  <section class="pr-scoreboard" aria-labelledby="sb">
    <div class="wrap split">
      <div>
        <p class="eyebrow">New</p>
        <h2 class="h2" id="sb">A scoreboard on every screen.</h2>
        <p class="sub">Turn on Scoreboard on Wi-Fi in Prater Studio and scan its QR code. Any browser at home shows the live clock and scores. The link has a private key, only works on your Wi-Fi, and stops working when you make a new link or quit Studio.</p>
      </div>
      <div class="sbdemo" aria-hidden="true">
        <div class="sbtop"><div><small>PRATER SCOREBOARD</small><b>Hide &amp; Seek</b><i>Seeking</i></div><strong>1:27</strong></div>
        <div class="row"><span>1</span><b>Mia<em>Seeker</em></b><u></u><strong>40</strong></div>
        <div class="row"><span>2</span><b>Leo<em>Hider</em></b><u>Found</u><strong>10</strong></div>
        <div class="row"><span>3</span><b>Ava<em>Hider</em></b><u></u><strong>0</strong></div>
      </div>
    </div>
  </section>
  <section class="pr-close" aria-labelledby="gt">
    <div class="wrap">
      <h2 class="h2" id="gt">Start with Prater on iPhone today.</h2>
      <p class="sub" style="margin-left:auto;margin-right:auto">Prater Studio adds to the games you already play. You don't need a Mac to play Prater.</p>
      <div class="cta">__BADGE__</div>
      <div class="links"><a href="/apps/prater/">Back to Prater ›</a><a href="mailto:courtney@praterapps.com?subject=Prater%20Studio">Ask about Prater Studio ›</a><a href="/prater/privacy.html">Privacy Policy ›</a></div>
      <p class="note" style="margin:30px auto 0">Prater Studio is in development. Features can change before release.</p>
    </div>
  </section>
</main>
"""

STUDIO_CSS = """
.pr .open-mail{display:inline-flex;align-items:center;height:56px;padding:0 26px;border-radius:14px;background:var(--cyan);color:#06121a;font-weight:700;font-size:18px;text-decoration:none}
.pr-scoreboard .split{align-items:center}
.sbdemo{background:#0a0e18;border:1px solid var(--line);border-radius:22px;padding:22px;box-shadow:0 40px 80px -30px rgba(0,0,0,.8)}
.sbdemo .sbtop{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:16px}
.sbdemo small{display:block;color:var(--cyan2);font-weight:800;letter-spacing:.14em;font-size:11px}
.sbdemo .sbtop b{display:block;font-size:26px;color:#fff}
.sbdemo i{font-style:normal;color:var(--soft)}
.sbdemo .sbtop strong{font-size:54px;line-height:1;color:#fff;font-variant-numeric:tabular-nums}
.sbdemo .row{display:grid;grid-template-columns:28px 1fr auto 44px;gap:12px;align-items:center;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:12px 16px;margin-top:8px;color:#fff}
.sbdemo .row span{color:var(--soft)}
.sbdemo .row em{display:block;font-style:normal;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--soft)}
.sbdemo .row u{text-decoration:none;font-size:11px;font-weight:800;text-transform:uppercase;background:rgba(255,255,255,.1);border-radius:99px;padding:3px 9px}
.sbdemo .row u:empty{display:none}
.sbdemo .row strong{text-align:right;font-variant-numeric:tabular-nums}
"""


def build_studio(prater_page):
    page = prater_page
    title, desc = "Prater Studio for Mac — Prater Apps", "Prater Studio turns your Mac into the game master's station: host games, replays, highlights and a scoreboard for any browser at home. In development."
    page = re.sub(r"<title>.*?</title>", f"<title>{E(title)}</title>", page, count=1)
    page = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + E(desc), page)
    page = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + E(title), page)
    page = page.replace('href="https://praterapps.com/apps/prater/"', 'href="https://praterapps.com/apps/prater/studio/"')
    page = page.replace("</style>", STUDIO_CSS + "</style>", 1)
    feats = "".join(f'<article class="game">{tag(DEV)}<h3>{E(n)}</h3><p>{E(d)}</p></article>' for n, d in STUDIO_FEATURES)
    main = (STUDIO_MAIN.replace("__DEV__", LABEL[DEV]).replace("__FEATURES__", feats).replace("__BADGE__", badge()))
    page, n = re.subn(r"<main id=\"main\".*?</main>\s*", lambda m: main, page, count=1, flags=re.S)
    assert n == 1
    os.makedirs(f"{OUT}/apps/prater/studio", exist_ok=True)
    open(f"{OUT}/apps/prater/studio/index.html", "w").write(page)
    print("studio page:", f"{OUT}/apps/prater/studio/index.html")


if __name__ == "__main__":
    build()
