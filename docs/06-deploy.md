# 6. Deployment (GitHub Pages) and launch checklist

Site: **https://gatiyatullin-ibragim.github.io/gatiyatullin_ibragim/** — live since 2026-12-03.
Credentials are never written to the repository or given to the agent. The `gh` CLI on the owner's machine was already signed in by the owner.

## 6.1 Why GitHub Pages (hosting change)

The site was prepared for InfinityFree (the host suggested in the brief): the owner created the account and the subdomain
`gatiyatullinibragim.page.gd`. On launch day the InfinityFree control panel was unreachable ("Control Panel … unreachable"), so the
File Manager showed no `htdocs` and nothing could be uploaded. The owner chose to move to GitHub Pages (design decision DD-6).
The `.htaccess` file is still built, so the same `dist/` can be uploaded to InfinityFree or any Apache host later.

## 6.2 How it is deployed

1. **Base URL.** `content/site.json` → `"baseUrl": "https://gatiyatullin-ibragim.github.io/gatiyatullin_ibragim"`. The generator takes the path (`/gatiyatullin_ibragim`) and prefixes every
   root link in the HTML; canonical/hreflang links, absolute `og:image`, `sitemap.xml` and the `robots.txt` sitemap line come from the same value.
   For a local preview at a domain root: `BASE_URL= python3 tools/build.py`.
2. **Workflow.** `.github/workflows/pages.yml` runs on every push to `main`: checkout → Python 3.12 → `tools/build.py` → `tools/check.py`
   → upload `dist/` → deploy to Pages. A failing check stops the deployment.
3. **Pages enabled once** with source "GitHub Actions" (`gh api -X POST repos/gatiyatullin-ibragim/gatiyatullin_ibragim/pages -f build_type=workflow`).
4. **Release.** `git tag -a v1.0.0 -m "Launch"` on the final commit and `git push origin v1.0.0`.

## 6.3 Launch checks (tests T-18…T-22 in `04-testing.md`)

- `http://` redirects to `https://` (301); HSTS present.
- `/does-not-exist` → HTTP 404 with the custom page in the saved language.
- All three languages open, Kazakh letters render, the language switch keeps the section, the gateway remembers the language.
- No errors in the browser console (CSP), no 4xx resources; YouTube and Spotify load.
- Lighthouse (mobile, `/en/`): Performance 90, Accessibility 100, Best Practices 100, SEO 100.
- Screenshots: `docs/launch/` (gateway, kk desktop, en desktop, kk and ru mobile, 404).

## 6.4 Hosting limits (for the report)

- No custom HTTP headers: CSP and Referrer-Policy are sent as `<meta>`; `X-Frame-Options`, `nosniff` and `Permissions-Policy` are not sent.
- The site is served from a sub-path of `github.io`; a custom domain would cost money and is out of scope.
- GitHub may log visitor IP addresses; this is stated in the site's privacy text.
- Soft limits: 1 GB site size, 100 GB/month bandwidth, 10 builds/hour. The site is < 1 MB.
- Backup and recovery: the Git repository plus the reproducible build; the same `dist/` also runs on InfinityFree (upload to `htdocs/`).

## 6.5 Launch evidence (live site, 2026-12-03)

| Gateway (`/`) | Kazakh, desktop |
|---|---|
| ![Language gateway](launch/gateway.jpg) | ![Kazakh page, desktop](launch/kk-desktop.jpg) |

| English, desktop | 404 page |
|---|---|
| ![English page, desktop](launch/en-desktop.jpg) | ![404 page](launch/404.jpg) |

| Kazakh, mobile | Russian, mobile |
|---|---|
| ![Kazakh page, mobile](launch/kk-mobile.jpg) | ![Russian page, mobile](launch/ru-mobile.jpg) |
