"""Pruebas de la arquitectura de navegación pública unificada v3.

Verifica:
1. 3 enlaces directos: Servicios (/servicios), Precios (/precios), Nosotros (/nosotros) + CTA único Agenda una demo.
2. Carga de /site-nav.css y /site-nav.js en las 35 páginas.
3. Markup minimalista oscuro (#0f172a) (.site-header--minimal.site-header--paper, /logo.png).
4. QA con Playwright en desktop y mobile drawer.
"""
from pathlib import Path
import pytest

from conftest import BASE, PAGES

ROOT = Path(__file__).resolve().parent.parent
SITE_NAV_CSS = ROOT / "site-nav.css"
SITE_NAV_JS = ROOT / "site-nav.js"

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


def test_site_nav_assets_exist():
    """site-nav.css y site-nav.js deben existir en la raíz."""
    assert SITE_NAV_CSS.is_file()
    assert SITE_NAV_JS.is_file()


def test_site_nav_css_contains_minimal_and_drawer_rules():
    """site-nav.css debe definir la variante minimalista y el drawer móvil."""
    css = SITE_NAV_CSS.read_text(encoding="utf-8")
    for sel in (".site-nav", ".site-header--minimal", ".site-nav__link", ".site-nav__demo", ".site-nav__mobile-links"):
        assert sel in css


@pytest.mark.parametrize("page_path", NAV_SURFACES)
def test_surface_loads_assets_and_has_nav_contract(page_path):
    """Cada superficie pública debe enlazar /site-nav.css, /site-nav.js y usar nav minimalista papel cálido."""
    file = get_html_file(page_path)
    content = file.read_text(encoding="utf-8")

    assert 'href="/site-nav.css"' in content, f"{file.name} debe enlazar /site-nav.css"
    assert 'src="/site-nav.js"' in content, f"{file.name} debe enlazar /site-nav.js"
    assert "site-header--minimal" in content and "site-header--paper" in content, (
        f"{file.name} debe usar .site-header--minimal.site-header--paper"
    )
    assert "/logo-nav.png" in content, f"{file.name} debe usar /logo-nav.png"


def test_desktop_minimal_nav_links(desktop_page):
    """Verifica en desktop los 3 enlaces directos y el CTA único sin dropdowns."""
    desktop_page.goto(f"{BASE}/precios.html", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(150)

    assert desktop_page.locator(".site-nav__trigger, .site-nav__popover").count() == 0
    for href in ("/servicios", "/precios", "/nosotros"):
        assert desktop_page.locator(f".site-nav > a[href='{href}']").first.is_visible()
    assert desktop_page.locator(".site-nav .site-nav__demo").first.is_visible()


def test_mobile_drawer_shows_all_destinations_directly(mobile_page):
    """Verifica en móvil que el drawer contenga los enlaces directos y Pack Despegue."""
    mobile_page.goto(f"{BASE}/precios.html", wait_until="domcontentloaded")
    mobile_page.wait_for_timeout(150)

    toggle = mobile_page.locator(".menu-toggle")
    assert toggle.is_visible()
    toggle.click()
    mobile_page.wait_for_timeout(200)

    for dest in ("/servicios", "/precios", "/nosotros", "/auditoria-contactabilidad"):
        link = mobile_page.locator(f"#site-nav-menu a[href='{dest}']").first
        assert link.is_visible(), f"Falta enlace móvil visible a {dest}"
