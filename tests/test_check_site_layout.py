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


BAD_SPEC = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1"><body style="margin:0;font:16px sans-serif">
<main style="padding:16px">
<h1 style="font-size:24px;margin:0">Titulo H1</h1>
<h2 style="font-size:26px;margin:0">Subtitulo H2 mayor que H1</h2>
<p style="font-size:13px;margin-left:0">Texto muy pequeno bajo 16px.</p>
<p style="font-size:16px;margin-left:20px">Parrafo desplazado 1.</p>
<p style="font-size:16px;margin-left:50px">Parrafo desplazado 2.</p>
<a href="#x" style="display:inline-block;height:24px;line-height:24px">Boton chico</a>
<div style="position:fixed;top:0;left:0;width:200px;height:60px;background:#000;color:#fff">Fijo encima</div>
</main></body>"""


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


def test_detecta_criterios_spec_extendidos(tmp_path):
    r = run(tmp_path, BAD_SPEC, "bad_spec.html")
    if r.returncode == 2:
        pytest.skip("chromium de Playwright no disponible")
    assert r.returncode == 1, r.stdout + r.stderr
    for kind in ("cuerpo", "tap", "jerarquia", "eje", "tapado"):
        assert kind in r.stdout, r.stdout


def test_detecta_desalineacion_movil_v3(tmp_path):
    bad_center = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1">
<body class="theme-paper" style="margin:0;font:16px sans-serif"><main>
<section class="hero" style="padding:24px"><h1 style="font-size:36px;text-align:center">Titulo</h1>
<a href="#x" class="btn" style="display:inline-flex;align-items:center;height:48px">Agenda una demo</a></section>
<section class="cta-final" style="padding:0"><div class="abono-box" style="padding:24px;width:100%;box-sizing:border-box">
<a href="#y" class="btn" style="display:inline-flex;align-items:center;height:48px">Demo</a></div></section>
</main></body>"""
    r = run(tmp_path, bad_center, "bad_center.html")
    if r.returncode == 2:
        pytest.skip("chromium de Playwright no disponible")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "centrado_movil" in r.stdout, r.stdout


def test_detecta_descentrado_eje_v3(tmp_path):
    bad_axis = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1">
<body class="theme-paper" style="margin:0;font:16px sans-serif"><main>
<section style="padding:24px"><h1 style="font-size:36px;width:200px;margin:0">Titulo corrido</h1></section>
</main></body>"""
    r = run(tmp_path, bad_axis, "bad_axis.html")
    if r.returncode == 2:
        pytest.skip("chromium de Playwright no disponible")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "eje" in r.stdout and "h1 dx=" in r.stdout, r.stdout


def test_detecta_grid_multicolumna_v3(tmp_path):
    bad_grid = """<!doctype html><meta name=viewport content="width=device-width,initial-scale=1">
<body class="theme-paper" style="margin:0;font:16px sans-serif"><main>
<section style="padding:24px;text-align:center"><h1 style="font-size:36px;margin:0 auto">Titulo centrado</h1>
<div class="two-cols" style="display:grid;grid-template-columns:1fr 1fr;gap:16px"><div>A</div><div>B</div></div>
</section></main></body>"""
    r = run(tmp_path, bad_grid, "bad_grid.html")
    if r.returncode == 2:
        pytest.skip("chromium de Playwright no disponible")
    assert r.returncode == 1, r.stdout + r.stderr
    assert "eje" in r.stdout and "grid 2 cols" in r.stdout, r.stdout
