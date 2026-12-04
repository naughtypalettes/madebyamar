#!/usr/bin/env python3
"""Local preview server for site/ that resolves clean URLs like GitHub Pages does:
/contact serves contact.html. Usage: python3 scripts/serve.py [port]"""
import http.server, pathlib, sys

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(SITE), **k)
    def translate_path(self, path):
        p = super().translate_path(path)
        if not pathlib.Path(p).exists() and pathlib.Path(p + ".html").is_file(): return p + ".html"
        return p

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
print(f"Serving site/ at http://localhost:{port}")
http.server.ThreadingHTTPServer(("", port), Handler).serve_forever()
