/* Runs before first paint: marks that JavaScript is available so CSS can hide
   elements that will be animated in. Without JS everything stays visible. */
document.documentElement.classList.add("js");
