// Wink One room page: shows the beacons that are on at one event.
// Link format: https://praterapps.com/winkone/room/?v=<venue-id>&k=<room-key>
// Reads only through the Supabase functions wink_room and wink_roster (see _supabase/wink_room.sql).
// Shows only what each person chose to broadcast. No names, no photos, nothing made up.
(function () {
  "use strict";
  var cfg = window.WINK_ROOM || {};
  var params = new URLSearchParams(location.search);
  var venue = (params.get("v") || "").toLowerCase();
  var key = params.get("k") || "";

  var $ = function (id) { return document.getElementById(id); };
  var titleEl = $("roomTitle"), statusEl = $("roomStatus"), dotEl = $("roomDot"),
      listEl = $("roomList"), emptyEl = $("roomEmpty"), countEl = $("roomCount");
  var timer = null;

  function setStatus(text, state) {
    statusEl.textContent = text;
    dotEl.className = "dot" + (state ? " " + state : "");
  }
  function showEmpty(text) {
    listEl.hidden = true;
    emptyEl.hidden = false;
    emptyEl.textContent = text;
  }

  function rpc(name, body) {
    return fetch(cfg.url.replace(/\/$/, "") + "/rest/v1/rpc/" + name, {
      method: "POST",
      headers: { "Content-Type": "application/json", "apikey": cfg.anonKey,
                 "Authorization": "Bearer " + cfg.anonKey },
      body: JSON.stringify(body)
    }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    });
  }

  function text(tag, value, cls) {
    var el = document.createElement(tag);
    if (cls) el.className = cls;
    el.textContent = value;
    return el;
  }
  function str(v, max) {
    return typeof v === "string" ? v.trim().slice(0, max || 120) : "";
  }
  var KIND = { pro: "Pro", fit: "Fit", item: "Offer / Need" };

  function card(row) {
    var p = row.payload || {};
    var kind = KIND[p.kind] ? p.kind : "item";
    var li = document.createElement("li");
    li.className = "card";
    li.appendChild(text("span", KIND[kind], "kind " + kind));
    var title = str(p.title) || str(p.company) || "Wink One beacon";
    li.appendChild(text("h3", title));
    if (str(p.company) && str(p.company) !== title) li.appendChild(text("p", str(p.company), "sub"));

    if (Array.isArray(p.badges) && p.badges.length) {
      var ul = document.createElement("ul");
      ul.className = "badges";
      p.badges.slice(0, 6).forEach(function (b) { if (str(b, 40)) ul.appendChild(text("li", str(b, 40))); });
      li.appendChild(ul);
    }
    var dl = document.createElement("dl"), any = false;
    [["offering", "Offering"], ["looking_for", "Looking for"], ["fit", "Wearing"]].forEach(function (f) {
      var v = str(p[f[0]], 160);
      if (v) { dl.appendChild(text("dt", f[1])); dl.appendChild(text("dd", v)); any = true; }
    });
    if (any) li.appendChild(dl);
    return li;
  }

  function render(rows) {
    countEl.textContent = rows.length === 1 ? "1 beacon on" : rows.length + " beacons on";
    if (!rows.length) {
      showEmpty("No beacons are on right now. This list updates by itself.");
      return;
    }
    emptyEl.hidden = true;
    listEl.hidden = false;
    var frag = document.createDocumentFragment();
    rows.forEach(function (r) { frag.appendChild(card(r)); });
    listEl.replaceChildren(frag);
  }

  function refresh() {
    rpc("wink_roster", { p_venue: venue, p_key: key })
      .then(function (rows) {
        setStatus("Live · updates every " + (cfg.pollSeconds || 8) + " seconds", "live");
        render(Array.isArray(rows) ? rows : []);
      })
      .catch(function () { setStatus("Can't reach the room right now. Trying again…", "warn"); });
  }

  function start() {
    stop();
    refresh();
    timer = setInterval(refresh, Math.max(5, cfg.pollSeconds || 8) * 1000);
  }
  function stop() { if (timer) { clearInterval(timer); timer = null; } }

  // 1. No venue in the link: plain landing page.
  if (!venue || !key || !/^[a-z0-9-]{2,40}$/.test(venue)) {
    setStatus("Scan the Wink One QR code at your event to see who's beaconing.", "");
    showEmpty("No event selected.");
    return;
  }
  // 2. The live service isn't set up yet.
  if (!cfg.url || !cfg.anonKey) {
    setStatus("This room isn't live yet.", "warn");
    showEmpty("Get Wink One to see and match with people nearby.");
    return;
  }
  // 3. Check the room, then poll while the page is on screen.
  rpc("wink_room", { p_venue: venue, p_key: key })
    .then(function (room) {
      if (!room || !room.name) {
        setStatus("This QR code isn't valid. Ask the event host for a new one.", "warn");
        showEmpty("Room not found.");
        return;
      }
      titleEl.textContent = room.name;
      document.title = room.name + " · Wink One room";
      if (!room.open) {
        setStatus("This room isn't open right now.", "warn");
        showEmpty("Come back during the event.");
        return;
      }
      start();
      document.addEventListener("visibilitychange", function () {
        if (document.visibilityState === "visible") start(); else stop();
      });
    })
    .catch(function () {
      setStatus("Can't reach the room right now. Refresh to try again.", "warn");
      showEmpty("Get Wink One to see and match with people nearby.");
    });
})();
