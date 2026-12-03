# AI-use record

Tool: **Claude Code** (Claude desktop app, Code tab) · Model: **Claude Opus 5.5** (`claude-opus-5-5`) · Agent with file, shell and browser tools.
No subscription was bought for this project.

| # | Date | Type | Prompt summary | Output used | Problems found | Changes made | Verification |
|---|---|---|---|---|---|---|---|
| 01 | 2026-12-03 | Planning | Full TSIS #01 brief pasted; asked the agent to confirm and restate the tasks | Task breakdown (8 tasks, 4 deliverables, deadline) | — | — | Compared with the brief by the owner |
| 02 | 2026-12-03 | Planning / design | Design wishes: non-template look, harmonious palette, 6 "slides" (hero, experience, projects, music, basketball, anime) | Design direction, list of missing required sections, copyright plan (official embeds only) | Wishes missed required content (education, courses, contact, privacy); anime/NBA clips are copyrighted | Added 4 sections; media via YouTube/Spotify embeds | Owner approved embeds |
| 03 | 2026-12-03 | Implementation | Photo, CV, name in 3 languages, GitHub link, courses, YouTube link — "build it" (exact text: `01-initial-prompt.md`) | First usable version: generator, content in 3 languages, CSS, JS, CV PDF, checks | See `02-first-output.md` | Fixes below | `tools/check.py`, browser at 1440×900 and 375×812 |
| 04 | 2026-12-03 | Refactoring / content | Owner: polish the Kazakh text myself, no achievements, keep plans, no school name, colour hero photo | Colour portrait via `tools/portrait.py`; achievements and school removed from content, generator and checks; 12 Kazakh wording fixes | Hero text stayed hidden when the tab was in the background (`requestAnimationFrame` paused) | Hero reveal switched to a timer | `tools/check.py` 78/78; browser 1440×900 |

Exchanges 05–06 (testing, debugging, refactoring, agentic review) are recorded as they happen.
