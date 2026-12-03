# First usable output and the corrections made before the first commit (2026-12-03)

## What the agent produced
- `tools/build.py` — stdlib static generator; `content/{site,kk,ru,en}.json` — all text in three languages.
- `assets/css/main.css`, `assets/js/{boot,main,gate}.js`, `.htaccess`, `robots.txt`, favicon.
- Portrait processed with Pillow: bystander in the background blurred, converted to monochrome, EXIF removed.
- Public CV PDF without the phone number (`tools/cv/cv.html` → `tools/make_cv.sh`).
- Project screenshots: GitHub pages of the owner's repositories and benchmark charts from those repositories.
- `tools/check.py` — 81 automated checks.

## Decisions the agent made and the reasons
| Decision | Reason |
|---|---|
| Static generator instead of a JS single-page language switch | Each language gets its own URL, `<html lang>`, title and description, and the site works without JS |
| Media as YouTube (`youtube-nocookie.com`) and Spotify embeds | Copyright and InfinityFree limits: clips and music cannot be re-hosted |
| Official clips where they exist (VIZ Media for HxH, Crunchyroll for Solo Leveling) | No official Naruto "Nine-Tails attack" clip was found; a fan upload that allows embedding is used and marked as such |
| Mailto form instead of a PHP mail form | InfinityFree free hosting blocks PHP `mail()`; nothing is stored on the server |
| Phone number removed from the site and CV | Assignment privacy rule |

## Problems found while testing the first output, and fixes
| # | Found by | Problem | Fix |
|---|---|---|---|
| 1 | Browser screenshot 1440×900 | Hero name covered the face in the photo | Photo moved to the right 64 % of the screen with a mask fade; name size limited by viewport height |
| 2 | Browser screenshot | Vermilion multiply wash made white screenshots look pink and muddy | Screenshots shown as inverted monochrome (dark, in palette); full colour on hover |
| 3 | Browser | Old CSS served from cache after changes | Build adds a content hash to CSS/JS URLs (`?v=…`) |
| 4 | Direct embed test | YouTube error 153 ("player configuration error") | iframe sends `strict-origin-when-cross-origin` referrer and `origin` parameter |
| 5 | Browser | YouTube title bar and controls visible over background video | Background iframes scaled ×1.3 so the edges with UI are cropped |
| 6 | Mobile 375×812 | Surname overflowed the screen | Mobile hero size `min(14vw, 13vh)` |
| 7 | Mobile | Anime video hidden by desktop gradient; Japanese column overlapped the list | Lighter vertical gradient on mobile, Japanese column hidden, media bar moved into the flow |
| 8 | Mobile | Email address broke inside the domain | Smaller size and `overflow-wrap: anywhere` |
| 9 | Code review of own output | Nested same-quote f-strings needed Python 3.12 | Refactored `gate_head()`; build verified with Python 3.9.6 |
