#!/usr/bin/env python3
"""Automated checks for content and the built site (run after tools/build.py).

Usage:  python3 tools/check.py
Exit code 0 = all checks passed, 1 = at least one failure. Warnings do not fail the run.
Each check prints an ID so results can be referenced in the test traceability table.
"""
from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
DIST = ROOT / "dist"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import SECTIONS, base_path  # noqa: E402  one source of truth (review R-11)

ALLOWED_EMPTY: set[str] = set()          # paths that may legitimately be empty
FORBIDDEN = re.compile(r"lorem ipsum|TODO|FIXME|placeholder|\+7\s?\(?7\d\d", re.I)
KAZAKH_LETTERS = set("әғқңөұүһіӘҒҚҢӨҰҮҺІ")

results: list[tuple[str, str, str]] = []   # (id, status, message)


def record(cid: str, ok: bool, msg: str, warn: bool = False) -> None:
    results.append((cid, "PASS" if ok else ("WARN" if warn else "FAIL"), msg))


def shape(obj, path=""):
    """Yield (path, type) for every leaf so language files can be compared structurally."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from shape(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        yield path, f"list[{len(obj)}]"
        for i, v in enumerate(obj):
            yield from shape(v, f"{path}[{i}]")
    else:
        yield path, type(obj).__name__


def leaves(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, obj


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.html_lang = None
        self.title = ""
        self._in_title = False
        self.meta_desc = None
        self.charset = None
        self.h1 = 0
        self.imgs: list[dict] = []
        self.links: list[str] = []
        self.ids: list[str] = []
        self.iframes_without_title = 0
        self.buttons_without_type = 0
        self.inputs: list[dict] = []
        self.labels_for: set[str] = set()
        self.inline_styles = 0       # style="" attributes (forbidden by the CSP)
        self.inline_scripts = 0      # <script> without src, or on*="" handlers

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "style" in a:
            self.inline_styles += 1
        if any(k.startswith("on") for k in a):
            self.inline_scripts += 1
        if tag == "script" and "src" not in a:
            self.inline_scripts += 1
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "html":
            self.html_lang = a.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            if a.get("name") == "description":
                self.meta_desc = a.get("content")
            if "charset" in a:
                self.charset = a["charset"]
        elif tag == "h1":
            self.h1 += 1
        elif tag == "img":
            self.imgs.append(a)
            if a.get("src"):
                self.links.append(a["src"])
        elif tag == "a" and "href" in a:
            self.links.append(a["href"])
        elif tag == "link" and a.get("rel") in ("stylesheet", "icon"):
            self.links.append(a["href"])
        elif tag == "script" and "src" in a:
            self.links.append(a["src"])
        elif tag == "source" and "srcset" in a:
            self.links.append(a["srcset"])
        elif tag == "iframe" and not a.get("title"):
            self.iframes_without_title += 1
        elif tag == "button" and "type" not in a:
            self.buttons_without_type += 1
        elif tag in ("input", "textarea"):
            self.inputs.append(a)
        elif tag == "label" and "for" in a:
            self.labels_for.add(a["for"])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def check_content(site: dict, langs: dict[str, dict]) -> None:
    base = langs["en"]
    base_shape = dict(shape(base))
    for code, data in langs.items():
        sh = dict(shape(data))
        missing = sorted(set(base_shape) - set(sh))
        extra = sorted(set(sh) - set(base_shape))
        diff = [k for k in base_shape if k in sh and base_shape[k] != sh[k]]
        record(f"C-01[{code}]", not (missing or extra or diff),
               f"{code}.json has the same structure as en.json"
               + (f" — missing {missing[:3]}, extra {extra[:3]}, type/length differs {diff[:3]}" if missing or extra or diff else ""))
        empty = [p for p, v in leaves(data) if isinstance(v, str) and not v.strip() and p not in ALLOWED_EMPTY]
        record(f"C-02[{code}]", not empty, f"{code}.json has no empty strings" + (f" — {empty[:5]}" if empty else ""))
        bad = [p for p, v in leaves(data) if isinstance(v, str) and FORBIDDEN.search(v)]
        record(f"C-03[{code}]", not bad, f"{code}.json has no placeholders or phone numbers" + (f" — {bad}" if bad else ""))

    # every id in site.json has text in every language
    for code, data in langs.items():
        miss = []
        for x in site["experience"]:
            if x["id"] not in data["experience"]["items"]:
                miss.append(x["id"])
        for x in site["projects"]:
            if x["id"] not in data["projects"]["items"]:
                miss.append(x["id"])
            elif len(data["projects"]["items"][x["id"]]["imageAlts"]) != len(x["images"]):
                miss.append(x["id"] + ":alts")
        for x in site["anime"]:
            if x["id"] not in data["anime"]["items"]:
                miss.append(x["id"])
        record(f"C-05[{code}]", not miss, f"{code}: every shared item has text" + (f" — missing {miss}" if miss else ""))

    kk_text = " ".join(v for _, v in leaves(langs["kk"]) if isinstance(v, str))
    used = sorted(KAZAKH_LETTERS & set(kk_text))
    record("C-06", len(used) >= 6, f"Kazakh text uses specific Kazakh letters ({''.join(used)})")

    assets = [site["cv"], site["portrait"]["webp"], site["portrait"]["jpg"]]
    for p in site["projects"]:
        assets += p["images"]
    missing = [a for a in assets if not (ROOT / a.lstrip("/")).exists()]
    record("C-07", not missing, "all referenced local assets exist" + (f" — {missing}" if missing else ""))


def resolve(page: Path, href: str) -> Path | None:
    href = href.split("#")[0].split("?")[0]
    if not href:
        return None
    target = DIST / href.lstrip("/") if href.startswith("/") else (page.parent / href)
    if target.is_dir() or href.endswith("/"):
        target = target / "index.html"
    return target


def check_dist(site: dict, langs: dict[str, dict]) -> None:
    if not DIST.exists():
        record("B-00", False, "dist/ does not exist — run tools/build.py first")
        return
    pages = [DIST / c / "index.html" for c in site["languages"]] + [DIST / "index.html", DIST / "404.html"]
    for page in pages:
        rel = page.relative_to(DIST)
        if not page.exists():
            record(f"B-01[{rel}]", False, f"{rel} was not generated")
            continue
        raw = page.read_bytes()
        try:
            html = raw.decode("utf-8")
            record(f"B-02[{rel}]", True, f"{rel} is valid UTF-8")
        except UnicodeDecodeError:
            record(f"B-02[{rel}]", False, f"{rel} is not valid UTF-8")
            continue
        p = PageParser()
        p.feed(html)
        prefix = base_path(site)
        if prefix:   # links carry the base path (GitHub Pages); map them back to dist/
            p.links = [h[len(prefix):] if h.startswith(prefix + "/") else h for h in p.links]
        code = rel.parts[0] if len(rel.parts) > 1 else None
        if code:
            record(f"B-03[{rel}]", p.html_lang == code, f"{rel}: <html lang> is '{p.html_lang}', expected '{code}'")
            expect_title = langs[code]["meta"]["title"]
            record(f"B-04[{rel}]", p.title.strip() == expect_title, f"{rel}: page title is translated")
            record(f"B-05[{rel}]", p.meta_desc == langs[code]["meta"]["description"], f"{rel}: meta description is translated")
            record(f"B-06[{rel}]", p.h1 == 1, f"{rel}: exactly one <h1> (found {p.h1})")
            for s in SECTIONS:
                if s not in p.ids:
                    record(f"B-07[{rel}]", False, f"{rel}: section #{s} missing")
                    break
            else:
                record(f"B-07[{rel}]", True, f"{rel}: all {len(SECTIONS)} sections present")
            lang_links = [h for h in p.links if re.fullmatch(r"/(kk|ru|en)/", h)]
            record(f"B-08[{rel}]", {"/kk/", "/ru/", "/en/"} <= set(lang_links), f"{rel}: links to all three languages")
            labelled = all(i.get("id") in p.labels_for for i in p.inputs)
            record(f"B-11[{rel}]", labelled, f"{rel}: every form field has a <label>")
        record(f"B-09[{rel}]", p.charset and p.charset.lower() == "utf-8", f"{rel}: declares UTF-8")
        no_alt = [i.get("src") for i in p.imgs if "alt" not in i]
        record(f"B-10[{rel}]", not no_alt, f"{rel}: every <img> has an alt attribute" + (f" — {no_alt}" if no_alt else ""))
        record(f"B-12[{rel}]", p.buttons_without_type == 0, f"{rel}: every <button> has an explicit type")
        record(f"B-20[{rel}]", p.inline_styles == 0 and p.inline_scripts == 0,
               f"{rel}: no inline style=\"\", inline <script> or on* handlers (CSP)"
               + (f" — {p.inline_styles} style, {p.inline_scripts} script" if p.inline_styles or p.inline_scripts else ""))
        dup = sorted({i for i in p.ids if p.ids.count(i) > 1})
        record(f"B-13[{rel}]", not dup, f"{rel}: element ids are unique" + (f" — {dup}" if dup else ""))
        broken = []
        for href in p.links:
            if href.startswith(("http://", "https://", "mailto:", "#", "data:")):
                if href.startswith("http://"):
                    broken.append(href + " (not HTTPS)")
                continue
            t = resolve(page, href)
            if t is not None and not t.exists():
                broken.append(href)
        record(f"B-14[{rel}]", not broken, f"{rel}: internal links and assets resolve, external links use HTTPS" + (f" — {broken}" if broken else ""))
        internal_hash = [h[1:] for h in p.links if h.startswith("#") and len(h) > 1]
        bad_hash = [h for h in internal_hash if h not in p.ids]
        record(f"B-15[{rel}]", not bad_hash, f"{rel}: in-page anchors point to existing ids" + (f" — {bad_hash}" if bad_hash else ""))
        record(f"B-16[{rel}]", not re.search(r"\+7\s?7\d\d", html), f"{rel}: no phone number in the page")

    total = sum(f.stat().st_size for f in DIST.rglob("*") if f.is_file())
    record("B-17", total < 5 * 1024 * 1024, f"release size {total / 1024:.0f} KB (budget 5 MB, InfinityFree file limit 10 MB)")
    big = [str(f.relative_to(DIST)) for f in DIST.rglob("*") if f.is_file() and f.stat().st_size > 400 * 1024]
    record("B-18", not big, "no single file over 400 KB" + (f" — {big}" if big else ""))
    secrets = [str(f.relative_to(DIST)) for f in DIST.rglob("*") if f.is_file() and f.suffix in {".html", ".js", ".css", ".txt"}
               and re.search(r"(api[_-]?key|secret|password|token)\s*[:=]", f.read_text("utf-8", "ignore"), re.I)]
    record("B-19", not secrets, "no secrets in the release" + (f" — {secrets}" if secrets else ""))


def main() -> int:
    site = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
    langs = {c: json.loads((CONTENT / f"{c}.json").read_text(encoding="utf-8")) for c in site["languages"]}
    check_content(site, langs)
    check_dist(site, langs)
    width = max(len(r[0]) for r in results)
    for cid, status, msg in results:
        print(f"{status:4}  {cid:<{width}}  {msg}")
    fails = sum(1 for r in results if r[1] == "FAIL")
    warns = sum(1 for r in results if r[1] == "WARN")
    print(f"\n{len(results)} checks: {len(results) - fails - warns} passed, {warns} warnings, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
