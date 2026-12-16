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
      var t = b.querySelector('.atpl[lang="' + (de ? "de" : "en") + '"]'), name = t ? t.textContent.trim() : "";   // the visible words come first in the name (WCAG 2.5.3)
      b.setAttribute("aria-label", (name ? name + ": " : "") + (de ? (open ? "Bereiche schließen" : "Bereiche öffnen") : (open ? "Close areas" : "Open areas")));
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
    // The theme button shows only a symbol (moon or sun) while its name is "Hell oder dunkel": the symbol is drawn by CSS from data-g instead of being
    // text, so the name is the only text of the button (WCAG 2.5.3, label in name).
    var th = document.getElementById("th");
    if (th) {
      var wrap = function () {
        var t = th.firstChild;
        if (t && t.nodeType === 3 && t.nodeValue.trim()) { th.setAttribute("data-g", t.nodeValue.trim()); th.removeChild(t); }
      };
      wrap();
      new MutationObserver(wrap).observe(th, { childList: true });
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
