#!/usr/bin/env python3
"""Sanity-check the built site: every local src/srcset/href in site/*.html must exist
(a bare page link like "contact" counts if contact.html exists),
and every image in data/images.json must have its AVIF + WebP files. Exits 1 on problems."""
import json, pathlib, re, sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
bad = []

class Refs(HTMLParser):
    def __init__(self): super().__init__(); self.refs = []
    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if not v: continue
            if k in ("src", "href"): self.refs.append(v)
            elif k == "srcset": self.refs += [c.strip().split(" ")[0] for c in v.split(",")]

for page in sorted(SITE.glob("*.html")):
    p = Refs(); p.feed(page.read_text())
    for ref in p.refs:
        if re.match(r"^(https?:|mailto:|#|data:)", ref): continue
        path, _, frag = ref.partition("#"); path = path.partition("?")[0]
        # clean URLs: "contact" resolves to contact.html, as GitHub Pages serves it
        if path and not (SITE / path).exists() and not (SITE / f"{path}.html").is_file(): bad.append(f"{page.name}: missing {ref}")

# url(...) references in the stylesheet (self-hosted fonts)
for ref in re.findall(r"url\(([^)]+)\)", (SITE / "styles.css").read_text()):
    ref = ref.strip("'\"")
    if not re.match(r"^(https?:|data:)", ref) and not (SITE / ref.partition("?")[0]).exists(): bad.append(f"styles.css: missing {ref}")

# production HTML must carry AVIF sources; a `make preview` build (WebP only) must not ship
if "--allow-preview" not in sys.argv and 'type="image/avif"' not in (SITE / "index.html").read_text():
    bad.append("index.html: no AVIF sources, this looks like a `make preview` build (run `make build`)")

for name, d in json.loads((ROOT / "data/images.json").read_text()).items():
    for w in d["sizes"]:
        for ext in ("avif", "webp"):
            if not (SITE / "img" / f"{name}-{w}.{ext}").exists(): bad.append(f"images.json: missing img/{name}-{w}.{ext}")

# every sitemap URL must map to a built page
sm = SITE / "sitemap.xml"
if not sm.exists(): bad.append("sitemap.xml: missing (run make build)")
else:
    for loc in re.findall(r"<loc>https://madebyamar\.co/([^<]*)</loc>", sm.read_text()):
        if not (SITE / f"{loc or 'index'}.html").is_file(): bad.append(f"sitemap.xml: no page for /{loc}")

print("\n".join(bad[:25] + ([f"... and {len(bad)-25} more"] if len(bad) > 25 else [])) if bad else "OK: all local references resolve")
sys.exit(1 if bad else 0)
