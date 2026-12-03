# Ibragim Gatiyatullin — personal website

Personal website for **Software Engineering — TSIS #01 (KBTU)**: a vibe-coded, three-language
(Kazakh · Russian · English), responsive static site, hosted on an InfinityFree subdomain over HTTPS.

- **Public URL:** _to be added after deployment_
- **Vibe-coding tool:** Claude Code (desktop app), model Claude Opus 5.5 (`claude-opus-5-5`)
- **Owner:** Ibragim Gatiyatullin, 3rd-year Software Engineering student, KBTU

## What is on the site

Nine full-screen "slides" on one page per language. The page background slowly changes tone per slide
(ink → icy blue for music → warm court brown for basketball → dark red for anime). ↑ ↓ / PageUp / PageDown / Home / End
move between slides on desktop.

| # | Section | Content |
|---|---|---|
| 01 | Intro | Name (letter-by-letter), role, colour portrait with parallax, CV (open / download), Kazakh ornament line |
| 02 | About | Student ID card (KBTU, programme, year, city), extracurricular activities, four key numbers |
| 03 | Experience | 2026 timeline: clicking a role bar opens its panel with metrics, what was done and stack |
| 04 | Projects | Auto-Recruiter, Backend for High-Load, RAG Support Bot → full-screen case with metrics and screenshot gallery |
| 05 | Courses | OOP, Software Engineering, ADS, Golang, Backend for Highloaded Environments |
| 06 | Music | $uicideboy$ — Antarctica (Spotify iFrame API: the disc spins only while the track plays) |
| 07 | Basketball | Scoreboard (10 years, live shot clock), court lines; Stephen Curry compilation as background |
| 08 | Anime | Hunter × Hunter, Solo Leveling, Naruto — clicking cuts to another clip; optional sound |
| 09 | Next / Contact | Plans, "let's talk" marquee in 3 languages, email, live Almaty clock, mailto form, privacy statement |

The Kazakh "qoshqar muiz" (ram's horn) ornament is an original SVG drawn for this site, not a copied pattern.

## Project structure

```
content/            all text and data (the only place to edit content)
  site.json         language-neutral data: links, images, video ids, stack lists
  kk.json ru.json en.json   translations with identical structure
assets/
  css/main.css      all styles (tokens, sections, responsive, motion)
  js/boot.js        marks "JS available" before first paint
  js/main.js        menu, tracking, page tones, keyboard, hero, timeline, case dialogs + gallery, Spotify, videos + sound, shot clock, clock, form
  js/gate.js        root language selector and 404 language
  img/              portrait (anonymised bystander, EXIF removed), project screenshots, favicon
  cv/               public CV PDF (no phone number)
tools/
  build.py          static generator: content + markup → dist/
  check.py          automated checks (content parity, lang/title/meta, links, alt, size, secrets)
  make_cv.sh        renders tools/cv/cv.html to the CV PDF
  portrait.py       prepares the portrait from the original photo (not stored in the repo)
  cv/cv.html        source of the public CV
docs/               engineering documents (see the list below)
.htaccess           HTTPS redirect, 404 page, security headers, caching (Apache / InfinityFree)
robots.txt
dist/               build output — upload its contents to htdocs (not committed)
```

## Commands

Requires only Python 3.9+ (standard library). No npm packages.

```bash
python3 tools/build.py                          # build dist/
python3 tools/check.py                          # run automated checks (exit 1 on failure)
python3 -m http.server 8090 --directory dist    # preview at http://localhost:8090
./tools/make_cv.sh                              # rebuild the CV PDF (needs Chromium)
```

## Deploying to InfinityFree

1. Create the account and a free subdomain; enable the free SSL certificate for it.
2. `python3 tools/build.py && python3 tools/check.py`
3. Upload **the contents** of `dist/` (including `.htaccess`) to `htdocs/` via the File Manager or FTP.
4. Open `https://<subdomain>/` and run the deployed-site tests in `docs/`.
5. Set `baseUrl` in `content/site.json` to the HTTPS URL and rebuild to add canonical/hreflang links and `sitemap.xml`.

## Language switching

Each language is a separate static page (`/kk/`, `/ru/`, `/en/`) with its own `<html lang>`, title and
meta description. The switcher in the top bar, menu and footer links to the same section in the other
language and remembers the choice in `localStorage`; the root page `/` redirects to the remembered
language or shows a three-language selector.

## Licences

- Code: MIT (see `LICENSE`).
- Text, portrait and CV: © Ibragim Gatiyatullin, all rights reserved.
- Project screenshots: the owner's own repositories and charts.
- Fonts: Fira Sans Extra Condensed, Golos Text, JetBrains Mono — SIL Open Font License 1.1, loaded from Google Fonts.
- Embedded media stays on YouTube / Spotify; rights belong to their owners (listed in the site footer and `docs/`).

## Documents

| File | Contents |
|---|---|
| `docs/01-requirements.md` | Audience, goals, scope, risks, FR/NFR, user stories with acceptance criteria, backlog, iterations |
| `docs/02-content-privacy.md` | Content inventory (3 languages, sources, owners, licenses), privacy classification, ethics risks |
| `docs/03-design.md` | Sitemap, wireframes, architecture, Mermaid diagrams, design decisions, licenses |
| `docs/04-testing.md` | Automated checks, 23 test cases, traceability, manual test scenario, security review |
| `docs/05-reflection.md` | Reflection draft |
| `docs/06-deploy.md` | InfinityFree deployment and launch checklist |
| `docs/ai-log/` | AI-use record, initial prompt, first output, transcript, agentic review |
| `docs/deliverables/04_Demo.txt` | Demo file for submission |

Submission PDFs: `python3 tools/report.py` → `out/01_Report.pdf`, `out/03_AI_Evidence.pdf` (not committed).
Diagrams: edit the Mermaid blocks in `docs/03-design.md`, then `MMDC=<path to mmdc> ./tools/diagrams.sh`
(mermaid-cli is a local dev tool only, installed outside the repository).
