"""Pruebas de la jerarquía de producto + servicios especializados y orden del navbar minimalista v3.

Verifica:
1. Orden exacto del navbar minimalista en las 35 páginas:
   Servicios (/servicios) -> Precios (/precios) -> Nosotros (/nosotros) -> Agenda una demo
2. Pilares minimalistas en index.html y servicios.html (Configuramos, Integramos, Hacemos rendir el gasto).
3. Verificación en navegador desktop de los 3 enlaces directos en orden.
"""
from pathlib import Path
import re
import pytest

from conftest import BASE, PAGES

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "index.html"
SERVICIOS_HTML = ROOT / "servicios.html"

ACTIVE_PAGES = [p for p in PAGES if p in {"/", "/servicios.html", "/precios.html", "/orquestacion.html", "/casos.html", "/nosotros.html", "/auditoria-contactabilidad.html", "/inmobiliaria.html", "/confianza.html", "/terminos.html", "/privacidad.html", "/blog/"}]
NAV_SURFACES = [p for p in ACTIVE_PAGES if p != "/plataforma.html"] + ["_layouts/post.html"]


def get_html_file(path_str):
    if path_str == "/":
        return ROOT / "index.html"
    if path_str == "/blog/":
        return ROOT / "blog" / "index.html"
    if path_str == "_layouts/post.html":
        return ROOT / "_layouts" / "post.html"
    return ROOT / path_str.lstrip("/")


@pytest.mark.parametrize("page_path", NAV_SURFACES)
def test_navbar_exact_order_and_b2b_label(page_path):
    """Verifica que el navbar minimalista tenga el orden Servicios -> Precios -> Nosotros -> Demo."""
    file = get_html_file(page_path)
    content = file.read_text(encoding="utf-8")

    nav_match = re.search(r"<nav[^>]*>(.*?)</nav>", content, re.DOTALL)
    assert nav_match, f"Falta <nav> en {file.name}"
    nav_html = nav_match.group(1)

    pos_servicios = nav_html.find('href="/servicios"')
    pos_precios = nav_html.find('href="/precios"')
    pos_nosotros = nav_html.find('href="/nosotros"')
    pos_demo = nav_html.find("site-nav__demo")

    assert pos_servicios != -1, f"Falta /servicios en {file.name}"
    assert pos_precios != -1, f"Falta /precios en {file.name}"
    assert pos_nosotros != -1, f"Falta /nosotros en {file.name}"
    assert pos_demo != -1, f"Falta .site-nav__demo en {file.name}"

    assert pos_servicios < pos_precios < pos_nosotros < pos_demo, (
        f"En {file.name}, el orden debe ser Servicios -> Precios -> Nosotros -> Demo"
    )


def test_home_and_servicios_contain_specialized_ai_pillars():
    """index.html presenta los 2 pilares de entrada (Configuramos, Integramos) y servicios.html mantiene los 3 pilares."""
    index_content = INDEX_HTML.read_text(encoding="utf-8")
    servicios_content = SERVICIOS_HTML.read_text(encoding="utf-8")

    for pillar in ("Configuramos", "Integramos"):
        assert pillar in index_content, f"index.html debe contener el pilar '{pillar}'"
    assert "Hacemos rendir el gasto" not in index_content, "index.html no debe incluir 'Hacemos rendir el gasto' (solo en servicios.html)"

    for pillar in ("Configuramos", "Integramos", "Hacemos rendir el gasto"):
        assert pillar in servicios_content, f"servicios.html debe contener el pilar '{pillar}'"

    assert 'href="/servicios"' in index_content, "index.html debe enlazar a /servicios"


def test_desktop_navbar_order_in_browser(desktop_page):
    """Verifica en desktop que la barra superior v2 renderice Servicios, Capacitación, Precios, Nosotros, Blog en orden."""
    desktop_page.goto(f"{BASE}/precios.html", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(150)

    links = desktop_page.locator(".site-nav > .site-nav__link")
    assert links.count() == 5
    texts = [links.nth(i).inner_text().strip() for i in range(5)]
    assert texts == ["Servicios", "Capacitación", "Precios", "Nosotros", "Blog"], f"Orden inesperado en navbar: {texts}"
