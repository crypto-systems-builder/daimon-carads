# daimonmedia.com home page: search listing fixes (16 Dec 2026)

Why: in Google the site showed a blank globe icon and "daimonmedia.com" as its name, and Google rewrote the search "daimon media" to "daimoon media" (another company).

Measured on 16 Dec 2026:
- The favicon was an inline `data:` SVG. Google needs a crawlable icon URL; `/favicon.ico` returned 404.
- `/robots.txt`, `/sitemap.xml` and any unknown path (`/about`, `/privacy`) returned the home page with status 200.
- No structured data, no canonical link, no `og:image`, no site name.
- No KvK number or place on the page.

What `apply.py <webroot>` does (safe to run twice, backs up `index.html` first):
- Real icon files and links (48 px ico, 96 px png, svg, apple touch icon, manifest).
- New title and description, canonical link, `og:site_name`, `og:image`.
- JSON-LD `WebSite` (name "Daimon Media") and `Organization` (KvK 74019961, Utrecht, founder).
- Footer line with KvK number and place.
- Copies `robots.txt` and `sitemap.xml` into the web root.

Still to do on the server (not in the script): make nginx answer 404 for paths that do not exist.
