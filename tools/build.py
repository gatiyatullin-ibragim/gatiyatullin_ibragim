#!/usr/bin/env python3
"""Static site generator for the personal website.

Content lives in content/*.json (one file per language + site.json with shared data).
Markup lives in this file, styles in assets/css, behaviour in assets/js.
Output: dist/ — upload its contents to InfinityFree htdocs.

Usage:  python3 tools/build.py
Only the Python standard library is used.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
DIST = ROOT / "dist"
STATIC = ["assets", ".htaccess", "robots.txt"]

SECTIONS = ["home", "about", "experience", "projects", "courses",
            "music", "sport", "anime", "plans", "contact"]

FONTS = ("https://fonts.googleapis.com/css2?family=Fira+Sans+Extra+Condensed:ital,wght@0,500;0,700;0,800;1,800"
         "&family=Golos+Text:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap")


def v(path: str) -> str:
    """Asset URL with a content hash, so browsers and the host cache never serve stale CSS/JS."""
    digest = hashlib.md5((ROOT / path.lstrip("/")).read_bytes()).hexdigest()[:8]
    return f"{path}?v={digest}"


def e(text: object) -> str:
    """Escape text for HTML element content and attribute values."""
    return escape(str(text), quote=True)


def load() -> tuple[dict, dict[str, dict]]:
    site = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
    langs = {code: json.loads((CONTENT / f"{code}.json").read_text(encoding="utf-8"))
             for code in site["languages"]}
    return site, langs


def num(i: int) -> str:
    return f"{i:02d}"


def ext_link(href: str, text: str, t: dict, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return (f'<a{c} href="{e(href)}" target="_blank" rel="noopener noreferrer">{text}'
            f'<span class="sr-only"> ({e(t["ui"]["external"])})</span></a>')


# ---------------------------------------------------------------- head / chrome

def head(site: dict, t: dict, code: str, title: str, description: str, path: str) -> str:
    alternates = ""
    base = site.get("baseUrl", "").rstrip("/")
    if base:
        alternates = "".join(
            f'<link rel="alternate" hreflang="{c}" href="{e(base)}/{c}/">' for c in site["languages"]
        ) + f'<link rel="alternate" hreflang="x-default" href="{e(base)}/">' \
            + f'<link rel="canonical" href="{e(base)}{e(path)}">'
    return f"""<!DOCTYPE html>
<html lang="{code}" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="author" content="{e(t['hero']['first'])} {e(t['hero']['last'])}">
<meta name="theme-color" content="#0c0c0d">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:locale" content="{ {'kk': 'kk_KZ', 'ru': 'ru_RU', 'en': 'en_US'}[code] }">
<meta property="og:image" content="/assets/img/portrait.jpg">
{alternates}
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<script src="{v('/assets/js/boot.js')}"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{v('/assets/css/main.css')}">
<script src="{v('/assets/js/main.js')}" defer></script>
</head>"""


def lang_switch(site: dict, langs: dict, code: str, t: dict, where: str) -> str:
    items = []
    for c in site["languages"]:
        lt = langs[c]
        current = ' aria-current="true"' if c == code else ""
        items.append(
            f'<li><a href="/{c}/" hreflang="{c}" lang="{c}" data-lang-link="{c}"{current}>'
            f'<span aria-hidden="true">{e(lt["label"])}</span><span class="sr-only">{e(lt["langName"])}</span></a></li>'
        )
    return (f'<nav class="lang lang--{where}" aria-label="{e(t["ui"]["language"])}">'
            f'<ul>{"".join(items)}</ul></nav>')


def topbar(site: dict, langs: dict, code: str, t: dict) -> str:
    links = "".join(
        f'<li><a href="#{s}" data-nav="{s}"><span class="menu__num">{num(i)}</span>'
        f'<span class="menu__label">{e(t["nav"][s])}</span></a></li>'
        for i, s in enumerate(SECTIONS, 1)
    )
    rail = "".join(
        f'<li><a href="#{s}" data-nav="{s}" aria-label="{e(t["nav"][s])}">'
        f'<span class="rail__num" aria-hidden="true">{num(i)}</span>'
        f'<span class="rail__label" aria-hidden="true">{e(t["nav"][s])}</span></a></li>'
        for i, s in enumerate(SECTIONS, 1)
    )
    return f"""<a class="skip" href="#main">{e(t['ui']['skip'])}</a>
<header class="bar">
  <a class="bar__brand" href="#home" aria-label="{e(t['hero']['first'])} {e(t['hero']['last'])} — {e(t['nav']['home'])}">
    <span class="bar__mono" aria-hidden="true">I.G.</span>
  </a>
  <p class="bar__count mono" aria-hidden="true"><span data-count>01</span><span class="bar__sep">/</span>{num(len(SECTIONS))}<span class="bar__now" data-count-label>{e(t['nav']['home'])}</span></p>
  {lang_switch(site, langs, code, t, 'top')}
  <button class="bar__menu" type="button" aria-expanded="false" aria-controls="menu" data-menu-toggle>
    <span class="bar__menu-text" data-open-text="{e(t['ui']['menu'])}" data-close-text="{e(t['ui']['close'])}">{e(t['ui']['menu'])}</span>
    <span class="bar__burger" aria-hidden="true"></span>
  </button>
</header>
<nav class="rail" aria-label="{e(t['ui']['slide'])}"><ol>{rail}</ol></nav>
<div class="menu" id="menu" data-menu hidden>
  <nav aria-label="{e(t['ui']['menu'])}"><ol class="menu__list">{links}</ol></nav>
  {lang_switch(site, langs, code, t, 'menu')}
</div>"""


def sec_head(i: int, label: str) -> str:
    return (f'<p class="kicker mono" aria-hidden="true"><span class="kicker__num">{num(i)}</span>'
            f'<span class="kicker__line"></span><span>{e(label)}</span></p>')


# ---------------------------------------------------------------- sections

def s_home(site: dict, t: dict) -> str:
    h = t["hero"]
    p = site["portrait"]
    return f"""<section class="slide hero" id="home" aria-labelledby="hero-title">
  <picture class="hero__photo">
    <source srcset="{e(p['webp'])}" type="image/webp">
    <img src="{e(p['jpg'])}" alt="{e(h['photoAlt'])}" width="960" height="960" fetchpriority="high" decoding="async">
  </picture>
  <div class="hero__shade" aria-hidden="true"></div>
  <div class="hero__inner">
    <p class="hero__greet mono" data-reveal>{e(h['greeting'])}</p>
    <h1 class="hero__name" id="hero-title"><span class="hero__first" data-reveal>{e(h['first'])}</span> <span class="hero__last" data-reveal>{e(h['last'])}</span></h1>
    <p class="hero__role" data-reveal><span class="hero__role-main">{e(h['role'])}</span><span class="hero__focus mono">{e(h['focus'])}</span></p>
    <p class="hero__tag" data-reveal>{e(h['tagline'])}</p>
    <div class="hero__cta" data-reveal>
      <a class="btn btn--solid" href="{e(site['cv'])}" target="_blank" rel="noopener">{e(h['cvOpen'])}<span class="btn__arrow" aria-hidden="true">↗</span><span class="sr-only"> ({e(t['ui']['external'])})</span></a>
      <a class="btn btn--line" href="{e(site['cv'])}" download>{e(h['cvDownload'])}<span class="btn__arrow" aria-hidden="true">↓</span></a>
    </div>
  </div>
  <p class="hero__loc mono" aria-hidden="true">43.2389° N · 76.8897° E<br>{e(h['location'])}</p>
  <a class="hero__scroll mono" href="#about"><span>{e(h['scroll'])}</span><span class="hero__scroll-line" aria-hidden="true"></span></a>
</section>"""


def s_about(t: dict) -> str:
    a = t["about"]
    school = ""
    if a.get("school"):
        school = f"""<div class="edu__block" data-reveal>
        <p class="edu__label mono">{e(a['schoolLabel'])}</p>
        <p class="edu__name">{e(a['school'])}</p>
      </div>"""
    ach = "".join(f"<li>{e(x)}</li>" for x in a["achievements"])
    extra = "".join(f"<li>{e(x)}</li>" for x in a["extra"])
    return f"""<section class="slide about" id="about" aria-labelledby="about-title">
  <div class="wrap">
    {sec_head(2, t['nav']['about'])}
    <h2 class="title" id="about-title" data-reveal>{e(a['title'])}</h2>
    <div class="about__grid">
      <p class="about__lead" data-reveal>{e(a['lead'])}</p>
      <div class="edu">
        <div class="edu__block edu__block--main" data-reveal>
          <p class="edu__label mono">{e(a['uniLabel'])}</p>
          <p class="edu__name">{e(a['uni'])}</p>
          <p class="edu__line">{e(a['major'])}</p>
          <p class="edu__line edu__line--dim">{e(a['year'])} · {e(a['city'])}</p>
        </div>
        {school}
      </div>
      <div class="about__lists">
        <div data-reveal>
          <h3 class="minihead mono">{e(a['achTitle'])}</h3>
          <ol class="ticks">{ach}</ol>
        </div>
        <div data-reveal>
          <h3 class="minihead mono">{e(a['extraTitle'])}</h3>
          <ul class="ticks ticks--plain">{extra}</ul>
        </div>
      </div>
    </div>
  </div>
</section>"""


def s_experience(site: dict, t: dict) -> str:
    x = t["experience"]
    items = []
    for i, meta in enumerate(site["experience"], 1):
        it = x["items"][meta["id"]]
        pid = f"xp-{meta['id']}"
        roles_short = " / ".join(r["role"] for r in it["roles"])
        first = it["roles"][-1]["period"].split("—")[0].strip()
        last = it["roles"][0]["period"].split("—")[-1].strip()
        roles = "".join(
            f"""<div class="xp__role">
              <p class="xp__role-head"><span class="xp__role-name">{e(r['role'])}</span><span class="xp__period mono">{e(r['period'])}</span></p>
              <ul class="xp__bullets">{''.join(f'<li>{e(b)}</li>' for b in r['bullets'])}</ul>
            </div>"""
            for r in it["roles"]
        )
        stack = "".join(f"<li>{e(s)}</li>" for s in meta["stack"])
        is_open = i == 1
        items.append(f"""<li class="xp__item" data-xp-item{' data-open' if is_open else ''}>
        <h3 class="xp__h">
          <button class="xp__btn" type="button" id="{pid}-btn" aria-expanded="{'true' if is_open else 'false'}" aria-controls="{pid}">
            <span class="xp__idx mono" aria-hidden="true">{num(i)}</span>
            <span class="xp__co">{e(it['company'])}</span>
            <span class="xp__meta mono">{e(roles_short)} · {e(first)} — {e(last)} · {e(it['place'])}</span>
            <span class="xp__sign" aria-hidden="true"></span>
          </button>
        </h3>
        <div class="xp__panel" id="{pid}" role="region" aria-labelledby="{pid}-btn">
          <div class="xp__panel-in">
            {roles}
            <ul class="tags" aria-label="{e(t['projects']['stackLabel'])}">{stack}</ul>
          </div>
        </div>
      </li>""")
    return f"""<section class="slide experience" id="experience" aria-labelledby="xp-title">
  <div class="wrap">
    {sec_head(3, t['nav']['experience'])}
    <div class="split-head">
      <h2 class="title" id="xp-title" data-reveal>{e(x['title'])}</h2>
      <p class="lead" data-reveal>{e(x['lead'])}</p>
    </div>
    <ol class="xp" data-xp>{''.join(items)}</ol>
  </div>
</section>"""


def s_projects(site: dict, t: dict) -> str:
    pj = t["projects"]
    cards, dialogs = [], []
    for i, meta in enumerate(site["projects"], 1):
        it = pj["items"][meta["id"]]
        did = f"pj-{meta['id']}"
        alts = it["imageAlts"]
        cards.append(f"""<li class="pj" data-reveal>
        <article class="pj__card">
          <figure class="pj__fig">
            <img src="{e(meta['images'][0])}" alt="{e(alts[0])}" loading="lazy" decoding="async" width="1280" height="860">
          </figure>
          <p class="pj__idx mono" aria-hidden="true">{num(i)}</p>
          <p class="pj__kicker mono">{e(it['kicker'])}</p>
          <h3 class="pj__name">{e(it['name'])}</h3>
          <p class="pj__sum">{e(it['summary'])}</p>
          <button class="pj__open" type="button" aria-haspopup="dialog" aria-controls="{did}" data-dialog-open="{did}">
            {e(pj['open'])}<span class="sr-only">: {e(it['name'])}</span><span class="pj__plus" aria-hidden="true">+</span>
          </button>
        </article>
      </li>""")
        gallery = "".join(
            f'<figure><img src="{e(src)}" alt="{e(alt)}" loading="lazy" decoding="async"></figure>'
            for src, alt in zip(meta["images"], alts)
        )
        built = "".join(f"<li>{e(b)}</li>" for b in it["built"])
        stack = "".join(f"<li>{e(s)}</li>" for s in meta["stack"])
        dialogs.append(f"""<dialog class="sheet" id="{did}" aria-labelledby="{did}-title">
  <div class="sheet__in">
    <header class="sheet__head">
      <p class="mono sheet__kicker">{num(i)} · {e(it['kicker'])}</p>
      <h3 class="sheet__title" id="{did}-title">{e(it['name'])}</h3>
      <button class="sheet__close" type="button" data-dialog-close>{e(pj['close'])}<span aria-hidden="true"> ✕</span></button>
    </header>
    <div class="sheet__gallery">{gallery}</div>
    <div class="sheet__body">
      <section><h4 class="minihead mono">{e(pj['whatLabel'])}</h4><p>{e(it['what'])}</p></section>
      <section><h4 class="minihead mono">{e(pj['builtLabel'])}</h4><ul class="ticks ticks--plain">{built}</ul></section>
      <section><h4 class="minihead mono">{e(pj['stackLabel'])}</h4><ul class="tags">{stack}</ul></section>
      <p>{ext_link(meta['repo'], e(pj['repo']) + ' <span aria-hidden="true">↗</span>', t, 'link-arrow')}</p>
    </div>
  </div>
</dialog>""")
    return f"""<section class="slide projects" id="projects" aria-labelledby="pj-title">
  <div class="wrap">
    {sec_head(4, t['nav']['projects'])}
    <div class="split-head">
      <h2 class="title" id="pj-title" data-reveal>{e(pj['title'])}</h2>
      <p class="lead" data-reveal>{e(pj['lead'])}</p>
    </div>
    <ul class="pj-grid">{''.join(cards)}</ul>
  </div>
  {''.join(dialogs)}
</section>"""


def s_courses(t: dict) -> str:
    c = t["courses"]
    rows = "".join(
        f"""<li class="course" data-reveal>
        <span class="course__code" aria-hidden="true">{e(x['code'])}</span>
        <div class="course__body">
          <h3 class="course__name">{e(x['name'])}</h3>
          <p class="course__desc">{e(x['desc'])}</p>
        </div>
        <p class="course__used mono"><span>{e(c['usedIn'])}</span> {e(x['used'])}</p>
      </li>"""
        for x in c["items"]
    )
    return f"""<section class="slide courses" id="courses" aria-labelledby="courses-title">
  <div class="wrap">
    {sec_head(5, t['nav']['courses'])}
    <div class="split-head">
      <h2 class="title" id="courses-title" data-reveal>{e(c['title'])}</h2>
      <p class="lead" data-reveal>{e(c['lead'])}</p>
    </div>
    <ol class="course-list">{rows}</ol>
  </div>
</section>"""


def s_music(site: dict, t: dict) -> str:
    m = t["music"]
    return f"""<section class="slide music" id="music" aria-labelledby="music-title">
  <div class="snow" aria-hidden="true"></div>
  <div class="wrap music__wrap">
    {sec_head(6, t['nav']['music'])}
    <h2 class="sr-only" id="music-title">{e(m['title'])}</h2>
    <p class="music__over mono" aria-hidden="true">{e(m['title'])}</p>
    <p class="music__track" aria-hidden="true" data-reveal>{e(m['track'])}</p>
    <div class="music__grid">
      <div class="music__text" data-reveal>
        <p class="music__artist">{e(m['artist'])} — <span lang="en">{e(m['track'])}</span></p>
        <p class="lead">{e(m['lead'])}</p>
        <p>{e(m['about'])}</p>
      </div>
      <div class="music__player" data-reveal>
        <div class="disc" aria-hidden="true"><span></span></div>
        <div class="embed embed--spotify" data-embed-src="{e(site['music']['spotifyEmbed'])}" data-embed-title="{e(m['player'])}" data-embed-allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture">
          {ext_link(site['music']['spotifyUrl'], e(m['openSpotify']) + ' <span aria-hidden="true">↗</span>', t, 'link-arrow')}
        </div>
        <p class="note">{e(m['note'])}</p>
      </div>
    </div>
  </div>
</section>"""


def bgvideo(video: str, start: int, label: str, extra_cls: str = "") -> str:
    poster = f"https://i.ytimg.com/vi/{video}/hqdefault.jpg"
    return (f'<div class="bgvid {extra_cls}" data-yt="{e(video)}" data-start="{start}" data-title="{e(label)}" aria-hidden="true">'
            f'<img class="bgvid__poster" src="{e(poster)}" alt="" loading="lazy" decoding="async"></div>')


def s_sport(site: dict, t: dict) -> str:
    s = t["sport"]
    v = site["sport"]
    pts = "".join(f"<li>{e(p)}</li>" for p in s["points"])
    return f"""<section class="slide sport" id="sport" aria-labelledby="sport-title" data-media>
  {bgvideo(v['video'], v['start'], s['title'], 'bgvid--blur')}
  <div class="sport__veil" aria-hidden="true"></div>
  <div class="wrap sport__wrap">
    <div class="sport__text">
      {sec_head(7, t['nav']['sport'])}
      <h2 class="title" id="sport-title" data-reveal>{e(s['title'])}</h2>
      <p class="sport__years" data-reveal><span class="sport__num">{e(s['years'])}</span><span class="sport__years-label mono">{e(s['yearsLabel'])}</span></p>
      <p class="lead" data-reveal>{e(s['lead'])}</p>
      <p data-reveal>{e(s['text'])}</p>
      <ul class="ticks ticks--plain" data-reveal>{pts}</ul>
    </div>
    <div class="sport__frame" data-reveal>
      {bgvideo(v['video'], v['start'], s['title'], 'bgvid--sharp')}
      <span class="sport__jersey" aria-hidden="true">30</span>
    </div>
  </div>
  <div class="media-bar">
    <p class="mono">{e(t['ui']['videoCredit'])}: {ext_link('https://www.youtube.com/watch?v=' + v['video'], e(v['credit']), t)}</p>
    <button class="media-toggle mono" type="button" data-media-toggle data-play="{e(t['ui']['playBg'])}" data-pause="{e(t['ui']['pauseBg'])}">{e(t['ui']['pauseBg'])}</button>
  </div>
</section>"""


def s_anime(site: dict, t: dict) -> str:
    a = t["anime"]
    first = site["anime"][0]
    buttons = []
    for i, meta in enumerate(site["anime"], 1):
        it = a["items"][meta["id"]]
        buttons.append(f"""<li><button class="ani__btn" type="button" aria-pressed="{'true' if i == 1 else 'false'}"
            data-ani="{e(meta['id'])}" data-yt="{e(meta['video'])}" data-start="{meta['start']}" data-credit="{e(meta['credit'])}" data-jp="{e(it['jp'])}">
          <span class="ani__num mono" aria-hidden="true">{num(i)}</span>
          <span class="ani__name">{e(it['name'])}</span>
          <span class="ani__note">{e(it['note'])}</span>
        </button></li>""")
    first_jp = a["items"][first["id"]]["jp"]
    return f"""<section class="slide anime" id="anime" aria-labelledby="anime-title" data-media>
  {bgvideo(first['video'], first['start'], a['title'], 'bgvid--grit')}
  <div class="grit" aria-hidden="true"><span class="grit__noise"></span><span class="grit__lines"></span><span class="grit__dots"></span></div>
  <p class="ani__jp" aria-hidden="true" data-ani-jp lang="ja">{e(first_jp)}</p>
  <p class="ani__scream" aria-hidden="true" lang="ja" data-ani-scream>{e(a['scream'])}</p>
  <div class="wrap anime__wrap">
    {sec_head(8, t['nav']['anime'])}
    <h2 class="title ani__title" id="anime-title" data-text="{e(a['title'])}">{e(a['title'])}</h2>
    <p class="lead">{e(a['lead'])}</p>
    <ol class="ani__list">{''.join(buttons)}</ol>
  </div>
  <div class="media-bar">
    <p class="mono">{e(a['now'])}: {ext_link('https://www.youtube.com/watch?v=' + first['video'], e(first['credit']), t, 'js-ani-credit')}</p>
    <button class="media-toggle mono" type="button" data-media-toggle data-play="{e(t['ui']['playBg'])}" data-pause="{e(t['ui']['pauseBg'])}">{e(t['ui']['pauseBg'])}</button>
  </div>
</section>"""


def s_plans(t: dict) -> str:
    p = t["plans"]
    items = "".join(
        f"""<li class="plan" data-reveal><p class="plan__when">{e(x['when'])}</p><p class="plan__what">{e(x['what'])}</p></li>"""
        for x in p["items"]
    )
    return f"""<section class="slide plans" id="plans" aria-labelledby="plans-title">
  <div class="wrap">
    {sec_head(9, t['nav']['plans'])}
    <div class="split-head">
      <h2 class="title" id="plans-title" data-reveal>{e(p['title'])}</h2>
      <p class="lead" data-reveal>{e(p['lead'])}</p>
    </div>
    <ol class="plan-list">{items}</ol>
  </div>
</section>"""


def s_contact(site: dict, t: dict) -> str:
    c = t["contact"]
    f = c["form"]
    person = site["person"]
    privacy = "".join(f"<p>{e(x)}</p>" for x in c["privacy"])
    return f"""<section class="slide contact" id="contact" aria-labelledby="contact-title">
  <div class="wrap">
    {sec_head(10, t['nav']['contact'])}
    <h2 class="title" id="contact-title" data-reveal>{e(c['title'])}</h2>
    <p class="lead" data-reveal>{e(c['lead'])}</p>
    <div class="contact__grid">
      <div class="contact__links" data-reveal>
        <p class="minihead mono">{e(c['emailLabel'])}</p>
        <a class="contact__mail" href="mailto:{e(person['email'])}">{e(person['email'])}</a>
        <ul class="contact__social">
          <li>{ext_link(person['github'], 'GitHub <span aria-hidden="true">↗</span>', t)}</li>
          <li>{ext_link(person['linkedin'], 'LinkedIn <span aria-hidden="true">↗</span>', t)}</li>
        </ul>
      </div>
      <form class="form" data-form novalidate data-to="{e(person['email'])}"
            data-err-required="{e(f['errRequired'])}" data-err-name="{e(f['errNameShort'])}"
            data-err-message="{e(f['errMessageShort'])}" data-err-long="{e(f['errTooLong'])}" data-ok="{e(f['ok'])}" data-reveal>
        <h3 class="minihead mono">{e(f['title'])}</h3>
        <div class="field">
          <label for="f-name">{e(f['name'])}</label>
          <input id="f-name" name="name" type="text" autocomplete="name" required minlength="2" maxlength="80" aria-describedby="f-name-err">
          <p class="field__err" id="f-name-err" aria-live="polite"></p>
        </div>
        <div class="field">
          <label for="f-msg">{e(f['message'])}</label>
          <textarea id="f-msg" name="message" rows="4" required minlength="10" maxlength="1000" aria-describedby="f-msg-err f-note"></textarea>
          <p class="field__err" id="f-msg-err" aria-live="polite"></p>
        </div>
        <button class="btn btn--solid" type="submit">{e(f['send'])}<span class="btn__arrow" aria-hidden="true">→</span></button>
        <p class="note" id="f-note">{e(f['note'])}</p>
        <p class="form__ok" role="status" data-form-status></p>
      </form>
    </div>
    <section class="privacy" aria-labelledby="privacy-title" data-reveal>
      <h3 class="minihead mono" id="privacy-title">{e(c['privacyTitle'])}</h3>
      <div class="privacy__text">{privacy}</div>
    </section>
  </div>
</section>"""


def footer(site: dict, langs: dict, code: str, t: dict) -> str:
    ft = t["footer"]
    credits = "".join(f"<li>{e(x)}</li>" for x in ft["credits"])
    return f"""<footer class="foot">
  <div class="wrap foot__grid">
    <p class="foot__big" aria-hidden="true">I.G. — 2026</p>
    <div>
      <p>{e(ft['rights'])}</p>
      <details class="foot__credits"><summary class="mono">{e(ft['creditsTitle'])}</summary><ul>{credits}</ul></details>
    </div>
    <div class="foot__side">
      {lang_switch(site, langs, code, t, 'foot')}
      <a class="link-arrow mono" href="#home">{e(ft['top'])} <span aria-hidden="true">↑</span></a>
    </div>
  </div>
</footer>"""


def page(site: dict, langs: dict, code: str) -> str:
    t = langs[code]
    body = "\n".join([
        s_home(site, t), s_about(t), s_experience(site, t), s_projects(site, t), s_courses(t),
        s_music(site, t), s_sport(site, t), s_anime(site, t), s_plans(t), s_contact(site, t),
    ])
    return f"""{head(site, t, code, t['meta']['title'], t['meta']['description'], f'/{code}/')}
<body data-lang="{code}">
{topbar(site, langs, code, t)}
<noscript><p class="noscript">{e(t['ui']['noscript'])}</p></noscript>
<main id="main">
{body}
</main>
{footer(site, langs, code, t)}
</body>
</html>
"""


def gate_head(site: dict, en: dict, title: str, path: str) -> str:
    """Head for the root selector and the 404 page: same as the language pages, but loads gate.js."""
    main_tag = '<script src="%s" defer></script>' % v("/assets/js/main.js")
    gate_tag = '<script src="%s"></script>' % v("/assets/js/gate.js")
    return head(site, en, "en", title, en["meta"]["description"], path).replace(main_tag, gate_tag)


def gateway(site: dict, langs: dict) -> str:
    """Root page: language selector. Redirects to the saved language if there is one."""
    en = langs["en"]
    opts = "".join(
        f'<li><a href="/{c}/" hreflang="{c}" lang="{c}" data-lang-link="{c}">'
        f'<span class="gate__code mono">{e(langs[c]["label"])}</span>'
        f'<span class="gate__name">{e(langs[c]["langName"])}</span>'
        f'<span class="gate__hi">{e(langs[c]["hero"]["greeting"])} {e(langs[c]["hero"]["first"])}</span></a></li>'
        for c in site["languages"]
    )
    head_html = gate_head(site, en, en["meta"]["title"], "/")
    return f"""{head_html}
<body class="gate-page">
<main class="gate">
  <p class="gate__mono mono" aria-hidden="true">I.G.</p>
  <h1 class="gate__title">Ибрагим Гатиятуллин <span>Ibragim Gatiyatullin</span></h1>
  <nav aria-label="Тіл / Язык / Language"><ul class="gate__list">{opts}</ul></nav>
  <p class="gate__note mono">Тілді таңдаңыз · Выберите язык · Choose a language</p>
</main>
</body>
</html>
"""


def not_found(site: dict, langs: dict) -> str:
    blocks = "".join(
        f"""<section class="nf__block" lang="{c}" data-nf="{c}">
      <p class="nf__code">{e(langs[c]['notFound']['code'])}</p>
      <h1 class="nf__title">{e(langs[c]['notFound']['title'])}</h1>
      <p>{e(langs[c]['notFound']['text'])}</p>
      <a class="btn btn--solid" href="/{c}/">{e(langs[c]['notFound']['back'])}<span class="btn__arrow" aria-hidden="true">→</span></a>
    </section>"""
        for c in site["languages"]
    )
    en = langs["en"]
    head_html = gate_head(site, en, en["meta"]["notFoundTitle"], "/404.html")
    return f"""{head_html}
<body class="nf-page">
<main class="nf">{blocks}</main>
</body>
</html>
"""


def sitemap(site: dict) -> str | None:
    base = site.get("baseUrl", "").rstrip("/")
    if not base:
        return None
    urls = "".join(f"<url><loc>{e(base)}/{c}/</loc></url>" for c in site["languages"])
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')


def build() -> None:
    site, langs = load()
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    for name in STATIC:
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, DIST / name)
        elif src.exists():
            shutil.copy2(src, DIST / name)
    for code in site["languages"]:
        out = DIST / code
        out.mkdir()
        (out / "index.html").write_text(page(site, langs, code), encoding="utf-8")
    (DIST / "index.html").write_text(gateway(site, langs), encoding="utf-8")
    (DIST / "404.html").write_text(not_found(site, langs), encoding="utf-8")
    sm = sitemap(site)
    if sm:
        (DIST / "sitemap.xml").write_text(sm, encoding="utf-8")
    print(f"Built {len(site['languages'])} languages into {DIST.relative_to(ROOT)}/")


if __name__ == "__main__":
    try:
        build()
    except (KeyError, json.JSONDecodeError) as exc:
        print(f"Build failed: {exc!r}", file=sys.stderr)
        sys.exit(1)
