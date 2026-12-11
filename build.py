"""Build the GitHub Pages copy of the site from the artifact source.

Usage: python3 build.py
Reads /home/claude/khalidi/index.html and writes index.html, fr/index.html, ar/index.html and
sitemap.xml, each page pre-rendered in its language so search engines read it without running scripts.
"""
import json, re, pathlib, subprocess, textwrap, datetime

ROOT = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path('/home/claude/khalidi/index.html')
URL = 'https://muathbasheer.com/'
TODAY = datetime.date.today().isoformat()
PATHS = {'en': '', 'fr': 'fr/', 'ar': 'ar/'}
# French stays on the site but out of search, so French-language Google shows the English page.
INDEXED = {'en': '', 'ar': 'ar/'}

META = {
    'en': dict(
        title='Muath E. Basheer · Behavioural Decision Science Researcher',
        desc='Muath E. Basheer (معاذ بشير), doctoral researcher at Université Paris-Panthéon-Assas '
             'and UCLouvain, studies supply chain contracts, bias and algorithms.',
        locale='en_GB', alt='Portrait of Muath E. Basheer'),
    'fr': dict(
        title='Muath E. Basheer · Chercheur en décision comportementale',
        desc='Muath E. Basheer (معاذ بشير), doctorant à l’Université Paris-Panthéon-Assas et à '
             'l’UCLouvain, étudie les contrats d’approvisionnement, les biais et les algorithmes.',
        locale='fr_FR', alt='Portrait de Muath E. Basheer'),
    'ar': dict(
        title='معاذ بشير · باحث في علم القرار السلوكي',
        desc='معاذ بشير (Muath E. Basheer) باحث دكتوراه في جامعة باريس بانتيون أساس وجامعة لوفان الكاثوليكية، '
             'يدرس عقود سلاسل الإمداد والتحيّز البشري والخوارزميات.',
        locale='ar_JO', alt='صورة معاذ بشير'),
}

PERSON_ID = URL + '#person'
person = {
    "@type": "Person", "@id": PERSON_ID,
    "name": "Muath E. Basheer",
    "givenName": "Muath", "familyName": "Basheer",
    "alternateName": ["معاذ بشير", "Muath Basheer", "M. E. Basheer"],
    "url": URL,
    "image": {"@type": "ImageObject", "url": URL + "img/muath-basheer.jpg", "width": 1100, "height": 1178},
    "description": META['en']['desc'],
    "jobTitle": "Doctoral researcher in behavioural decision science",
    "email": "mailto:Muath.Basheer@assas-universite.org",
    "knowsAbout": ["Behavioural decision science", "Behavioural operations management", "Supply chain contracting",
                   "Contract theory", "Game theory", "Human-AI interaction", "Algorithm aversion",
                   "Supply chain coordination", "Agri-food value chains in Jordan"],
    "affiliation": [
        {"@type": "CollegeOrUniversity", "name": "Université Paris-Panthéon-Assas", "url": "https://www.u-paris2.fr/"},
        {"@type": "CollegeOrUniversity", "name": "UCLouvain", "url": "https://uclouvain.be/"},
        {"@type": "CollegeOrUniversity", "name": "SKEMA Business School", "description": "Visiting PhD scholar"},
    ],
    "alumniOf": [
        {"@type": "CollegeOrUniversity", "name": "KU Leuven"},
        {"@type": "CollegeOrUniversity", "name": "UCLouvain"},
    ],
    "worksFor": {"@type": "Organization", "name": "ZooNexa", "url": "https://zoonexa.com",
                 "description": "Livestock and poultry technology for farms in the Middle East and North Africa",
                 "sameAs": "https://www.linkedin.com/company/zoonexa-mena"},
    "award": ["France Excellence PhD scholarship (2025)", "DAAD scholarship (2019)"],
    "nationality": {"@type": "Country", "name": "Jordan"},
    "knowsLanguage": ["ar", "en", "fr"],
    "identifier": {"@type": "PropertyValue", "propertyID": "ORCID", "value": "0000-0003-0266-1091"},
    "sameAs": [
        "https://orcid.org/0000-0003-0266-1091",
        "https://scholar.google.com/citations?user=m0qaM-4AAAAJ",
        "https://www.researchgate.net/profile/Muath-Basheer",
        "https://www.linkedin.com/in/muathbasheer",
        "https://github.com/MuathBasheerPhD",
    ],
}
works = [
    {"@type": "ScholarlyArticle", "@id": "https://doi.org/10.3390/admsci13020051",
     "headline": "Analysis of Warehouse Value-Added Services Using Pareto as a Quality Tool: "
                 "A Case Study of a Third-Party Logistics Service Provider",
     "author": [{"@type": "Person", "name": "Luay Jum’a"}, {"@id": PERSON_ID}],
     "datePublished": "2023", "isPartOf": {"@type": "Periodical", "name": "Administrative Sciences"},
     "sameAs": "https://www.mdpi.com/2076-3387/13/2/51", "isAccessibleForFree": True},
    {"@type": "ScholarlyArticle", "@id": "https://www.researchgate.net/publication/378103833",
     "headline": "Empirical Research on Supply Chain Coordination and Cooperation Mechanisms in Jordan’s "
                 "Olive Oil Industry: Insights from Small-Scale Farmers",
     "author": {"@id": PERSON_ID}, "datePublished": "2024", "pagination": "7-32",
     "isPartOf": {"@type": "Book", "name": "Proceedings of the 1st Jordanian Conference on Logistics in the "
                                           "Mashreq Region (JCLM1)", "isbn": "978-3-9826123-0-0"}},
]


def jsonld(lang):
    page_url = URL + PATHS[lang]
    graph = [
        {"@type": "ProfilePage", "@id": page_url + "#page", "url": page_url, "name": META[lang]['title'],
         "inLanguage": lang, "mainEntity": {"@id": PERSON_ID}, "dateModified": TODAY,
         "isPartOf": {"@id": URL + "#site"}},
        {"@type": "WebSite", "@id": URL + "#site", "name": "Muath E. Basheer", "url": URL,
         "inLanguage": ["en", "fr", "ar"], "publisher": {"@id": PERSON_ID}},
        person, *works,
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


csp = ("default-src 'self'; script-src 'self' 'unsafe-inline'; "
       "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src https://fonts.gstatic.com; img-src 'self' data:; media-src 'self'; "
       "connect-src 'self'; base-uri 'self'; form-action 'none'; object-src 'none'")


def alternates():
    out = [f'<link rel="alternate" hreflang="{l}" href="{URL}{p}">' for l, p in INDEXED.items()]
    out.append(f'<link rel="alternate" hreflang="x-default" href="{URL}">')
    return '\n'.join(out)


src = SRC.read_text()
lines = src.split('\n')
end = next(i for i, l in enumerate(lines) if l.rstrip().endswith('</style>'))
head0 = '\n'.join(l for l in lines[:end + 1] if 'claude:' not in l)
body0 = '\n'.join(lines[end + 1:])


def absolutise(s):
    """Site-absolute paths, so /fr/ and /ar/ load the same files."""
    return re.sub(r'(["\'])(img|writing)/', r'\1/\2/', s)


head0 = absolutise(head0).replace('<style>', '<style>\nimg{max-width:100%}[hidden]{display:none!important}', 1)
body0 = absolutise(body0).replace('/img/portrait_hero.jpg', '/img/muath-basheer.jpg')

# Language comes from the page URL; the switch moves to that language's URL.
STORED = "/*lang-boot*/"  # source always opens in English; the built pages take language from the URL
assert STORED in body0, 'language bootstrap changed in source'
body0 = body0.replace(STORED, "{const P=document.documentElement.dataset.page;if(T[P])L=P}")
CLICK = "b.onclick=()=>{L=b.dataset.l;try{localStorage.setItem('mb-lang',L)}catch(e){}render()}"
assert CLICK in body0, 'language switch changed in source'
body0 = body0.replace(CLICK, "b.onclick=()=>{location.href=({en:'/',fr:'/fr/',ar:'/ar/'})[b.dataset.l]+location.hash}")

js = textwrap.dedent('''
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+process.argv[2]);await p.waitForTimeout(1200);
const h=await p.evaluate(()=>'<!doctype html>\\n'+document.documentElement.outerHTML);
require('fs').writeFileSync(process.argv[2],h);await b.close()})();
''')
pathlib.Path('/tmp/prerender.js').write_text(js)

for lang, sub in PATHS.items():
    m = META[lang]
    page_url = URL + sub
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{m["desc"]}">', head0)
    head = head.replace('<title>Muath E. Basheer</title>', f'<title>{m["title"]}</title>')
    extra = f'''<link rel="preload" as="image" href="/img/muath-basheer.jpg" fetchpriority="high">
<link rel="canonical" href="{page_url}">
{alternates() if lang in INDEXED else ''}
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="author" content="Muath E. Basheer">
<meta name="robots" content="{'index, follow, max-image-preview:large' if lang in INDEXED else 'noindex, follow'}">
<meta property="og:site_name" content="Muath E. Basheer">
<meta property="og:title" content="{m["title"]}">
<meta property="og:description" content="{m["desc"]}">
<meta property="og:type" content="profile">
<meta property="profile:first_name" content="Muath">
<meta property="profile:last_name" content="Basheer">
<meta property="og:locale" content="{m["locale"]}">
<meta property="og:url" content="{page_url}">
<meta property="og:image" content="{URL}img/muath-basheer.jpg">
<meta property="og:image:width" content="1100">
<meta property="og:image:height" content="1178">
<meta property="og:image:alt" content="{m["alt"]}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{jsonld(lang)}</script>'''
    dirattr = ' dir="rtl"' if lang == 'ar' else ''
    doc = (f'<!doctype html>\n<html lang="{lang}"{dirattr} data-page="{lang}">\n<head>\n<meta charset="utf-8">\n'
           f'<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
           f'{head}\n{extra}\n</head>\n<body>\n{body0}\n</body>\n</html>\n')
    out = ROOT / sub / 'index.html'
    out.parent.mkdir(exist_ok=True)
    # file:// pre-render needs the absolute paths to resolve inside the site folder
    out.write_text(doc.replace('"/img/', f'"{ROOT}/img/'))
    subprocess.run(['node', '/tmp/prerender.js', str(out)], check=True)
    html = out.read_text().replace(f'{ROOT}/img/', '/img/')
    out.write_text(html)
    print(lang, out, len(html), 'chars; lang ok:', f'lang="{lang}"' in html[:300])

alt_xml = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{URL}{p}"/>' for l, p in INDEXED.items())
urls = ''.join(
    f'<url><loc>{URL}{p}</loc><lastmod>{TODAY}</lastmod>{alt_xml}'
    f'<image:image><image:loc>{URL}img/muath-basheer.jpg</image:loc></image:image></url>\n'
    for p in INDEXED.values())
for essay in sorted((ROOT / 'writing').glob('*.html')):
    urls += f'<url><loc>{URL}writing/{essay.name}</loc><lastmod>{TODAY}</lastmod></url>\n'
for essay in sorted((ROOT / 'writing' / 'ar').glob('*.html')):
    urls += f'<url><loc>{URL}writing/ar/{essay.name}</loc><lastmod>{TODAY}</lastmod></url>\n'
(ROOT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
    'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    + urls + '</urlset>\n')
print('sitemap ok')
