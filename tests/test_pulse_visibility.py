"""Pruebas de visibilidad y propuesta de valor de TheIA Pulse (/pulse.html).

Verifica:
1. /pulse.html existe, carga con HTTP 200 y 1 <h1>.
2. /atencion-cliente.html enlaza a /pulse como pieza del paraguas.
3. sitemap.xml registra https://theia.cl/pulse.
"""
from pathlib import Path
from conftest import BASE

ROOT = Path(__file__).resolve().parent.parent


def test_pulse_page_exists_and_linked_in_ecosystem():
    """pulse.html existe, aparece en sitemap.xml y es enlazado desde atencion-cliente.html."""
    pulse_html = ROOT / "pulse.html"
    assert pulse_html.is_file(), "pulse.html no existe"
    content = pulse_html.read_text(encoding="utf-8")
    assert "Pulse" in content

    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    assert "https://theia.cl/pulse" in sitemap, "sitemap.xml debe incluir /pulse"

    atencion = (ROOT / "atencion-cliente.html").read_text(encoding="utf-8")
    assert 'href="/pulse"' in atencion, "atencion-cliente.html debe enlazar a /pulse"


def test_pulse_page_loads_in_browser(desktop_page):
    """Verifica en desktop que /pulse.html cargue correctamente con <h1> y navbar unificado."""
    resp = desktop_page.goto(f"{BASE}/pulse.html", wait_until="domcontentloaded")
    assert resp and resp.ok
    assert desktop_page.locator("h1").count() == 1
    assert desktop_page.locator("nav.site-header--minimal.site-header--paper").is_visible()
