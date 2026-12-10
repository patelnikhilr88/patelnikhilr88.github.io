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
 "image": BASE + "/nikhil-patel.jpg", "jobTitle": "Senior Consultant",
 "description": "Machine learning researcher working on biomedical image classification, healthcare operations and workforce analytics.",
 "worksFor": {"@type": "Organization", "name": "Deloitte Consulting LLP"},
 "alumniOf": [{"@type": "CollegeOrUniversity", "name": "University of Dubuque"}, {"@type": "CollegeOrUniversity", "name": "University of Mumbai"}],
 "memberOf": {"@type": "Organization", "name": "IEEE"},
 "address": {"@type": "PostalAddress", "addressLocality": "Houston", "addressRegion": "TX", "addressCountry": "US"},
 "knowsAbout": ["Machine learning", "Deep learning", "Medical image classification", "Healthcare operations", "Workforce analytics", "Generative AI"],
 "sameAs": ["https://scholar.google.com/citations?user=C9FAtmgAAAAJ", "https://orcid.org/0000-0001-6221-3843", "https://github.com/patelnikhilr88", "https://www.linkedin.com/in/nikhil-p-82760551/", "https://www.researchgate.net/profile/Nikhil-Patel-63"]
}
STUBS = '<div hidden><div id="chips"></div><select id="sort" aria-hidden="true"></select><ol id="pubs"></ol><p id="count"></p></div>\n'

def page(vid, path, title, desc, nav, extra_ld=None, noindex=False, extra_head=''):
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
    h += extra_head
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
    body = relink(body).replace('src="nikhil-patel.jpg"', 'src="/nikhil-patel.jpg"')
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
    'Publications by Nikhil Patel in IEEE, Springer and MDPI venues, with citation counts and DOI links.', 'publications', extra_head='<script>window.PUBPAGES=1</script>\n'))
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
# ---- one page per paper ----
THEME_NAMES = {'imaging': 'Medical imaging & vision', 'health': 'Healthcare operations', 'work': 'Workforce analytics', 'biz': 'Business AI', 'edu': 'Education analytics'}
THEME_ANCHOR = {'imaging': 'imaging', 'health': 'healthcare', 'work': 'workforce', 'biz': 'business', 'edu': 'education-analytics'}
FULL = {'N Patel': 'Nikhil Patel', 'S Trivedi': 'Sandeep Trivedi', 'N Faruqui': 'Nuruzzaman Faruqui', 'JM Chatterjee': 'Jyotir Moy Chatterjee', 'S Sivakumar': 'Shanmugasundaram Sivakumar'}
def slug(t):
    return '-'.join(re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-').split('-')[:8])
pubs = []
for m in re.finditer(r'^\{t:"(.*?)",a:"(.*?)",v:"(.*?)",y:(\d+),c:(\d+),k:"(\w+)"(?:,d:"(.*?)")?\},?$', s, flags=re.M):
    pubs.append(dict(zip('tavyckd', m.groups())))
assert len(pubs) == 20, len(pubs)
contribs = re.findall(r'<article class="contrib">.*?</article>', views['research'], flags=re.S)
def writeup(p):
    for c in contribs:
        where = text_of(re.search(r'<p class="where">(.*?)</p>', c, flags=re.S).group(1))
        if p['d'] and p['d'].lower() in where.lower():
            return c
        if not p['d'] and p['v'] in where:
            return c
    return None
n_w = 0
for p in pubs:
    sl = slug(p['t']); path = '/publications/' + sl + '/'
    names = [a.strip() for a in p['a'].split(',') if a.strip() != 'et al.']
    etal = 'et al.' in p['a']
    alist = ', '.join('<strong>Nikhil Patel</strong>' if a == 'N Patel' else html.escape(FULL.get(a, a)) for a in names) + (', et al.' if etal else '')
    doi = ('<a href="https://doi.org/%s">doi:%s</a>' % (p['d'], p['d'])) if p['d'] else ''
    cite = '%s (%s). %s. <em>%s</em>.%s' % (html.escape(p['a']), p['y'], html.escape(p['t']), html.escape(p['v']), (' https://doi.org/' + p['d']) if p['d'] else '')
    w = writeup(p)
    if w:
        n_w += 1
        w = re.sub(r'<p class="where">.*?</p>', '', w, count=1, flags=re.S)
        summary = '  <section class="row">\n    <h2>The study in plain language</h2>\n    <div>\n      <div class="contribs">' + w + '</div>\n      <p class="small" style="margin-top:14px">More studies in this area: <a href="/research/#%s">%s</a>.</p>\n    </div>\n  </section>\n' % (THEME_ANCHOR[p['k']], THEME_NAMES[p['k']])
    else:
        summary = '  <section class="row">\n    <h2>Related work</h2>\n    <div><p>This paper is part of my work on <a href="/research/#%s">%s</a>.</p></div>\n  </section>\n' % (THEME_ANCHOR[p['k']], THEME_NAMES[p['k']].lower())
    body = ('  <div class="view on" id="paper">\n  <div class="pagehead">\n    <p class="kicker">Publication · %s · %s</p>\n'
            '    <h2 class="pagetitle" style="font-size:clamp(26px,3.4vw,40px);line-height:1.2;max-width:28ch">%s</h2>\n    <p class="lede">%s</p>\n  </div>\n\n'
            '  <section class="row">\n    <h2>Publication details</h2>\n    <div>\n      <p><em>%s</em>, %s.%s</p>\n'
            '      <p>Cited <strong>%s</strong> times (Google Scholar, 10 December 2026).</p>\n'
            '      <p class="small" style="margin-top:14px"><strong>Cite as:</strong> %s</p>\n    </div>\n  </section>\n\n%s'
            '  <p style="margin:28px 0 0"><a href="/publications/">← All publications</a></p>\n  </div>\n') % (
            THEME_NAMES[p['k']].replace('&', '&amp;'), p['y'], html.escape(p['t']), alist, html.escape(p['v']), p['y'], (' ' + doi) if doi else '', p['c'], cite, summary)
    vid = 'paper-' + sl
    views[vid] = body
    ld = {"@context": "https://schema.org", "@type": "ScholarlyArticle", "headline": p['t'][:110], "name": p['t'],
          "author": [dict({"@type": "Person", "name": FULL.get(a, a)}, **({"url": BASE + "/"} if a == 'N Patel' else {})) for a in names],
          "datePublished": p['y'], "isPartOf": {"@type": "CreativeWork", "name": re.split(r' \d+\(|, \d| \d+, | vol\. ', p['v'])[0]},
          "url": BASE + path, "mainEntityOfPage": BASE + path}
    if p['d']:
        ld["sameAs"] = "https://doi.org/" + p['d']; ld["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": p['d']}
    eh = '<meta name="citation_title" content="%s">\n' % html.escape(p['t'], quote=True)
    eh += ''.join('<meta name="citation_author" content="%s">\n' % html.escape(FULL.get(a, a), quote=True) for a in names)
    eh += '<meta name="citation_publication_date" content="%s">\n' % p['y']
    if p['d']:
        eh += '<meta name="citation_doi" content="%s">\n' % p['d']
    d = '%s. %s. %s, %s.' % (p['t'], ', '.join(FULL.get(a, a) for a in names[:3]), p['v'], p['y'])
    d = d if len(d) <= 158 else d[:155].rsplit(' ', 1)[0] + '...'
    t = p['t'] if len(p['t']) <= 70 else p['t'][:67].rsplit(' ', 1)[0] + '...'
    urls.append(page(vid, path, t + ' | Nikhil Patel', d, 'publications', extra_ld=ld, extra_head=eh))
print('papers with write-up:', n_w, file=sys.stderr)

page('home', '/404', 'Page not found | Nikhil Patel', 'Page not found.', 'home', noindex=True)

for f in ('nikhil-patel.jpg', 'logo.svg', 'favicon.png', 'apple-touch-icon.png', 'google90076c12de90f923.html'):
    shutil.copy(os.path.join(os.path.dirname(SRC), f), os.path.join(OUT, f))
open(os.path.join(OUT, 'CNAME'), 'w').write('nikhilpatelai.com\n')
open(os.path.join(OUT, '.nojekyll'), 'w').write('')
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % BASE)
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>%s</loc><lastmod>2026-12-09</lastmod></url>\n' % u for u in urls) + '</urlset>\n'
open(os.path.join(OUT, 'sitemap.xml'), 'w').write(sm)
print('\n'.join(urls))
