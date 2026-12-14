# The YAPPP page's extra sections: the communication workflow, platforms,
# built-into-Apple features and a guide to every area of Settings.
# Every line here matches what the YAPPP Xcode project actually does.
import os
from html import escape as E

OUT = os.path.dirname(os.path.abspath(os.path.dirname(__file__)))

WORKFLOW = [
    ("1", "One tap speaks",
     "Tap any tile and YAPPP says it out loud in the voice you picked. The character on the tile comes alive while it talks."),
    ("2", "A second tap reaches a caregiver",
     "Your caregivers' faces pop up on the tile you just tapped. Tap a face and that caregiver gets the message right away on their phone, even when YAPPP is closed on their end."),
    ("3", "Caregivers reply like a text",
     "The request comes in like a text message. Caregivers answer from the notification with <b>On my way</b>, record a reply, or open the conversation in YAPPP."),
    ("4", "The answer comes back to the tile",
     "Caregivers can send back a voice or video reply. It shows up on the exact tile that asked, and one tap on <b>Hear Reply</b> plays it."),
]

PLATFORMS = [
    ("iPhone", "The full board, sized for every iPhone.", "On the App Store"),
    ("iPad", "Bigger tiles and a two-panel layout.", "On the App Store"),
    ("Mac", "The same board and caregiver tools on your Mac.", "On the Mac App Store"),
    ("Apple Watch", "Worn by the speaker (mini board, Help, hear replies) or by a caregiver (requests, quick replies, help alarm).", "On the App Store"),
    ("Apple TV", "Mirror mode with camera effects, plus games to play solo or with YAPPP devices nearby.", "Approved for Apple TV"),
    ("CarPlay", "Talk tiles, Send and Replies tabs, and Help alerts on the car screen.", "Coming in 2.3"),
]

SIRI = [
    "“Say <i>Juice</i> in YAPPP”",
    "“Send <i>Help</i> in YAPPP”",
    "“Send <i>Hungry</i> to everyone in YAPPP”",
    "“Hear my reply in YAPPP”",
    "“Record a reply in YAPPP”",
    "“What was said on YAPPP”",
    "“Open YAPPP board”",
]

APPLE = [
    ("Siri &amp; App Intents",
     "Say a tile, send a tile to one caregiver or everyone, hear or record a reply, open a board or ask what was said last. Every action is also in the Shortcuts app."),
    ("Widgets",
     "<b>Speak Tiles</b> (pick your own tiles), <b>Caregiver Feed</b>, <b>Today</b> for StandBy, and an <b>Open Board</b> button for the Lock Screen."),
    ("Control Center",
     "A <b>Help</b> button that says “I need help” and alerts your caregivers, and a button that opens your board."),
    ("iMessage app",
     "Coming in 2.3: open YAPPP in any iMessage chat and tap a tile. It goes in as a picture card with a short spoken clip, so everyone can hear it, even without YAPPP."),
    ("Messages-style notifications",
     "Requests arrive like a text. Caregivers answer from the notification with On my way, Record Reply, or I'm coming for help alerts."),
    ("Live Activities",
     "Coming in 2.3: the request and an On my way button on the Lock Screen and Dynamic Island, in the Apple Watch Smart Stack and on the CarPlay Dashboard."),
    ("iCloud",
     "Tiles, boards and settings stay in sync across your devices. Turn it off and everything stays on this device."),
]

SETTINGS = [
    ("🎬", "Animated speaking tiles",
     "Tiles move when they talk: characters come alive when tapped and settle a second after. Video and sign-language tiles play on their own. Turn <b>Animate Tiles</b> off for a calmer board."),
    ("🔎", "“What's this?”",
     "Point the camera at something and YAPPP suggests the word, on your device. People, places and things are sorted for you, and a photo of a person becomes a tile in one tap."),
    ("🧒", "Who uses this board",
     "Choose the board that fits: the <b>Under-3 board</b> with a few big tiles, or the full board for older talkers. Turn music in games on or off here too."),
    ("🏫", "School mode",
     "For school-owned devices. Student data stays on the device: no caregiver messages, iCloud, alerts to other phones or location, and nothing goes to the internet. A school's device management can lock it on."),
    ("👥", "Caregivers &amp; devices",
     "Connect caregivers with an invite code, add their photos to the board, link more than one device, and choose how they reply: voice, video, or their choice."),
    ("🌍", "Language &amp; speech",
     "Switch the whole app to another language, set a language for each tile, and pick the voice and speaking speed. Any tile can use your own recorded voice."),
    ("▦", "Layout &amp; tiles",
     "Grid columns, card size and card style (emoji, photo, text). Add or edit tiles, turn on the ASL board, and send sound to a speaker or TV."),
    ("🔔", "Notifications &amp; reminders",
     "Pick which alerts you get and set a daily practice reminder at the time that works for you."),
    ("📄", "Export &amp; reports",
     "Export usage as CSV or PDF, or make a report for a speech-language pathologist or an IEP meeting."),
    ("🗄️", "Data management",
     "Turn iCloud sync on or off, back up and restore your boards, share a board as a file, or delete all data."),
    ("❓", "Help &amp; About",
     "A built-in help guide with answers to common questions, plus the privacy policy and terms."),
]


def video_block():
    """The Simulator recording of the workflow, once it exists; the board loop until then."""
    if os.path.exists(f"{OUT}/media/yappp-workflow.mp4"):
        src, poster = "/media/yappp-workflow.mp4", "/media/yappp-workflow.jpg"
        label = "Recording of YAPPP: one tap speaks a tile, a second tap sends it to a caregiver, and the caregiver's reply plays on the same tile"
    else:
        src, poster = "/media/yappp-loop.mp4", "/media/yappp-loop.jpg"
        label = "Short looping demo of making tiles in YAPPP"
    return (f'<div class="wf-video"><video src="{src}" poster="{poster}" autoplay loop muted playsinline controls preload="metadata" '
            f'aria-label="{label}"></video></div>')


def sections():
    steps = "".join(f'<li><span class="n" aria-hidden="true">{n}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for n, t, d in WORKFLOW)
    plats = "".join(f'<li><h3>{p}</h3><p>{d}</p><span class="st">{s}</span></li>' for p, d, s in PLATFORMS)
    apple = "".join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in APPLE)
    siri = "".join(f"<li>{s}</li>" for s in SIRI)
    sets = "".join(f'<li><span class="ic" aria-hidden="true">{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, t, d in SETTINGS)
    return f"""
  <section class="asec wrap yos" id="talk" aria-labelledby="tk">
    <p class="ey">The new YAPPP</p>
    <h2 id="tk">Talk, ask and hear back, all from one tile</h2>
    <div class="wf">
      <ol class="steps">{steps}</ol>
      {video_block()}
    </div>
  </section>
  <section class="asec wrap yos" id="platforms" aria-labelledby="pf">
    <h2 id="pf">On every screen in your day</h2>
    <ul class="plats">{plats}</ul>
  </section>
  <section class="asec wrap yos" id="apple" aria-labelledby="ap">
    <h2 id="ap">Built into iPhone</h2>
    <div class="apple">
      <ul class="cards">{apple}</ul>
      <aside class="siri" aria-label="Things you can say to Siri"><h3>Just ask Siri</h3><ul>{siri}</ul></aside>
    </div>
  </section>
  <section class="asec wrap yos" id="settings-guide" aria-labelledby="sg">
    <h2 id="sg">Everything in Settings, explained</h2>
    <p class="lede">The board stays simple. Everything a caregiver needs sits in Settings, behind the board.</p>
    <ul class="setg">{sets}</ul>
  </section>
"""


CSS = """
/* YAPPP feature sections */
.yos .ey{margin:0 0 6px;font-size:13px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--accentText)}
.yos h3{margin:0 0 4px;font-size:18px;color:var(--deep);letter-spacing:-.01em}
.yos p{margin:0;color:#2c2f36}
.yos .lede{margin:-8px 0 18px;font-size:17px}
.wf{display:grid;grid-template-columns:1.1fr 1fr;gap:28px;align-items:center}
.steps{list-style:none;margin:0;padding:0;display:grid;gap:14px}
.steps li{display:flex;gap:16px;align-items:flex-start;background:rgba(255,255,255,.85);border:1px solid rgba(14,33,72,.07);border-radius:var(--radius);padding:18px 20px;box-shadow:var(--shadow)}
.steps .n{flex:none;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:18px;background:var(--accent);color:var(--onAccent)}
.wf-video{justify-self:center;width:min(330px,100%);border-radius:44px;padding:10px;background:#0b0b0c;box-shadow:var(--shadow)}
.wf-video video{display:block;width:100%;border-radius:35px;background:#000}
.plats{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.plats li,.cards li,.setg li{background:linear-gradient(160deg,var(--tint),#fff);border:1px solid rgba(14,33,72,.07);border-radius:var(--radius);padding:20px}
.plats .st{display:inline-block;margin-top:10px;font-size:12px;font-weight:800;text-transform:uppercase;letter-spacing:.05em;color:var(--accentText)}
.apple{display:grid;grid-template-columns:2fr 1fr;gap:18px;align-items:start}
.cards{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.siri{background:linear-gradient(160deg,var(--deep),color-mix(in srgb,var(--deep) 70%,var(--accent)));color:#fff;border-radius:var(--radius);padding:22px}
.siri h3{color:#fff}
.siri ul{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:8px}
.siri li{background:rgba(255,255,255,.12);border-radius:14px;padding:9px 12px;font-weight:600}
.setg{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.setg .ic{display:block;font-size:26px;margin-bottom:8px}
@media (max-width:900px){.wf,.apple{grid-template-columns:1fr}.plats,.setg{grid-template-columns:repeat(2,1fr)}}
@media (max-width:600px){.plats,.setg,.cards{grid-template-columns:1fr}}
"""
