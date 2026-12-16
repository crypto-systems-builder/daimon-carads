#!/usr/bin/env python3
"""Patch the Daimon Media home page head for search listings. Idempotent.
Usage: python3 apply.py /path/to/webroot [backup_dir]
(expects index.html in the web root; copies the static files beside it)
Saves the old index.html in backup_dir before the first change. The backup is kept
outside the web root on purpose, so it is never served. Default: ~/backups/daimonmedia-home-20261216"""
import re, shutil, sys, os, json
root = sys.argv[1]
here = os.path.dirname(os.path.abspath(__file__))
idx = os.path.join(root, 'index.html')
h = open(idx, encoding='utf-8').read()
bakdir = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser('~/backups/daimonmedia-home-20261216')
if os.path.commonpath([os.path.abspath(bakdir), os.path.abspath(root)]) == os.path.abspath(root):
    sys.exit('backup_dir must be outside the web root')
os.makedirs(bakdir, exist_ok=True)
bak = os.path.join(bakdir, 'index.html')
if not os.path.exists(bak):
    shutil.copy2(idx, bak)
orig = h
TITLE = 'Daimon Media | AI Video Ads &amp; Marketing Automation'
DESC = 'Daimon Media in Utrecht builds AI video ads at scale, competitor ad intelligence and custom AI automation for agencies, media buyers and brands.'
ICONS = '''<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">'''
ld = [
 {"@context":"https://schema.org","@type":"WebSite","@id":"https://daimonmedia.com/#website","name":"Daimon Media","alternateName":["DaimonMedia","daimonmedia.com"],"url":"https://daimonmedia.com/","inLanguage":"en","publisher":{"@id":"https://daimonmedia.com/#org"}},
 {"@context":"https://schema.org","@type":"Organization","@id":"https://daimonmedia.com/#org","name":"Daimon Media","legalName":"Daimon Media","url":"https://daimonmedia.com/","logo":"https://daimonmedia.com/icon-512.png","image":"https://daimonmedia.com/og-image.png","description":DESC,"email":"jonathan@daimonmedia.com","founder":{"@type":"Person","name":"Jonathan Alberto"},"address":{"@type":"PostalAddress","addressLocality":"Utrecht","addressCountry":"NL"},"identifier":{"@type":"PropertyValue","propertyID":"KvK","value":"74019961"},"sameAs":["https://github.com/crypto-systems-builder"]}
]
HEAD_EXTRA = '''<link rel="canonical" href="https://daimonmedia.com/">
<meta property="og:site_name" content="Daimon Media">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="https://daimonmedia.com/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:title" content="%s">
<meta name="twitter:description" content="%s">
<meta name="twitter:image" content="https://daimonmedia.com/og-image.png">
<meta name="application-name" content="Daimon Media">
<meta name="apple-mobile-web-app-title" content="Daimon Media">
<!-- seo-head-20261216 -->
<script type="application/ld+json">%s</script>
''' % (TITLE, DESC, json.dumps(ld, ensure_ascii=False))
# 1 favicon: replace the inline data: icon
h = re.sub(r'<link rel="icon" href="data:image/svg\+xml,.*?</svg>">', ICONS, h, count=1, flags=re.S)
# 2 title + descriptions
h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % TITLE, h, count=1, flags=re.S)
h = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1)+DESC+m.group(2), h, count=1)
h = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1)+TITLE+m.group(2), h, count=1)
h = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1)+DESC+m.group(2), h, count=1)
h = h.replace('<meta property="og:url" content="https://daimonmedia.com">', '<meta property="og:url" content="https://daimonmedia.com/">')
# 3 canonical, og image, site name, JSON-LD
if 'seo-head-20261216' not in h:
    h = h.replace('</head>', HEAD_EXTRA + '</head>', 1)
# 4 footer: legal identity line
h = h.replace('© 2026 Daimon Media · daimonmedia.com', '© 2026 Daimon Media · KvK 74019961 · Utrecht, Netherlands')
if h != orig:
    open(idx, 'w', encoding='utf-8').write(h)
for f in ['favicon.ico','favicon.svg','favicon-48x48.png','favicon-96x96.png','icon-192.png','icon-512.png','apple-touch-icon.png','og-image.png','site.webmanifest','robots.txt','sitemap.xml']:
    src = os.path.join(here, f); dst = os.path.join(root, f)
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copy2(src, dst)
print('changed' if h != orig else 'no change', '| icon links:', h.count('rel="icon"'), '| ld:', h.count('application/ld+json'), '| canonical:', h.count('rel="canonical"'))
