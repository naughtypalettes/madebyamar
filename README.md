# MadeByAmar portfolio

Portfolio site for Amar Elkaz: a home page, four case studies (The Nomad Social Work Project, SPARKS 2027, Holiday Bottle Drive, Experimental), Packages and Contact. It's static HTML/CSS/JS, so it runs on any static host.

## Quick start

```bash
pip install -r requirements.txt
make serve            # open http://localhost:8000
```

The `site/` folder is the whole website and is ready to deploy. Drag it into Netlify, point GitHub Pages or Cloudflare Pages at it, or upload it to any web host.

## Editing

- Project text and images: `data/projects.json`, then `make build`
- Home, About, Contact copy: templates in `scripts/build.py`, then `make build`
- Colours: the `:root` block at the top of `site/styles.css`. All other styles are in the same file
- Carousel, menu, colour picker and form behaviour: `site/main.js`
- New or changed images: put PNGs or JPGs in `source/images/`, then `make all`

`CLAUDE.md` has the full details (structure, design tokens, conventions, open items). Claude Code reads it automatically when you open this folder.
