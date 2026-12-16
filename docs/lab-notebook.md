# Lab Notebook

Append-only log of non-trivial passes through the loop in `CLAUDE.md`. Newest at
the bottom. Read before starting related work. Failures belong here — they are the map.

## Entry template

```
### <date> — <short title>
CONSTRAINT   what limited output here, measured (Law 2)
HYPOTHESIS   If X, then Y — because Z
PREDICTION   written before the test
RESULT       what happened, including what didn't fit
CONCLUSION   kept / killed / revised
PROCEDURE    Do X, under condition C, to get Y — because Z
NEXT         the next question, and where the constraint moved
```

## Entries

### 2026-12-16 — daimonmedia.com Google listing (globe icon, domain as site name)
CONSTRAINT   Google result for "daimon media" showed a generic globe and "daimonmedia.com" as the
             site name. Measured on the live site: icon was an inline data: link, /favicon.ico 404,
             0 JSON-LD blocks, and every unknown path (robots.txt, sitemap.xml, /about) returned
             the home page with 200.
HYPOTHESIS   If the home page links a crawlable icon file and carries WebSite structured data with
             name "Daimon Media", then Google shows the D icon and the name, because Google's
             favicon doc requires a fetchable file URL and its site-name doc calls WebSite data the
             most important signal.
PREDICTION   (written 16 Dec before the change) D icon and "Daimon Media" site name within 1-3
             weeks of Google's recrawl. Falsified if still a globe after a confirmed recrawl.
RESULT       Site side applied 16 Dec 10:29 UTC with site-fixes/daimonmedia-home-seo/apply.py plus
             one nginx line (try_files ... =404). Verified from outside: / has new title, 1 JSON-LD
             (WebSite + Organization), canonical, 3 real icon links; favicon.ico, robots.txt,
             sitemap.xml, og-image.png, site.webmanifest all 200 with the right type; unknown paths
             404; /kit/, /carads/, /control/, /wedding/ unchanged. Google side: not yet known.
             Did not fit: apply.py left its index.html backup inside the public web root (removed
             by hand on the server); live nginx file in sites-enabled differs from sites-available.
CONCLUSION   Site-side cause confirmed and fixed; the Google outcome is open until recrawl.
             The "daimoon media" autocorrect is not addressed by this and cannot be from the site.
PROCEDURE    Run apply.py <webroot> on a static site whose favicon is inline or missing, to give
             search engines a fetchable icon and a site name, because they only read files and
             structured data, not inline data: icons. Write the backup outside the web root.
NEXT         Did Google pick it up? Check the live result for "daimon media" after Search Console
             indexing is requested. Constraint moved to: no outside proof of the company
             (ChatGPT answered "unverified" on 16 Dec).
