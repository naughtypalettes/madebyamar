#!/usr/bin/env python3
"""Local preview server for site/ that resolves clean URLs like GitHub Pages does:
/contact serves contact.html. Trailing-slash URLs such as /contact/ redirect to /contact.
Usage: python3 scripts/serve.py [port]"""
import http.server, pathlib, sys
from urllib.parse import urlsplit, urlunsplit

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(SITE), **k)
    def do_GET(self):
        parts = urlsplit(self.path)
        path = parts.path
        if path != "/" and path.endswith("/"):
            dest = urlunsplit(("", "", path.rstrip("/"), parts.query, parts.fragment))
            self.send_response(301)
            self.send_header("Location", dest)
            self.end_headers()
            return
        return super().do_GET()
    def do_HEAD(self):
        parts = urlsplit(self.path)
        path = parts.path
        if path != "/" and path.endswith("/"):
            dest = urlunsplit(("", "", path.rstrip("/"), parts.query, parts.fragment))
            self.send_response(301)
            self.send_header("Location", dest)
            self.end_headers()
            return
        return super().do_HEAD()
    def translate_path(self, path):
        p = super().translate_path(path)
        if not pathlib.Path(p).exists() and pathlib.Path(p + ".html").is_file(): return p + ".html"
        return p

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
print(f"Serving site/ at http://localhost:{port}")
http.server.ThreadingHTTPServer(("", port), Handler).serve_forever()
