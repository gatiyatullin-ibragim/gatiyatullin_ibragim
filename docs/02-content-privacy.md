# 2. Content inventory, privacy and ethics

All visible text lives in `content/kk.json`, `content/ru.json` and `content/en.json`, which have an identical structure (check C-01). Language-neutral data lives in `content/site.json`: links, video ids, stack lists, image paths. The tables below list each content block once; the three language versions are the same block translated.

## 2.1 Text content by section

| Section | Content | kk | ru | en | Source of the facts | Owner |
|---|---|---|---|---|---|---|
| Meta | Page title, description, 404 text | ✓ | ✓ | ✓ | — | Ibragim Gatiyatullin |
| Home | Greeting, name, role "Software Engineer", focus (backend · Go · Python · highload), tagline, location Almaty | ✓ | ✓ | ✓ | CV; owner's message (name spelling in three languages) | Owner |
| Education | KBTU, BSc in Software Engineering, 3rd year, graduation 2028, Almaty; extracurricular: KBTU University Development Team, faculty basketball team; four numbers (1,000+ users, 3,000 RPS, 246 µs p95, 10 years) | ✓ | ✓ | ✓ | CV; `backend_for_highload` repository (load-test numbers); owner's message (KBTU 3rd year, basketball) | Owner |
| Experience | KBTU University Development Team: Software Engineer (Sep 2026 – present). Startup: Junior Go Developer and Python Backend Developer. Periods, metrics, tasks, stack. | ✓ | ✓ | ✓ | CV | Owner |
| Projects | Auto-Recruiter, Backend for High-Load, RAG Support Bot: summary, problem, what was built, results, metrics, stack, repository links | ✓ | ✓ | ✓ | Owner's GitHub repositories (README files, result tables) | Owner |
| Courses | OOP, Software Engineering, ADS, Golang, Backend for Highloaded Environments; description and where used | ✓ | ✓ | ✓ | Owner's message (list of subjects) | Owner |
| Music | $uicideboy$ — "Antarctica", short note about the artist | ✓ | ✓ | ✓ | Owner's message; public facts about the artist | Owner (text) |
| Basketball | 10 years, KBTU faculty team, favourite player Stephen Curry | ✓ | ✓ | ✓ | Owner's message | Owner |
| Anime | Hunter × Hunter, Solo Leveling, Naruto, with one-line notes | ✓ | ✓ | ✓ | Owner's message | Owner |
| Next / Contact | Three plan horizons, email, GitHub, LinkedIn, form labels and validation messages, privacy statement, Almaty clock label | ✓ | ✓ | ✓ | Owner's message ("plans as drafted"); CV (email, links) | Owner |
| Footer | Rights, media credits, keyboard hint | ✓ | ✓ | ✓ | — | Owner |

The Kazakh translation was produced by the agent and reviewed in two passes. The owner delegated that review to the agent. There were 12 wording fixes, including "маус." for June and the colour version of the photo description.

## 2.2 Media and external items

| Item | File / origin | Used in | Source and owner | License / permission | Notes |
|---|---|---|---|---|---|
| Portrait | `assets/img/portrait.{webp,jpg}` | Home, ID card | Owner's own photo, supplied by the owner | Owner consent (owner's request) | A bystander in the background was blurred with `tools/portrait.py`. EXIF and GPS metadata removed. The original stays outside the repository. |
| Project screenshots (6) | `assets/img/projects/*.webp` | Project cards, case galleries | Screenshots of the owner's own GitHub repositories and their result charts and tables | Owner's work | No tokens, emails or other people's names visible (checked). |
| CV | `assets/cv/Ibragim_Gatiyatullin_CV.pdf`, built from `tools/cv/cv.html` | Home buttons | Owner's CV | Owner | Phone number removed from the public version. |
| Favicon "I.G." | `assets/img/favicon.svg` | All pages | Made for this site | MIT (repository license) | — |
| Kazakh ornament "қошқар мүйіз" | Inline SVG generated in `tools/build.py` | Dividers, hero, ID card, footer | Drawn for this site, inspired by the traditional ram's-horn motif (public cultural heritage) | MIT | Not traced from any copyrighted pattern. |
| Fonts: Fira Sans Extra Condensed, Golos Text, JetBrains Mono | Google Fonts CSS | All pages | Mozilla / Carrois; Paratype; JetBrains | SIL Open Font License 1.1 | Credited in the footer. |
| "Antarctica" — $uicideboy$ | Spotify embed (`open.spotify.com`) | Music | G59 Records / Spotify | Official Spotify embed, not re-hosted | Credited in the footer. A 30-second preview plays without a Spotify login. |
| Stephen Curry threes compilation | YouTube `hUOfC2ilXak` (privacy-enhanced embed) | Basketball | Uploader channel MaxaMillion711; footage © NBA | Official YouTube embed, not re-hosted | Credited under the video. A fan compilation, so the embed may disappear if YouTube removes it, and a poster is shown then. |
| Hunter × Hunter clip | YouTube `33JhQyEI9Sg` | Anime | VIZ Media (official channel) | Official YouTube embed | Credited. |
| Solo Leveling clip | YouTube `IrHTT2IEKpE` | Anime | Crunchyroll (official channel) | Official YouTube embed | Credited. |
| Naruto, Kurama attack | YouTube `JAMyK-5WzDM` | Anime | Uploader "SageNaruto Uzumaki" (fan upload); © Studio Pierrot / Viz | YouTube embed of a fan upload | No official clip of this scene exists. Flagged as a fan upload in the credit line. Replace it if an official clip appears. |
| Video posters | `i.ytimg.com` thumbnails | Basketball, anime | YouTube | Part of YouTube's embed service | Loaded only near the section (lazy). |

## 2.3 Personal details: classification

| Detail | Class | Where / why |
|---|---|---|
| Full name (kk/ru/en spelling) | Public | Home, footer, title |
| Photo (colour) | Public | Home and ID card; owner asked for it |
| University, major, year, graduation year, city | Public | Education, ID card |
| Work roles, periods, team sizes, tasks | Public | Experience; from the CV |
| Project descriptions, metrics, repository links | Public | Projects; links point to the owner's public repositories |
| Email `gatiyatullinibragim@gmail.com` | Public | Contact; the same address as the CV. Chosen as the safe contact method (below). |
| GitHub, LinkedIn | Public | Contact |
| Hobbies (music, basketball, anime) | Public | Owner's choice |
| Phone number | **Omitted** | Removed from the public CV; automated checks C-03 and B-16 |
| Home address, ID / passport numbers | **Omitted** | Never collected |
| Grades, transcripts, certificates, documents | **Omitted** | Not published (brief rule) |
| Previous high-school name | **Omitted** | Owner decision |
| Achievements | **Omitted** | Owner decision ("I'll fill it in later", then decided against) |
| Names or faces of other people | **Omitted** | Bystander blurred. Team members are not named, only "a team of 8 developers". |
| Exact age, date of birth | **Omitted** | Not needed |
| Private notes, raw photo, transcripts of the AI session | **Private** | Kept outside the public repository (`.gitignore`, scratch directory) |

## 2.4 Privacy and ethics risk assessment

| Risk | What could go wrong | Assessment | Measures taken | Remaining risk |
|---|---|---|---|---|
| Oversharing | Phone, address, documents or a bystander's face leak through the CV, photo metadata or screenshots | Medium likelihood, high impact | Classification above. Phone removed from the CV. EXIF stripped. Bystander blurred. Screenshots reviewed. Automated phone check on every build. | Low |
| Copyright | Music and video re-hosted without rights | High likelihood if done naively | Only official embeds, nothing downloaded, every item credited. The fan upload is marked as such. | Low–medium: an embed may be removed by its uploader |
| False or inflated claims | AI writes impressive but untrue achievements or numbers | Medium | Every number traced to the CV or a repository (§2.1). Achievements block not published. Owner reviewed the content. `check.py` rejects placeholder text. | Low |
| AI-generated text bias | Generic "passionate developer" tone, Western-centric phrasing, inaccurate Kazakh | Medium | Short factual sentences, no superlatives, Kazakh reviewed separately. The owner's voice is kept (plans text unchanged). | Low |
| Third-party tracking | YouTube, Spotify, Google Fonts and the host (GitHub Pages) receive the visitor's IP address | Certain when those parts load | YouTube privacy-enhanced domain. Embeds created only when their section is reached. No own analytics or cookies. Disclosed in the privacy statement, including the GitHub Pages IP logging. | Medium for Google Fonts: they load on every page. Self-hosting was proposed and declined by the owner for this release. Candidate for v1.1. |
| Account security | Hosting, GitHub or email accounts compromised, site defaced | Low–medium | Owner's accounts with unique passwords and 2FA (recommended to the owner). No credentials in the repository (check B-19, `.gitignore`). Hosting and GitHub credentials never shared with the agent; the `gh` CLI was signed in by the owner. | Low |
| Spam to the published email | Address harvested by bots | Medium | Acceptable for a public CV address. The form only opens the visitor's mail app, so no server endpoint can be abused. | Low |
| Cultural sensitivity | Misuse of the Kazakh ornament | Low | A simple, respectful use of a widely used folk motif as a divider, drawn for this site | Low |

## 2.5 Safe contact method

The site shows one email address (the same as in the public CV), plus GitHub and LinkedIn. The form does **not** send data anywhere. It validates the input in the page language and then opens the visitor's own mail client with a `mailto:` link. Without JavaScript the form is hidden and the email address is used instead.

As a result:
- the site stores no personal data;
- there is no server endpoint to attack or spam;
- the visitor sees exactly what is sent and from which address.

The trade-off is that a visitor without a configured mail app cannot send from the form. The email address is shown in large type next to the form, so it can be copied.
