#!/usr/bin/env python3
"""Generate the site's HTML pages into site/.

Content lives in data/projects.json (case studies) and in the page templates below
(home hero, About, Contact, nav, footer). Image sizes come from data/images.json,
which scripts/optimize_images.py writes. Never hand-edit site/*.html: rerun this.

  python3 scripts/build.py            # AVIF + WebP <picture> sources (production)
  python3 scripts/build.py --no-avif  # WebP only, .html links (claude.ai artifact preview)

Page URLs are clean (/contact, /nswp): files stay contact.html etc., GitHub Pages serves
contact.html at /contact, and links, canonical and og:url all use the bare form. Old
.html links still load and the HEAD script trims .html from the address bar.
The preview build keeps .html links because artifact hosting doesn't resolve bare paths.
"""
import argparse, datetime, hashlib, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
ap = argparse.ArgumentParser()
ap.add_argument("--no-avif", action="store_true", help="omit AVIF <source> tags")
ARGS = ap.parse_args()
AVIF = not ARGS.no_avif
CLEAN = not ARGS.no_avif   # clean URLs in production; .html links in the artifact preview
def url(file):
    """Link/canonical path for a page file: 'contact.html' -> 'contact' (or as-is in preview)."""
    return file[:-5] if CLEAN and file.endswith('.html') else file
IM = json.loads((ROOT / "data/images.json").read_text())
P = json.loads((ROOT / "data/projects.json").read_text())["projects"]
FAQ = json.loads((ROOT / "data/faq.json").read_text())["faq"]
QUOTES = json.loads((ROOT / "data/testimonials.json").read_text())["testimonials"]
PK = json.loads((ROOT / "data/packages.json").read_text())

def pic(name, alt, sizes, cls='', lazy=True, prio=False):
    """Responsive <picture> for an image in data/images.json."""
    d=IM[name]; ws=d['sizes']; big=ws[-1]
    h=round(d['h']*big/d['w'])
    ss=lambda ext: ', '.join(f'img/{name}-{w}.{ext} {w}w' for w in ws)
    attrs=f' class="{cls}"' if cls else ''
    extra=(' loading="lazy"' if lazy else '')+(' fetchpriority="high"' if prio else '')
    src=f'<source type="image/avif" srcset="{ss("avif")}" sizes="{sizes}">' if AVIF else ''
    return (f'<picture>{src}'
            f'<img{attrs} src="img/{name}-{big}.webp" srcset="{ss("webp")}" sizes="{sizes}" alt="{alt}" width="{big}" height="{h}" decoding="async"{extra}></picture>')

FULL='(max-width: 1440px) 100vw, 1440px'
HALF='(max-width: 699px) 100vw, (max-width: 1440px) 50vw, 720px'  # 2-column case grid
CARD='(max-width: 1002px) calc(100vw - 32px), 970px'

# Cache-busting: ?v=<content hash> changes whenever the file changes, so browsers never
# pair new HTML with a stale cached styles.css or main.js.
def ver(f): return hashlib.sha1((SITE/f).read_bytes()).hexdigest()[:8]
CSS_V, JS_V = ver('styles.css'), ver('main.js')
# Address-bar cleanup when someone lands on an old link: /index.html -> /, /contact.html -> /contact.
# Trailing slashes (/contact/) are redirected on the 404 page and by scripts/serve.py locally.
STRIP=("(function(){var p=location.pathname,c=p.replace(/\\/index\\.html$/,'/')"+(".replace(/\\.html$/,'')" if CLEAN else "")+
       ";if(c!==p)history.replaceState(null,'',c+location.search+location.hash)})()")
# Self-hosted Jost (site/fonts/, @font-face in styles.css), the Google Fonts geometric stand-in
# for Futura PT. The stack in styles.css prefers 'Futura PT' when a visitor has it. There is no
# Futura PT file and no Adobe Fonts kit in the repo; to serve the licensed webfont, add the kit
# <link> immediately before FONT_PRELOAD (the family name must be "Futura PT").
FONT_PRELOAD='<link rel="preload" href="fonts/jost.woff2" as="font" type="font/woff2" crossorigin>'
YEAR=datetime.date.today().year   # footer copyright; the Pages workflow rebuilds on every deploy and each 1 January
CALENDLY='https://calendly.com/madebyamarco/30min'
LINKEDIN='https://linkedin.com/in/amar-elkaz'
# Formspree form ID (the part after /f/ in https://formspree.io/f/<id>). While it's empty the
# contact form falls back to opening the visitor's mail app (mailto:), as before.
FORMSPREE_ID='xeakjrql'
# Cloudflare Web Analytics: production build only (the artifact preview can't load it).
CF_BEACON='<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "aae81e53485e4f93b0b35543e644a32a"}\'></script>' if CLEAN else ''
HEAD=f'''<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{FONT_PRELOAD}<link rel="stylesheet" href="styles.css?v={CSS_V}"><link rel="icon" href="favicon.ico" sizes="48x48"><link rel="icon" href="favicon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="apple-touch-icon.png"><meta name="theme-color" content="#232323"><script>document.documentElement.classList.add('js');{STRIP}</script>{CF_BEACON}'''
BOOK_CTA='Book a free 30-minute call'
# Wordmark (source/brand/logo.png, copied to site/logo.png): droplet-free "made by amar",
# white glyphs with a true alpha-0 background (1437×661). The nav link has no plate.
# The square favicon stays the "M" mark.
NAV=(f'<a class="skip" href="#main">Skip to content</a><nav class="nav" aria-label="Main">'
     f'<a class="nav__brand" href="./"><img class="nav__logo" src="logo.png" alt="MadeByAmar" width="1437" height="661"></a>'
     f'<button class="nav__toggle" type="button" aria-expanded="false" aria-controls="nav-menu">Menu</button>'
     f'<ul id="nav-menu"><li><a href="./#work">Work</a></li><li><a href="{url("marketing-packages.html")}">Packages</a></li>'
     f'<li><a href="./#about">About</a></li><li><a href="./#faq">FAQ</a></li>'
     f'<li><a class="nav__cta" href="{url("contact.html")}#book">{BOOK_CTA}</a></li></ul></nav>')
FOOT=f'''<footer class="footer"><div class="footer__inner"><p class="footer__big">Got a project?<br><a href="{url('contact.html')}">Let&#8217;s talk &rarr;</a></p><ul class="footer__links"><li><a href="./#about">About</a></li><li><a href="./#faq">FAQ</a></li><li><a href="mailto:hello@madebyamar.co">hello@madebyamar.co</a></li><li><a href="{LINKEDIN}" rel="noopener">LinkedIn</a></li><li><a href="https://instagram.com/madebyamar.co" rel="noopener">Instagram @madebyamar.co</a></li><li><a href="https://x.com/madebyamar" rel="noopener">X @madebyamar</a></li><li><a href="https://madebyamarco.myshopify.com/" rel="noopener">Shop prints</a></li></ul><p class="footer__small">&copy; {YEAR} Amar Elkaz &middot; MadeByAmar</p></div></footer>'''
TAIL=f'<script src="main.js?v={JS_V}" defer></script></body></html>\n'
def esc(s): return s.replace('&','&amp;')
def ctas(book=BOOK_CTA, start='Start a project'):
    """The two next steps offered everywhere: book a call, or write in."""
    return (f'<div class="ctas"><a class="btn" href="{url('contact.html')}#book">{book} &rarr;</a>'
            f'<a class="btn btn--ghost" href="{url('contact.html')}">{start}</a></div>')
def callsteps():
    """What happens on the free 30-minute call. Used on home and /contact."""
    steps=(
        ('Share your project or goals','Tell me what you are working on, who it is for, and what you want the work to do.'),
        ('Amar asks focused questions','I ask about audience, timeline, budget and what success looks like, so the scope is clear.'),
        ('Receive a written proposal with a fixed price','You get what is included, what is not, and one fixed price before any work starts.'),
    )
    items=''.join(f'<li><h3>{h}</h3><p>{b}</p></li>' for h,b in steps)
    return (f'<section class="callsteps" aria-labelledby="callsteps-title">'
            f'<div class="callsteps__head"><p class="badge">The first conversation</p>'
            f'<h2 id="callsteps-title" class="callsteps__title">What happens on the call</h2></div>'
            f'<ol class="callsteps__list">{items}</ol></section>')
# <title>, description and social (Open Graph / Twitter) tags for one page.
# Home is the full site name; every other page is "Page | Amar Elkaz".
SITE_URL='https://madebyamar.co/'
SITE_NAME='MadeByAmar | Brand Designer & Marketing Strategist, Alberta'
BRAND='MadeByAmar'   # the site name (WebSite JSON-LD on home + og:site_name); keep the two the same
# Keep descriptions under ~155 characters so Google doesn't cut them off mid-sentence.
HOME_DESC=('Brand designer and marketing strategist in Alberta. Campaigns, branding and monthly '
           'packages for nonprofits, arts organizations and local small businesses.')
OG_ALT='Amar Elkaz, brand designer and marketing strategist'
# Stable ids that tie the structured data on every page to one business and one person.
BIZ_ID=SITE_URL+'#business'; PERSON_ID=SITE_URL+'#amar'
def meta(title, desc, path='', image='og-home', alt=OG_ALT):
    a=lambda v: v.replace('&','&amp;').replace('"','&quot;')
    img=IM[image]; w=img['sizes'][-1]; h=round(img['h']*w/img['w'])
    ext='jpg' if image.startswith(('og-','card-')) else 'webp'   # share images ship a JPEG for LinkedIn
    return (f'<title>{esc(title)}</title><meta name="description" content="{a(desc)}">'
            f'<link rel="canonical" href="{SITE_URL}{path}">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="{BRAND}"><meta property="og:locale" content="en_CA">'
            f'<meta property="og:title" content="{a(title)}"><meta property="og:description" content="{a(desc)}">'
            f'<meta property="og:url" content="{SITE_URL}{path}">'
            f'<meta property="og:image" content="{SITE_URL}img/{image}-{w}.{ext}"><meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}"><meta property="og:image:alt" content="{a(alt)}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@madebyamar">'
            f'<meta name="twitter:title" content="{a(title)}"><meta name="twitter:description" content="{a(desc)}">'
            f'<meta name="twitter:image" content="{SITE_URL}img/{image}-{w}.{ext}"><meta name="twitter:image:alt" content="{a(alt)}">')
def ld(o): return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False).replace('</','<\\/')+'</script>'
def crumbs(*items): return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
    {"@type":"ListItem","position":i,"name":n,"item":u} for i,(n,u) in enumerate(items,1)]}
AB={"@type":"AdministrativeArea","name":"Alberta, Canada"}
def city(n): return {"@type":"City","name":n,"containedInPlace":AB}
def words(t): return ' '.join(f'<span class="w"><span>{esc(w)}</span></span>' for w in t.split())
CLIENT_P=[p for p in P if p['client']!='Personal work']   # numbered "Case study 01 / 03"; personal work is labelled as such
PERSONAL_P=[p for p in P if p['client']=='Personal work']
def casesum(p):
    s=p.get('summary')
    if not s: return ''
    rows=(('The brief',s['problem']),('My role',s['role']),('Deliverables',s['deliverables']),('Status',s['status']))
    body=''.join(f'<div class="casesum__item"><h2>{h}</h2><p>{esc(t)}</p></div>' for h,t in rows)
    return f'<section class="casesum" aria-label="Case study summary">{body}</section>'
for n,p in enumerate(P):
    personal=p['client']=='Personal work'
    chain=PERSONAL_P if personal else CLIENT_P
    idx=chain.index(p)
    nxt=chain[(idx+1)%len(chain)]; prv=chain[idx-1]
    names=p['sections']
    grid=p.get('layout')=='grid'   # "layout": "grid" in projects.json = 2-column grid
    imgs=[]
    for i,nm in enumerate(names,1):
        alt=esc(p['alts'][i-1]).replace('"','&quot;') if p.get('alts') else f'{esc(p["title"])}: {nm}'
        imgs.append('  '+pic(f"{p['slug']}-{i:02d}", alt, HALF if grid else FULL, 'reveal', lazy=i>(2 if grid else 1), prio=i==1))
    tags=''.join(f'<li>{esc(t)}</li>' for t in p['tags'])
    case_ld={"@context":"https://schema.org","@type":"CreativeWork","name":p["title"],"description":p["blurb"],
      "url":SITE_URL+url(p["file"]),"image":f"{SITE_URL}img/{p['card']}-{IM[p['card']]['sizes'][-1]}.jpg",
      "keywords":', '.join(p["tags"]),"inLanguage":"en-CA",
      "creator":{"@type":"Person","@id":PERSON_ID,"name":"Amar Elkaz","url":SITE_URL},
      **({"sourceOrganization":{"@type":"Organization","name":p["client"]}} if not personal else {})}
    # Titles lead with MadeByAmar and stay short enough for search results.
    ttl=(f'MadeByAmar | {p["title"]} poster work' if personal
         else f'MadeByAmar | {p["short"]} case study')
    og_alt=f'{p["title"]} {"poster work" if personal else "case study"} by Amar Elkaz'
    if personal:
        endcta=f'''<section class="endcta reveal" aria-labelledby="endcta-title">
  <h2 id="endcta-title" class="endcta__title">This is personal work, <span>not a client project.</span></h2>
  <p class="endcta__blurb">These posters are where I test collage, type and image before they reach client work. For campaign and brand projects, see the case studies.</p>
  <div class="ctas"><a class="btn" href="./#work">See client work &rarr;</a><a class="btn btn--ghost" href="{url('contact.html')}">Send a message</a></div>
</section>'''
        more=(f'<nav class="prevnext prevnext--solo" aria-label="More work">'
              f'<a class="next" href="./#work"><span>Client work</span>See the case studies &rarr;</a></nav>')
        sticky=''
    else:
        endcta=f'''<section class="endcta reveal" aria-labelledby="endcta-title">
  <h2 id="endcta-title" class="endcta__title">Have a project like this <span>in mind?</span></h2>
  <p class="endcta__blurb">Tell me what you&#8217;re working on, or book a free 30-minute call to talk it through.</p>
  {ctas()}
</section>'''
        more=(f'<nav class="prevnext" aria-label="More projects"><a class="next next--prev" href="{url(prv["file"])}"><span>Previous project</span>&larr; {esc(prv["short"])}</a>'
              f'<a class="next" href="{url(nxt["file"])}"><span>Next project</span>{esc(nxt["short"])} &rarr;</a></nav>')
        sticky=f'<a class="stickycta" href="{url("contact.html")}#book" aria-hidden="true" tabindex="-1">{BOOK_CTA} &rarr;</a>'
    html=f'''{HEAD}{meta(ttl, p["blurb"], url(p["file"]), p["card"], og_alt)}{ld(case_ld)}{ld(crumbs(("Home",SITE_URL),(p["title"],SITE_URL+url(p["file"]))))}</head><body class="page-case{" page-personal" if personal else ""}">
{NAV}
<section id="main" class="titlecard" aria-labelledby="tc-title">
  {pic("texture","",FULL,"titlecard__bg",lazy=False)}
  <div class="titlecard__inner">
    <p class="badge">{"Personal work" if personal else f"Case study {CLIENT_P.index(p)+1:02d} / {len(CLIENT_P):02d}"}</p>
    <h1 id="tc-title" class="titlecard__title">{words(p["title"])}</h1>
    <p class="titlecard__blurb anim" style="--d:.55s">{esc(p["blurb"])}</p>
    <dl class="data anim" style="--d:.7s"><dt>{"Type" if personal else "Client"}</dt><dd>{esc(p["client"])}</dd><dt>Year</dt><dd>{esc(p["year"])}</dd><dt>Scope</dt><dd>{' · '.join(esc(t) for t in p["tags"][:2])}</dd></dl>
    <ul class="tags anim" style="--d:.85s">{tags}</ul>
  </div>
  <a class="scrollcue anim" style="--d:1.1s" href="#work" aria-label="Scroll to the case study"><span></span></a>
</section>
{casesum(p)}
<main id="work" class="case{" case--grid" if grid else ""}" aria-label="{esc(p["title"])} {"poster work" if personal else "case study"}">
{chr(10).join(imgs)}
</main>
{endcta}
{sticky}
{more}
{FOOT}
{TAIL}'''
    (SITE / p['file']).write_text(html)
cards=[]
for n,p in enumerate(CLIENT_P):
    cards.append(f'''  <article class="project reveal">
    <header class="project__head"><h2 class="project__title">{esc(p["title"])}</h2><ul class="project__tags">{''.join(f"<li>{esc(t)}</li>" for t in p["tags"][:3])}</ul></header>
    <a class="card" href="{url(p['file'])}" aria-label="View {esc(p['title'])} case study">{pic(p['card'],"",CARD,lazy=n>0)}<span class="card__cta">View case study &rarr;</span></a>
  </article>''')
personal_cards=[]
for p in PERSONAL_P:
    personal_cards.append(f'''  <article class="personal__card reveal">
    <a class="card card--sm" href="{url(p['file'])}" aria-label="View {esc(p['title'])} personal work">{pic(p['card'],"",'(max-width: 699px) calc(100vw - 32px), 480px',lazy=True)}<span class="card__cta">View personal work &rarr;</span></a>
    <div class="personal__copy"><p class="badge">Personal work</p><h2 class="personal__title">{esc(p["title"])}</h2><p>{esc(p["blurb"])}</p><ul class="project__tags">{''.join(f"<li>{esc(t)}</li>" for t in p["tags"][:3])}</ul></div>
  </article>''')
# Client quotes (data/testimonials.json): the pull line large, then the rest of the quote
# (the pull sentence is taken out of the body so it isn't read twice).
def body(t): return [x for x in (q.replace(t['pull'],'',1).strip() for q in t['quote']) if x]
def who(t): return f'<cite class="quote__who"><b>{t["name"]}</b>' + (f'<span>{t["role"]}</span>' if t.get('role') else '') + '</cite>'
def pull_html(t):
    """Keep pull verbatim for body(); wrap only the listed key phrases in yellow."""
    s=t['pull']
    for h in t.get('highlights',[]):
        if h not in s: raise SystemExit(f'testimonials.json: highlight {h!r} is not in the pull quote')
        s=s.replace(h, f'<span class="quote__hl">{h}</span>', 1)
    return s
def more(t):
    b=''.join(f'<p>{x}</p>' for x in body(t))
    return f'<details class="quote__more"><summary>Read the full quote</summary>{b}</details>' if b else ''
quotes='\n'.join(f'''    <figure class="quote reveal"><blockquote><p class="quote__pull">&#8220;{pull_html(t)}&#8221;</p>{more(t)}</blockquote><figcaption>{who(t)}</figcaption></figure>''' for t in QUOTES)
# FAQ (data/faq.json): native <details> accordions, so it works without JS and with
# keyboard/screen readers. FAQPage JSON-LD mirrors the same text for search and AI answers.
# Page links in answers are written as "contact.html" and pass through url() like every other link.
import html as _html
def plain(t): return _html.unescape(re.sub(r'<[^>]+>','',t))
def links(t): return re.sub(r'href="([\w-]+\.html)', lambda m: f'href="{url(m.group(1))}', t)
def faq_body(q):
    ul=''.join(f'<li>{links(t)}</li>' for t in q.get('points',[]))
    return f'<p>{links(q["a"])}</p>'+(f'<ul>{ul}</ul>' if ul else '')
def faq_text(q): return ' '.join([plain(q['a'])]+[plain(t).rstrip('.')+'.' for t in q.get('points',[])])
faq_items='\n'.join(f'''    <details class="faq__item"><summary><span class="faq__q">{q["q"]}</span><span class="faq__icon" aria-hidden="true"></span></summary><div class="faq__a">{faq_body(q)}</div></details>''' for q in FAQ)
faq_ld=json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":plain(q["q"]),"acceptedAnswer":{"@type":"Answer","text":faq_text(q)}} for q in FAQ]},ensure_ascii=False).replace('</','<\\/')
# Who this is, for search engines and AI answers: one @graph that names the site (WebSite, which
# sets the site name Google shows), the business (ProfessionalService) and the person behind it.
# Other pages point back to these by @id (BIZ_ID, PERSON_ID). No street address: Amar works from
# Alberta without a public storefront, so the address is region + country and areaServed lists
# the cities served (keep it in step with the "Where" line on /marketing-packages).
BIZ_REF={"@type":"ProfessionalService","@id":BIZ_ID,"name":BRAND,"url":SITE_URL,"email":"hello@madebyamar.co",
  "address":{"@type":"PostalAddress","addressRegion":"AB","addressCountry":"CA"}}
PERSON_REF={"@type":"Person","@id":PERSON_ID,"name":"Amar Elkaz","url":SITE_URL}
AREA=[AB,city("Red Deer"),city("Calgary")]
biz_ld=json.dumps({"@context":"https://schema.org","@graph":[
  {"@type":"WebSite","@id":SITE_URL+"#website","name":BRAND,"alternateName":["Amar Elkaz","madebyamar.co"],
   "url":SITE_URL,"inLanguage":"en-CA","publisher":{"@id":BIZ_ID}},
  {**BIZ_REF,"image":f"{SITE_URL}img/og-home-1200.jpg","logo":f"{SITE_URL}favicon-192.png","priceRange":"$750–$5,000 CAD",
   "description":HOME_DESC,"areaServed":AREA,"founder":{"@id":PERSON_ID},
   "knowsAbout":["Brand strategy","Visual identity","Campaign strategy","Social content","Web pages",
                 "Paid ads","Analytics","Marketing retainers","Small business marketing","Nonprofit marketing"],
   "hasOfferCatalog":{"@type":"OfferCatalog","name":"Monthly marketing packages","url":SITE_URL+url('marketing-packages.html')},
   "sameAs":["https://instagram.com/madebyamar.co","https://x.com/madebyamar"]},
  {**PERSON_REF,"jobTitle":"Brand Designer and Marketing Strategist","image":f"{SITE_URL}img/about-portrait-1080.webp",
   "worksFor":{"@id":BIZ_ID},"homeLocation":{"@type":"City","name":"Red Deer","containedInPlace":AB},"sameAs":[LINKEDIN]}]},ensure_ascii=False).replace('</','<\\/')
home=f'''{HEAD}{meta(SITE_NAME, HOME_DESC)}<script type="application/ld+json">{faq_ld}</script><script type="application/ld+json">{biz_ld}</script></head><body class="page-home">
{NAV}
<header id="main" class="hero">
  {pic("home-hero","Portrait of Amar Elkaz",FULL,"hero__bg",lazy=False,prio=True)}
  <div class="hero__text">
    <h1 class="hero__name">{words("Amar Elkaz")}</h1>
    <p class="hero__role anim" style="--d:.6s">Brand Designer <b>&amp;</b> Marketing Strategist</p>
  </div>
</header>
<section class="pitch" aria-label="What I do">
  <p class="pitch__line anim" style="--d:.8s">I plan and design campaigns for nonprofits, arts organizations and local small businesses across Alberta, <span>from the strategy to every piece that ships.</span></p>
  <div class="anim" style="--d:.95s">{ctas().replace(f'href="{url("contact.html")}">Start a project', 'href="./#work">See the work')}</div>
</section>
<section class="offers" aria-labelledby="offers-title">
  <div class="offers__head">
    <p class="badge">Two ways to work together</p>
    <h2 id="offers-title" class="offers__title">Project work, or monthly marketing.</h2>
  </div>
  <div class="offers__grid">
    <article class="offer">
      <h3 class="offer__name">Project work</h3>
      <p class="offer__price">$750 to $5,000 <span>CAD</span></p>
      <p class="offer__lead">A fixed-price project with a written proposal before any work starts.</p>
      <ul class="offer__list">
        <li>Logo-only projects from $750</li>
        <li>Landing pages from $750</li>
        <li>Brand identity from $1,500</li>
        <li>Full branding and web packages up to $5,000</li>
      </ul>
      <a class="btn btn--ghost" href="{url('contact.html')}">Start a project</a>
    </article>
    <article class="offer">
      <h3 class="offer__name">Monthly marketing</h3>
      <p class="offer__price">From $750/month <span>CAD</span></p>
      <p class="offer__lead">Ongoing strategy, creative and social for nonprofits, arts organizations and local small businesses.</p>
      <ul class="offer__list">
        <li>Marketing Essentials, $750/month</li>
        <li>Marketing Partner, $1,500/month</li>
        <li>Marketing &amp; Growth Partner, $2,500/month</li>
      </ul>
      <a class="btn btn--ghost" href="{url('marketing-packages.html')}">See monthly packages</a>
    </article>
  </div>
</section>
{callsteps()}
<main>
<section id="work" class="work" aria-label="Selected work">
{chr(10).join(cards)}
</section>
<section class="personal" aria-labelledby="personal-title">
  <div class="personal__head">
    <p class="badge">Personal work</p>
    <h2 id="personal-title" class="personal__heading">Poster experiments, kept separate from client work.</h2>
  </div>
{chr(10).join(personal_cards)}
</section>
<section class="quotes" aria-labelledby="quotes-title">
  <div class="quotes__head reveal">
    <p class="badge">Kind words</p>
    <h2 id="quotes-title" class="quotes__title">From the people <span>I work with.</span></h2>
  </div>
  <div class="quotes__list">
{quotes}
  </div>
</section>
<section id="about" class="about" aria-labelledby="about-title">
  <div class="about__grid">
    {pic("about-portrait","Amar Elkaz","(max-width: 760px) min(420px, calc(100vw - 32px)), 460px","about__photo reveal")}
    <div class="about__copy reveal">
      <p class="badge">Strategist + creative</p>
      <h2 id="about-title" class="about__title">I start with the strategy, <span>then make the work people remember.</span></h2>
      <p>I&#8217;m Amar Elkaz, a brand designer and marketing strategist based in Red Deer, Alberta. I work with nonprofits, arts organizations and local small businesses across Alberta to turn a goal into a campaign people actually notice: the plan, the visual system and every piece that ships.</p>
      <p>Most of my projects start with a hard question (who is this for, and why would they care?) and end with a complete kit: social content, landing pages, booking flows, and the campaign creative that ships with them.</p>
      <p>Need ongoing support rather than a one-off project? I also work with nonprofits, arts organizations and local small businesses on a <a class="about__link" href="{url('marketing-packages.html')}">monthly marketing retainer</a>, from $750 a month.</p>
      <div class="history">
        <p class="badge">Work history</p>
        <ul>
          <li><strong>Homegrown Arts &amp; Media Collective</strong> Marketing Coordinator, 2026</li>
          <li><strong>Trail Appliances</strong> Digital Marketing Assistant, 2021&#8211;2023. Weekly Google Analytics reporting, with a verified 5% click-through-rate lift.</li>
          <li><strong>Family Services of Central Alberta</strong> Marketing Assistant, 2021</li>
        </ul>
      </div>
      <a class="btn" href="{url('contact.html')}">Start a project &rarr;</a>
    </div>
  </div>
  <ul class="services reveal" aria-label="Services">
    <li>Brand strategy and visual identity</li><li>Campaign strategy and creative</li><li>Social content and web pages</li><li>Paid ads and analytics</li>
  </ul>
  <p class="services__note reveal">Print, merch and motion are available as add-ons when a project needs them.</p>
</section>
<section id="faq" class="faq" aria-labelledby="faq-title">
  <div class="faq__head reveal">
    <p class="badge">Good questions</p>
    <h2 id="faq-title" class="faq__title">Questions clients ask <span>before we start.</span></h2>
    <p class="faq__blurb">Cost, timing, revisions and what you get. Don&#8217;t see yours?</p>
    <a class="btn" href="{url('contact.html')}">Send a message &rarr;</a>
  </div>
  <div class="faq__list reveal">
{faq_items}
  </div>
</section>
</main>
<a class="stickycta" href="{url('contact.html')}#book" aria-hidden="true" tabindex="-1">{BOOK_CTA} &rarr;</a>
{FOOT}
{TAIL}'''
(SITE / 'index.html').write_text(home)

FORMSPREE=f'https://formspree.io/f/{FORMSPREE_ID}' if FORMSPREE_ID else ''
form_attrs=(f'action="{FORMSPREE}" method="post" data-thanks="{url("thanks.html")}"' if FORMSPREE
            else 'action="mailto:hello@madebyamar.co" method="post" enctype="text/plain"')
cq=next((t for t in QUOTES if t.get('contact')), None)
contact_quote=(f'''      <figure class="cquote anim" style="--d:.9s"><blockquote>&#8220;{pull_html(cq)}&#8221;</blockquote><figcaption>{who(cq)}</figcaption></figure>''' if cq else '')
contact=f'''{HEAD}{meta('MadeByAmar | Contact', "Start a project with Amar Elkaz, a freelance brand designer and marketing strategist in Alberta, or book a free 30-minute call.", url('contact.html'))}</head><body class="page-contact">
{NAV}
<main id="main" class="contact">
  {pic("texture","",FULL,"titlecard__bg",lazy=False)}
  <div class="contact__grid">
    <div class="contact__intro">
      <p class="badge">Let&#8217;s talk</p>
      <h1 class="titlecard__title">{words("Start a project")}</h1>
      <p class="titlecard__blurb anim" style="--d:.5s">Tell me what you&#8217;re working on. I usually reply within two business days.</p>
      <p class="anim" style="--d:.6s"><a class="btn btn--ghost contact__book" href="#book">Rather talk? Book a free 30-minute call &darr;</a></p>
      <p class="contact__direct anim" style="--d:.7s">Prefer email? <a href="mailto:hello@madebyamar.co">hello@madebyamar.co</a></p>
      <p class="contact__direct anim" style="--d:.8s">Questions first? <a href="./#faq">Read the FAQ &rarr;</a></p>
{contact_quote}
    </div>
    <form class="form anim" style="--d:.4s" id="contact-form" {form_attrs} novalidate>
      <p class="form__note"><span class="req" aria-hidden="true">*</span> Required. Everything else is optional.</p>
      <input type="hidden" name="_subject" value="New project inquiry (madebyamar.co)">
      <div class="hp" aria-hidden="true"><label for="f-hp">Leave this empty</label><input id="f-hp" name="_gotcha" tabindex="-1" autocomplete="off"></div>
      <div class="field"><label for="f-name">Name <span class="req" aria-hidden="true">*</span></label><input id="f-name" name="name" autocomplete="name" required aria-required="true"></div>
      <div class="field"><label for="f-email">Email <span class="req" aria-hidden="true">*</span></label><input id="f-email" name="email" type="email" autocomplete="email" required aria-required="true"></div>
      <div class="field"><label for="f-org">Organization <span>(optional)</span></label><input id="f-org" name="organization" autocomplete="organization"></div>
      <fieldset class="field"><legend>What do you need?</legend><div class="chips">
        <label><input type="checkbox" name="needs" value="Campaign strategy"><span>Campaign strategy</span></label>
        <label><input type="checkbox" name="needs" value="Brand / design system"><span>Brand / design system</span></label>
        <label><input type="checkbox" name="needs" value="Social content"><span>Social content</span></label>
        <label><input type="checkbox" name="needs" value="Website / landing page"><span>Website / landing page</span></label>
        <label><input type="checkbox" name="needs" value="Print"><span>Print</span></label>
        <label><input type="checkbox" name="needs" value="Motion"><span>Motion</span></label>
        <label><input type="checkbox" name="needs" value="Monthly marketing support"><span>Monthly marketing support</span></label>
        <label class="chips__job"><input type="checkbox" name="needs" value="Job or hiring inquiry"><span>Job or hiring inquiry</span></label>
      </div></fieldset>
      <div class="field2">
        <div class="field"><label for="f-budget">Budget <span>(CAD)</span></label><select id="f-budget" name="budget"><option value="">Choose a range</option><option>Under $1,500</option><option>$1,500&#8211;$3,000</option><option>$3,000&#8211;$5,000</option><option>$5,000+</option><option>Not sure yet</option></select></div>
        <div class="field"><label for="f-when">Timeline</label><select id="f-when" name="timeline"><option value="">Choose one</option><option>As soon as possible</option><option>In 1&#8211;3 months</option><option>In 3+ months</option><option>Just exploring</option></select></div>
      </div>
      <div class="field"><label for="f-package">Monthly package <span>(optional)</span></label><select id="f-package" name="package"><option value="">Not a monthly package</option>{''.join(f'<option value="{esc(t["name"])}" data-key="{t["key"]}">{esc(t["name"])} (${t["price"]:,}/month)</option>' for t in PK["tiers"])}<option value="Not sure which package" data-key="unsure">Not sure which package yet</option></select></div>
      <div class="field"><label for="f-msg">Tell me about the project <span class="req" aria-hidden="true">*</span></label><textarea id="f-msg" name="message" rows="6" required aria-required="true"></textarea></div>
      <button class="btn" type="submit">Send a message &rarr;</button>
      <p class="form__status" id="form-status" role="status" aria-live="polite"></p>
    </form>
  </div>
  {callsteps()}
  <section class="book" id="book" aria-labelledby="book-title">
    <div class="book__head reveal">
      <p class="eyebrow">Or skip the email</p>
      <h2 class="book__title" id="book-title">Book a free 30&#8209;minute call</h2>
      <p class="book__blurb">Free, no obligation. Calls run Monday to Friday: pick a time that works for you and we&#8217;ll talk through your project, goals and timeline.</p>
      <p class="book__pkg" id="pkg-banner" hidden></p>
    </div>
    <div class="book__frame" data-booked="{url('booked.html')}" data-calendly="{CALENDLY}?hide_gdpr_banner=1&amp;hide_event_type_details=1&amp;background_color=232323&amp;text_color=ffffff&amp;primary_color=5700ff">
      <p class="book__fallback"><span class="book__spinner" aria-hidden="true"></span>Loading the booking calendar. If it doesn&#8217;t appear, <a href="{CALENDLY}" target="_blank" rel="noopener">open it on Calendly &rarr;</a></p>
    </div>
  </section>
</main>
{FOOT}
{TAIL}'''
(SITE / 'contact.html').write_text(contact)

# Monthly marketing packages (/marketing-packages). Content: data/packages.json.
def money(n): return f'${n:,}'
def tier(t):
    feat=t.get('featured')
    facts=''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k,v in t['facts'])
    inc=''.join(f'<li>{esc(x)}</li>' for x in t['includes'])
    page,rest=re.match(r'([\w-]+)(.*)',t['href']).groups()   # "contact?package=x" -> url('contact.html') + "?package=x"
    href=url(page+'.html')+rest.replace('&','&amp;')
    tid=f'tier-{t["key"]}'
    return f'''    <article class="tier{" tier--featured" if feat else ""} reveal" aria-labelledby="{tid}">
      {'<p class="tier__flag">Recommended</p>' if feat else ''}<h3 id="{tid}" class="tier__name">{esc(t["name"])}</h3>
      <p class="tier__price"><b>{money(t["price"])}</b><span>CAD / month</span></p>
      <p class="tier__for">{esc(t["for"])}</p>
      <a class="btn{"" if feat else " btn--ghost"} tier__cta" href="{href}">{t["cta"]} &rarr;</a>
      <dl class="tier__facts">{facts}</dl>
      <p class="tier__inc-label">What&#8217;s included</p>
      <ul class="tier__inc">{inc}</ul>
    </article>'''
tiers='\n'.join(tier(t) for t in PK['tiers'])
value='\n'.join(f'    <li><h3>{esc(h)}</h3><p>{esc(b)}</p></li>' for h,b in PK['value'])
flex=''.join(f'<li>{esc(x)}</li>' for x in PK['flex'])
addons='\n'.join(f'      <tr><th scope="row">{esc(a)}</th><td>{b}</td></tr>' for a,b in PK['addons'])
BYSLUG={p['slug']:p for p in P}
pk_work='\n'.join(f'''    <li class="pkwork__item reveal"><a class="card" href="{url(BYSLUG[w['slug']]['file'])}" aria-label="View {esc(BYSLUG[w['slug']]['title'])} case study">{pic(BYSLUG[w['slug']]['card'],"",'(max-width: 699px) calc(100vw - 32px), 560px')}</a>
      <h3 class="pkwork__title"><a href="{url(BYSLUG[w['slug']]['file'])}">{esc(BYSLUG[w['slug']]['title'])}</a></h3>
      <p class="pkwork__blurb">{esc(BYSLUG[w['slug']]['blurb'])}</p>
      <ul class="tags" aria-label="Shows">{''.join(f'<li>{esc(x)}</li>' for x in w['shows'])}</ul></li>''' for w in PK['work'])
pk_faq='\n'.join(f'''    <details class="faq__item"><summary><span class="faq__q">{q["q"]}</span><span class="faq__icon" aria-hidden="true"></span></summary><div class="faq__a">{faq_body(q)}</div></details>''' for q in PK['faq'])
PK_URL=url('marketing-packages.html')
pk_faq_ld={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":plain(q["q"]),"acceptedAnswer":{"@type":"Answer","text":faq_text(q)}} for q in PK['faq']]}
provider={**BIZ_REF,"founder":PERSON_REF}
pk_service_ld={"@context":"https://schema.org","@type":"Service","name":"Monthly marketing packages for nonprofits, arts organizations and local small businesses",
  "serviceType":"Marketing retainer","url":f"{SITE_URL}{PK_URL}","provider":provider,
  "description":"Monthly marketing retainers for nonprofits, arts organizations and local small businesses across Alberta: strategy, creative design, social media management and ongoing digital marketing support.",
  "areaServed":AREA,
  "hasOfferCatalog":{"@type":"OfferCatalog","name":"Monthly marketing packages","itemListElement":[
    {"@type":"Offer","name":t["name"],"description":plain(t["for"]),"price":str(t["price"]),"priceCurrency":"CAD","url":f"{SITE_URL}{PK_URL}#tier-{t['key']}",
     "priceSpecification":{"@type":"UnitPriceSpecification","price":str(t["price"]),"priceCurrency":"CAD","unitCode":"MON","unitText":"month","valueAddedTaxIncluded":False}}
    for t in PK['tiers']]}}
pk_crumbs=crumbs(("Home",SITE_URL),("Marketing packages",f"{SITE_URL}{PK_URL}"))
PK_DESC=('Monthly marketing from $750 CAD for Alberta nonprofits, arts organizations and local small businesses. '
         'Strategy, creative and social media.')
book=f"{url('contact.html')}#book"
# Short quotes next to the prices: the pull line + who said it (full quotes are on home).
pk_quotes='\n'.join(f'''    <figure class="quote quote--short reveal"><blockquote><p class="quote__pull">&#8220;{pull_html(t)}&#8221;</p></blockquote><figcaption>{who(t)}</figcaption></figure>''' for t in QUOTES)
nextsteps='\n'.join(f'    <li><h3>{esc(h)}</h3><p>{esc(b)}</p></li>' for h,b in PK['next'])
packages=f'''{HEAD}{meta('MadeByAmar | Marketing packages in Alberta', PK_DESC, PK_URL)}{ld(pk_service_ld)}{ld(pk_faq_ld)}{ld(pk_crumbs)}</head><body class="page-packages">
{NAV}
<header id="main" class="titlecard pkhero" aria-labelledby="pk-title">
  {pic("texture","",FULL,"titlecard__bg",lazy=False)}
  <div class="titlecard__inner">
    <p class="badge">Monthly marketing for nonprofits, arts organizations and local small businesses in Alberta</p>
    <h1 id="pk-title" class="pkhero__title">{words("I run your marketing every month,")} <span class="pkhero__em">{words("for one fixed price.")}</span></h1>
    <p class="titlecard__blurb anim" style="--d:.55s">I plan, design and post your social media, make short videos and keep your marketing on track, so you can get back to the work of your organization or business. You work with me directly. Packages start at $750 a month. Nonprofits and arts organizations can also ask about a custom monthly retainer.</p>
    <div class="ctas pkhero__ctas anim" style="--d:.7s"><a class="btn" href="{book}">{BOOK_CTA} &rarr;</a><a class="btn btn--ghost" href="#packages">See the packages</a></div>
  </div>
</header>
<main class="pk">
<section id="packages" class="pksec pkprices" aria-labelledby="packages-title">
  <div class="pksec__head reveal">
    <h2 id="packages-title" class="pksec__title">Pick the package that fits <span>your organization.</span></h2>
    <p class="pksec__lead">Each package is one fixed price a month, for nonprofits, arts organizations and local small businesses. Marketing Partner is the package I recommend, because it covers strategy, creative and ongoing support in one plan.</p>
  </div>
  <div class="tiers">
{tiers}
  </div>
  <ul class="pkprices__notes reveal">
    <li>All prices are in Canadian dollars, before applicable taxes.</li>
    <li>Advertising spend is separate.</li>
    <li>One-time onboarding fee of $500. First term is three months, then month to month.</li>
    <li>Nonprofit or arts organization? I also offer a custom monthly retainer at a nonprofit rate. <a href="{url('contact.html')}">Ask me about it</a>.</li>
  </ul>
  <div class="pkquotes" aria-label="What clients and colleagues say">
{pk_quotes}
  </div>
  <div id="flexible" class="pkflex__grid pkflex">
    <div class="pksec__head reveal">
      <h3 class="pksec__sub">What a flexible deliverable can be</h3>
      <p class="pksec__lead">Marketing Partner includes one flexible deliverable a month, and Marketing &amp; Growth Partner includes two. When your priorities change, you choose what it goes to.</p>
    </div>
    <div class="pkflex__list reveal">
      <p class="pkflex__label">Each month, choose from:</p>
      <ul class="pkflex__items">{flex}</ul>
      <p class="pkflex__note">Each flexible deliverable covers about two hours of production. I quote larger projects separately.</p>
    </div>
  </div>
</section>
<section class="pksec pkvalue" aria-labelledby="value-title">
  <div class="pksec__head reveal">
    <h2 id="value-title" class="pksec__title">A marketing partner costs less than <span>a marketing hire.</span></h2>
    <p class="pksec__lead">A full-time hire costs a salary, benefits and training. A new freelancer for every task costs your time. I work with nonprofits, arts organizations and local small businesses, including shops, trades, clinics and independent stores, in Red Deer, Calgary and across Alberta.</p>
  </div>
  <ul class="pkgrid pkgrid--3 reveal">
{value}
  </ul>
</section>
<section class="pksec" aria-labelledby="pkwork-title">
  <div class="pksec__head reveal">
    <h2 id="pkwork-title" class="pksec__title">Work I&#8217;ve made <span>for clients.</span></h2>
    <p class="pksec__lead">The same strategy and creative skills go into every monthly package.</p>
  </div>
  <ul class="pkwork">
{pk_work}
  </ul>
</section>
<section id="addons" class="pksec pkaddons" aria-labelledby="addons-title">
  <div class="pkaddons__grid">
    <div class="pksec__head reveal">
      <h2 id="addons-title" class="pksec__title">Extra services you can add <span>to any package.</span></h2>
      <p class="pksec__lead">You can also book these on their own. Prices are starting points in CAD, before tax. I quote larger projects before any work starts.</p>
    </div>
    <table class="addons reveal">
      <caption class="sr-only">Additional services and starting prices</caption>
      <thead><tr><th scope="col">Service</th><th scope="col">Price (CAD)</th></tr></thead>
      <tbody>
{addons}
      </tbody>
    </table>
  </div>
</section>
<section id="faq" class="faq" aria-labelledby="faq-title">
  <div class="faq__head reveal">
    <h2 id="faq-title" class="faq__title">Questions about <span>the packages.</span></h2>
    <p class="faq__blurb">Commitment, onboarding, payment and more. Don&#8217;t see your question?</p>
    <a class="btn btn--ghost" href="{url('contact.html')}">Send a message &rarr;</a>
  </div>
  <div class="faq__list reveal">
{pk_faq}
  </div>
</section>
</main>
<section class="endcta pkend reveal" aria-labelledby="endcta-title">
  <h2 id="endcta-title" class="endcta__title">Ready to talk about <span>your marketing?</span></h2>
  <p class="endcta__blurb">Book a free 30-minute call. Here&#8217;s what happens after you book.</p>
  <ol class="pknext">
{nextsteps}
  </ol>
  <div class="ctas"><a class="btn" href="{book}">{BOOK_CTA} &rarr;</a><a class="btn btn--ghost" href="{url('contact.html')}">Send a message</a></div>
</section>
<a class="stickycta" href="{book}" aria-hidden="true" tabindex="-1">{BOOK_CTA} &rarr;</a>
{FOOT}
{TAIL}'''
(SITE / 'marketing-packages.html').write_text(packages)

# Thank-you page after a Formspree submission. Its page views count sent inquiries in analytics.
thanks=f'''{HEAD}{meta('MadeByAmar | Thanks', "Your message is on its way.", url('thanks.html'))}<meta name="robots" content="noindex"></head><body class="page-contact">
{NAV}
<main id="main" class="contact thanks">
  {pic("texture","",FULL,"titlecard__bg",lazy=False)}
  <div class="thanks__inner">
    <p class="badge">Message sent</p>
    <h1 class="titlecard__title">{words("Thanks, talk soon")}</h1>
    <p class="titlecard__blurb anim" style="--d:.5s">Your message is in my inbox. I usually reply within two business days.</p>
    <p class="titlecard__blurb anim" style="--d:.65s">Want to talk sooner? Book a free 30-minute call, Monday to Friday.</p>
    <div class="anim" style="--d:.8s">{ctas().replace(f'href="{url("contact.html")}">Start a project', 'href="./#work">Back to the work')}</div>
  </div>
</main>
{FOOT}
{TAIL}'''
(SITE / 'thanks.html').write_text(thanks)

# After a Calendly booking on /contact, main.js sends the visitor here, so bookings show up as
# page views of /booked in Cloudflare Web Analytics (it has no custom events). Calendly still
# emails the invite and confirmation as usual.
booked=f'''{HEAD}{meta('MadeByAmar | Call booked', "Your call is booked.", url('booked.html'))}<meta name="robots" content="noindex"></head><body class="page-contact">
{NAV}
<main id="main" class="contact thanks">
  {pic("texture","",FULL,"titlecard__bg",lazy=False)}
  <div class="thanks__inner">
    <p class="badge">Call booked</p>
    <h1 class="titlecard__title">{words("You’re booked, talk soon")}</h1>
    <p class="titlecard__blurb anim" style="--d:.5s">Calendly has emailed you the invite and the call link. Need to change the time? Use the links in that email.</p>
    <p class="titlecard__blurb anim" style="--d:.65s">Before we talk, have a look at the work, or the monthly packages if you want ongoing support.</p>
    <div class="ctas anim" style="--d:.8s"><a class="btn" href="./#work">See the work &rarr;</a><a class="btn btn--ghost" href="{url('marketing-packages.html')}">Marketing packages</a></div>
  </div>
</main>
{FOOT}
{TAIL}'''
(SITE / 'booked.html').write_text(booked)

# 404 page. GitHub Pages serves site/404.html for any unknown URL, at that URL, so a deep path
# like /work/old-page would break relative links: <base href="/"> anchors them to the root
# (production only; the artifact preview isn't at a domain root). noindex keeps it out of the sitemap.
base='<base href="/">' if CLEAN else ''
# GitHub Pages has no trailing-slash rewrite, so /contact/ lands here. Send those URLs to the clean path.
SLASH=("<script>(function(){var p=location.pathname;if(p.length>1&&p.charAt(p.length-1)==='/')"
       "{location.replace(p.replace(/\\/+$/,'')+location.search+location.hash)}})()</script>")
notfound=f'''{HEAD.replace('<meta charset="utf-8">', '<meta charset="utf-8">'+base+SLASH)}<title>MadeByAmar | Page not found</title><meta name="robots" content="noindex"></head><body class="page-contact">
{NAV}
<main id="main" class="contact thanks">
  {pic("texture","",FULL,"titlecard__bg",lazy=False)}
  <div class="thanks__inner">
    <p class="badge">Error 404</p>
    <h1 class="titlecard__title">{words("Page not found")}</h1>
    <p class="titlecard__blurb anim" style="--d:.5s">This page has moved or never existed. Try the work, the monthly marketing packages, or get in touch.</p>
    <div class="ctas anim" style="--d:.65s"><a class="btn" href="./#work">See the work &rarr;</a><a class="btn btn--ghost" href="{url('marketing-packages.html')}">Marketing packages</a></div>
  </div>
</main>
{FOOT}
{TAIL}'''
(SITE / '404.html').write_text(notfound)

# sitemap.xml + robots.txt for search engines. Every indexable page, by its clean URL
# (thanks.html is noindex, so it's left out). New pages show up here automatically
# as long as they don't carry a noindex tag. No <lastmod>: the build can't know when
# content really changed, and a lastmod that moves on every build gets ignored.
pages=sorted(f.name for f in SITE.glob('*.html') if 'name="robots" content="noindex"' not in f.read_text())
locs=[SITE_URL+('' if f=='index.html' else f[:-5]) for f in pages]
locs.sort(key=lambda u:(u!=SITE_URL, u))   # home first
(SITE/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  +''.join(f'  <url><loc>{u}</loc></url>\n' for u in locs)+'</urlset>\n')
(SITE/'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n')
print(f"Built {len(P)+6} pages into site/ ({'AVIF + WebP' if AVIF else 'WebP only'})")
