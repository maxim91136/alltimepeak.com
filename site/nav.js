/* Area button on narrow screens: opens and closes the panel with all six areas (three groups of two).
   Closes on Escape, on a tap outside the panel and when an area is chosen. Nothing stored, no tracking. */
(function () {
  "use strict";

  // Second header row with all eight areas (like the app), from 821 px (CSS decides). Both languages in the markup, the page's lang picks one.
  var AREAS = [["/sport/", "Sport", "Sport"], ["/history/", "Geschichte", "History"], ["/books/", "Bücher", "Books"], ["/video-games/", "Videospiele", "Video games"],
    ["/economy/", "Wirtschaft", "Economy"], ["/questions/", "Fragen", "Questions"], ["/duel/", "Duell", "Duel"], ["/time-travel/", "Zeitreise", "Time travel"]];
  function rows() {
    var wrap = document.querySelector("header .wrap");
    if (!wrap || document.querySelector(".atp-tabs")) return;
    var row = document.createElement("nav"); row.className = "atp-tabs"; row.setAttribute("aria-label", "Bereiche");
    AREAS.forEach(function (x) {
      var a = document.createElement("a"); a.href = x[0];
      [["de", x[1]], ["en", x[2]]].forEach(function (w) { var s = document.createElement("span"); s.className = "atpl"; s.lang = w[0]; s.textContent = w[1]; a.appendChild(s); });
      if (location.pathname.replace(/^\/en(?=\/)/, "").indexOf(x[0]) === 0) a.setAttribute("aria-current", "page");
      row.appendChild(a);
    });
    var head = wrap.closest("header"); wrap.parentNode.insertBefore(row, wrap.nextSibling);
    document.body.classList.add("atp-kopf");
    var measure = function () {
      document.documentElement.style.setProperty("--atp-reihe", row.offsetHeight + "px");
      document.documentElement.style.setProperty("--atp-kopf", head.getBoundingClientRect().height + "px");
      document.body.classList.toggle("atp-kopf-fest", getComputedStyle(head).position === "fixed");
    };
    measure();
    window.addEventListener("resize", measure);
    window.dispatchEvent(new Event("resize"));
  }
  function start() {
    rows();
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
