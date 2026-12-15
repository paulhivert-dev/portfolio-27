#!/usr/bin/env python3
"""Sert le dossier des maquettes en local, sans cache (sinon le navigateur
garde une version périmée après chaque édition).

    python3 serve.py            # sert ./maquette sur http://127.0.0.1:4610
"""
import http.server, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maquette')
PORT = 4610


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_header(self, key, value):
        if key in ("Last-Modified", "ETag"):
            return
        super().send_header(key, value)


if __name__ == '__main__':
    os.chdir(sys.argv[1] if len(sys.argv) > 1 else ROOT)
    print(f"http://127.0.0.1:{PORT}/")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
