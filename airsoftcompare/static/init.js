// Theme and language before first paint, so the page doesn't flash.
(function () {
  var d = document.documentElement, t = null, l = null;
  try { t = localStorage.getItem("theme"); l = localStorage.getItem("lang"); } catch (e) { /* storage blocked */ }
  if (t === "light" || t === "dark") {
    d.dataset.theme = t;
    // The page preloads the camouflage matching the system theme; a chosen opposite theme gets its own
    // early, so the header (the largest thing on screen) doesn't wait for the stylesheet to ask for it.
    if ((t === "dark") !== (window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches)) {
      var k = document.createElement("link");
      k.rel = "preload"; k.as = "image"; k.fetchPriority = "high";
      k.href = "/static/camo-" + t + ".svg?v=" + d.getAttribute("data-v");
      document.head.appendChild(k);
    }
  }
  d.classList.add("js");  // the app draws the page; static fallback content stays hidden
  var nav = (navigator.language || "en").slice(0, 2).toLowerCase();
  // Homepage: the category bar starts hidden (it slides in once the category tiles scroll away).
  if (location.pathname === "/" && !location.search) d.classList.add("home-start");
  d.lang = l || (["cs", "sk", "de", "en"].indexOf(nav) >= 0 ? nav : "en");
})();
