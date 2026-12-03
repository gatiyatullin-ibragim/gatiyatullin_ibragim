# Agentic code review (exchange 06)

**Date:** 2026-12-03
**Tool:** Claude Code. A separate reviewer agent (general-purpose sub-agent, Claude Opus 5.5) was started from the main session in **read-only** mode. It was told to read AGENTS.md first and then review the generator, checks, JS, CSS, `.htaccess` and content.
**Reviewed version:** commit `95b6474`.
**Prompt (summary):** "You are the independent code reviewer… READ ONLY… Look for correctness bugs, security issues, accessibility, performance, maintainability, robustness, Python 3.9 compatibility. Report 8–15 concrete findings, ranked, each with file:line, severity, failure scenario and suggested fix. Verify each claim by reading the code."

The reviewer returned 14 findings. The decisions are below.
- **Accepted:** applied as suggested.
- **Corrected:** the problem was real, but the suggested fix was changed.
- **Rejected:** not applied, with the reason.

| ID | Sev. | Finding (short) | Decision | What was done / why |
|---|---|---|---|---|
| R-01 | High | `boot.js` sets the `.js` class before `main.js` runs. If `main.js` fails to load or crashes, the hero name and all `[data-reveal]` text stay invisible. | **Accepted** | `boot.js` now takes the `.js` class off again after 4 s unless `main.js` has added `js-ready`. Each `init*` function runs inside its own `try/catch`, so one failure no longer stops the rest. |
| R-02 | High | Without JS the form sent a GET to the page itself, so the message ended up in the URL, history and server logs. | **Accepted**, fix changed at launch | First fix: `action="mailto:…" method="post" enctype="text/plain"`. On the live HTTPS site Lighthouse flagged this as an insecure form action (mixed content, Best Practices 77). Final fix: the form is `hidden` in the HTML and shown by JS, which validates and opens the mailto link; without JS the email address is used. Best Practices 100. |
| R-03 | Medium | In browsers without `<dialog>`, project details were unreachable (the comment claimed otherwise). | **Accepted** | Fallback: the case is shown inline (`.case--inline`) and the "Open" button is hidden. |
| R-04 | Medium | ↓/End at the last slide jumped back to its top, so the footer was unreachable by keyboard. | **Accepted** | Moving past the last slide now scrolls to the page end. Verified: End and ↓ reach the bottom (9618/9618 px). |
| R-05 | Medium | The fan-uploaded clips (Naruto, the Curry compilation) are likely to be taken down. YouTube's error page would then cover the poster. The reviewer suggested replacing them with official uploads. | **Rejected** | No official upload of the Kurama-attack scene or of a Curry threes compilation exists. The owner chose these clips knowing that, and they are marked as fan uploads in the credits. AGENTS.md requires *official embeds* (the official YouTube player), which is what is used. Nothing is re-hosted. The risk is recorded in the content inventory (§2.2) and in the demo limitations. |
| R-06 | Medium | The full-screen mobile menu was not modal: Tab moved focus into the hidden page behind it. | **Accepted** | `main` and the footer get `inert` while the menu is open. Verified at 375 px: focus stays in the menu, and Esc closes it and returns focus to the button. |
| R-07 | Medium | `--mute #75706a` on ink is 3.99:1, and the ID-card labels are about 4.2:1. Both are below WCAG AA for small text. | **Accepted** | `--mute` → `#8a847c` (about 5:1). Card labels now use ink at 70 % opacity, which stays inside the palette. |
| R-08 | Low–med. | Language links were 36 px high and media buttons 40 px, below the 44 px rule. | **Accepted**, and extended | Both are now 44 px. A follow-up scan at 375 px found three more small targets (logo, email, "Back to top"). They were fixed too, and the scan is now clean. |
| R-09 | Medium | Basketball loads two YouTube players of the same video on desktop (blurred background plus sharp frame). The suggestion was a blurred poster image instead of the second player. | **Rejected** | The moving, blurred game footage behind the sharp clip is an explicit design wish of the owner. A static poster would remove it. The cost is already limited: the blurred player is skipped under 900 px, both players exist only while the section is visible, and they are removed when the tab is hidden. |
| R-10 | Low | Visible strings hard-coded in code ("UTC+5", the mail subject, the year 2026, gateway texts, "I.G."); dead `return st;`. | **Corrected** | Moved to content: `timezoneLabel` and `timelineYear` in `site.json`, the mail subject per language in `contact.form.subject`. The "today" marker now uses the data year and hides itself in later years. The dead code was removed. Kept as is: the root gateway text, which is deliberately trilingual because the visitor has not chosen a language yet, and the "I.G." monogram, which is a logo, not text. |
| R-11 | Low | Gaps in `check.py`: `<img src>` was not checked, there was no check for the inline style/script ban, and the section list was duplicated. | **Accepted** | Image paths are now part of B-14. New check B-20 (no `style=""`, inline `<script>` or `on*` handlers). `SECTIONS` is imported from `build.py`. Now 83 checks. |
| R-12 | Low | `tools/portrait.py` uses Pillow, against the "standard library only" rule. | **Corrected** | The script is a one-off local photo tool, not part of the build or the checks, so it was kept. The exception is now documented in AGENTS.md instead of rewriting the image processing without Pillow. |
| R-13 | Low | No HSTS. The JS caching rule misses `text/javascript`. Hashed assets are cached only 7 days. `og:image` is relative and `baseUrl` is empty (no canonical or sitemap). | **Accepted** (`.htaccess`); the rest is **deferred to deployment** | HSTS added (`max-age=31536000`), `text/javascript` added, CSS/JS cached for 1 year. `baseUrl` was set at launch (GitHub Pages URL), which made `og:image` absolute and generated canonical, hreflang and `sitemap.xml`. On GitHub Pages HSTS comes from the host. |
| R-14 | Low | The privacy text did not mention Google Fonts or the YouTube preview images. | **Accepted** | The third privacy paragraph is updated in kk, ru and en. Self-hosting the fonts stays a v1.1 option (owner declined it for this release). |

**Summary:** 10 accepted (R-01, 02, 03, 04, 06, 07, 08, 11, 13, 14), 2 corrected (R-10, R-12), 2 rejected (R-05, R-09).

**Verification after the fixes:**
- `tools/check.py`: 83/83 passed, on Python 3.14 and 3.9.6.
- Browser tests T-01…T-16 (see `docs/04-testing.md`) re-run on 1440×900, 375×812 and 320 px.
