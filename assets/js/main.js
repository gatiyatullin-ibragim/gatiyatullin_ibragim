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

  /* ---------- 1. Language: remember choice, keep the current section ---------- */
  function initLanguage() {
    try { localStorage.setItem("lang", doc.body.getAttribute("data-lang")); } catch (e) { /* ignore */ }
    $$("[data-lang-link]").forEach(function (a) {
      a.addEventListener("click", function () {
        var code = a.getAttribute("data-lang-link");
        try { localStorage.setItem("lang", code); } catch (e) { /* ignore */ }
        a.href = "/" + code + "/" + (location.hash || "");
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

  /* ---------- 5. Experience accordion (one open at a time) ---------- */
  function initExperience() {
    var items = $$("[data-xp-item]");
    function setItem(item, open) {
      var btn = $(".xp__btn", item);
      var panel = $(".xp__panel", item);
      btn.setAttribute("aria-expanded", String(open));
      if (open) { item.setAttribute("data-open", ""); panel.removeAttribute("inert"); }
      else { item.removeAttribute("data-open"); panel.setAttribute("inert", ""); }
    }
    items.forEach(function (item) {
      setItem(item, item.hasAttribute("data-open"));
      $(".xp__btn", item).addEventListener("click", function () {
        var willOpen = !item.hasAttribute("data-open");
        items.forEach(function (other) { setItem(other, false); });
        setItem(item, willOpen);
      });
    });
  }

  /* ---------- 6. Project dialogs ---------- */
  function initDialogs() {
    $$("[data-dialog-open]").forEach(function (btn) {
      var dlg = doc.getElementById(btn.getAttribute("data-dialog-open"));
      if (!dlg || typeof dlg.showModal !== "function") return;   // old browser: details stay reachable via no-JS styles
      btn.addEventListener("click", function () {
        dlg.showModal();
        doc.body.style.overflow = "hidden";
      });
      dlg.addEventListener("close", function () { doc.body.style.overflow = ""; btn.focus(); });
      dlg.addEventListener("click", function (ev) { if (ev.target === dlg) dlg.close(); });   // backdrop
      $$("[data-dialog-close]", dlg).forEach(function (c) { c.addEventListener("click", function () { dlg.close(); }); });
    });
  }

  /* ---------- 7. Embeds: Spotify iframe is created only near its section ---------- */
  function initEmbeds() {
    var holders = $$("[data-embed-src]");
    if (!holders.length) return;
    function load(h) {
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
    if (!("IntersectionObserver" in window)) { holders.forEach(load); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { load(en.target); io.unobserve(en.target); } });
    }, { rootMargin: "300px 0px" });
    holders.forEach(function (h) { io.observe(h); });
  }

  /* ---------- 8. Background videos (YouTube, muted, looped) ---------- */
  function ytSrc(id, start) {
    var p = "autoplay=1&mute=1&controls=0&loop=1&playlist=" + encodeURIComponent(id) +
            "&playsinline=1&rel=0&modestbranding=1&disablekb=1&iv_load_policy=3&enablejsapi=0" +
            "&origin=" + encodeURIComponent(location.origin) + "&start=" + (parseInt(start, 10) || 0);
    return "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(id) + "?" + p;
  }
  function startVideo(box) {
    if (box.querySelector("iframe")) return;
    var f = doc.createElement("iframe");
    f.src = ytSrc(box.getAttribute("data-yt"), box.getAttribute("data-start"));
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

  var mediaState = new WeakMap();   // section -> { paused: bool, visible: bool }

  function syncSection(section) {
    var st = mediaState.get(section);
    var narrow = window.innerWidth < 900;
    $$(".bgvid", section).forEach(function (box) {
      // on phones the blurred duplicate is skipped to save data
      var skip = narrow && box.classList.contains("bgvid--blur");
      if (st.visible && !st.paused && !skip) startVideo(box); else stopVideo(box);
    });
    var t = $("[data-media-toggle]", section);
    if (t) {
      t.textContent = st.paused ? t.getAttribute("data-play") : t.getAttribute("data-pause");
      t.setAttribute("aria-pressed", String(!st.paused));
    }
  }

  function initMedia() {
    var sections = $$("[data-media]");
    sections.forEach(function (s) {
      mediaState.set(s, { paused: reduceMotion, visible: false });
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
        mediaState.get(en.target).visible = en.isIntersecting;
        syncSection(en.target);
      });
    }, { threshold: 0.2 });
    sections.forEach(function (s) { io.observe(s); });
    doc.addEventListener("visibilitychange", function () {
      sections.forEach(function (s) {
        var st = mediaState.get(s);
        if (doc.hidden) $$(".bgvid", s).forEach(stopVideo); else syncSection(s);
        return st;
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
        stopVideo(box);
        syncSection(section);
      });
    });
  }

  /* ---------- 10. Contact form: validate, then open the visitor's mail app ---------- */
  function initForm() {
    var form = $("[data-form]");
    if (!form) return;
    var name = form.elements.name;
    var msg = form.elements.message;
    var status = $("[data-form-status]", form);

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
      var subject = "Website — " + name.value.trim();
      var href = "mailto:" + form.getAttribute("data-to") +
        "?subject=" + encodeURIComponent(subject) +
        "&body=" + encodeURIComponent(msg.value.trim() + "\n\n— " + name.value.trim());
      status.textContent = form.getAttribute("data-ok");
      window.location.href = href;
    });
  }

  function init() {
    initLanguage();
    initMenu();
    initTracking();
    initReveal();
    initExperience();
    initDialogs();
    initEmbeds();
    initMedia();
    initAnime();
    initForm();
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", init); else init();
})();
