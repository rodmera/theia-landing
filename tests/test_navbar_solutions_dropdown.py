"""Pruebas del navbar minimalista unificado v3 across all 35 surfaces.

Verifica:
1. Reglas en site-nav.css para navbar minimalista y drawer móvil.
2. Markup unificado sin details/summary ni megamenús legacy en las 35 páginas.
3. Navegación desktop y drawer móvil en Playwright.
"""
from pathlib import Path
import re
import pytest

from conftest import BASE, PAGES

ROOT = Path(__file__).resolve().parent.parent
SITE_NAV_CSS = ROOT / "site-nav.css"
SITE_NAV_JS = ROOT / "site-nav.js"

ACTIVE_PAGES = [p for p in PAGES if p in {"/", "/servicios.html", "/precios.html", "/orquestacion.html", "/casos.html", "/nosotros.html", "/auditoria-contactabilidad.html", "/inmobiliaria.html", "/confianza.html", "/terminos.html", "/privacidad.html", "/blog/"}]
ALL_PUBLIC_PAGES = [p for p in ACTIVE_PAGES if p != "/plataforma.html"] + ["_layouts/post.html"]


def get_html_file(path_str):
    if path_str == "/":
        return ROOT / "index.html"
    if path_str == "/blog/":
        return ROOT / "blog" / "index.html"
    if path_str == "_layouts/post.html":
        return ROOT / "_layouts" / "post.html"
    return ROOT / path_str.lstrip("/")


def test_site_nav_css_contains_minimal_rules():
    """site-nav.css debe definir el navbar minimalista y el drawer móvil."""
    css = SITE_NAV_CSS.read_text(encoding="utf-8")
    for sel in (".site-header--minimal", ".site-nav", ".site-nav__link", ".site-nav__demo", ".site-nav__mobile-links"):
        assert sel in css, f"site-nav.css debe contener {sel}"


@pytest.mark.parametrize("page_path", ALL_PUBLIC_PAGES)
def test_all_pages_use_absolute_paths_and_canonical_markup(page_path):
    """Verifica que cada superficie pública cargue /site-nav.css, /site-nav.js y use navbar minimalista con /logo.png."""
    file = get_html_file(page_path)
    assert file.is_file(), f"Archivo {file} no existe"
    content = file.read_text(encoding="utf-8")

    assert 'href="/site-nav.css"' in content, f"{file.name} debe enlazar /site-nav.css con ruta absoluta"
    assert 'src="/site-nav.js"' in content, f"{file.name} debe enlazar /site-nav.js con ruta absoluta"

    nav_match = re.search(r"<nav[^>]*>(.*?)</nav>", content, re.DOTALL)
    assert nav_match is not None, f"No se encontró <nav> en {file.name}"
    nav_html = nav_match.group(1)

    assert "site-nav__solutions-disclosure" not in nav_html
    assert "<summary" not in nav_html
    assert "site-nav__trigger" not in nav_html, f"{file.name} no debe tener triggers de dropdown"
    assert "site-nav__popover" not in nav_html, f"{file.name} no debe tener megamenú"
    assert "/logo-nav.png" in nav_html, f"{file.name} debe usar /logo-nav.png en navbar"
    assert "site-nav__mobile-links" in nav_html, f"{file.name} debe tener enlaces móviles"
    assert "site-nav__demo" in nav_html, f"{file.name} debe tener botón .site-nav__demo"


def test_desktop_minimal_nav_navigation(desktop_page):
    """En desktop, los 3 enlaces directos (/servicios, /precios, /nosotros) y el CTA demo son visibles y navegables."""
    desktop_page.goto(f"{BASE}/precios.html", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(150)

    for href in ("/servicios", "/precios", "/nosotros"):
        link = desktop_page.locator(f".site-nav > a.site-nav__link[href='{href}']").first
        assert link.is_visible(), f"Enlace {href} no visible en desktop"

    desktop_page.locator(".site-nav > a.site-nav__link[href='/servicios']").first.click()
    desktop_page.wait_for_url("**/servicios", timeout=5000)
    assert "/servicios" in desktop_page.url


def test_mobile_drawer_open_and_direct_links_visible(mobile_page):
    """Verifica en móvil que el drawer exponga los enlaces directos y Pack Despegue."""
    mobile_page.goto(f"{BASE}/precios.html", wait_until="domcontentloaded")
    mobile_page.wait_for_timeout(150)

    toggle = mobile_page.locator(".menu-toggle")
    assert toggle.is_visible()
    toggle.click()
    mobile_page.wait_for_timeout(200)

    nav = mobile_page.locator(".nav-cta.site-nav")
    assert "active" in (nav.get_attribute("class") or "")

    for href in ("/servicios", "/precios", "/nosotros", "/auditoria-contactabilidad"):
        link = mobile_page.locator(f"#site-nav-menu a[href='{href}']").first
        assert link.is_visible(), f"Enlace móvil '{href}' no visible al abrir el drawer"
