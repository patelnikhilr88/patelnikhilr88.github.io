#!/usr/bin/env python3
"""Build the multi-page site for nikhilpatelai.com from the single-file index.html."""
import re, sys, os, json, shutil, html
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')
OUT = sys.argv[1]
BASE = 'https://nikhilpatelai.com'
s = open(SRC, encoding='utf-8').read()

head = s[:s.index('</head>')]
header = s[s.index('<header class="top">'):s.index('</header>') + len('</header>')]
main_open = '<main class="wrap" id="top">\n'
contact_start = s.index('  <section class="row" id="contact">')
contact = s[contact_start:s.index('</main>')]
tail = s[s.index('</main>'):]

starts = [m.start() for m in re.finditer(r'  <div class="view" id="', s)] + [contact_start]
views = {}
for a, b in zip(starts, starts[1:]):
    chunk = s[a:b].rstrip() + '\n'
    vid = re.match(r'  <div class="view" id="([^"]+)"', chunk).group(1)
    views[vid] = chunk.replace('<div class="view"', '<div class="view on"', 1)

ROUTES = {'home': '/', 'research': '/research/', 'publications': '/publications/', 'blog': '/blog/', 'cv': '/cv/'}
for vid in views:
    if vid.startswith('post-'):
        ROUTES[vid] = '/blog/' + vid[5:] + '/'
for a in ('imaging', 'workforce', 'business', 'healthcare', 'education-analytics'):
    ROUTES[a] = '/research/#' + a

def relink(t):
    def f(m):
        k = m.group(1)
        return 'href="%s"' % ROUTES[k] if k in ROUTES else m.group(0)
    return re.sub(r'href="#([a-z0-9-]+)"', f, t)

def text_of(fragment):
    return html.unescape(re.sub(r'<[^>]+>', '', fragment)).strip()

PERSON = {
 "@context": "https://schema.org", "@type": "Person", "name": "Nikhil Patel", "url": BASE + "/",
 "image": BASE + "/portrait.jpg", "jobTitle": "Senior Consultant",
 "description": "Machine learning researcher working on biomedical image classification, healthcare operations and workforce analytics.",
 "worksFor": {"@type": "Organization", "name": "Deloitte Consulting LLP"},
 "alumniOf": [{"@type": "CollegeOrUniversity", "name": "University of Dubuque"}, {"@type": "CollegeOrUniversity", "name": "University of Mumbai"}],
 "memberOf": {"@type": "Organization", "name": "IEEE"},
 "address": {"@type": "PostalAddress", "addressLocality": "Houston", "addressRegion": "TX", "addressCountry": "US"},
 "knowsAbout": ["Machine learning", "Deep learning", "Medical image classification", "Healthcare operations", "Workforce analytics", "Generative AI"],
 "sameAs": ["https://scholar.google.com/citations?user=C9FAtmgAAAAJ", "https://orcid.org/0000-0001-6221-3843", "https://github.com/patelnikhilr88"]
}
STUBS = '<div hidden><div id="chips"></div><select id="sort" aria-hidden="true"></select><ol id="pubs"></ol><p id="count"></p></div>\n'

def page(vid, path, title, desc, nav, extra_ld=None, noindex=False):
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(title), h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(desc, quote=True), h, count=1)
    url = BASE + path
    for f in ('logo.svg', 'favicon.png', 'apple-touch-icon.png'):
        h = h.replace('href="%s"' % f, 'href="/%s"' % f)
    h = h.replace('<link rel="canonical" href="https://nikhilpatelai.com/">', '<link rel="canonical" href="%s">' % url)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % html.escape(title, quote=True), h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % html.escape(desc, quote=True), h)
    h = h.replace('<meta property="og:url" content="https://nikhilpatelai.com/">', '<meta property="og:url" content="%s">' % url)
    if noindex:
        h += '<meta name="robots" content="noindex">\n'
    lds = [PERSON] if vid == 'home' else []
    if extra_ld:
        lds.append(extra_ld)
    for ld in lds:
        h += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'
    if vid == 'home':
        h += '<script>(function(){var r=%s,k=location.hash.slice(1);if(r[k]){location.replace(r[k])}})();</script>\n' % json.dumps({k: v for k, v in ROUTES.items() if k != 'home'})
    hd = relink(header).replace('data-nav="%s"' % nav, 'data-nav="%s" aria-current="page"' % nav)
    body = views[vid]
    if vid != 'home':
        body = re.sub(r'<h2 class="pagetitle">(.*?)</h2>', r'<h1 class="pagetitle">\1</h1>', body, count=1, flags=re.S)
    body = relink(body).replace('src="portrait.jpg"', 'src="/portrait.jpg"')
    t = tail.replace('window.addEventListener("hashchange",route);\n  route();', '')
    assert 'route();' not in t
    stubs = '' if vid == 'publications' else STUBS
    doc = h + '</head>\n<body>\n\n' + hd + '\n\n' + main_open + '\n' + body + '\n' + relink(contact) + stubs + t
    dest = os.path.join(OUT, path.strip('/'), 'index.html') if path != '/404' else os.path.join(OUT, '404.html')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf-8').write(doc)
    return url

urls = []
urls.append(page('home', '/', 'Nikhil Patel | Machine Learning Researcher and Senior Consultant',
    'Nikhil Patel is a machine learning researcher and Senior Consultant at Deloitte Consulting LLP in Houston. Research, publications and writing on AI for medical imaging, healthcare and the workplace.', 'home'))
urls.append(page('research', '/research/', 'Research | Nikhil Patel',
    "Nikhil Patel's research explained study by study: deep learning for medical imaging, workforce analytics, business AI and healthcare operations.", 'research'))
urls.append(page('publications', '/publications/', 'Publications | Nikhil Patel',
    'Publications by Nikhil Patel in IEEE, Springer and MDPI venues, with citation counts and DOI links.', 'publications'))
urls.append(page('blog', '/blog/', 'Blog | Nikhil Patel',
    'Articles by Nikhil Patel on building and evaluating machine learning models for medical imaging, healthcare operations and the workplace.', 'blog'))
urls.append(page('cv', '/cv/', 'CV | Nikhil Patel',
    'Experience, education, peer review and professional service of Nikhil Patel, Senior Consultant at Deloitte Consulting LLP and IEEE Senior Member.', 'cv'))
for vid, body in views.items():
    if not vid.startswith('post-'):
        continue
    title = text_of(re.search(r'<h2 class="pagetitle">(.*?)</h2>', body, flags=re.S).group(1))
    first = text_of(re.search(r'</figure>\s*<p>(.*?)</p>', body, flags=re.S).group(1))
    desc = first if len(first) <= 158 else first[:155].rsplit(' ', 1)[0] + '...'
    path = ROUTES[vid]
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": title, "datePublished": "2026-12-09",
          "author": {"@type": "Person", "name": "Nikhil Patel", "url": BASE + "/"}, "mainEntityOfPage": BASE + path}
    urls.append(page(vid, path, title + ' | Nikhil Patel', desc, 'blog', extra_ld=ld))
page('home', '/404', 'Page not found | Nikhil Patel', 'Page not found.', 'home', noindex=True)

for f in ('portrait.jpg', 'logo.svg', 'favicon.png', 'apple-touch-icon.png', 'google90076c12de90f923.html'):
    shutil.copy(os.path.join(os.path.dirname(SRC), f), os.path.join(OUT, f))
open(os.path.join(OUT, 'CNAME'), 'w').write('nikhilpatelai.com\n')
open(os.path.join(OUT, '.nojekyll'), 'w').write('')
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % BASE)
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>%s</loc><lastmod>2026-12-09</lastmod></url>\n' % u for u in urls) + '</urlset>\n'
open(os.path.join(OUT, 'sitemap.xml'), 'w').write(sm)
print('\n'.join(urls))
