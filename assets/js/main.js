/* Behaviour for the language pages. No dependencies.
   Every feature degrades gracefully: without JS all text is visible and links work. */
(function () {
  "use strict";

  var doc = document;
  var root = doc.documentElement;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var $ = function (sel, ctx) { return (ctx || doc).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || doc).querySelectorAll(sel)); };

  root.classList.add("js");
  root.classList.add("js-ready");   // tells boot.js that the script really runs

  /* ---------- 1. Language: remember choice, keep the current section ---------- */
  function initLanguage() {
    try { localStorage.setItem("lang", doc.body.getAttribute("data-lang")); } catch (e) { /* ignore */ }
    $$("[data-lang-link]").forEach(function (a) {
      a.addEventListener("click", function () {
        var code = a.getAttribute("data-lang-link");
        try { localStorage.setItem("lang", code); } catch (e) { /* ignore */ }
        // keep the generated href (it already contains the base path) and carry the current section
        a.href = a.getAttribute("href").split("#")[0] + (location.hash || "");
      });
    });
  }

  /* ---------- 2. Mobile menu ---------- */
  function initMenu() {
    var btn = $("[data-menu-toggle]");
    var menu = $("[data-menu]");
    if (!btn || !menu) return;
    var label = $(".bar__menu-text", btn);

    function setOpen(open) {
      btn.setAttribute("aria-expanded", String(open));
      menu.hidden = !open;
      label.textContent = label.getAttribute(open ? "data-close-text" : "data-open-text");
      doc.body.style.overflow = open ? "hidden" : "";
      // the full-screen menu is modal: the page behind it must not take focus (review R-06)
      ["main", ".foot"].forEach(function (sel) {
        var el = $(sel);
        if (!el) return;
        if (open) el.setAttribute("inert", ""); else el.removeAttribute("inert");
      });
      if (open) { var first = $("a", menu); if (first) first.focus(); }
    }
    btn.addEventListener("click", function () { setOpen(menu.hidden); });
    menu.addEventListener("click", function (ev) { if (ev.target.closest("a")) setOpen(false); });
    doc.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && !menu.hidden) { setOpen(false); btn.focus(); }
    });
    window.addEventListener("resize", function () { if (window.innerWidth >= 900 && !menu.hidden) setOpen(false); });
  }

  /* ---------- 3. Section tracking: counter, rail, menu highlight ---------- */
  function initTracking() {
    var sections = $$("main > .slide");
    var count = $("[data-count]");
    var countLabel = $("[data-count-label]");
    if (!("IntersectionObserver" in window) || !sections.length) return;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var id = en.target.id;
        var idx = sections.indexOf(en.target) + 1;
        if (count) count.textContent = (idx < 10 ? "0" : "") + idx;
        $$("[data-nav]").forEach(function (a) {
          if (a.getAttribute("data-nav") === id) a.setAttribute("aria-current", "true");
          else a.removeAttribute("aria-current");
        });
        var navLink = $('.menu [data-nav="' + id + '"] .menu__label');
        if (countLabel && navLink) countLabel.textContent = navLink.textContent;
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    sections.forEach(function (s) { io.observe(s); });
  }

  /* ---------- 4. Reveal on scroll ---------- */
  function initReveal() {
    var items = $$("[data-reveal]");
    if (reduceMotion || !("IntersectionObserver" in window)) {
      items.forEach(function (el) { el.classList.add("is-in"); });
      return;
    }
    // the first screen never waits for the observer: it animates in right after the first frame
    var heroItems = $$(".hero [data-reveal]");
    // setTimeout, not requestAnimationFrame: rAF never fires in a background tab, which left the hero empty
    setTimeout(function () { heroItems.forEach(function (el) { el.classList.add("is-in"); }); }, 60);
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -5% 0px" });
    items.forEach(function (el) { if (heroItems.indexOf(el) === -1) io.observe(el); });
  }

  /* ---------- 5. Experience timeline: a bar selects its role panel ---------- */
  function initTimeline() {
    var bars = $$("[data-role]");
    bars.forEach(function (bar) {
      bar.addEventListener("click", function () {
        var id = bar.getAttribute("data-role");
        bars.forEach(function (b) { b.setAttribute("aria-pressed", String(b === bar)); });
        $$("[data-role-panel]").forEach(function (p) {
          if (p.id === id) p.removeAttribute("data-hidden"); else p.setAttribute("data-hidden", "");
        });
      });
    });
    // "today" marker: position inside the 12-month grid
    var now = $(".tl__now");
    var tl = $(".tl[data-year]");
    if (now && tl) {
      var d = new Date();
      var year = parseInt(tl.getAttribute("data-year"), 10);
      if (year < d.getFullYear()) now.hidden = true;   // the timeline is in the past: no "today" marker
      if (d.getFullYear() === year) {
        var start = new Date(year, 0, 1), end = new Date(year + 1, 0, 1);
        now.style.left = ((d - start) / (end - start) * 100).toFixed(2) + "%";
      }
    }
  }

  /* ---------- 6. Project dialogs ---------- */
  function initDialogs() {
    $$("[data-dialog-open]").forEach(function (btn) {
      var dlg = doc.getElementById(btn.getAttribute("data-dialog-open"));
      if (!dlg) return;
      if (typeof dlg.showModal !== "function") {
        // old browser without <dialog>: show the case inline and hide the button (review R-03)
        dlg.classList.add("case--inline");
        btn.hidden = true;
        return;
      }
      btn.addEventListener("click", function () {
        dlg.showModal();
        doc.body.style.overflow = "hidden";
      });
      dlg.addEventListener("close", function () { doc.body.style.overflow = ""; btn.focus(); });
      dlg.addEventListener("click", function (ev) { if (ev.target === dlg) dlg.close(); });   // backdrop
      $$("[data-dialog-close]", dlg).forEach(function (c) { c.addEventListener("click", function () { dlg.close(); }); });
    });
  }

  /* ---------- 6b. Project case gallery: scroll-snap track + prev/next ---------- */
  function initGalleries() {
    $$("[data-gallery]").forEach(function (g) {
      var track = $("[data-gallery-track]", g);
      var slides = $$(".gal__slide", track);
      var out = $("[data-gallery-index]", g);
      if (!track || !slides.length) return;
      function current() {
        var x = track.scrollLeft, best = 0, bestD = Infinity;
        slides.forEach(function (sl, i) {
          var dd = Math.abs(sl.offsetLeft - track.offsetLeft - x);
          if (dd < bestD) { bestD = dd; best = i; }
        });
        return best;
      }
      function go(i) {
        i = (i + slides.length) % slides.length;
        track.scrollTo({ left: slides[i].offsetLeft - track.offsetLeft, behavior: reduceMotion ? "auto" : "smooth" });
      }
      $("[data-gallery-prev]", g).addEventListener("click", function () { go(current() - 1); });
      $("[data-gallery-next]", g).addEventListener("click", function () { go(current() + 1); });
      var tick = null;
      track.addEventListener("scroll", function () {
        clearTimeout(tick);
        tick = setTimeout(function () { if (out) out.textContent = String(current() + 1); }, 80);
      });
    });
  }

  /* ---------- 7. Embeds: Spotify iframe is created only near its section ---------- */
  function initEmbeds() {
    var holders = $$("[data-embed-src]");
    if (!holders.length) return;
    function load(h) {
      if (h.classList.contains("is-loaded")) return;
      if (h.hasAttribute("data-spotify") && loadSpotifyApi(h)) return;
      plainIframe(h);
    }
    function plainIframe(h) {
      if (h.classList.contains("is-loaded")) return;
      var f = doc.createElement("iframe");
      f.src = h.getAttribute("data-embed-src");
      f.title = h.getAttribute("data-embed-title");
      f.allow = h.getAttribute("data-embed-allow");
      f.loading = "lazy";
      f.height = "152";
      h.innerHTML = "";
      h.appendChild(f);
      h.classList.add("is-loaded");
    }
    /* Spotify iFrame API: lets the page know when the track plays, so the disc spins and the glow pulses.
       If the API script is blocked or slow, the plain embed iframe is used instead. */
    function loadSpotifyApi(h) {
      var mount = $("[data-spotify-mount]", h);
      if (!mount) return false;
      var done = false;
      var fallback = setTimeout(function () { if (!done) { done = true; plainIframe(h); } }, 6000);
      window.onSpotifyIframeApiReady = function (api) {
        if (done) return;
        done = true;
        clearTimeout(fallback);
        $$(":scope > :not([data-spotify-mount])", h).forEach(function (n) { n.remove(); });
        api.createController(mount, { uri: h.getAttribute("data-spotify"), width: "100%", height: 152 }, function (ctrl) {
          var f = $("iframe", h);
          if (f) { f.title = h.getAttribute("data-embed-title"); f.setAttribute("allow", h.getAttribute("data-embed-allow")); }
          h.classList.add("is-loaded");
          ctrl.addListener("playback_update", function (ev) {
            var playing = ev && ev.data && !ev.data.isPaused;
            doc.body.classList.toggle("is-playing", !!playing);
          });
        });
      };
      var sc = doc.createElement("script");
      sc.src = "https://open.spotify.com/embed/iframe-api/v1";
      sc.async = true;
      sc.onerror = function () { if (!done) { done = true; clearTimeout(fallback); plainIframe(h); } };
      doc.head.appendChild(sc);
      return true;
    }
    if (!("IntersectionObserver" in window)) { holders.forEach(load); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { load(en.target); io.unobserve(en.target); } });
    }, { rootMargin: "300px 0px" });
    holders.forEach(function (h) { io.observe(h); });
  }

  /* ---------- 8. Background videos (YouTube, muted, looped) ---------- */
  function ytSrc(id, start, sound) {
    var p = "autoplay=1&mute=" + (sound ? "0" : "1") + "&controls=0&loop=1&playlist=" + encodeURIComponent(id) +
            "&playsinline=1&rel=0&modestbranding=1&disablekb=1&iv_load_policy=3&enablejsapi=0" +
            "&origin=" + encodeURIComponent(location.origin) + "&start=" + (parseInt(start, 10) || 0);
    return "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(id) + "?" + p;
  }
  function startVideo(box, sound) {
    if (box.querySelector("iframe")) return;
    var f = doc.createElement("iframe");
    f.src = ytSrc(box.getAttribute("data-yt"), box.getAttribute("data-start"), sound);
    f.title = box.getAttribute("data-title") || "";
    f.allow = "autoplay; encrypted-media; picture-in-picture";
    f.referrerPolicy = "strict-origin-when-cross-origin";   // YouTube refuses embeds without a referrer (error 153)
    f.setAttribute("tabindex", "-1");
    f.setAttribute("aria-hidden", "true");
    f.addEventListener("load", function () { box.classList.add("is-live"); });
    box.appendChild(f);
  }
  function stopVideo(box) {
    var f = box.querySelector("iframe");
    if (f) f.remove();
    box.classList.remove("is-live");
  }

  var mediaState = new WeakMap();   // section -> { paused, visible, sound }

  function syncSection(section) {
    var st = mediaState.get(section);
    var narrow = window.innerWidth < 900;
    $$(".bgvid", section).forEach(function (box) {
      // on phones the blurred duplicate is skipped to save data
      var skip = narrow && box.classList.contains("bgvid--blur");
      // sound goes only to the main clip, never to the blurred duplicate
      var withSound = st.sound && !box.classList.contains("bgvid--blur");
      if (st.visible && !st.paused && !skip) startVideo(box, withSound); else stopVideo(box);
    });
    var snd = $("[data-sound-toggle]", section);
    if (snd) {
      snd.textContent = snd.getAttribute(st.sound ? "data-off" : "data-on");
      snd.setAttribute("aria-pressed", String(st.sound));
    }
    var t = $("[data-media-toggle]", section);
    if (t) {
      t.textContent = st.paused ? t.getAttribute("data-play") : t.getAttribute("data-pause");
      t.setAttribute("aria-pressed", String(!st.paused));
    }
  }

  function initMedia() {
    var sections = $$("[data-media]");
    sections.forEach(function (s) {
      mediaState.set(s, { paused: reduceMotion, visible: false, sound: false });
      var snd = $("[data-sound-toggle]", s);
      if (snd) snd.addEventListener("click", function () {
        var st = mediaState.get(s);
        // only one section plays sound at a time
        $$("[data-media]").forEach(function (o) {
          if (o !== s && mediaState.get(o).sound) { mediaState.get(o).sound = false; $$(".bgvid", o).forEach(stopVideo); syncSection(o); }
        });
        st.sound = !st.sound;
        if (st.sound) st.paused = false;
        $$(".bgvid", s).forEach(function (b) { if (!b.classList.contains("bgvid--blur")) stopVideo(b); });
        syncSection(s);
      });
      var t = $("[data-media-toggle]", s);
      if (t) t.addEventListener("click", function () {
        var st = mediaState.get(s);
        st.paused = !st.paused;
        syncSection(s);
      });
      syncSection(s);
    });
    if (!("IntersectionObserver" in window)) return;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var st = mediaState.get(en.target);
        st.visible = en.isIntersecting;
        if (!en.isIntersecting && st.sound) st.sound = false;   // leaving the slide silences it
        syncSection(en.target);
      });
    }, { threshold: 0.2 });
    sections.forEach(function (s) { io.observe(s); });
    doc.addEventListener("visibilitychange", function () {
      sections.forEach(function (s) {
        var st = mediaState.get(s);
        if (doc.hidden) $$(".bgvid", s).forEach(stopVideo); else syncSection(s);
      });
    });
  }

  /* ---------- 9. Anime switcher ---------- */
  function initAnime() {
    var section = $("#anime");
    if (!section) return;
    var box = $(".bgvid", section);
    var jp = $("[data-ani-jp]", section);
    var credit = $(".js-ani-credit", section);
    var buttons = $$("[data-ani]", section);
    section.setAttribute("data-current", buttons.length ? buttons[0].getAttribute("data-ani") : "");

    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        if (btn.getAttribute("aria-pressed") === "true") return;
        buttons.forEach(function (b) { b.setAttribute("aria-pressed", "false"); });
        btn.setAttribute("aria-pressed", "true");
        var id = btn.getAttribute("data-yt");
        section.setAttribute("data-current", btn.getAttribute("data-ani"));
        box.setAttribute("data-yt", id);
        box.setAttribute("data-start", btn.getAttribute("data-start"));
        var poster = $(".bgvid__poster", box);
        if (poster) poster.src = "https://i.ytimg.com/vi/" + encodeURIComponent(id) + "/hqdefault.jpg";
        if (jp) jp.textContent = btn.getAttribute("data-jp");
        if (credit) {
          credit.firstChild.textContent = btn.getAttribute("data-credit");
          credit.href = "https://www.youtube.com/watch?v=" + encodeURIComponent(id);
        }
        if (!reduceMotion) {
          section.classList.remove("is-cut");
          void section.offsetWidth;   // restart the CSS animation
          section.classList.add("is-cut");
        }
        stopVideo(box);
        syncSection(section);
      });
    });
  }

  /* ---------- 9b. Page tone: background colour follows the slide in view ---------- */
  function initTones() {
    var slides = $$("main > .slide[data-tone]");
    var foot = $(".foot");
    if (foot) { foot.setAttribute("data-tone", "ink"); slides.push(foot); }
    if (!("IntersectionObserver" in window)) return;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        doc.body.setAttribute("data-tone", en.target.getAttribute("data-tone"));
        en.target.classList.add("is-seen");
      });
    }, { rootMargin: "-40% 0px -55% 0px" });
    slides.forEach(function (s) { io.observe(s); });
    // ornaments draw in when they scroll into view
    var orns = $$(".orn");
    var io2 = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("is-in"); io2.unobserve(en.target); } });
    }, { threshold: 0.3 });
    orns.forEach(function (o) { io2.observe(o); });
  }

  /* ---------- 9c. Keyboard: arrows / PageUp / PageDown / Home / End move between slides ---------- */
  function initKeys() {
    var slides = $$("main > .slide");
    var menu = $("[data-menu]");
    doc.addEventListener("keydown", function (ev) {
      if (ev.defaultPrevented || ev.altKey || ev.ctrlKey || ev.metaKey) return;
      var tg = ev.target;
      if (tg && (tg.isContentEditable || /^(INPUT|TEXTAREA|SELECT|BUTTON|IFRAME)$/.test(tg.tagName))) return;
      if ($("dialog[open]") || (menu && !menu.hidden)) return;
      var k = ev.key, dir = 0;
      if (k === "ArrowDown" || k === "PageDown") dir = 1;
      else if (k === "ArrowUp" || k === "PageUp") dir = -1;
      else if (k === "Home") dir = -99;
      else if (k === "End") dir = 99;
      else return;
      var y = window.scrollY, vh = window.innerHeight;
      var i = 0;
      slides.forEach(function (s, n) { if (s.offsetTop <= y + 4) i = n; });
      var cur = slides[i];
      // a slide taller than the screen is scrolled through first
      if (dir === 1 && cur.offsetTop + cur.offsetHeight > y + vh + 8) {
        ev.preventDefault();
        window.scrollTo({ top: Math.min(y + vh * 0.85, cur.offsetTop + cur.offsetHeight - vh), behavior: reduceMotion ? "auto" : "smooth" });
        return;
      }
      if (dir === -1 && y > cur.offsetTop + 8) {
        ev.preventDefault();
        window.scrollTo({ top: Math.max(cur.offsetTop, y - vh * 0.85), behavior: reduceMotion ? "auto" : "smooth" });
        return;
      }
      if (dir > 0 && (i === slides.length - 1 || dir === 99)) {
        // past the last slide: go to the very end so the footer is reachable (review R-04)
        ev.preventDefault();
        window.scrollTo({ top: doc.documentElement.scrollHeight, behavior: reduceMotion ? "auto" : "smooth" });
        return;
      }
      var next = Math.max(0, Math.min(slides.length - 1, i + dir));
      ev.preventDefault();
      window.scrollTo({ top: slides[next].offsetTop, behavior: reduceMotion ? "auto" : "smooth" });
    });
  }

  /* ---------- 9d. Hero: letters in, pointer parallax, zoom/darken on scroll ---------- */
  function initHero() {
    var hero = $(".hero");
    if (!hero) return;
    setTimeout(function () { hero.classList.add("is-ready"); }, 80);
    if (reduceMotion) return;
    var ticking = false;
    function onScroll() {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        var p = Math.min(1, Math.max(0, window.scrollY / (hero.offsetHeight || 1)));
        hero.style.setProperty("--hp", p.toFixed(3));
        ticking = false;
      });
    }
    window.addEventListener("scroll", onScroll, { passive: true });
    if (window.matchMedia("(pointer: fine)").matches) {
      hero.addEventListener("pointermove", function (ev) {
        var r = hero.getBoundingClientRect();
        var x = (ev.clientX - r.left) / r.width - 0.5;
        var y = (ev.clientY - r.top) / r.height - 0.5;
        hero.style.setProperty("--px", (x * -18).toFixed(1) + "px");
        hero.style.setProperty("--py", (y * -12).toFixed(1) + "px");
      });
      hero.addEventListener("pointerleave", function () {
        hero.style.setProperty("--px", "0px");
        hero.style.setProperty("--py", "0px");
      });
    }
  }

  /* ---------- 9e. Basketball shot clock: 24 -> 0 while the slide is visible ---------- */
  function initShotClock() {
    var el = $("[data-shot-clock]");
    var section = $("#sport");
    if (!el || !section || reduceMotion || !("IntersectionObserver" in window)) return;
    var n = 24, timer = null;
    function tick() { n = n <= 0 ? 24 : n - 1; el.textContent = (n < 10 ? "0" : "") + n; }
    new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && !timer) timer = setInterval(tick, 1000);
        else if (!en.isIntersecting && timer) { clearInterval(timer); timer = null; }
      });
    }, { threshold: 0.3 }).observe(section);
  }

  /* ---------- 9f. Live Almaty clock in the finale ---------- */
  function initClock() {
    var el = $("[data-clock]");
    if (!el) return;
    var fmt;
    try {
      fmt = new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Almaty", hour: "2-digit", minute: "2-digit", hour12: false });
    } catch (e) { return; }
    function upd() {
      var d = new Date();
      el.textContent = fmt.format(d);
      el.setAttribute("datetime", d.toISOString());
    }
    upd();
    setInterval(upd, 15000);
  }

  /* ---------- 10. Contact form: validate, then open the visitor's mail app ---------- */
  function initForm() {
    var form = $("[data-form]");
    if (!form) return;
    var name = form.elements.name;
    var msg = form.elements.message;
    var status = $("[data-form-status]", form);
    form.noValidate = true;   // with JS, the translated messages replace the browser's own

    function setError(field, text) {
      var out = doc.getElementById(field.id + "-err");
      out.textContent = text || "";
      if (text) field.setAttribute("aria-invalid", "true"); else field.removeAttribute("aria-invalid");
    }
    function check(field) {
      var v = field.value.trim();
      if (!v) return form.getAttribute("data-err-required");
      if (field === name && v.length < 2) return form.getAttribute("data-err-name");
      if (field === msg && v.length < 10) return form.getAttribute("data-err-message");
      if (field === msg && v.length > 1000) return form.getAttribute("data-err-long");
      return "";
    }
    [name, msg].forEach(function (f) {
      f.addEventListener("blur", function () { if (f.value) setError(f, check(f)); });
      f.addEventListener("input", function () { if (f.getAttribute("aria-invalid")) setError(f, check(f)); });
    });
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      status.textContent = "";
      var firstBad = null;
      [name, msg].forEach(function (f) {
        var err = check(f);
        setError(f, err);
        if (err && !firstBad) firstBad = f;
      });
      if (firstBad) { firstBad.focus(); return; }
      var subject = form.getAttribute("data-subject") + " — " + name.value.trim();
      var href = "mailto:" + form.getAttribute("data-to") +
        "?subject=" + encodeURIComponent(subject) +
        "&body=" + encodeURIComponent(msg.value.trim() + "\n\n— " + name.value.trim());
      status.textContent = form.getAttribute("data-ok");
      window.location.href = href;
    });
  }

  function init() {
    // each feature is independent: one failing (e.g. a blocked embed API) must not stop the others
    [initLanguage, initMenu, initTracking, initReveal, initTimeline, initDialogs, initGalleries, initEmbeds, initMedia, initAnime, initTones, initKeys, initHero, initShotClock, initClock, initForm].forEach(function (fn) {
      try { fn(); } catch (err) { if (window.console) console.error(err); }
    });
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", init); else init();
})();
