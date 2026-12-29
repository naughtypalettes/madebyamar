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
import argparse, datetime, hashlib, html as _html, json, pathlib, re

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

def pic(name, alt, sizes, cls='', lazy=True, prio=False, pos=''):
    """Responsive <picture> for an image in data/images.json. pos is a CSS object-position."""
    d=IM[name]; ws=d['sizes']; big=ws[-1]
    h=round(d['h']*big/d['w'])
    ss=lambda ext: ', '.join(f'img/{name}-{w}.{ext} {w}w' for w in ws)
    attrs=(f' class="{cls}"' if cls else '')+(f' style="object-position:{pos}"' if pos else '')
    extra=(' loading="lazy"' if lazy else '')+(' fetchpriority="high"' if prio else '')
    src=f'<source type="image/avif" srcset="{ss("avif")}" sizes="{sizes}">' if AVIF else ''
    return (f'<picture>{src}'
            f'<img{attrs} src="img/{name}-{big}.webp" srcset="{ss("webp")}" sizes="{sizes}" alt="{alt}" width="{big}" height="{h}" decoding="async"{extra}></picture>')

FULL='(max-width: 1100px) calc(100vw - 40px), 1100px'     # case-study slices inside the sheet
HALF='(max-width: 860px) calc(100vw - 40px), 540px'       # 2-column grids inside the sheet
def tile(name, alt, pos, css_w, ratio=1, cls='', lazy=True, prio=False):
    """A cropped art tile. css_w is the tile's width in CSS (any CSS length) and ratio its
    width / height, so the browser picks a file wide enough for the part that is cropped off."""
    aspect=IM[name]['w']/IM[name]['h']
    k=max(1, aspect/ratio)
    return pic(name, alt, f'calc({css_w} * {k:.2f})', ('pic '+cls).strip(), lazy, prio, pos)

# Cache-busting: ?v=<content hash> changes whenever the file changes, so browsers never
# pair new HTML with a stale cached styles.css or main.js.
def ver(f): return hashlib.sha1((SITE/f).read_bytes()).hexdigest()[:8]
CSS_V, JS_V, ICON_V = ver('styles.css'), ver('main.js'), ver('favicon-192.png')
# Address-bar cleanup when someone lands on an old link: /index.html -> /, /contact.html -> /contact.
# Trailing slashes (/contact/) are redirected on the 404 page and by scripts/serve.py locally.
STRIP=("(function(){var p=location.pathname,c=p.replace(/\\/index\\.html$/,'/')"+(".replace(/\\.html$/,'')" if CLEAN else "")+
       ";if(c!==p)history.replaceState(null,'',c+location.search+location.hash)})()")
# Self-hosted Outfit (site/fonts/, @font-face in styles.css): the brand typeface.
FONT_PRELOAD='<link rel="preload" href="fonts/outfit.woff2" as="font" type="font/woff2" crossorigin>'
YEAR=datetime.date.today().year   # footer copyright; the Pages workflow rebuilds on every deploy and each 1 January
CALENDLY='https://calendly.com/madebyamarco/30min'
LINKEDIN='https://linkedin.com/in/amar-elkaz'
# Formspree form ID (the part after /f/ in https://formspree.io/f/<id>). While it's empty the
# contact form falls back to opening the visitor's mail app (mailto:), as before.
FORMSPREE_ID='xeakjrql'
# Cloudflare Web Analytics: production build only (the artifact preview can't load it).
CF_BEACON='<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{"token": "aae81e53485e4f93b0b35543e644a32a"}\'></script>' if CLEAN else ''
# Google Tag Manager: Google's install snippet, high in every <head>. Production build only.
# What it tracks is set up in the GTM container at tagmanager.google.com, not here.
GTM_ID='GTM-PDZJ8VXR'
GTM=(f'<script async src="https://www.googletagmanager.com/gtm.js?id={GTM_ID}"></script>'
     "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());</script>") if CLEAN else ''
# The saved colour theme is applied before the first paint. Themes live in styles.css.
THEME_JS="try{var t=localStorage.getItem('mba-theme');if(/^(bone|violet|volt|void)$/.test(t))document.documentElement.setAttribute('data-theme',t)}catch(e){}"
def head(theme='bone', extra=''):
    """Everything up to <title>. theme is the page's own default; a visitor's pick overrides it."""
    return (f'<!doctype html><html lang="en-CA" data-theme="{theme}"><head><meta charset="utf-8">{extra}{GTM}<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'{FONT_PRELOAD}<link rel="stylesheet" href="styles.css?v={CSS_V}"><link rel="icon" href="favicon.ico?v={ICON_V}" sizes="48x48"><link rel="icon" href="favicon-192.png?v={ICON_V}" type="image/png" sizes="192x192">'
            f'<link rel="apple-touch-icon" href="apple-touch-icon.png?v={ICON_V}"><script>document.documentElement.classList.add('+"'js'"+f');{THEME_JS};{STRIP}</script>{CF_BEACON}')
BOOK_CTA='Book a free 30-minute call'
CONTACT=url('contact.html'); BOOK=CONTACT; PACKAGES=url('marketing-packages.html')
PILOT=CONTACT+'?package=pilot'   # preselects "First Campaign" on the contact form
CAMPAIGN=url('first-campaign.html')
# The logo path is drawn once per page and reused, so it takes the theme's colour.
LOGO_D=re.search(r' d="([^"]+)"', (ROOT/'source/brand/logo.svg').read_text()).group(1)
SPRITE=f'<svg width="0" height="0" aria-hidden="true" class="sprite"><defs><path id="mba" fill="currentColor" fill-rule="evenodd" d="{LOGO_D}"></path></defs></svg>'
def logo(label='MadeByAmar'): return f'<svg class="logo" role="img" aria-label="{label}" viewBox="294.096 1170.515 465.604 214.078"><use href="#mba"></use></svg>'
def esc(s): return s.replace('&','&amp;')
def attr(s): return _html.escape(_html.unescape(s))
X_ICON='<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><path d="M3 3l16 16M19 3 3 19" stroke="currentColor" stroke-width="3" fill="none"></path></svg>'
PLUS='<svg class="plus" aria-hidden="true" width="20" height="20" viewBox="0 0 22 22"><path d="M11 1v20M1 11h20" stroke="currentColor" stroke-width="3.5" fill="none"></path></svg>'
SWATCHES=''.join(f'<button type="button" class="swatch swatch--{k}" data-set-theme="{k}" aria-pressed="false" aria-label="{n}"></button>'
                 for k,n in (('bone','Light colours'),('violet','Violet colours'),('volt','Volt colours'),('void','Dark mode')))
# One round button opens the colour picker. On phones the same panel also holds the page links.
MENU=f'''<div class="menu"><button type="button" class="btn round menu__btn" aria-expanded="false" aria-controls="menu-panel" aria-label="Menu and colours"><svg class="menu__pal" width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="M12 2a10 10 0 1 0 0 20c1.5 0 2.3-1.1 2.3-2.2 0-1.5-1.2-1.9-1.2-3 0-1 .8-1.7 1.9-1.7H17.5A4.5 4.5 0 0 0 22 10.600C22 5.800 17.500 2 12 2ZM6.500 13a1.600 1.600 0 1 1 0-3.200 1.600 1.600 0 0 1 0 3.200ZM9.500 8.600a1.600 1.600 0 1 1 0-3.200 1.600 1.600 0 0 1 0 3.200ZM14.500 8.600a1.600 1.600 0 1 1 0-3.200 1.600 1.600 0 0 1 0 3.200ZM18 12.500a1.600 1.600 0 1 1 0-3.200 1.600 1.600 0 0 1 0 3.200Z"></path></svg><svg class="menu__bars" width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 8h18M3 16h18" stroke="currentColor" stroke-width="3" fill="none"></path></svg></button><div class="menu__panel" id="menu-panel" hidden><ul class="menu__links"><li><a href="./#work">Work</a></li><li><a href="{PACKAGES}">Packages</a></li><li><a href="./#about">About</a></li><li><a href="{CONTACT}#faq">FAQ</a></li></ul><div class="menu__swatches" role="group" aria-label="Colours">{SWATCHES}</div></div></div>'''
def nav(home=False):
    brand=(f'<a href="#about" class="btn round" aria-label="About Amar">{pic("about-portrait","","48px","pic",lazy=False,pos="48% 20%")}</a>' if home
           else f'<a href="./" class="top__logo" aria-label="MadeByAmar home">{logo("MadeByAmar home")}</a>')
    return (f'{SPRITE}<a class="skip" href="#main">Skip to content</a><header class="top">{brand}<nav class="top__nav" aria-label="Main">'
            f'<a href="./#work" class="btn btn--sm wide">Work</a><a href="{PACKAGES}" class="btn btn--sm wide">Packages</a>'
            f'<a href="{BOOK}" class="btn btn--sm"><span>Book a <span class="wide">free </span>call</span></a>{MENU}</nav></header>')
FLINKS=(('./#work','Work'),(PACKAGES,'Packages'),(CAMPAIGN,'First Campaign'),('./#about','About'),(CONTACT+'#faq','FAQ'),('https://madebyamarco.myshopify.com/','Shop prints'),(url('privacy.html'),'Privacy'))
SOCIAL=(('mailto:hello@madebyamar.co','hello@madebyamar.co'),('https://instagram.com/madebyamar.co','Instagram'),(LINKEDIN,'LinkedIn'),('https://x.com/madebyamar','X'))
def linkrow(ls): return '<ul class="foot__links">'+''.join(f'<li><a href="{h}"{" rel=noopener" if h.startswith("http") else ""}>{t}</a></li>' for h,t in ls)+'</ul>'
def foot(cta=True):
    ask=(f'<h2 class="h2">Tell me what you<br>are working on.</h2><a href="{BOOK}" class="btn foot__btn">{BOOK_CTA}</a>' if cta else '')
    return (f'<footer class="foot">{ask}<div class="foot__logo">{logo("MadeByAmar logo")}</div>{linkrow(SOCIAL)}{linkrow(FLINKS)}'
            f'<p class="foot__small">Red Deer, Alberta. &copy; {YEAR} Amar Elkaz</p></footer>')
TAIL=f'<script src="main.js?v={JS_V}" defer></script></body></html>\n'
# <title>, description and social (Open Graph / Twitter) tags for one page.
# Home is the full site name; every other page is "Page | Amar Elkaz".
SITE_URL='https://madebyamar.co/'
SITE_NAME='MadeByAmar | Brand Designer & Marketing Strategist, Alberta'
BRAND='MadeByAmar'   # the site name (WebSite JSON-LD on home + og:site_name); keep the two the same
# Keep descriptions under ~155 characters so Google doesn't cut them off mid-sentence.
HOME_DESC=('Brand design and marketing for Alberta nonprofits and small teams. '
           'I plan, design and measure the work.')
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
CLIENT_P=[p for p in P if p['client']!='Personal work']   # numbered "Case study 01 / 03"; personal work is labelled as such
PERSONAL_P=[p for p in P if p['client']=='Personal work']
# FAQ (data/faq.json): native <details> accordions, so it works without JS and with
# keyboard/screen readers. FAQPage JSON-LD mirrors the same text for search and AI answers.
# Page links in answers are written as "contact.html" and pass through url() like every other link.
def plain(t): return _html.unescape(re.sub(r'<[^>]+>','',t))
def links(t): return re.sub(r'href="([\w-]+\.html)', lambda m: f'href="{url(m.group(1))}', t)
def faq_body(q):
    ul=''.join(f'<li>{links(t)}</li>' for t in q.get('points',[]))
    return f'<p>{links(q["a"])}</p>'+(f'<ul>{ul}</ul>' if ul else '')
def faq_text(q): return ' '.join([plain(q['a'])]+[plain(t).rstrip('.')+'.' for t in q.get('points',[])])
def faq_html(qs, open_first=True):
    return '\n'.join(f'''<details class="card faq__item"{" open" if open_first and i==0 else ""}><summary>{q["q"]}{PLUS}</summary><div class="faq__a">{faq_body(q)}</div></details>''' for i,q in enumerate(qs))
def faq_ld(qs): return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":plain(q["q"]),"acceptedAnswer":{"@type":"Answer","text":faq_text(q)}} for q in qs]}
# Client quotes (data/testimonials.json): the pull line large, the rest behind "Read the full quote".
def quote(t, full=True):
    rest=[x for x in (q.replace(t['pull'],'',1).strip() for q in t['quote']) if x] if full else []
    more=f'<details class="quote__more"><summary>Read the full quote</summary>{"".join(f"<p>{x}</p>" for x in rest)}</details>' if rest else ''
    return (f'<figure class="quote"><blockquote><p class="h2">&#8220;{t["pull"]}&#8221;</p>{more}</blockquote>'
            f'<figcaption><strong>{t["name"]}</strong><br>{t["role"]}</figcaption></figure>')
def fan(tiles, cls=''):
    """Overlapping tilted tiles: (image, alt, object-position, tilt, y offset, deal-in x)."""
    out=''.join(f'<div class="tile" style="--r:{r}deg;--y:{y}px;--x:{x}%;--d:{i*.07:.2f}s">{tile(n,attr(a),p,"clamp(120px, 17.5vw, 252px)",lazy=lazy,prio=False)}</div>' for i,(n,a,p,r,y,x,lazy) in enumerate(tiles))
    return f'<div class="fan{" "+cls if cls else ""}">{out}</div>'

# ---------------------------------------------------------------- case studies
for p in P:
    personal=p['client']=='Personal work'
    chain=PERSONAL_P if personal else CLIENT_P
    nxt=chain[(chain.index(p)+1)%len(chain)]
    grid=p.get('layout')=='grid'
    alts=p.get('alts') or [f'{p["title"]}: {nm}' for nm in p['sections']]
    boards=[pic(f"{p['slug']}-{i:02d}", attr(alt), HALF if grid else FULL, '', lazy=not(personal and i<3), prio=personal and i==1) for i,alt in enumerate(alts,1)]
    case_ld={"@context":"https://schema.org","@type":"CreativeWork","name":p["title"],"description":p["blurb"],
      "url":SITE_URL+url(p["file"]),"image":f"{SITE_URL}img/{p['card']}-{IM[p['card']]['sizes'][-1]}.jpg",
      "keywords":', '.join(p["tags"]),"inLanguage":"en-CA",
      "creator":{"@type":"Person","@id":PERSON_ID,"name":"Amar Elkaz","url":SITE_URL},
      **({"sourceOrganization":{"@type":"Organization","name":p["client"]}} if not personal else {})}
    # Titles lead with MadeByAmar and stay short enough for search results.
    ttl=(f'MadeByAmar | {p["title"]} poster work' if personal
         else f'MadeByAmar | {p["short"]} case study')
    og_alt=f'{p["title"]} {"poster work" if personal else "case study"} by Amar Elkaz'
    fact=lambda k,v: f'<div><dt>{k}</dt><dd>{esc(v)}</dd></div>'
    if personal:
        facts=fact('Type','Personal work')+fact('Made with',', '.join(p['tags']))+fact('Year',p['year'])
        middle=f'<div class="posters">{"".join(f"<div>{b}</div>" for b in boards)}</div>'
        nextup=f'''<section class="upnext"><h2 class="h2">See the client work</h2>{fan([(*CLIENT_P[0]["fan"][0][:1],CLIENT_P[0]["title"],CLIENT_P[0]["fan"][0][1],-5,8,0,True),(CLIENT_P[1]["fan"][1][0],CLIENT_P[1]["title"],CLIENT_P[1]["fan"][1][1],3,-8,0,True)])}<a href="./#work" class="btn">Back to the work</a></section>'''
    else:
        s=p['summary']
        facts=fact('Made for',p['client'])+fact('My role',s['role'].rstrip('.'))+fact('Year',p['year'])
        feats=''.join(f'''<div class="feat"><div class="feat__img">{tile(f["img"],attr(f["alt"]),f["pos"],"min(540px, 100vw - 40px)")}</div><h2 class="h3">{esc(f["title"])}</h2><p>{esc(f["text"])}</p></div>''' for f in p['features'])
        middle=(f'<div class="cover">{tile(p["art"],attr(p["art_alt"]),p["art_pos"],"min(1100px, 100vw - 40px)",1.6,lazy=False,prio=True)}</div>'
                f'<dl class="brief"><div><dt>The brief</dt><dd>{esc(s["problem"])}</dd></div><div><dt>What I delivered</dt><dd>{esc(s["deliverables"])}</dd></div><div><dt>Where it stands</dt><dd>{esc(s["status"])}</dd></div></dl>'
                f'<div class="feats">{feats}</div>'
                f'<details class="boards"><summary class="btn">See every board ({len(boards)})</summary><div class="boards__list">{"".join(boards)}</div></details>')
        if p['slug']=='nswp': middle+=quote(QUOTES[0], full=False)
        a,b=nxt['fan']
        nextup=(f'<section class="upnext"><h2 class="h2">Up next</h2>{fan([(a[0],nxt["title"],a[1],-5,8,0,True),(b[0],"",b[1],3,-8,0,True)])}'
                f'<a href="{url(nxt["file"])}" class="btn">See {esc(nxt["title"])}</a></section>')
    ask=(f'<section class="card hi ask" id="ask"><p class="lead">Like what you see? Tell me about your project. I’ll reply within two business days.</p>'
         f'<a href="{BOOK}" class="btn">Book a free call</a>'
         f'<p class="ask__links"><a href="{PACKAGES}">See packages</a> <a href="mailto:hello@madebyamar.co">hello@madebyamar.co</a></p></section>')
    html=f'''{head('violet')}{meta(ttl, p["desc"], url(p["file"]), p["card"], og_alt)}{ld(case_ld)}{ld(crumbs(("Home",SITE_URL),(p["title"],SITE_URL+url(p["file"]))))}</head><body><div class="site site--sheet">
{nav()}
<main id="main" class="sheet">
<div class="sheet__bar"><a href="./#work" class="btn round sheet__x" aria-label="Close and go back home">{X_ICON}</a></div>
<div class="sheet__in">
<h1 class="h1">{esc(p["title"])}</h1>
<p class="lead">{esc(p["intro"])}</p>
<dl class="facts">{facts}</dl>
{middle}
{nextup}
{ask}
</div></main>
{foot(cta=False)}
</div>
{TAIL}'''
    (SITE / p['file']).write_text(html)

# ---------------------------------------------------------------- home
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
HERO=[("art-nomad","Nomad Social Work Project campaign art","0% 40%",-3,14,120,False),("art-repetition","Violet halftone poster of a knight and a wizard","50% 20%",4,-12,40,False),
      ("art-bottle-drive","Holiday Bottle Drive campaign art","6% 50%",-5,10,-40,False),("art-sparks","SPARKS is back campaign art","0% 50%",3,-6,-120,False)]
# The project carousel: image, position, title, line, case-study file.
SLIDES=[("art-nomad","0% 40%","The Nomad Social Work Project","A bilingual launch campaign for a social worker embedded in Alberta’s arts communities.","nswp.html"),
        ("art-sparks","0% 50%","SPARKS 2027","One campaign for two audiences: emerging storytellers, and the working mentors they need.","sparks.html"),
        ("art-bottle-drive","6% 50%","Holiday Bottle Drive","Campaign, pixel design system and a pickup booking app, planned and designed in one prep week.","bottle-drive.html")]
CAR_W='clamp(290px, 33vw, 476px)'
def slide_pos(i): return ((i+1)%len(SLIDES))-1   # 0 = front, 1 = right, -1 = left, anything else = hidden
car=''.join(f'<button type="button" class="tile" data-i="{i}" data-pos="{slide_pos(i)}" aria-label="Show {t}">{tile(n,"",pos,CAR_W)}</button>' for i,(n,pos,t,l,f) in enumerate(SLIDES))
caps=''.join(f'''<div class="cap{" on" if i==0 else ""}" data-i="{i}"><h3 class="h3 h3--lg">{t}</h3><p>{l}</p>{f'<a href="{url(f)}" class="btn" aria-label="Read the {t} case study">Read the case study</a>' if f else ''}</div>''' for i,(n,pos,t,l,f) in enumerate(SLIDES))
# Pieces and posters: front (image, position), back (or None), tilt, name, kind, link.
PIECES=[(("art-repetition","50% 15%"),None,0,"Marketing is about repetition","Poster","experimental.html"),
        (("nswp-09","50% 20%"),("nswp-05","50% 50%"),-4,"Nomad feed","Six-post social system","nswp.html"),
        (("sparks-04","0% 100%"),("art-sparks","50% 50%"),3,"SPARKS system","Three colourways","sparks.html"),
        (("art-acid","50% 40%"),("exp-05","50% 50%"),4,"Abstract in acid green","Poster","experimental.html"),
        (("art-nomad-landing","50% 23%"),None,0,"Nomad landing page","Web design","nswp.html")]
PW='(max-width: 860px) 45vw, 300px'
def piece(front,back,r,name,kind,link):
    im=lambda o: pic(o[0],"",PW if IM[o[0]]['w']<=IM[o[0]]['h'] else '(max-width: 860px) 100vw, 900px','pic',pos=o[1])
    stack=(f'<span class="tile back">{im(back)}</span>' if back else '')+f'<span class="tile front" style="--r:{r}deg">{im(front)}</span>'
    inner=f'<span class="stack">{stack}</span><span class="piece__name">{name}</span><span class="piece__kind">{kind}</span>'
    return f'<li><a href="{url(link)}" class="piece">{inner}</a></li>' if link else f'<li><div class="piece">{inner}</div></li>'
# What I do: name, tile, line. The stat card is Homegrown's own Instagram data.
STAT='''<div class="stat"><strong>23,932</strong><b>Instagram views in four weeks</b><span>968 interactions and 55 new follows<br>Homegrown Arts &amp; Media Collective<br>Nov 5 to Dec 2, 2026</span></div>'''
SVC_W='min(380px, 100vw - 40px)'
SERVICES=[("Brand and identity",tile("sparks-04","SPARKS visual system","0% 0%",SVC_W,1.61),-3,"Positioning, logo, colour, type and a guide your team can follow without me."),
          ("Campaigns",tile("art-bottle-drive","Holiday Bottle Drive campaign art","6% 50%",SVC_W,1.61),3,"One brief covers audience, message, channels and timing. Then I make every piece that ships."),
          ("Social, email and web",tile("art-nomad-bilingual","Nomad posts in English and French","50% 40%",SVC_W,1.61),-2,"Content calendars, posts, newsletters, short videos from your footage, and pages with one clear job."),
          ("Ads and analytics",STAT,3,"Google, Meta and LinkedIn ads, tracking, and a monthly report that ends in a clear next step.")]
svc=''.join(f'''<li class="svc{" on" if i==0 else ""}"><h3><button type="button" class="svc__btn" aria-expanded="{"true" if i==0 else "false"}" aria-controls="svc-{i}">{n}</button></h3><div class="svc__body" id="svc-{i}"><div class="tile svc__tile" style="--r:{r}deg">{t}</div><p>{l}</p></div></li>''' for i,(n,t,r,l) in enumerate(SERVICES))
def steps(items): return '<ol class="steps">'+''.join(f'<li><h3 class="h3">{h}</h3><p>{b}</p></li>' for h,b in items)+'</ol>'
# The four worries small teams raise most (audit of 2026-12-24), each with a plain answer.
WORRIES=(("There’s no time","I plan it, make it and schedule it. You approve the work and get back to running things."),
         ("Money gets wasted","Prices are fixed and public. Every month you see what I did, what it did and what comes next."),
         ("Nobody knows what works",f'Start with a <a href="{PACKAGES}#audit">marketing audit</a>, from $500. You get a short list of what to keep, fix and stop.'),
         ("The last agency was hard to leave",f'Your accounts, ad data and files are yours. Monthly plans run <a href="{PACKAGES}#terms">month to month</a> from the start.'))
home=f'''{head()}{meta(SITE_NAME, HOME_DESC)}<script type="application/ld+json">{biz_ld}</script></head><body class="page-home"><div class="site">
{nav(home=True)}
<main id="main">
<section class="hero">
<p class="hero__where"><strong>Red Deer, Alberta</strong><br><a href="mailto:hello@madebyamar.co">hello@madebyamar.co</a></p>
<div class="hero__logo">{logo()}</div>
<h1 class="h1">Brand design and marketing for Alberta nonprofits and small teams</h1>
<p class="hero__what"><strong>Your marketing gets done every month, without you having to do it.</strong><br>I plan, design and measure it.</p>
<a href="{BOOK}" class="btn">{BOOK_CTA}</a>
{fan(HERO)}
</section>
<section id="work" class="work" aria-labelledby="work-title">
<div class="pad"><h2 id="work-title" class="h2">Work that had a job to do</h2><p class="lead">Three 2026 campaigns for Homegrown Arts &amp; Media Collective, where I’m the digital marketing coordinator</p></div>
<div class="car">{car}</div>
<div class="caps pad" aria-live="polite">{caps}</div>
<div class="car__nav"><button type="button" class="btn round" data-step="-1" aria-label="Previous project"><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M15 4 7 12l8 8" fill="none" stroke="currentColor" stroke-width="3"></path></svg></button><button type="button" class="btn round" data-step="1" aria-label="Next project"><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4l8 8-8 8" fill="none" stroke="currentColor" stroke-width="3"></path></svg></button></div>
</section>
<section class="sec"><div class="in in--wide">
<h2 class="h2">What usually gets in the way</h2>{steps(WORRIES)}
</div></section>
<section class="sec"><div class="in">
<h2 class="h2">Pieces and posters</h2><p class="lead">From client campaigns, and from after hours</p>
<ul class="grid">{''.join(piece(*x) for x in PIECES)}</ul>
</div></section>
<section id="services" class="sec"><div class="in in--wide">
<h2 class="kicker">What I do</h2><ul class="svcs">{svc}</ul>
</div></section>
<section id="process" class="sec"><div class="in in--wide">
<h2 class="h2">How I work</h2>{steps((("Discovery","We talk through your goals, your audience and what success looks like."),("Strategy","You get a short brief. We both sign off on it before design begins."),("Design","I share concepts, you respond, I refine. Revision rounds are in the proposal."),("Delivery","You get organized files, editable templates and a walkthrough.")))}
</div></section>
<section id="pricing" class="sec"><div class="in">
<h2 class="h2">One project, or every month</h2>
<div class="offers">
<div class="card tilt offer" style="--r:-1.6deg"><h3 class="h3">Project work</h3><p class="offer__price">$750 to $5,000</p><p>For a launch, a rebrand or a landing page. You get a written proposal with a fixed price, what is included and what is not.</p><a href="{CONTACT}" class="btn">Start a project</a></div>
<div class="card hi tilt offer" style="--r:1.6deg"><h3 class="h3">Monthly marketing</h3><p class="offer__price">From $750</p><p>For steady marketing without a full-time hire. Planning, content and reporting for one fixed price, month to month.</p><a href="{PACKAGES}" class="btn">Compare packages</a></div>
</div>
<p class="note">Not ready for a monthly plan? Start with a <a href="{CAMPAIGN}">First Campaign</a>: $750, fixed, ready to post in 10 business days.</p>
<p class="note">Prices in Canadian dollars, before tax.</p>
</div></section>
<section class="sec"><div class="in in--mid">{quote(QUOTES[0])}</div></section>
<section id="about" class="sec about"><div class="in in--text">
<div class="tile tilt about__pic" style="--r:-4deg">{pic("about-portrait","Black and white profile portrait of Amar in a cap","220px","pic",pos="48% 30%")}</div>
<h2 class="big">I’m Amar Elkaz, a brand designer and marketing strategist in Red Deer, Alberta.</h2>
<p class="big">Most of my projects start with a hard question: who is this for, and why would they care?</p>
<p class="big big--soft">I’ve worked for Homegrown Arts &amp; Media Collective and Family Services of Central Alberta.</p>
</div></section>
</main>
{foot()}
</div>{TAIL}'''
(SITE / 'index.html').write_text(home)

# ---------------------------------------------------------------- contact
FORMSPREE=f'https://formspree.io/f/{FORMSPREE_ID}' if FORMSPREE_ID else ''
form_attrs=(f'action="{FORMSPREE}" method="post" data-thanks="{url("thanks.html")}"' if FORMSPREE
            else 'action="mailto:hello@madebyamar.co" method="post" enctype="text/plain"')
NEEDS=("Campaign strategy","Brand / design system","Social content","Email newsletters","Ads and tracking","Marketing audit","Website / landing page","Print","Motion","Monthly marketing support","Job or hiring inquiry")
needs=''.join(f'<label><input type="checkbox" name="needs" value="{n}"><span>{n}</span></label>' for n in NEEDS)
def opts(first,*o): return f'<option value="">{first}</option>'+''.join(f'<option>{x}</option>' for x in o)
contact=f'''{head()}{meta('MadeByAmar | Contact', "Book a free 30-minute call with Amar Elkaz, brand designer and marketing strategist in Red Deer, Alberta, or send a message about your project.", CONTACT)}{ld(faq_ld(FAQ))}</head><body class="page-contact"><div class="site">
{nav()}
<main id="main">
<section class="intro"><h1 class="h1 h1--narrow">Book a free <span class="nowrap">30-minute</span> call</h1>
<div class="duo">
<div class="card hi duo__card" id="book"><h2 class="h3 h3--xl">Pick a time</h2><p>Calls run Monday to Friday.</p><p class="book__pkg" id="pkg-banner" hidden></p>
<div class="book__frame" data-booked="{url('booked.html')}" data-calendly="{CALENDLY}?hide_gdpr_banner=1&amp;hide_event_type_details=1"><p class="book__fallback">Loading the booking calendar. If it doesn&#8217;t appear, <a href="{CALENDLY}" target="_blank" rel="noopener">open it on Calendly</a>.</p></div><p>Calendar not showing? <a href="{CALENDLY}" target="_blank" rel="noopener">Open it on Calendly</a></p></div>
<div class="card duo__card" id="message"><h2 class="h3 h3--xl">Or send a message</h2><p>I usually reply within two business days.</p>
<form class="form" id="contact-form" {form_attrs} novalidate>
<input type="hidden" name="_subject" value="New project inquiry (madebyamar.co)">
<div class="hp" aria-hidden="true"><label for="f-hp">Leave this empty</label><input id="f-hp" name="_gotcha" tabindex="-1" autocomplete="off"></div>
<div class="field"><label for="f-name">Your name</label><input id="f-name" name="name" autocomplete="name" required></div>
<div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
<div class="field"><label for="f-org">Organization or business <span>(optional)</span></label><input id="f-org" name="organization" autocomplete="organization"></div>
<div class="field"><label for="f-msg">What are you working on?</label><textarea id="f-msg" name="message" rows="4" required></textarea></div>
<details class="more" id="form-more"><summary><b>Add budget, timing or services <span>(optional)</span></b>{PLUS}</summary>
<fieldset class="field"><legend>What do you need?</legend><div class="chips">{needs}</div></fieldset>
<div class="field"><label for="f-budget">Budget (CAD)</label><select id="f-budget" name="budget">{opts("Choose a range","Under $1,500","$1,500&#8211;$3,000","$3,000&#8211;$5,000","$5,000+","Not sure yet")}</select></div>
<div class="field"><label for="f-when">Timeline</label><select id="f-when" name="timeline">{opts("Choose one","As soon as possible","In 1&#8211;3 months","In 3+ months","Just exploring")}</select></div>
<div class="field"><label for="f-package">Package</label><select id="f-package" name="package"><option value="">Not a monthly package</option>{''.join(f'<option value="{esc(t["name"])}" data-key="{t["key"]}">{esc(t["name"])} (${t["price"]:,}/month)</option>' for t in PK["tiers"])}<option value="First Campaign" data-key="pilot">First Campaign ($750, one project)</option><option value="Nonprofit retainer" data-key="nonprofit">Nonprofit retainer (about $75/hour)</option><option value="Not sure which package" data-key="unsure">Not sure which package yet</option></select></div>
</details>
<button class="btn" type="submit">Send message</button>
<p class="form__privacy">I use your details to reply to you. <a href="{url("privacy.html")}">Privacy</a></p>
<p class="form__status" id="form-status" role="status" aria-live="polite"></p>
</form></div>
</div></section>
<section class="sec"><div class="in in--mid"><h2 class="h2">What happens on the call</h2>{steps((("Share your goals","Tell me about the project and when you need it."),("I ask focused questions","Who is it for, what exists already, and what would success look like?"),("You get a written proposal","It has a fixed price, what is included and what is not.")))}</div></section>
<section id="faq" class="sec"><div class="in in--faq"><h2 class="h2">Before you ask</h2><div class="faq">{faq_html(FAQ)}</div></div></section>
</main>
{foot(cta=False)}
</div>{TAIL}'''
(SITE / 'contact.html').write_text(contact)

# ---------------------------------------------------------------- monthly packages (data/packages.json)
def tier(t, r):
    page,rest=re.match(r'([\w-]+)(.*)',t['href']).groups()   # "contact?package=x" -> url('contact.html') + "?package=x"
    href=url(page+'.html')+rest.replace('&','&amp;')
    li=lambda xs: ''.join(f'<li>{esc(x)}</li>' for x in xs)
    return f'''<article class="card tilt tier{" hi" if t.get("featured") else ""}" style="--r:{r}deg" aria-labelledby="tier-{t["key"]}"><h2 id="tier-{t["key"]}" class="h3">{esc(t["name"])}</h2><p class="tier__price"><strong>${t["price"]:,}</strong>a month</p><p class="tier__for">{esc(t["pitch"])}</p><ul>{li(t["highlights"])}</ul><details class="tier__all"><summary>Everything included{PLUS}</summary><ul>{li(t["includes"])}</ul></details><a href="{href}" class="btn" aria-label="Book a free call about {attr(t["name"])}">{t["cta"]}</a></article>'''
tiers=''.join(tier(t,r) for t,r in zip(PK['tiers'],(-2,0,2)))
rows=''.join(f'<tr><th scope="row">{k}</th>'+''.join(f'<td>{dict(t["facts"])[k]}</td>' for t in PK['tiers'])+'</tr>' for k,_ in PK['tiers'][0]['facts'])
addons=''.join(f'<li class="card">{esc(a)} <strong>{b}</strong></li>' for a,b in PK['addons'])
provider={**BIZ_REF,"founder":PERSON_REF}
pk_service_ld={"@context":"https://schema.org","@type":"Service","name":"Monthly marketing packages for nonprofits, arts organizations and local small businesses",
  "serviceType":"Marketing retainer","url":f"{SITE_URL}{PACKAGES}","provider":provider,
  "description":"Monthly marketing retainers for nonprofits, arts organizations and local small businesses across Alberta: strategy, creative design, social media management and ongoing digital marketing support.",
  "areaServed":AREA,
  "hasOfferCatalog":{"@type":"OfferCatalog","name":"Monthly marketing packages","itemListElement":[
    {"@type":"Offer","name":t["name"],"description":plain(t["for"]),"price":str(t["price"]),"priceCurrency":"CAD","url":f"{SITE_URL}{PACKAGES}#tier-{t['key']}",
     "priceSpecification":{"@type":"UnitPriceSpecification","price":str(t["price"]),"priceCurrency":"CAD","unitCode":"MON","unitText":"month","valueAddedTaxIncluded":False}}
    for t in PK['tiers']]}}
pk_crumbs=crumbs(("Home",SITE_URL),("Marketing packages",f"{SITE_URL}{PACKAGES}"))
PK_DESC=('One fixed price a month, from $750 CAD. Strategy, content, social media and reporting '
         'for Alberta nonprofits, arts organizations and small businesses.')
TERMS=(("You own everything","Your accounts, ad data and files are yours, and they stay yours if we stop working together."),
       ("Month to month","There’s no minimum term. You can leave any time with 30 days’ notice."),
       ("You deal with me","I plan the work, make it and report on it. If a photo or video shoot needs a collaborator, I tell you first."),
       ("No surprise bills","The price is the same every month. Extra work gets a quote before it starts."))
# Sample monthly report. The café and every number are invented and labelled so on the page;
# keep that label, and keep the totals consistent if you change a figure.
REPORT_STATS=(("4,180","people reached","up from 3,730"),("96","website clicks","up from 79"),("14","messages and calls","up from 9"))
REPORT=f'''<div class="card report"><p class="report__tag">Sample report. The café and its numbers are invented.</p><h3 class="h3 h3--lg">Corner Café, October</h3><p class="report__sum">More people clicked through to the menu this month, mostly from one post about the new weekend hours.</p><dl class="report__stats">{"".join(f"<div><dt>{l}</dt><dd class='n'>{n}</dd><dd>{c}</dd></div>" for n,l,c in REPORT_STATS)}</dl><div class="report__cols"><div><h4>What I did</h4><ul><li>Planned the month and published six posts</li><li>Updated the menu link on Instagram and Facebook</li></ul></div><div><h4>What worked, and what didn’t</h4><ul><li>The weekend hours post brought 31 of the 96 clicks</li><li>Two product photos got likes but no clicks</li></ul></div><div><h4>What comes next</h4><ul><li>Post about hours and the menu every week</li><li>Replace product photos with short clips</li></ul></div></div></div>'''
NP_HREF=url('contact.html')+'?package=nonprofit#message'
packages=f'''{head()}{meta('MadeByAmar | Marketing packages in Alberta', PK_DESC, PACKAGES)}{ld(pk_service_ld)}{ld(faq_ld(PK['faq']))}{ld(pk_crumbs)}</head><body class="page-packages"><div class="site">
{nav()}
<main id="main">
<section class="intro"><h1 class="h1">One fixed price a month</h1><p class="lead">I plan the marketing, make it and tell you how it did. You approve the work and get back to running things.</p>
<div class="tiers" id="packages">{tiers}</div>
<p class="note note--wide">Canadian dollars, before tax. Ad spend is separate. Every package runs month to month, with no minimum term.</p></section>
<section class="sec" id="pilot"><div class="in in--text"><h2 class="h2">Not ready for a monthly plan? Start with one campaign.</h2><p class="lead">Six designed pieces with captions, ready to post in 10 business days. $750, fixed. If it works, we can talk about ongoing help.</p><a href="{CAMPAIGN}" class="btn">See the First Campaign</a></div></section>
<section class="sec" id="terms"><div class="in in--wide"><h2 class="h2">Easy to start, easy to leave</h2>{steps(TERMS)}</div></section>
<section class="sec"><div class="in in--mid"><h2 class="h2" id="compare">Side by side</h2><div class="card tablewrap" tabindex="0" role="region" aria-labelledby="compare"><table><thead><tr><th scope="col">What you get</th>{''.join(f'<th scope="col">{t["short"]}</th>' for t in PK['tiers'])}</tr></thead><tbody>{rows}</tbody></table></div></div></section>
<section class="sec" id="report"><div class="in in--mid"><h2 class="h2">See what your money did</h2><p class="lead">Every package ends the month with a report you can read in five minutes.</p>{REPORT}</div></section>
<section class="sec" id="nonprofits"><div class="in in--mid"><div class="card hi np"><h2 class="h2">For nonprofits and arts organizations</h2><p class="lead">A monthly retainer at about $75 an hour, built around the hours you can fund.</p>
<div class="np__eg"><h3 class="h3">For example: 10 hours a month, about $750</h3><ul><li>A plan for each quarter, agreed with your team</li><li>One impact story a month that shows donors where their money goes</li><li>Social posts and an email made from that story</li></ul></div>
<a href="{NP_HREF}" class="btn">Ask for a nonprofit proposal</a><p>See how the <a href="{url('bottle-drive.html')}">Holiday Bottle Drive</a> page shows donors where the money goes.</p></div>
{quote(QUOTES[0],full=False)}</div></section>
<section class="sec" id="audit"><div class="in in--text"><h2 class="h2">Not sure what’s working?</h2><p class="lead">Start with a marketing audit, from $500. I review your channels, your brand and your numbers. You get a short list of what to keep, fix and stop, whether or not we keep working together.</p><a href="{BOOK}" class="btn">Book a call about an audit</a></div></section>
<section class="sec" id="addons"><div class="in in--mid"><h2 class="h2">Add what you need</h2><p class="lead">To any package, or on its own</p><ul class="pills">{addons}</ul></div></section>
<section class="sec"><div class="in in--mid">{quote(QUOTES[1])}</div></section>
<section id="faq" class="sec"><div class="in in--faq"><h2 class="h2">About the packages</h2><div class="faq">{faq_html(PK['faq'])}</div></div></section>
</main>
{foot()}
</div>{TAIL}'''
(SITE / 'marketing-packages.html').write_text(packages)

# ---------------------------------------------------------------- First Campaign, the $750 starter offer
# Price and payment terms are Amar's (2026-12-29): $375 deposit to start, $375 on final
# files. The deposit is refundable until the client approves the brief. Don't promise results.
FC_DESC='One campaign, planned, designed and written in 10 business days. $750 fixed, for Alberta nonprofits, arts groups and small teams.'
# What you get: one picture and a short name per slide. The drawn ones are plain CSS (.fc__doc, .fc__cap, .fc__cal).
FC_W='(max-width: 860px) 78vw, 400px'
FC_CAL=''.join(f'<i class="{"on" if d in (2,5,9,12,16,19,23,26) else ""}"></i>' for d in range(28))
FC_GET=(("A one-page brief",'<div class="fc__doc" aria-hidden="true"><b>Who</b><i></i><i></i><b>Say</b><i></i><i></i><b>Do</b><i></i></div>'),
        ("Six designed pieces",pic("nswp-09","Six social posts in one design system","(max-width: 860px) 130vw, 660px","pic",pos="50% 90%")),
        ("Six captions",f'<div class="fc__cap" aria-hidden="true">{pic("post-6","","200px","pic",pos="50% 40%")}<i></i><i></i><i></i></div>'),
        ("Editable templates",pic("post-templates","The same layouts in two colours",FC_W,"pic")),
        ("A plan for next month",f'<div class="fc__cal" aria-hidden="true">{FC_CAL}</div>'))
FC_DAYS=(("1","You send"),("3","Brief"),("7","Designs"),("8","Your edits"),("10","Done"))
FC_POSTS=(("post-4",-8,22),("post-2",5,0),("post-1",-3,-14),("post-6",4,2),("post-3",9,24))
ARROW=lambda d,label: f'<button type="button" class="btn round" data-snap="{d}" aria-label="{label}"><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="{"M15 4 7 12l8 8" if d<0 else "M9 4l8 8-8 8"}" fill="none" stroke="currentColor" stroke-width="3"></path></svg></button>'
FC_FAQ=[{"q":"How does payment work?","a":"It’s $375 to start and $375 when you get the final files.","points":["The first $375 is a deposit. It books your spot, and it’s refundable until you approve the brief","The price, the pieces and the dates are in writing before you pay","No GST is charged"]},
        {"q":"What isn’t included?","a":"Paid ads, printing, photo shoots and posting. If you need more, you get a price first."},
        {"q":"What do you need from me?","a":"Your details, your logo and photos, and one person who can say yes.","points":["You approve the brief, then send one set of changes to the designs","The dates hold when your materials and feedback arrive on time"]},
        {"q":"Do you guarantee results?","a":"No. I don’t promise likes or sales. I promise a clear plan, good work and a date."},
        {"q":"Who owns the work?","a":"You do, once the final invoice is paid. Fonts and stock images keep their own licences."},
        {"q":"Do I have to sign up for a monthly plan?","a":'No. If you’d like ongoing help, <a href="marketing-packages.html">monthly plans</a> start at $750 a month, with no minimum term.'}]
fc_ld={"@context":"https://schema.org","@type":"Service","name":"First Campaign","serviceType":"Marketing campaign design","url":f"{SITE_URL}{CAMPAIGN}","provider":provider,
  "description":FC_DESC,"areaServed":AREA,"offers":{"@type":"Offer","price":"750","priceCurrency":"CAD","url":f"{SITE_URL}{CAMPAIGN}"}}
campaign=f'''{head()}{meta('MadeByAmar | First Campaign, $750', FC_DESC, CAMPAIGN)}{ld(fc_ld)}{ld(faq_ld(FC_FAQ))}{ld(crumbs(("Home",SITE_URL),("First Campaign",f"{SITE_URL}{CAMPAIGN}")))}</head><body class="page-campaign"><div class="site">
{nav()}
<main id="main">
<section class="intro"><h1 class="h1">Your next campaign, done in 10 business days</h1>
<p class="fc__price"><strong>$750</strong> fixed</p>
<a href="{PILOT}" class="btn">{BOOK_CTA}</a>
<div class="fan fc__fan">{''.join(f'<div class="tile" style="--r:{r}deg;--y:{y}px">{pic(n,"","(max-width: 860px) 150px, 252px","pic",lazy=False)}</div>' for n,r,y in FC_POSTS)}</div>
<p class="fc__credit">Posts I designed for Homegrown Arts &amp; Media Collective, where I’m the digital marketing coordinator. <a href="{url("nswp.html")}">See the project</a></p></section>
<section class="sec fc__get" id="included" aria-labelledby="get-title"><h2 class="h2" id="get-title">What you get</h2>
<ul class="snap" tabindex="0" aria-labelledby="get-title">{''.join(f'<li class="snap__item"><div class="tile snap__pic">{v}</div><h3 class="h3">{t}</h3></li>' for t,v in FC_GET)}</ul>
<div class="car__nav">{ARROW(-1,"Previous")}{ARROW(1,"Next")}</div></section>
<section class="sec" id="timeline"><div class="in"><h2 class="h2">10 business days</h2><ol class="days">{''.join(f'<li><span class="days__n"><span class="days__d">Day </span>{n}</span>{t}</li>' for n,t in FC_DAYS)}</ol></div></section>
<section class="sec"><div class="in in--mid"><div class="card hi np"><h2 class="h2">Like the brief, or get your deposit back</h2><p class="lead">Your $375 is refundable until you approve it.</p></div>{quote(QUOTES[0],full=False)}</div></section>
<section class="sec" id="faq"><div class="in in--faq"><h2 class="h2">Before you ask</h2><div class="faq">{faq_html(FC_FAQ,open_first=False)}</div></div></section>
</main>
{foot().replace(f'href="{BOOK}" class="btn foot__btn"',f'href="{PILOT}" class="btn foot__btn"')}
</div>{TAIL}'''
(SITE / 'first-campaign.html').write_text(campaign)

# ---------------------------------------------------------------- privacy (draft by Claude; Amar to review)
PRIVACY=(("What you send me","If you use the contact form, I get your name, email, message and anything else you fill in. If you book a call, I get what you enter in the booking calendar. I use it to reply, prepare for our call and do the work you ask for. I don’t sell it or add you to a mailing list."),
  ("What the site measures","Google Analytics, loaded through Google Tag Manager, and Cloudflare Web Analytics tell me which pages people visit and roughly where visitors come from. Google Analytics uses cookies. You can block them in your browser and the site still works."),
  ("What stays on your device","If you pick a colour theme, your browser remembers it. That choice isn’t sent to me."),
  ("Who handles it","Formspree delivers the contact form, Calendly runs the bookings, and Google and Cloudflare run the analytics. These companies may store information outside Canada, under their own privacy policies."),
  ("How long I keep it","I keep messages for as long as I need them to reply, do the work and keep business records."),
  ("Your choices",'You can ask to see, correct or delete what I have about you. Write to <a href="mailto:hello@madebyamar.co">hello@madebyamar.co</a>.'))
privacy=f'''{head()}{meta('MadeByAmar | Privacy', 'What madebyamar.co collects when you visit, send a message or book a call, and how to have it corrected or deleted.', url('privacy.html'))}</head><body><div class="site">
{nav()}
<main id="main"><section class="intro"><h1 class="h1">Privacy</h1><p class="lead">I’m Amar Elkaz, and I run MadeByAmar in Red Deer, Alberta. This is what the site collects and why.</p>
<div class="card prose">{"".join(f'<h2 class="h3">{h}</h2><p>{b}</p>' for h,b in PRIVACY)}<p>Last updated December 24, 2026</p></div></section></main>
{foot(cta=False)}
</div>{TAIL}'''
(SITE / 'privacy.html').write_text(privacy)

# ---------------------------------------------------------------- short pages
def simple(title, desc, file, h1, paras, links, extra='', social=True):
    tags=meta(title, desc, url(file)) if social else f'<title>{title}</title>'
    btns=''.join(f'<a class="btn" href="{h}">{t}</a>' for h,t in links)
    (SITE/file).write_text(f'''{head(extra=extra)}{tags}<meta name="robots" content="noindex"></head><body><div class="site">
{nav()}
<main id="main"><section class="intro intro--msg"><h1 class="h1">{h1}</h1>{''.join(f'<p class="lead">{x}</p>' for x in paras)}<div class="btns">{btns}</div></section></main>
{foot(cta=False)}
</div>{TAIL}''')
# After a Formspree submission. Its page views count sent inquiries in analytics.
simple('MadeByAmar | Thanks',"Your message is on its way.",'thanks.html','Thanks, talk soon',
       ("Your message is in my inbox. I usually reply within two business days.",),((BOOK,BOOK_CTA),('./#work','Back to the work')))
# After a Calendly booking on /contact, main.js sends the visitor here, so bookings show up as
# page views of /booked in Cloudflare Web Analytics (it has no custom events).
simple('MadeByAmar | Call booked',"Your call is booked.",'booked.html','You’re booked, talk soon',
       ("Calendly has emailed you the invite and the call link. Need to change the time? Use the links in that email.",),(('./#work','See the work'),(PACKAGES,'Marketing packages')))
# 404 page. GitHub Pages serves site/404.html for any unknown URL, at that URL, so a deep path
# like /work/old-page would break relative links: <base href="/"> anchors them to the root
# (production only; the artifact preview isn't at a domain root). noindex keeps it out of the sitemap.
base='<base href="/">' if CLEAN else ''
# GitHub Pages has no trailing-slash rewrite, so /contact/ lands here. Send those URLs to the clean path.
SLASH=("<script>(function(){var p=location.pathname;if(p.length>1&&p.charAt(p.length-1)==='/')"
       "{location.replace(p.replace(/\\/+$/,'')+location.search+location.hash)}})()</script>")
simple('MadeByAmar | Page not found','','404.html','Page not found',("This page has moved or never existed.",),
       (('./#work','See the work'),(PACKAGES,'Marketing packages'),(CONTACT,'Get in touch')),extra=base+SLASH,social=False)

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
print(f"Built {len(P)+7} pages into site/ ({'AVIF + WebP' if AVIF else 'WebP only'})")
