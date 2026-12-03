# 1. Requirements

Project: personal website of Ibragim Gatiyatullin · KBTU, Software Engineering, TSIS #01
Owner: Ibragim Gatiyatullin · Builder: Claude Code (Claude Opus 5.5) under the owner's direction
Status of this document: checkpoint 1 (requirements), updated after checkpoints 2–4

## 1.1 Audience and goals

| Audience | What they need from the site |
|---|---|
| Course instructor / grader | Find every required section quickly, in any of the three languages; verify that claims are real (links to repositories, CV). |
| Recruiters and team leads (Kazakhstan, international) | In under a minute: who he is, what he has built, which stack, how to contact him. |
| Fellow students, KBTU Development Team | Projects, links to code, a way to write. |
| Kazakh-, Russian- and English-speaking visitors | The full site in their language, including buttons, errors and page metadata. |

Goals
1. Present the owner truthfully as a backend-focused software engineering student (Go, Python, high-load).
2. Show evidence: projects with screenshots and repository links, measurable results, CV.
3. Show personality (music, basketball, anime) without breaking copyright or privacy.
4. Be a clean engineering exercise: requirements → design → build → tests → launch, fully traceable.

## 1.2 Scope, constraints, risks, exclusions

**In scope:** one static site in three languages (kk / ru / en). It has a root language gateway, nine sections per language, a 404 page and a downloadable CV. It works on desktop and mobile.

**Constraints**
- C-1: Free hosting only. Nothing is bought: no hosting, domain or subscriptions. The brief suggests InfinityFree; the site was first prepared for it and then moved to **GitHub Pages** (free, HTTPS), because the InfinityFree control panel was unreachable on launch day (owner decision, 2026-12-03, see DD-6).
- C-2: Only static files are served: no database, no server code and no server mail. `.htaccess` is kept for Apache hosts; on GitHub Pages the CSP is sent as a `<meta>` tag.
- C-3: Individual work, deadline 2026-12-06 23:59:59.
- C-4: Only content confirmed by the owner (CV, repositories, the owner's own messages).
- C-5: Third-party media only through official embeds. Nothing is re-hosted.

**Risks**

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| RK-1 | AI-generated text invents achievements or numbers | Medium | High | Every claim traced to the CV or a repository (content inventory, §2). The owner reviews the text. `check.py` rejects placeholders. |
| RK-2 | Oversharing personal data (phone, address, documents, bystanders) | Medium | High | Privacy classification (§2.3). Phone removed from the public CV. The bystander in the portrait is blurred and EXIF is stripped. Automated phone-number check. |
| RK-3 | Copyright: music, NBA and anime clips | High | Medium | Official YouTube and Spotify embeds only, credited. Nothing is downloaded or re-hosted. |
| RK-4 | Free host limits or downtime (happened: the InfinityFree panel was unreachable at launch) | Medium | Medium | Small static release (< 1 MB). The repository is the backup and the build is reproducible, so the site moved to GitHub Pages in under an hour. GitHub Actions rebuilds and checks every push. |
| RK-5 | Kazakh text quality or missing glyphs | Medium | Medium | Fonts with Cyrillic Extended (Kazakh letters). Manual review. Check C-06 confirms Kazakh-specific letters are present. |
| RK-6 | Embeds blocked (network, ad blockers, CSP) | Medium | Low | Poster image and fallback links. The Spotify player is a plain iframe with an "Open in Spotify" link. |
| RK-7 | Deadline | Medium | High | Iterations with working releases at each checkpoint. |

**Exclusions (out of scope)**
- Login, accounts, a database or a server-side contact form. Authentication is optional, so there is no protected content. The contact form opens the visitor's own mail app.
- Analytics, cookies, paid services, a custom domain.
- **Achievements block** and **previous high-school name.** The brief lists both, but the owner explicitly decided not to publish them (2026-12-03). The site shows extracurricular activities instead. See §1.6 (checkpoint changes) and the limitations in `04_Demo.txt`.

## 1.3 Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | The root URL shows a language gateway (Қазақша / Русский / English) and remembers the visitor's last choice. | Must |
| FR-02 | Every section has a language switch that opens the same section in the other language (`/ru/#projects` → `/en/#projects`). | Must |
| FR-03 | The home section shows a greeting, name, role, focus, portrait and CV buttons (open in browser / download PDF). | Must |
| FR-04 | The education section shows university (KBTU), major, year, graduation year and city, plus extracurricular activities. | Must |
| FR-05 | The experience section shows roles on a 2026 timeline. Selecting a role shows its period, location, metrics, tasks and stack. | Must |
| FR-06 | The projects section shows three projects with screenshots. Each opens a detailed case with metrics, a gallery, the problem, what was built, results and a link to the repository. | Must |
| FR-07 | The courses section lists completed subjects with a description and where each was applied. | Must |
| FR-08 | The hobby sections show the favourite track (Spotify embed), basketball (10 years, faculty team, background video) and anime (three titles; selecting one switches the background clip). | Should |
| FR-09 | The finale shows future plans (three horizons) and contact options: email, GitHub, LinkedIn. | Must |
| FR-10 | The contact form validates name and message in the page language and then opens the visitor's mail app with the text filled in. | Must |
| FR-11 | A short privacy statement explains what is and is not published, what is stored in the browser and how embeds behave. | Must |
| FR-12 | A 404 page is shown in all three languages with links back to each language version. | Should |
| FR-13 | Navigation: section rail and counter on desktop, full-screen menu on mobile, keyboard slide navigation (↑ ↓ PageUp PageDown Home End), skip link. | Must |
| FR-14 | Background videos can be paused, and sound can be switched on by the visitor only. | Should |

## 1.4 Non-functional requirements

| ID | Category | Requirement | Measure |
|---|---|---|---|
| NFR-01 | Responsiveness | The layout works from 320 px phones to 1920 px desktops. | No horizontal scroll at 320 px. Checked at 320, 375, 768, 1440 px. |
| NFR-02 | Usability | Any required section is reachable in at most 2 actions from any page. The language switch keeps the current section. | Manual test with another person. Task success rate. |
| NFR-03 | Accessibility | Semantic HTML, one `<h1>` per page, labelled controls, `alt` on every image, visible focus, `prefers-reduced-motion` respected, touch targets ≥ 44 px. | Lighthouse accessibility ≥ 90. `check.py` B-06, B-10, B-11, B-12. |
| NFR-04 | Privacy | No phone, address, ID numbers, grades or documents. No cookies or analytics. Embeds load only when their section is reached, using YouTube's privacy-enhanced domain. | Checks C-03, B-16. Content inventory classification. |
| NFR-05 | Security | HTTPS only. Content-Security-Policy without inline script or style. `nosniff`, `X-Frame-Options`, Referrer-Policy and Permissions-Policy headers. No secrets in the repository. Input validated and encoded. | Security review §4.4. Headers checked on the deployed URL. Check B-19. |
| NFR-06 | Performance | Release < 5 MB, no file > 400 KB. Third-party iframes are created only near their section. Images in WebP with explicit size. | Checks B-17, B-18. Lighthouse performance on the deployed URL. |
| NFR-07 | Maintainability | Content only in `content/*.json` with identical structure across languages. Markup generated in one place. Python standard library only. Automated checks before every commit. | Check C-01. README and AGENTS.md. |
| NFR-08 | Compatibility and resilience | Current Chrome, Safari, Firefox and Edge, plus iOS Safari and Android Chrome. All text and links work without JavaScript. Failing embeds show fallbacks. | Browser matrix in tests. No-JS test. |

## 1.5 User stories and acceptance criteria

**US-01 — Choose a language.** As a Kazakh-speaking visitor, I want to read the site in Kazakh, so that I understand everything without translating.
- AC-01: Given I open the root URL for the first time, when I choose "Қазақша", then `/kk/` opens with `<html lang="kk">`, a Kazakh title, menu, buttons and meta description.
- AC-02: Given I chose Kazakh before, when I open the root URL again, then I am taken to `/kk/` automatically.

**US-02 — Switch language without losing my place.** As a grader comparing translations, I want to switch language in the middle of the page, so that I land on the same section.
- AC-03: Given I am on `/ru/#projects`, when I click "ENG" in the top bar, menu or footer, then `/en/#projects` opens at the projects section.

**US-03 — Understand who he is quickly.** As a recruiter, I want to see name, role, education and CV on the first screens, so that I can decide in under a minute.
- AC-04: Given I open any language version on a phone or desktop, when the page loads, then the first screen shows the name, the role "Software Engineer", the stack focus and the CV buttons without scrolling.
- AC-05: Given I press "Download PDF", then a PDF CV without a phone number is downloaded. Given I press "Open CV", then it opens in a new tab.

**US-04 — Check real work.** As a team lead, I want details and proof for each project, so that I can trust the claims.
- AC-06: Given I am on the projects section, when I activate "Open" on a project card, then a full-screen dialog opens with metrics, a screenshot gallery (previous/next), problem, solution, results and a link to the GitHub repository. Esc or "Close" closes it and returns focus to the button.
- AC-07: Given I am on the experience section, when I select a role bar on the timeline, then that role's panel (period, metrics, tasks, stack) is shown and the bar is marked as pressed.

**US-05 — Contact him safely.** As a visitor, I want to send a message without giving my data to a third party, so that I can write without signing up.
- AC-08: Given I submit the form with an empty or too-short name or message, then an error in the page language appears under the field, the field is marked `aria-invalid` and focus moves to it.
- AC-09: Given the form is valid, when I press "Open in email app", then my mail app opens with the subject and message filled in. Nothing is sent to any server.

**US-06 — Use it on my phone.** As a student on a phone, I want a layout that fits my screen, so that I can read without zooming.
- AC-10: Given a 320–430 px wide screen, then there is no horizontal scroll, the menu opens full-screen from the "Menu" button and closes with a link or Esc, and touch targets are at least 44 px.

**US-07 — Navigate without a mouse.** As a keyboard or screen-reader user, I want to reach everything with the keyboard, so that the site is usable for me.
- AC-11: Given I press Tab on page load, then a visible "Skip to content" link appears first, and every control has a visible focus outline and an accessible name.
- AC-12: Given focus is not in a form field, when I press ↓ or PageDown, then the page moves to the next section (long sections are scrolled through first).

**US-08 — See his interests without being ambushed by media.** As a visitor, I want hobby sections with media that respect my data and attention, so that nothing plays sound or tracks me unexpectedly.
- AC-13: Given I reach the basketball or anime section, then the background video plays muted. "Pause background video" stops it, and sound turns on only after I press "Turn sound on".
- AC-14: Given I select another anime title, then the background clip, Japanese caption and source credit change to that title.
- AC-15: Given the page has not reached a media section, then no YouTube or Spotify request has been made.

**US-09 — Recover from a wrong link.** As a visitor with a broken link, I want a helpful error page, so that I can find the site.
- AC-16: Given I open a non-existent URL on the deployed site, then the 404 page appears in my saved language with links to all three versions.

## 1.6 Backlog and iterations

Priority: Must / Should / Could (MoSCoW). Status as of 2026-12-03.

| # | Backlog item | Covers | Priority | Iteration | Status |
|---|---|---|---|---|---|
| B-01 | Generator, content model in JSON, three languages | FR-01, FR-02, NFR-07 | Must | 1 | Done |
| B-02 | Home with portrait and CV | FR-03 | Must | 1 | Done |
| B-03 | Education, courses | FR-04, FR-07 | Must | 1 | Done |
| B-04 | Experience and projects with details | FR-05, FR-06 | Must | 1 → 3 | Done (redesigned in iteration 3) |
| B-05 | Contact, mail form, privacy | FR-09–FR-11 | Must | 1 | Done |
| B-06 | Music, basketball, anime with embeds | FR-08, FR-14 | Should | 1 | Done |
| B-07 | 404 page, gateway | FR-01, FR-12 | Should | 1 | Done |
| B-08 | Automated checks (`tools/check.py`) | NFR-03–NFR-07 | Must | 1 | Done |
| B-09 | Colour portrait, Kazakh review, remove achievements and school | NFR-04, owner feedback | Must | 2 | Done |
| B-10 | Design upgrade: page tones, timeline, case dialogs, scoreboard, finale | FR-05, FR-06, FR-09, FR-13 | Should | 3 | Done |
| B-11 | Engineering documents, tests, traceability | Tasks 1–3, 6 | Must | 4 | Done |
| B-12 | Agentic code review and fixes | Task 7 | Must | 4 | Done |
| B-13 | Deploy over HTTPS, release tag | Task 8 | Must | 5 | Done (GitHub Pages instead of InfinityFree, DD-6) |
| B-14 | Manual test with another person | Task 6 | Must | 5 | Not done: owner decision (no tester available) |
| B-15 | Custom cursor, Open Graph image, self-hosted fonts | — | Could | — | Rejected by the owner (scope) |
| B-16 | Achievements block, previous school | Brief content list | — | — | Won't do: owner decision |

**Iteration 1 — prototype** (commit `87096cc`). Generator, nine sections plus plans, three languages, CV PDF, automated checks.
*Checkpoint review:* the hero name covered the face, project screenshots looked muddy, YouTube showed error 153, and the mobile surname overflowed. All were fixed inside the iteration.

**Iteration 2 — owner feedback** (commit `13405e5`). The owner asked for a colour photo, Kazakh polish, no achievements, no school name and the plans text kept as drafted.
*Changes:* the portrait was reprocessed in colour with the bystander still blurred. Twelve Kazakh wording fixes. The achievements and school fields were removed from content, generator and checks.

**Iteration 3 — design upgrade** (commit `95b6474`). The owner asked for "the most beautiful, designer-level site". The agent proposed four tiers, and the owner approved tiers 1–3 and rejected tier 4.
*Changes:* About rebuilt as an ID card, experience timeline, project case dialogs, scoreboard, page tones, keyboard navigation, own Kazakh ornament, and Plans merged into the contact finale. Nine sections instead of ten.

**Iteration 4 — quality** (commits `866d5e1`, `6ad7df5`). Documents, tests, agentic code review and fixes.

**Iteration 5 — launch** (commits `b6f7d80` … `a18c9c2`, tag `v1.0.0`). Planned: deploy to InfinityFree, test the public URL, manual test with another person, tag, reflection.
*Checkpoint review:* the InfinityFree control panel was unreachable, so the File Manager showed no `htdocs`. The owner chose to move to GitHub Pages. The site is served there from a sub-path (`/gatiyatullin_ibragim/`), which required base-path support in the generator, a CSP `<meta>` tag and a GitHub Actions workflow. Testing the live site found two problems that the local server could not show: the Spotify iFrame API needs `unsafe-eval` under the CSP (replaced by the plain embed), and the `mailto:` form action caused a mixed-content warning in Lighthouse (the form is now shown only with JS). The manual test with another person was skipped (owner decision).
