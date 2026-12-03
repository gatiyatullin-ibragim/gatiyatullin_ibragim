# 4. Testing, traceability and security review

Test environment (local): `python3 -m http.server 8090 --directory dist` on macOS. Tests ran in the Claude desktop browser pane (Chromium) at 1440×900, 375×812 (mobile emulation) and 320 px, driven by scripted checks plus visual review of screenshots. The automated checks were run with Python 3.14 and Python 3.9.6.
Deployed environment: GitHub Pages, https://gatiyatullin-ibragim.github.io/gatiyatullin_ibragim/ (HTTPS), tested on 2026-12-03 in the Claude desktop browser pane (Chromium) and PageSpeed Insights.

## 4.1 Automated checks (`tools/check.py`, 83 checks)

| Check | What it verifies | Covers |
|---|---|---|
| C-01 | kk/ru/en JSON have an identical structure (same keys, same list lengths) | NFR-07, AC-01 |
| C-02 | No empty strings in any language | AC-01 |
| C-03 | No placeholders (lorem, TODO, "placeholder") and no phone numbers in content | NFR-04, RK-1, RK-2 |
| C-05 | Every shared item (experience, project, anime) has text in every language | AC-01 |
| C-06 | Kazakh text uses Kazakh-specific letters (ә ғ қ ң ө ұ ү һ і) | RK-5 |
| C-07 | Every local asset referenced in `site.json` exists | NFR-08 |
| B-01, B-02, B-09 | Each page is generated, is valid UTF-8 and declares UTF-8 | FR-01 |
| B-03, B-04, B-05 | Correct `<html lang>`, translated title and meta description | AC-01 |
| B-06 | Exactly one `<h1>` per page | NFR-03 |
| B-07 | All 9 sections present in each language (list imported from `build.py`) | FR-03–FR-11 |
| B-08 | Each page links to all three language versions | FR-02 |
| B-10, B-11, B-12 | `alt` on every image, a `<label>` for every field, `type` on every button | NFR-03 |
| B-13, B-15 | Unique ids; in-page anchors point to existing ids | FR-13 |
| B-14 | Internal links, scripts, styles and images resolve; external links use HTTPS | NFR-05, NFR-08 |
| B-16 | No phone number in the generated HTML | NFR-04 |
| B-17, B-18 | Release < 5 MB (actual ≈ 0.9 MB), no file > 400 KB | NFR-06 |
| B-19 | No secrets (keys, tokens, passwords) in the release | NFR-05 |
| B-20 | No inline `style=""`, inline `<script>` or `on*` handlers (CSP) | NFR-05 |

Result on 2026-12-03, after the review fixes: **83 passed, 0 warnings, 0 failed** (Python 3.14 and 3.9.6).

## 4.2 Test cases

| Test | Type | Steps | Expected | Result |
|---|---|---|---|---|
| T-01 | Automated | `python3 tools/build.py && python3 tools/check.py` | 0 failed | ✅ Pass, 83/83 |
| T-02 | Language | Open `/`, choose a language, open `/` again | Gateway shows three languages; the second visit redirects to the saved language. `lang`, title and meta are translated. | ✅ Pass. `/` → `/en/` with `lang=en` saved; B-03…B-05 pass for kk/ru/en. |
| T-03 | Language switch | On `/en/#projects`, activate the "РУС" link in the top bar | Opens `/ru/#projects`; choice saved | ✅ Pass. The link href became `/ru/#projects`, and `localStorage.lang = ru`. |
| T-04 | First screen | Load `/en/` and `/kk/` at 1440×900 and 375×812 | Name, role, focus and both CV buttons visible without scrolling | ✅ Pass (screenshots) |
| T-05 | Links | Inspect the CV buttons; B-14 | "Open CV" opens the PDF in a new tab (`target=_blank rel=noopener`); "Download PDF" has `download` | ✅ Pass |
| T-06 | Dialog | Activate "Open" on the Backend for High-Load card, then close | Full-screen case with 2 gallery images and a GitHub link; closing returns focus to the button | ✅ Pass (gallery next → "2", repo link correct, focus returned) |
| T-07 | Timeline | Click the third role bar | That bar `aria-pressed=true`, the others false; only its panel visible | ✅ Pass (`false,false,true`, panels `001`) |
| T-08 | Form validation | Submit with an empty name and "hi" as the message | Translated errors under both fields; `aria-invalid=true`; focus on the first invalid field | ✅ Pass ("Please fill in this field." / "The message should be at least 10 characters.") |
| T-09 | Form → mail | Valid name and message, submit | Mail app opens with the subject "Website — name" and the message; no request to a server | ✅ Pass (mailto link composed with the translated subject; no network request). The form is hidden without JS. Opening a real mail app on a phone: not tested (no manual tester). |
| T-10 | Responsive | Measure `scrollWidth` vs viewport at 320, 375, 1440 px on all sections | No horizontal scroll | ✅ Pass (375 = 375; 320 → no overflowing element) |
| T-11 | Mobile menu | At 375 px open the menu, Tab, press Esc | Focus inside the menu; page behind is `inert`; Esc closes and returns focus to "Menu" | ✅ Pass |
| T-12 | Accessibility: keyboard | Press Tab on load; tab through the controls | First stop is "Skip to content" → `#main`; visible focus ring on every control | ✅ Pass |
| T-13 | Accessibility: targets and contrast | Scan all controls at 375 px for height < 44 px; contrast of small text | No target < 44 px; small text ≥ 4.5:1 | ✅ Pass after fixes R-07/R-08 (3 extra targets found and fixed) |
| T-14 | Keyboard navigation | Press ↓, End, ↓, Home outside form fields | Moves by slide; End reaches the footer; Home returns to the top | ✅ Pass (End → 9618/9618 px; Home → top) |
| T-15 | Media | Reach Anime, switch the clip, sound on, pause | Muted autoplay; clip, Japanese caption and credit change, with a cut flash; sound only after pressing the button; pause removes the player | ✅ Pass (`mute=1` → `mute=0` only after the click; 0 iframes when paused) |
| T-16 | Privacy: lazy embeds | Load the page and stay on the first screen | No request to YouTube, ytimg or Spotify | ✅ Pass (0 requests at scrollY 0) |
| T-17 | Error handling: JS fails | Load a copy of the page without `main.js` | Text hidden for animation becomes visible again | ✅ Pass (after 4 s the `js` class is removed; hero text opacity 1) |
| T-18 | Error handling: embeds fail | Live site: load the music and video sections; check the console | Spotify plain iframe loads; "Open in Spotify" link and YouTube poster stay if a player fails | ✅ Pass on the live site. Found here: the Spotify iFrame API was blocked by the CSP and then needed `unsafe-eval`, so it was replaced by the plain embed; 0 console errors after the fix. |
| T-19 | 404 | Open `/does-not-exist` on the deployed site | 404 page in the saved language, with links to kk/ru/en | ✅ Pass (HTTP 404, custom page in English after choosing English; links carry `/gatiyatullin_ibragim/`) |
| T-20 | Browser compatibility | Open the deployed site in Chrome, Safari (macOS), Firefox, iOS Safari, Android Chrome | Same layout, menu, dialogs, embeds | Chromium ✅ (desktop and mobile emulation). Safari/WebKit, Firefox and real phones: not tested (no tester; the local WebKit build did not match the test tool). Known gap. |
| T-21 | Deployed security | `curl -I https://…/en/`; open `http://…` | 301 to HTTPS; HSTS; CSP active; no CSP errors in the console | ✅ Pass: `http://` → 301 → `https://`; `strict-transport-security: max-age=31556952`; CSP and Referrer-Policy via `<meta>`; 0 console errors. GitHub Pages sends no `X-Frame-Options`, `nosniff` or `Permissions-Policy` (host limit, DD-6). |
| T-22 | Lighthouse | Lighthouse (mobile) on the deployed `/en/` | Accessibility ≥ 90 | ✅ Pass (Lighthouse 13.6, mobile): Performance 90, Accessibility 100, Best Practices 100, SEO 100; LCP 3.2 s, CLS 0, TBT 0 ms. First run found a mixed-content warning from the `mailto:` form action (Best Practices 77), fixed before the final run. |
| T-23 | Manual test with another person | Scenario §4.4 on the tester's own phone | Tasks completed without help; problems logged | ❌ *Not performed: the owner decided to go without a second tester (2026-12-03). Known gap against the brief; the scenario stays ready for v1.1.* |

## 4.3 Traceability

| Requirement | Acceptance criterion | Tests | Status |
|---|---|---|---|
| FR-01 | AC-01, AC-02 | T-01 (B-03…B-05, B-08), T-02 | ✅ |
| FR-02 | AC-03 | T-03, B-08 | ✅ |
| FR-03 | AC-04, AC-05 | T-04, T-05 | ✅ |
| FR-04, FR-07 | AC-04 | T-01 (B-07), T-04 | ✅ |
| FR-05 | AC-07 | T-07 | ✅ |
| FR-06 | AC-06 | T-06 | ✅ |
| FR-08, FR-14 | AC-13, AC-14, AC-15 | T-15, T-16, T-18 | ✅ |
| FR-09 | — | T-01 (B-07), T-04 | ✅ |
| FR-10 | AC-08, AC-09 | T-08, T-09 | ✅ (real mail app on a phone not tested) |
| FR-11 | — | T-01 (B-07), content review §2 | ✅ |
| FR-12 | AC-16 | T-19 | ✅ |
| FR-13 | AC-11, AC-12 | T-11, T-12, T-14 | ✅ |
| NFR-01 | AC-10 | T-10, T-11 | ✅ |
| NFR-02 | — | T-23 (not performed), T-03, T-14 | ⚠️ Partly: navigation checked by scripts, no external tester |
| NFR-03 | AC-11 | T-01 (B-06, B-10…B-12), T-12, T-13, T-22 | ✅ |
| NFR-04 | AC-15 | T-01 (C-03, B-16), T-16 | ✅ |
| NFR-05 | — | T-01 (B-14, B-19, B-20), T-21, §4.5 | ✅ (some headers not available on the host) |
| NFR-06 | — | T-01 (B-17, B-18), T-16, T-22 | ✅ |
| NFR-07 | — | T-01 (C-01, C-05) | ✅ |
| NFR-08 | — | T-17, T-18, T-20 | ✅ / T-20 partly (Chromium only) |

## 4.4 Manual test with another person (scenario)

> **Status:** not performed. The owner decided to submit without a second tester. The scenario is kept so the test can be run later without changes.

The tester uses their own phone and the deployed URL, without help. The observer (the owner) notes time, hesitations and problems only, never the tester's personal data. The tester's name is recorded only with their consent; otherwise "Tester A".

1. Open the link. Choose your language.
2. Find where Ibragim studies and in which year.
3. Open his CV.
4. Find the project about high load and open its details. Swipe to the second screenshot. Close it.
5. Switch the site to another language. Are you still in the same place?
6. Find his favourite track and start it.
7. In the anime section, switch to Solo Leveling.
8. Write him a test message with the form, but don't send the email.
9. Rate 1–5: ease of finding things, readability on the phone, looks. One thing you would change?

| # | Task | Done without help? | Time | Problems noticed |
|---|---|---|---|---|
| 1–8 | *filled in during the test* | | | |

## 4.5 Security review

| Area | Finding | Status |
|---|---|---|
| HTTPS | GitHub Pages enforces HTTPS: `http://` → 301 → `https://`, HSTS `max-age=31556952` (T-21). `.htaccess` keeps the same redirect and HSTS for Apache hosts. | ✅ Verified live |
| Content Security Policy | `default-src 'self'`; scripts only from self (no `unsafe-inline`, no `unsafe-eval`); frames only YouTube-nocookie and Spotify; `object-src 'none'`; `base-uri 'self'`. Sent by `.htaccess` and as a `<meta>` tag (GitHub Pages has no custom headers; `frame-ancestors` cannot be set by `<meta>`). B-20 enforces no inline code. | ✅ |
| Other headers | `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` denying camera, microphone and geolocation, `Options -Indexes` | ✅ in `.htaccess` / ⚠️ not sent by GitHub Pages (host limit; Referrer-Policy via `<meta>`). Clickjacking risk is low: the site has no actions to trick a visitor into. |
| Input validation and output encoding | The only input is the contact form. It is validated client-side (required, length 2–80 and 10–1000) and URL-encoded into a `mailto:` link, never inserted into the page as HTML. Without JS the form is hidden, so nothing can be submitted to a URL. Everything generated from content is escaped by `e()` (HTML escape with quotes). | ✅ |
| Secrets | None needed: no API keys, no database, no server mail. B-19 scans the release. `.gitignore` excludes local settings. The deploy uses GitHub's built-in Pages token (`id-token: write`), no stored secrets. GitHub and InfinityFree credentials are held by the owner only and never written to the repository or shared with the agent. | ✅ |
| Authentication | Not implemented (optional in the brief). There is no private content, so there is nothing to protect. The threat model is therefore limited to defacement and data exposure. | ✅ N/A |
| Third parties | YouTube via the privacy-enhanced domain and Spotify, both loaded lazily; Google Fonts on every page (disclosed). External links use `rel="noopener noreferrer"`. | ✅ (fonts disclosed; self-hosting is a v1.1 option) |
| Graceful failure | No JS → all content readable (and the safety net if JS fails mid-way, T-17). Blocked embeds → poster or link. Unknown URL → 404 page. Each JS feature is isolated in `try/catch`. | ✅ |
| Backups and recovery | The source of truth is the Git repository (GitHub) and the build is reproducible (`tools/build.py`). Recovery means re-running the Pages workflow (or deploying `dist/` to any static host, as the move from InfinityFree showed). Release tag `v1.0.0` marks the deployed version. | ✅ |
| Dependencies | No runtime dependencies shipped. Python stdlib only for build and checks (Pillow only for the one-off portrait tool). This leaves a minimal supply-chain surface. | ✅ |
| Account security | Recommended to the owner: unique passwords and 2FA on GitHub (which now hosts and deploys the site), Google and InfinityFree. | Owner action |
