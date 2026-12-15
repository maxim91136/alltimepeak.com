/* Area button on narrow screens: opens and closes the panel with all six areas (three groups of two).
   Closes on Escape, on a tap outside the panel and when an area is chosen. Nothing stored, no tracking. */
(function () {
  "use strict";
  function start() {
    var b = document.getElementById("atpNb"), p = document.getElementById("atpNp");
    if (!b || !p) return;
    var w = p.firstElementChild;
    document.body.appendChild(p);   // the bar has a backdrop blur, which would clip a fixed panel inside it
    function label() {
      var de = (document.documentElement.lang || "de").indexOf("de") === 0, open = b.getAttribute("aria-expanded") === "true";
      b.setAttribute("aria-label", de ? (open ? "Bereiche schließen" : "Bereiche öffnen") : (open ? "Close areas" : "Open areas"));
    }
    function set(open) {
      if (open) {
        var h = b.closest("header"), r = h ? h.getBoundingClientRect() : null;
        p.style.setProperty("--atp-nt", Math.max(0, Math.round(r ? r.bottom : 62)) + "px");
      }
      p.hidden = !open;
      b.setAttribute("aria-expanded", open ? "true" : "false");
      label();
      if (open) { var a = p.querySelector("a[aria-current]") || p.querySelector("a"); if (a) a.focus({ preventScroll: true }); }
    }
    b.addEventListener("click", function () { set(p.hidden); });
    p.addEventListener("click", function (e) { if (!w.contains(e.target)) set(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !p.hidden) { set(false); b.focus(); } });
    window.addEventListener("resize", function () { if (!p.hidden && window.innerWidth >= 1100) set(false); });
    new MutationObserver(label).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
    label();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
