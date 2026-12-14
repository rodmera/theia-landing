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


def test_home_v2_390px_una_columna_centrada_y_desktop_multicolumna(mobile_page, desktop_page):
    """Contrato v2: en 390px toda la Home v2 colapsa a 1 columna centrada, sin overflow en 1024px y grillas multicolumna en 1280px."""
    from conftest import BASE

    prev_m = mobile_page.viewport_size
    prev_d = desktop_page.viewport_size
    try:
        mobile_page.set_viewport_size({"width": 390, "height": 844})
        mobile_page.goto(f"{BASE}/", wait_until="domcontentloaded")
        mobile_page.evaluate("() => document.fonts.ready")
        mob = mobile_page.evaluate("""() => {
            const vw = window.innerWidth;
            const cx = vw / 2;
            const multi = [];
            document.querySelectorAll('main *').forEach(el => {
                if (el.closest('table') || el.classList.contains('hv2-funnel-row')) return;
                const cs = getComputedStyle(el);
                if (cs.display === 'none' || cs.visibility === 'hidden') return;
                if (cs.display === 'grid' || cs.display === 'inline-grid') {
                    const cols = cs.gridTemplateColumns.trim().split(/\\s+/).filter(Boolean);
                    if (cols.length >= 2) multi.push(el.className || el.tagName);
                }
            });
            const misaligned = [];
            document.querySelectorAll('main h1, main h2.section-title').forEach(h => {
                const r = h.getBoundingClientRect();
                const dx = Math.round((r.left + r.right) / 2 - cx);
                if (Math.abs(dx) > 2) misaligned.push(`${h.tagName}:${dx}px`);
            });
            return { multi, misaligned, overflow: document.documentElement.scrollWidth > vw + 1 };
        }""")
        assert not mob["overflow"], f"Home v2@390 tiene overflow: {mob}"
        assert not mob["multi"], f"Home v2@390 debe ser 1 columna, grids multicolumna: {mob['multi']}"
        assert not mob["misaligned"], f"Home v2@390 títulos descentrados: {mob['misaligned']}"

        desktop_page.set_viewport_size({"width": 1024, "height": 800})
        desktop_page.goto(f"{BASE}/", wait_until="domcontentloaded")
        ov_1024 = desktop_page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth + 1")
        assert not ov_1024, "Home v2@1024 tiene overflow horizontal"

        desktop_page.set_viewport_size({"width": 1280, "height": 800})
        desktop_page.goto(f"{BASE}/", wait_until="domcontentloaded")
        desk = desktop_page.evaluate("""() => {
            const heroCols = getComputedStyle(document.querySelector('#hero .hv2-g-hero')).gridTemplateColumns.trim().split(/\\s+/).length;
            const srvCols = getComputedStyle(document.querySelector('#servicios .hv2-g-2')).gridTemplateColumns.trim().split(/\\s+/).length;
            const wrapMax = getComputedStyle(document.querySelector('#hero .hv2-wrap')).maxWidth;
            return { heroCols, srvCols, wrapMax };
        }""")
        assert desk["heroCols"] == 2 and desk["srvCols"] == 2, f"Home v2@1280 debe usar grillas 2 cols: {desk}"
        assert desk["wrapMax"] == "1200px", f"Home v2@1280 contenedor debe ser 1200px: {desk}"
    finally:
        if prev_m:
            mobile_page.set_viewport_size(prev_m)
        if prev_d:
            desktop_page.set_viewport_size(prev_d)


def test_changed_pages_detects_subfolder_noindex_page(monkeypatch):
    """check-site-layout.py debe reconocer subcarpetas como agendar/index.html -> /agendar/."""
    import importlib.util

    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    spec = importlib.util.spec_from_file_location("check_site_layout", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.page_url("http://127.0.0.1:8080", "/agendar/") == "http://127.0.0.1:8080/agendar/"

    def _fake_run(cmd, **kwargs):
        out = "agendar/index.html\npages-v2.css\n" if "diff" in cmd else ""
        return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr="")

    monkeypatch.setattr(mod.subprocess, "run", _fake_run)
    pages, shared = mod.changed_pages("origin/main")
    assert "/agendar/" in pages, f"changed_pages no detectó /agendar/: {pages}"
    assert "pages-v2.css" in shared

    # Cuando solo cambia un asset compartido (sin agendar/index.html en diff), resolve_urls igual incluye /agendar/.
    def _fake_shared_only(cmd, **kwargs):
        return subprocess.CompletedProcess(cmd, 0, stdout="pages-v2.css\n" if "diff" in cmd else "", stderr="")

    monkeypatch.setattr(mod.subprocess, "run", _fake_shared_only)
    monkeypatch.setattr(mod, "pages_from_sitemap", lambda base: [f"{base}/"])
    urls = mod.resolve_urls("http://127.0.0.1:8080", [], "origin/main")
    assert "http://127.0.0.1:8080/agendar/" in urls, f"resolve_urls omitió /agendar/ ante cambio compartido: {urls}"


def test_check_site_layout_falla_en_http_404(mobile_page):
    """Una URL que responde HTTP 404 debe fallar en check-site-layout.py y no pasar como página válida."""
    from conftest import BASE

    r = subprocess.run(
        [sys.executable, str(SCRIPT), "/ruta-que-no-existe-404/", "--base", BASE, "--widths", "390", "--no-bust"],
        capture_output=True, text=True, timeout=60,
    )
    assert r.returncode != 0, f"Debió fallar en HTTP 404:\n{r.stdout}\n{r.stderr}"
    assert "HTTP 404" in r.stdout, r.stdout


def test_measure_timeout_fallback_and_cleanup(monkeypatch):
    """measure() reintenta load solo ante TimeoutError, no ante errores fatales, y cierra ctx/browser en finally."""
    import importlib.util
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    spec = importlib.util.spec_from_file_location("check_site_layout", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    calls: list[tuple[str, str]] = []
    closed = {"ctx": 0, "browser": 0}

    class _Resp:
        status = 200

    class _FakePage:
        def goto(self, url, wait_until="load", timeout=45000):
            calls.append((url, wait_until))
            if "timeout" in url and wait_until == "networkidle":
                raise PlaywrightTimeoutError("timeout")
            if "fatal" in url:
                raise RuntimeError("net::ERR_CONNECTION_REFUSED")
            return _Resp()

        def evaluate(self, *_a, **_kw):
            return {"gaps": [], "overflow": False, "widows": [], "tables": [], "brokenImgs": []}

        def wait_for_timeout(self, _ms):
            pass

    class _FakeCtx:
        def __init__(self, fail_new_page=False):
            self._fail = fail_new_page

        def new_page(self):
            if self._fail:
                raise RuntimeError("crash al crear página")
            return _FakePage()

        def close(self):
            closed["ctx"] += 1

    class _FakeBrowser:
        def __init__(self, fail_new_page=False):
            self._fail = fail_new_page

        def new_context(self, **_kw):
            return _FakeCtx(self._fail)

        def close(self):
            closed["browser"] += 1

    class _FakePW:
        def __init__(self, fail_new_page=False):
            self.chromium = type("C", (), {"launch": lambda _s: _FakeBrowser(fail_new_page)})()

    results, errors = mod.measure(
        _FakePW(), ["http://x/timeout", "http://x/fatal"], [390], 150, 160, bust=False
    )
    assert len(results) == 1 and results[0]["url"] == "http://x/timeout"
    assert len(errors) == 1 and "ERR_CONNECTION_REFUSED" in errors[0]["error"]
    assert ("http://x/timeout", "networkidle") in calls and ("http://x/timeout", "load") in calls
    assert calls.count(("http://x/fatal", "load")) == 0, "No debe reintentar load ante error no-timeout"
    assert closed == {"ctx": 1, "browser": 1}

    closed["ctx"] = closed["browser"] = 0
    with pytest.raises(RuntimeError, match="crash al crear página"):
        mod.measure(_FakePW(fail_new_page=True), ["http://x/ok"], [390], 150, 160, bust=False)
    assert closed == {"ctx": 1, "browser": 1}, f"ctx/browser no se cerraron tras excepción: {closed}"

