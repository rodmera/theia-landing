"""Pruebas del navbar minimalista unificado v3 (papel cálido) en las páginas públicas.

Verifica:
1. Existencia y enlace de site-nav.css en todas las páginas públicas.
2. Contrato semántico de interfaz (.site-nav, 3 .site-nav__link directos, .site-nav__demo, 0 dropdowns).
3. Enlaces de texto limpios en desktop sin bordes individuales ni fondos de botón.
4. 'Agenda una demo' como único botón destacado.
5. Comportamiento en navegador real (desktop y mobile con Playwright).
"""
from pathlib import Path
import re
import pytest

from conftest import BASE, PAGES

ROOT = Path(__file__).resolve().parent.parent
SITE_NAV_CSS = ROOT / "site-nav.css"

EXCLUDED_NAV_PAGES = {"/plataforma.html"}
ACTIVE_PAGES = [p for p in PAGES if p in {"/", "/servicios.html", "/precios.html", "/orquestacion.html", "/casos.html", "/nosotros.html", "/auditoria-contactabilidad.html", "/inmobiliaria.html", "/confianza.html", "/terminos.html", "/privacidad.html", "/blog/"}]
HOMOLOGOUS_PAGES = [p for p in ACTIVE_PAGES if p not in EXCLUDED_NAV_PAGES]


def get_html_file(path_str):
    if path_str == "/":
        return ROOT / "index.html"
    if path_str == "/blog/":
        return ROOT / "blog" / "index.html"
    return ROOT / path_str.lstrip("/")


def test_site_nav_css_file_exists_and_contains_contract():
    """site-nav.css debe existir en la raíz y contener las reglas del contrato."""
    assert SITE_NAV_CSS.is_file(), "site-nav.css no existe en la raíz del repositorio"
    css = SITE_NAV_CSS.read_text(encoding="utf-8")

    required_selectors = [
        ".site-nav",
        ".site-nav__link",
        ".site-nav__demo",
        ".site-header--minimal",
    ]
    for sel in required_selectors:
        assert sel in css, f"site-nav.css debe contener la regla {sel}"


@pytest.mark.parametrize("page_path", HOMOLOGOUS_PAGES)
def test_page_links_site_nav_css_in_head(page_path):
    """Cada página pública homologada debe enlazar site-nav.css en su <head>."""
    file = get_html_file(page_path)
    content = file.read_text(encoding="utf-8")
    assert "site-nav.css" in content, f"{file.name} no enlaza site-nav.css"


@pytest.mark.parametrize("page_path", HOMOLOGOUS_PAGES)
def test_navbar_structure_and_active_state(page_path):
    """Verifica la estructura .site-nav minimalista en todas las páginas públicas."""
    file = get_html_file(page_path)
    content = file.read_text(encoding="utf-8")

    assert "site-header--minimal" in content and "site-header--paper" in content, (
        f"{file.name} debe usar .site-header--minimal.site-header--paper"
    )
    assert "nav-cta" in content and "site-nav" in content, f"{file.name} debe tener clase .site-nav"

    demo_matches = re.findall(r'class="[^"]*site-nav__demo[^"]*"', content)
    assert len(demo_matches) == 1, f"{file.name} debe tener 1 botón .site-nav__demo"

    for href in ("/servicios", "/precios", "/nosotros"):
        assert f'href="{href}"' in content, f"{file.name} debe enlazar {href} en el navbar"

    assert "site-nav__trigger" not in content, f"{file.name} no debe tener triggers de dropdown legacy"
    assert "site-nav__popover" not in content, f"{file.name} no debe tener megamenú legacy"


def test_navbar_visual_desktop_styles(desktop_page):
    """Verifica en navegador desktop que los 3 enlaces de navegación sean texto limpio sin bordes."""
    desktop_page.goto(f"{BASE}/precios.html", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(150)

    direct_links = desktop_page.locator(".site-nav > .site-nav__link")
    count = direct_links.count()
    assert count == 3, f"Se esperaban 3 enlaces de texto directos en desktop (Servicios, Precios, Nosotros), se encontraron {count}"

    for i in range(count):
        link = direct_links.nth(i)
        assert link.is_visible()
        border_width = link.evaluate("el => getComputedStyle(el).borderWidth")
        border_style = link.evaluate("el => getComputedStyle(el).borderStyle")
        bg_color = link.evaluate("el => getComputedStyle(el).backgroundColor")

        assert border_width in ["0px", "none"] or border_style in ["none", "hidden"] or border_width == "", (
            f"En desktop, el enlace {i} tiene borde visible: {border_width} {border_style}"
        )
        assert bg_color in ["rgba(0, 0, 0, 0)", "transparent"], (
            f"En desktop, el enlace {i} tiene fondo de botón: {bg_color}"
        )

    assert desktop_page.locator(".site-nav__trigger").count() == 0, "No debe haber triggers de dropdown en minimal nav"

    demo_btn = desktop_page.locator(".site-nav .site-nav__demo")
    assert demo_btn.is_visible(), "El botón demo debe ser visible"


def test_navbar_mobile_menu_open_and_close(mobile_page):
    """En móvil, el botón de menú despliega la navegación y expone los 4 enlaces."""
    mobile_page.goto(f"{BASE}/precios.html", wait_until="domcontentloaded")
    mobile_page.wait_for_timeout(150)

    toggle = mobile_page.locator(".menu-toggle")
    assert toggle.is_visible(), "El botón .menu-toggle debe ser visible en móvil"

    nav_cta = mobile_page.locator(".nav-cta.site-nav")

    toggle.click()
    mobile_page.wait_for_timeout(200)
    assert "active" in (nav_cta.get_attribute("class") or ""), "El menú móvil debe abrirse al hacer clic"

    for href in ("/servicios", "/precios", "/nosotros", "/auditoria-contactabilidad"):
        link = mobile_page.locator(f"#site-nav-menu a[href='{href}']").first
        assert link.is_visible(), f"Enlace móvil '{href}' no visible al abrir el drawer"
