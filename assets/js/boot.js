/* Runs before first paint: marks that JavaScript is available so CSS can hide
   elements that will be animated in. Without JS everything stays visible.
   Safety net (review R-01): if main.js has not started within 4 s (blocked, failed
   to download, or crashed), the mark is taken off again so no text stays hidden. */
(function () {
  var root = document.documentElement;
  root.classList.add("js");
  setTimeout(function () {
    if (!root.classList.contains("js-ready")) root.classList.toggle("js", false);
  }, 4000);
})();
