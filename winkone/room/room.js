// Wink One event page: what vendors at one event are selling and wearing.
// Link on the sign: https://praterapps.com/winkone/room/?v=<event-id>&k=<shopper-key>
// Reads only through the Supabase functions in _supabase/wink_room.sql.
// Everything a vendor typed is shown as plain text, and links must be https.
(function () {
  "use strict";
  var cfg = window.WINK_ROOM || {};
  var params = new URLSearchParams(location.search);
  var venue = (params.get("v") || "").toLowerCase();
  var key = params.get("k") || "";

  var $ = function (id) { return document.getElementById(id); };
  var titleEl = $("roomTitle"), statusEl = $("roomStatus"), dotEl = $("roomDot"),
      listEl = $("roomList"), emptyEl = $("roomEmpty"), countEl = $("roomCount"), sheet = $("itemSheet");
  var timer = null, last = "", counted = {}, seenWatcher = null;

  // A random number for this tab only, so one person's taps count once. Gone when the tab closes.
  var visitor = (function () {
    var make = function () {
      var b = new Uint8Array(16); crypto.getRandomValues(b);
      return Array.from(b, function (x) { return x.toString(16).padStart(2, "0"); }).join("");
    };
    try {
      var v = sessionStorage.getItem("winkVisitor");
      if (!v) { v = make(); sessionStorage.setItem("winkVisitor", v); }
      return v;
    } catch (e) { return make(); }
  })();

  function setStatus(text, state) {
    if (statusEl.textContent !== text) statusEl.textContent = text;
    dotEl.className = "dot" + (state ? " " + state : "");
  }
  function showEmpty(text) {
    last = "";
    listEl.hidden = true;
    emptyEl.hidden = false;
    emptyEl.textContent = text;
  }

  function rpc(name, body, keepalive) {
    return fetch(cfg.url.replace(/\/$/, "") + "/rest/v1/rpc/" + name, {
      method: "POST", keepalive: !!keepalive,
      headers: { "Content-Type": "application/json", "apikey": cfg.anonKey,
                 "Authorization": "Bearer " + cfg.anonKey },
      body: JSON.stringify(body)
    }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.status === 204 ? null : r.text().then(function (t) { return t ? JSON.parse(t) : null; });
    });
  }

  function count(card, kind, item) {
    var k = card + kind + item;
    if (counted[k]) return;
    counted[k] = true;
    rpc("wink_tap", { p_venue: venue, p_key: key, p_card: card, p_kind: kind, p_item: item, p_visitor: visitor }, true)
      .catch(function () { counted[k] = false; });
  }

  function text(tag, value, cls) {
    var el = document.createElement(tag);
    if (cls) el.className = cls;
    el.textContent = value;
    return el;
  }
  function str(v, max) { return typeof v === "string" ? v.trim().slice(0, max || 120) : ""; }

  function price(item) {
    var n = parseFloat(str(item.price).replace(/[^0-9.]/g, ""));
    if (!isFinite(n)) return "";
    try {
      return new Intl.NumberFormat(undefined, { style: "currency", currency: str(item.currency, 3) || "USD",
        minimumFractionDigits: n % 1 ? 2 : 0 }).format(n);
    } catch (e) { return String(n); }
  }
  function storeLink(item) {
    try { var u = new URL(str(item.url, 1000)); return u.protocol === "https:" ? u : null; } catch (e) { return null; }
  }

  function openItem(row, item) {
    count(row.id, "tap", item.id);
    $("itemWho").textContent = (item.worn ? "Worn by " : "Sold by ") + str(row.payload.business, 60);
    $("itemTitle").textContent = str(item.title, 80);
    $("itemBrand").textContent = str(item.brand, 40);
    $("itemPrice").textContent = price(item);
    var link = storeLink(item), shop = $("itemShop");
    shop.hidden = !link;
    $("itemAsk").hidden = !!link;
    $("itemHost").textContent = link ? "Opens " + link.hostname.replace(/^www\./, "") + " in a new tab. Check the final price there." : "";
    if (link) {
      shop.href = link.href;
      shop.onclick = function () { count(row.id, "store", item.id); };
    } else { shop.removeAttribute("href"); shop.onclick = null; }
    sheet.showModal();
  }
  $("itemClose").addEventListener("click", function () { sheet.close(); });
  sheet.addEventListener("click", function (e) { if (e.target === sheet) sheet.close(); });

  function itemList(row, items, heading) {
    var box = document.createElement("div");
    box.appendChild(text("h4", heading));
    var ul = document.createElement("ul");
    ul.className = "items";
    items.forEach(function (item) {
      var li = document.createElement("li"), b = document.createElement("button");
      b.type = "button";
      var name = text("span", str(item.title, 80), "t");
      if (str(item.brand)) name.appendChild(text("small", str(item.brand, 40)));
      b.appendChild(name);
      b.appendChild(text("span", price(item) || "See more", "p"));
      b.addEventListener("click", function () { openItem(row, item); });
      li.appendChild(b); ul.appendChild(li);
    });
    box.appendChild(ul);
    return box;
  }

  function card(row) {
    var p = row.payload || {}, li = document.createElement("li");
    li.className = "card";
    li.dataset.card = row.id;
    li.appendChild(text("h3", str(p.business, 60)));
    if (str(p.about)) li.appendChild(text("p", str(p.about), "sub"));
    if (Array.isArray(p.badges) && p.badges.length) {
      var ul = document.createElement("ul");
      ul.className = "badges";
      p.badges.slice(0, 4).forEach(function (b) { if (str(b, 24)) ul.appendChild(text("li", str(b, 24))); });
      li.appendChild(ul);
    }
    var items = (Array.isArray(p.items) ? p.items : []).filter(function (i) { return i && str(i.title) && str(i.id); });
    var sale = items.filter(function (i) { return !i.worn; }), worn = items.filter(function (i) { return i.worn; });
    if (sale.length) li.appendChild(itemList(row, sale, "For sale"));
    if (worn.length) li.appendChild(itemList(row, worn, "Wearing"));
    var report = text("a", "Report", "report");
    report.setAttribute("aria-label", "Report " + str(p.business, 60));
    report.href = "mailto:support@praterapps.com?subject=" + encodeURIComponent("Report a Wink One card") +
      "&body=" + encodeURIComponent("Event: " + venue + "\nCard: " + row.id + "\nWhat's wrong: ");
    li.appendChild(report);
    return li;
  }

  // Counts a card as seen once half of it has been on screen.
  function watch() {
    if (seenWatcher) seenWatcher.disconnect();
    if (!("IntersectionObserver" in window)) return;
    seenWatcher = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        count(e.target.dataset.card, "seen", "");
        seenWatcher.unobserve(e.target);
      });
    }, { threshold: 0.5 });
    listEl.querySelectorAll("h3").forEach(function (h) { h.dataset.card = h.parentNode.dataset.card; seenWatcher.observe(h); });
  }

  function render(rows) {
    countEl.textContent = rows.length === 1 ? "1 vendor" : rows.length + " vendors";
    if (!rows.length) { showEmpty("No vendors are on right now. This page updates by itself."); return; }
    // Rebuild only when something changed, so nobody loses their place.
    var now = JSON.stringify(rows);
    if (now === last) return;
    last = now;
    emptyEl.hidden = true;
    listEl.hidden = false;
    var frag = document.createDocumentFragment();
    rows.forEach(function (r) { frag.appendChild(card(r)); });
    listEl.replaceChildren(frag);
    watch();
  }

  function refresh() {
    rpc("wink_roster", { p_venue: venue, p_key: key })
      .then(function (rows) {
        rows = Array.isArray(rows) ? rows : [];
        setStatus(rows.length ? "Live · " + (rows.length === 1 ? "1 vendor" : rows.length + " vendors") : "Live", "live");
        render(rows);
      })
      .catch(function () { setStatus("Can't reach the event right now. Trying again…", "warn"); });
  }
  function start() { stop(); refresh(); timer = setInterval(refresh, Math.max(5, cfg.pollSeconds || 8) * 1000); }
  function stop() { if (timer) { clearInterval(timer); timer = null; } }

  if (!venue || !key || !/^[a-z0-9-]{2,40}$/.test(venue)) {
    setStatus("Scan the Wink One sign at your event to start.", "");
    showEmpty("No event selected.");
    return;
  }
  if (!cfg.url || !cfg.anonKey) {
    setStatus("This event page isn't live yet.", "warn");
    showEmpty("Get Wink One to see people nearby.");
    return;
  }
  rpc("wink_room", { p_venue: venue, p_key: key })
    .then(function (room) {
      if (!room || !room.name) {
        setStatus("This code isn't valid. Ask the event host for a new one.", "warn");
        showEmpty("Event not found.");
        return;
      }
      titleEl.textContent = "Shop " + room.name;
      document.title = room.name + " · Wink One";
      if (!room.open) {
        setStatus("This event isn't open right now.", "warn");
        showEmpty("Come back during the event.");
        return;
      }
      start();
      document.addEventListener("visibilitychange", function () {
        if (document.visibilityState === "visible") start(); else stop();
      });
    })
    .catch(function () {
      setStatus("Can't reach the event right now. Refresh to try again.", "warn");
      showEmpty("Check your connection.");
    });
})();
