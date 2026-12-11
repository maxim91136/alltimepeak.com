/* Marks the page as scrolled (the phone BETA tag hides then, so it never sits on content).
   "Nach oben": small round button bottom right, shown once the page has been scrolled
   more than one and a half screens. No tracking, nothing stored. */
(function () {
  "use strict";
  var b = document.createElement("button");
  b.type = "button"; b.className = "atp-top"; b.textContent = "↑";
  function label() { var de = (document.documentElement.lang || "de").indexOf("de") === 0;
    b.setAttribute("aria-label", de ? "Nach oben" : "Back to top"); b.title = b.getAttribute("aria-label"); }
  b.addEventListener("click", function () {
    var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: 0, behavior: still ? "auto" : "smooth" });
  });
  function check() { document.documentElement.classList.toggle("atp-scrolled", window.scrollY > 40); var on = window.scrollY > window.innerHeight * 1.5; b.classList.toggle("on", on); if (on) label(); }
  function start() { document.body.appendChild(b); label(); check(); window.addEventListener("scroll", check, { passive: true }); }
  if (document.body) start(); else document.addEventListener("DOMContentLoaded", start);
})();
