# 6. Deployment (InfinityFree) and launch checklist

The owner does the account and upload steps. Credentials are never written to the repository or given to the agent.

Site: **https://gatiyatullinibragim.page.gd/** (InfinityFree, created by the owner on 2026-12-03).

Note: InfinityFree answers non-browser clients (curl, bots) with a JavaScript cookie challenge (`aes.js`, `?i=1`), so header checks are done in a browser (DevTools → Network), not with `curl -I`.

1. **Account and site.** Sign up at infinityfree.com → *Create account* → choose a free subdomain
   (e.g. `ibragim-gatiyatullin.infinityfreeapp.com`). Nothing is bought.
2. **SSL.** Control panel → *Free SSL Certificates* → issue a certificate for the subdomain and wait until it is active.
   The `.htaccess` HTTPS redirect and HSTS assume SSL is on.
3. **Base URL.** Put the final address into `content/site.json` → `"baseUrl": "https://<subdomain>"`.
   This adds canonical and hreflang links, absolute `og:image` and `sitemap.xml` (review R-13).
4. **Build and check.**
   `python3 tools/build.py && python3 tools/check.py` → must be 0 failed.
5. **Upload.** Control panel → *File Manager* → open `htdocs/` → delete the default `index2.html`
   → upload **the contents** of `dist/` (not the folder itself): `index.html`, `404.html`, `.htaccess`, `robots.txt`,
   `sitemap.xml`, `kk/`, `ru/`, `en/`, `assets/`. (FTP with FileZilla works too: host, user and password from the panel.)
   Make sure `.htaccess` is uploaded: hidden files may need to be shown first.
6. **Test the public URL** (tests T-19…T-22 in `04-testing.md`):
   - `http://` redirects to `https://`; `curl -I https://<subdomain>/en/` shows CSP, HSTS, nosniff, X-Frame-Options;
   - `/does-not-exist` shows the 404 page; all three languages open, Kazakh letters render;
   - no errors in the browser console (CSP); YouTube and Spotify play;
   - Lighthouse (mobile) accessibility ≥ 90; save the screenshots.
7. **Manual test** with another person (scenario in `04-testing.md` §4.4).
8. **Release.** Commit the final `baseUrl`, then `git tag -a v1.0.0 -m "Launch"` and push the tag.
   Record the URL, final commit SHA, launch date and screenshots in `04_Demo.txt` and the report.
9. **Hosting limits to note in the report:** daily hit limit, 10 MB per file, no SSH or server logs, possible
   suspension of inactive free accounts; backup = the Git repository + reproducible build.
