// Vendor code page. Link: /winkone/room/join/#v=<event-id>&k=<vendor-key>
// The key rides after the "#", so it is never sent to the website's server.
(function () {
  "use strict";
  var p = new URLSearchParams(location.hash.slice(1));
  var venue = (p.get("v") || "").toLowerCase(), key = p.get("k") || "";
  var open = document.getElementById("joinOpen");
  if (/^[a-z0-9-]{2,40}$/.test(venue) && /^[A-Za-z0-9_-]{16,64}$/.test(key)) {
    open.href = "winkone://event?v=" + encodeURIComponent(venue) + "&k=" + encodeURIComponent(key);
    open.hidden = false;
  } else {
    document.getElementById("joinBad").hidden = false;
  }
})();
