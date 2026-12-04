"""Humo del chequeo de layout: detecta defectos conocidos y deja pasar una página sana."""
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("playwright.sync_api")
SCRIPT = Path(__file__).resolve().parent.parent / "tools" / "check-site-layout.py"

BAD = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><body style="margin:0;font:16px sans-serif">
<h1 style="width:260px;margin:0">Un titulo largo que termina solo</h1><p>Texto</p>
<div style="height:400px"></div><p>Despues de un hueco enorme</p>
<table style="width:900px"><tr><td>a</td><td>b</td></tr></table>
<img src="no-existe.png" alt="roto" width=40 height=40></body>"""
GOOD = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><body style="margin:0;font:16px sans-serif">
<h1 style="margin:0">Titulo corto</h1><p>Texto de una pagina sana.</p><p>Otro parrafo breve.</p></body>"""


def run(tmp_path, html, name):
    f = tmp_path / name
    f.write_text(html, "utf-8")
    return subprocess.run([sys.executable, str(SCRIPT), f.as_uri(), "--widths", "390", "--no-bust"],
                          capture_output=True, text=True, timeout=120)


def test_detecta_defectos(tmp_path):
    r = run(tmp_path, BAD, "bad.html")
    if r.returncode == 2:
        pytest.skip("chromium de Playwright no disponible: " + r.stderr[-200:])
    assert r.returncode == 1, r.stdout + r.stderr
    for kind in ("hueco", "tabla", "img_rota"):
        assert kind in r.stdout, r.stdout


def test_pagina_sana_pasa(tmp_path):
    r = run(tmp_path, GOOD, "good.html")
    if r.returncode == 2:
        pytest.skip("chromium de Playwright no disponible")
    assert r.returncode == 0, r.stdout + r.stderr
