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
import argparse, hashlib, json, pathlib, re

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
STRIP=("(function(){var p=location.pathname,c=p.replace(/\\/index\\.html$/,'/')"+(".replace(/\\.html$/,'')" if CLEAN else "")+
       ";if(c!==p)history.replaceState(null,'',c+location.search+location.hash)})()")
HEAD=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;900&display=swap" rel="stylesheet"><link rel="stylesheet" href="styles.css?v={CSS_V}"><script>document.documentElement.classList.add('js');{STRIP}</script>'''
NAV=f'<nav class="nav" aria-label="Main"><a class="nav__brand" href="./">MBA<span>+</span></a><ul><li><a href="./#work">Work</a></li><li><a href="./#about">About</a></li><li><a href="./#faq">FAQ</a></li><li><a class="nav__cta" href="{url('contact.html')}">Contact</a></li></ul></nav>'
FOOT=f'''<footer class="footer"><div class="footer__inner"><p class="footer__big">Got a project?<br><a href="{url('contact.html')}">Let&#8217;s talk &rarr;</a></p><ul class="footer__links"><li><a href="mailto:hello@madebyamar.co">hello@madebyamar.co</a></li><li><a href="https://instagram.com/madebyamar.co" rel="noopener">Instagram @madebyamar.co</a></li><li><a href="https://x.com/madebyamar" rel="noopener">X @madebyamar</a></li></ul><p class="footer__small">&copy; 2026 Amar Elkaz &middot; MadeByAmar</p></div></footer>'''
TAIL=f'<script src="main.js?v={JS_V}" defer></script></body></html>\n'
CALENDLY='https://calendly.com/madebyamarco/30min'
def esc(s): return s.replace('&','&amp;')
# <title>, description and social (Open Graph / Twitter) tags for one page.
# Home is the full site name; every other page is "Page | Amar Elkaz".
SITE_URL='https://madebyamar.co/'
SITE_NAME='Amar Elkaz | Digital Marketing Strategist + Brand Designer'
def meta(title, desc, path='', image='home-hero'):
    a=lambda v: v.replace('&','&amp;').replace('"','&quot;')
    img=IM[image]; w=img['sizes'][-1]; h=round(img['h']*w/img['w'])
    return (f'<title>{esc(title)}</title><meta name="description" content="{a(desc)}">'
            f'<link rel="canonical" href="{SITE_URL}{path}">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="Amar Elkaz">'
            f'<meta property="og:title" content="{a(title)}"><meta property="og:description" content="{a(desc)}">'
            f'<meta property="og:url" content="{SITE_URL}{path}">'
            f'<meta property="og:image" content="{SITE_URL}img/{image}-{w}.webp"><meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@madebyamar">'
            f'<meta name="twitter:title" content="{a(title)}"><meta name="twitter:description" content="{a(desc)}">'
            f'<meta name="twitter:image" content="{SITE_URL}img/{image}-{w}.webp">')
def words(t): return ' '.join(f'<span class="w"><span>{esc(w)}</span></span>' for w in t.split())
for n,p in enumerate(P):
    nxt=P[(n+1)%len(P)]
    names=p['sections']
    grid=p.get('layout')=='grid'   # "layout": "grid" in projects.json = 2-column grid
    imgs=[]
    for i,nm in enumerate(names,1):
        alt=f'{esc(p["title"])}: {nm}'
        imgs.append('  '+pic(f"{p['slug']}-{i:02d}", alt, HALF if grid else FULL, 'reveal', lazy=i>(2 if grid else 1), prio=i==1))
    tags=''.join(f'<li>{esc(t)}</li>' for t in p['tags'])
    html=f'''{HEAD}{meta(f'{p["title"]} | Amar Elkaz', p["blurb"], url(p["file"]), p["card"])}</head><body class="page-case">
{NAV}
<section class="titlecard" style="--accent:{p['accent']}" aria-labelledby="tc-title">
  {pic("texture","",FULL,"titlecard__bg",lazy=False)}
  <div class="titlecard__inner">
    <p class="badge"><span class="badge__plus">+</span><span>Case study<br>{n+1:02d} / {len(P):02d}</span></p>
    <h1 id="tc-title" class="titlecard__title">{words(p["title"])}</h1>
    <p class="titlecard__meta anim" style="--d:.55s">{esc(p["client"])} <span aria-hidden="true">·</span> {esc(p["year"])}</p>
    <p class="titlecard__blurb anim" style="--d:.7s">{esc(p["blurb"])}</p>
    <ul class="tags anim" style="--d:.85s">{tags}</ul>
  </div>
  <a class="scrollcue anim" style="--d:1.1s" href="#work" aria-label="Scroll to the case study"><span></span></a>
</section>
<main id="work" class="case{" case--grid" if grid else ""}" aria-label="{esc(p["title"])} case study">
{chr(10).join(imgs)}
</main>
<a class="next" href="{url(nxt['file'])}"><span>Next project</span>{esc(nxt['short'])} &rarr;</a>
{FOOT}
{TAIL}'''
    (SITE / p['file']).write_text(html)
cards=[]
for n,p in enumerate(P):
    cards.append(f'''  <article class="project reveal">
    <header class="project__head"><span class="project__num">{n+1:02d}</span><h2 class="project__title">{esc(p["title"])}</h2><ul class="project__tags">{''.join(f"<li>{esc(t)}</li>" for t in p["tags"][:3])}</ul></header>
    <a class="card" href="{url(p['file'])}" aria-label="View {esc(p['title'])} case study">{pic(p['card'],"",CARD,lazy=n>0)}<span class="card__cta">View case study &rarr;</span></a>
  </article>''')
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
home=f'''{HEAD}{meta(SITE_NAME, "Portfolio of Amar Elkaz, a digital marketing strategist and brand designer. Campaign strategy, brand systems and social content.")}<script type="application/ld+json">{faq_ld}</script></head><body class="page-home">
{NAV}
<header class="hero">
  {pic("home-hero","Portrait of Amar Elkaz",FULL,"hero__bg",lazy=False,prio=True)}
  <div class="hero__text">
    <h1 class="hero__name">{words("AMAR ELKAZ")}</h1>
    <p class="hero__role anim" style="--d:.6s">Digital Marketing Strategist &amp; Brand Designer</p>
  </div>
</header>
<main>
<section id="work" class="work" aria-label="Selected work">
{chr(10).join(cards)}
</section>
<section id="about" class="about" aria-labelledby="about-title">
  <div class="about__grid">
    {pic("about-portrait","Amar Elkaz","(max-width: 760px) min(420px, calc(100vw - 32px)), 460px","about__photo reveal")}
    <div class="about__copy reveal">
      <p class="badge"><span class="badge__plus">+</span><span>Strategist<br>Creative</span></p>
      <h2 id="about-title" class="about__title">Strategy first. <span>Then the stuff people remember.</span></h2>
      <p>I&#8217;m Amar Elkaz, a digital marketing strategist and brand designer based in Alberta. I work with arts organizations, nonprofits and small teams to turn a goal into a campaign people actually notice: the plan, the visual system and every piece that ships.</p>
      <p>Most of my projects start with a hard question (who is this for, and why would they care?) and end with a complete kit: social content, landing pages, booking flows, print and motion, all speaking the same language.</p>
      <a class="btn" href="{url('contact.html')}">Start a project &rarr;</a>
    </div>
  </div>
  <ul class="services reveal" aria-label="Services">
    <li><b>01</b>Campaign strategy</li><li><b>02</b>Brand &amp; design systems</li><li><b>03</b>Social content</li><li><b>04</b>Web &amp; landing pages</li><li><b>05</b>Print &amp; merch</li><li><b>06</b>Motion</li>
  </ul>
</section>
<section id="faq" class="faq" aria-labelledby="faq-title">
  <div class="faq__head reveal">
    <p class="badge"><span class="badge__plus">+</span><span>Good<br>questions</span></p>
    <h2 id="faq-title" class="faq__title">Before you <span>ask.</span></h2>
    <p class="faq__blurb">The things clients usually want to know before we start. Don&#8217;t see yours?</p>
    <a class="btn" href="{url('contact.html')}">Ask me directly &rarr;</a>
  </div>
  <div class="faq__list reveal">
{faq_items}
  </div>
</section>
</main>
{FOOT}
{TAIL}'''
(SITE / 'index.html').write_text(home)

contact=f'''{HEAD}{meta('Contact | Amar Elkaz', "Start a project with Amar Elkaz, or book a 30-minute call.", url('contact.html'))}</head><body class="page-contact">
{NAV}
<main class="contact">
  {pic("texture","",FULL,"titlecard__bg",lazy=False)}
  <div class="contact__grid">
    <div class="contact__intro">
      <p class="badge"><span class="badge__plus">+</span><span>Let&#8217;s<br>talk</span></p>
      <h1 class="titlecard__title" style="--accent:var(--yellow)">{words("Start a project")}</h1>
      <p class="titlecard__blurb anim" style="--d:.5s">Tell me what you&#8217;re working on. I usually reply within two business days.</p>
      <p class="contact__direct anim" style="--d:.65s">Prefer email? <a href="mailto:hello@madebyamar.co">hello@madebyamar.co</a></p>
      <p class="contact__direct anim" style="--d:.75s">Rather talk it through? <a href="#book">Book a 30-minute call &darr;</a></p>
      <p class="contact__direct anim" style="--d:.85s">Questions first? <a href="./#faq">Read the FAQ &rarr;</a></p>
    </div>
    <form class="form anim" style="--d:.4s" id="contact-form" action="mailto:hello@madebyamar.co" method="post" enctype="text/plain" novalidate>
      <div class="field"><label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required></div>
      <div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
      <div class="field"><label for="f-org">Organization <span>(optional)</span></label><input id="f-org" name="organization" autocomplete="organization"></div>
      <fieldset class="field"><legend>What do you need?</legend><div class="chips">
        <label><input type="checkbox" name="needs" value="Campaign strategy"><span>Campaign strategy</span></label>
        <label><input type="checkbox" name="needs" value="Brand / design system"><span>Brand / design system</span></label>
        <label><input type="checkbox" name="needs" value="Social content"><span>Social content</span></label>
        <label><input type="checkbox" name="needs" value="Website / landing page"><span>Website / landing page</span></label>
        <label><input type="checkbox" name="needs" value="Print"><span>Print</span></label>
        <label><input type="checkbox" name="needs" value="Motion"><span>Motion</span></label>
      </div></fieldset>
      <div class="field"><label for="f-msg">Tell me about the project</label><textarea id="f-msg" name="message" rows="6" required></textarea></div>
      <button class="btn" type="submit">Send message &rarr;</button>
      <p class="form__status" id="form-status" role="status" aria-live="polite"></p>
    </form>
  </div>
  <section class="book" id="book" aria-labelledby="book-title">
    <div class="book__head reveal">
      <p class="eyebrow">Or skip the email</p>
      <h2 class="book__title" id="book-title">Book a 30&#8209;minute call</h2>
      <p class="book__blurb">Pick a time that works for you. We&#8217;ll talk through your project, goals and timeline.</p>
    </div>
    <div class="book__frame" data-calendly="{CALENDLY}?hide_gdpr_banner=1&amp;background_color=141414&amp;text_color=ffffff&amp;primary_color=fbdd49">
      <p class="book__fallback">The booking calendar loads here. If it doesn&#8217;t, <a href="{CALENDLY}" target="_blank" rel="noopener">open it on Calendly &rarr;</a></p>
    </div>
  </section>
</main>
{FOOT}
{TAIL}'''
(SITE / 'contact.html').write_text(contact)
print(f"Built {len(P)+2} pages into site/ ({'AVIF + WebP' if AVIF else 'WebP only'})")
