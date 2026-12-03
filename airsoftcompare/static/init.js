// Theme and language before first paint, so the page doesn't flash.
(function () {
  var d = document.documentElement, t = null, l = null;
  try { t = localStorage.getItem("theme"); l = localStorage.getItem("lang"); } catch (e) { /* storage blocked */ }
  if (t === "light" || t === "dark") d.dataset.theme = t;
  // The header's camouflage is the largest thing on screen: fetch the one for the theme in use right
  // away, before the stylesheet asks for it (only this script knows a theme chosen on the site).
  var dark = t ? t === "dark" : !!(window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches);
  var k = document.createElement("link");
  k.rel = "preload"; k.as = "image"; k.fetchPriority = "high";
  k.href = "/static/camo-" + (dark ? "dark" : "light") + ".svg?v=" + d.getAttribute("data-v");
  document.head.appendChild(k);
  d.classList.add("js");  // the app draws the page; static fallback content stays hidden
  var nav = (navigator.language || "en").slice(0, 2).toLowerCase();
  // Homepage: the category bar starts hidden (it slides in once the category tiles scroll away).
  if (location.pathname === "/" && !location.search) d.classList.add("home-start");
  // Search engines' crawlers report English; they get the page's own language (Czech, except for the
  // translated articles), the same page a Czech visitor sees (people still get their browser's language).
  if (/bot|crawl|spider|slurp|seznam/i.test(navigator.userAgent)) nav = d.lang || "cs";
  d.lang = l || (["cs", "sk", "de", "en"].indexOf(nav) >= 0 ? nav : "en");
})();
