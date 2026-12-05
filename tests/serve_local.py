"""Servidor HTTP local para tests que replica el comportamiento de GitHub Pages:
resuelve rutas sin extensión (.html) si el archivo correspondiente existe.
"""
import sys
import http.server
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class PagesHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        translated = super().translate_path(path)
        p = Path(translated)
        if not p.exists() and not p.suffix:
            candidate = p.with_suffix(".html")
            if candidate.is_file():
                return str(candidate)
        return translated


if __name__ == "__main__":
    import functools
    import os

    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    serve_dir = sys.argv[2] if len(sys.argv) > 2 else str(ROOT)
    os.chdir(serve_dir)
    handler = functools.partial(PagesHTTPRequestHandler, directory=serve_dir)
    # ThreadingHTTPServer (no HTTPServer): el single-thread sirve un subrecurso a la
    # vez y con keep-alive bloquea las demás conexiones del navegador. Las páginas con
    # varios assets (calculadora.html: 3 css + 3 js) no alcanzaban a disparar
    # domcontentloaded y Playwright cortaba a los 30s. Sólo se manifestaba con -n 4,
    # cuando los workers compiten por CPU y la ventana se ensancha.
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    server.serve_forever()
