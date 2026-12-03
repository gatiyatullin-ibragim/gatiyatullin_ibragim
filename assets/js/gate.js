/* Root language gateway and 404 page.
   - Root: if the visitor already chose a language, go there; otherwise show the selector.
   - 404: show the message in the saved / browser language (all three are in the HTML). */
(function () {
  "use strict";
  var LANGS = ["kk", "ru", "en"];

  function saved() {
    try { return localStorage.getItem("lang"); } catch (e) { return null; }
  }
  function remember(code) {
    try { localStorage.setItem("lang", code); } catch (e) { /* storage disabled: ignore */ }
  }
  function guess() {
    var list = navigator.languages || [navigator.language || "en"];
    for (var i = 0; i < list.length; i++) {
      var c = String(list[i]).slice(0, 2).toLowerCase();
      if (LANGS.indexOf(c) !== -1) return c;
    }
    return "en";
  }

  var pref = saved();
  // base path of the site ("" at a domain root, "/gatiyatullin_ibragim" on GitHub Pages)
  var base = document.documentElement.getAttribute("data-base") || "";
  var isRoot = location.pathname === base + "/" || location.pathname === base + "/index.html";
  if (isRoot && pref && LANGS.indexOf(pref) !== -1) {
    location.replace(base + "/" + pref + "/" + location.hash);
    return;
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.documentElement.classList.add("js");
    document.documentElement.classList.add("js-ready");   // tells boot.js the script runs (review R-01)
    var lang = pref || guess();

    document.querySelectorAll("[data-lang-link]").forEach(function (a) {
      if (a.getAttribute("data-lang-link") === lang) a.setAttribute("data-suggested", "true");
      a.addEventListener("click", function () { remember(a.getAttribute("data-lang-link")); });
    });

    var blocks = document.querySelectorAll("[data-nf]");
    if (blocks.length) {
      var shown = false;
      blocks.forEach(function (b) {
        if (b.getAttribute("data-nf") === lang) { b.classList.add("is-shown"); shown = true; }
      });
      if (!shown) blocks[blocks.length - 1].classList.add("is-shown");
      document.documentElement.lang = lang;
    }
  });
})();
