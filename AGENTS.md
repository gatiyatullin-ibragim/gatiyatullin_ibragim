# AGENTS.md — instructions for AI coding agents

## Scope
Static personal website of Ibragim Gatiyatullin for KBTU Software Engineering TSIS #01.
Three languages (kk, ru, en), desktop + mobile, hosted on GitHub Pages under `/gatiyatullin_ibragim/` (static files only, no server code; `.htaccess` kept for Apache hosts).
Root-relative links get the base path from `baseUrl` at build time; never hard-code the prefix.
Out of scope: authentication, databases, server-side mail, analytics, paid services.

## Commands
- Build: `python3 tools/build.py` → `dist/` (`BASE_URL= python3 tools/build.py` for a root-level local preview)
- Test: `python3 tools/check.py` (must report 0 failed before any commit)
- Preview: `python3 -m http.server 8090 --directory dist`
- CV PDF: `./tools/make_cv.sh`

## Conventions
- **Content** lives only in `content/*.json`. Never hard-code visible text in `tools/build.py`, CSS or JS.
  `kk.json`, `ru.json`, `en.json` must keep an identical structure (checked by C-01).
- **Markup** is generated in `tools/build.py`; escape every value with `e()`.
- **Styles** in `assets/css/main.css`, grouped by the numbered sections in its header. Use the tokens in `:root`;
  do not add new colours outside the palette (ink / bone / vermilion accent / ice for the music slide; page tones ink, ice, court, blood).
- **JS** in `assets/js/main.js`: vanilla, no dependencies, every feature must degrade without JS.
- No inline `<script>` or `style=""` attributes (the CSP in `.htaccess` and the `<meta>` tag forbids them; no `unsafe-eval` either).
- Accessibility: one `<h1>` per page, labelled controls, visible focus, `alt` on every image,
  `prefers-reduced-motion` respected, touch targets ≥ 44 px.
- Python standard library only; keep compatibility with Python 3.9. Exceptions: `tools/portrait.py` (one-off local photo processing) needs Pillow, and `tools/report_docx.py` (Word copies of the submission files) needs python-docx and Pillow; neither is part of the build or the checks.

## Content rules (privacy and truthfulness)
- Only facts confirmed by the owner (CV, repositories, owner's messages). No invented achievements, numbers or quotes.
- Never publish: phone number, home address, ID numbers, grades, documents, other people's faces or names without consent.
- Third-party media only as official embeds (YouTube privacy-enhanced mode, Spotify); never re-host it. Credit every source.

## Acceptance criteria (summary)
- All 9 sections exist in all three languages; language switch works from every section and keeps the section.
- `tools/check.py` passes; no horizontal scroll at 320 px; Lighthouse accessibility ≥ 90.
- The deployed site opens over HTTPS, with no broken links or missing assets.
Full requirements, user stories and acceptance criteria: `docs/`.
