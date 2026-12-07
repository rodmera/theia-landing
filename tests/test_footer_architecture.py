"""
test_footer_architecture.py — Verificación de Arquitectura y Layout del Footer Unificado v3 (3 Columnas, papel cálido).

Contratos validados:
1. Existencia y enlace de /site-footer.css en todas las páginas con footer.
2. Estructura unificada de 3 columnas (.site-footer--minimal.site-footer--paper): Marca (/logo.png), Navegación, Contacto (email + WhatsApp + Instagram, SIN LinkedIn).
3. Barra inferior (.footer-bottom) con copyright y enlaces legales (/privacidad, /terminos.html, /confianza).
4. Layout visual en Desktop (1366x768) y Mobile (390x844) sin overflow horizontal.
5. Secciones redundantes ocultas en index.html.
"""
import pytest
from conftest import BASE, ROOT

SITE_FOOTER_CSS = ROOT / "site-footer.css"

HTML_FILES_WITH_FOOTER = sorted(
    [f for f in ROOT.glob("*.html") if f.name in {"index.html", "servicios.html", "precios.html", "orquestacion.html", "casos.html", "nosotros.html", "auditoria-contactabilidad.html", "inmobiliaria.html", "confianza.html", "terminos.html", "privacidad.html"}]
    + [ROOT / "blog" / "index.html", ROOT / "_layouts" / "post.html"]
)


def test_site_footer_css_exists_and_has_rules():
    """site-footer.css debe existir en la raíz y contener las reglas del contrato."""
    assert SITE_FOOTER_CSS.is_file(), "site-footer.css no existe en la raíz del repositorio"
    css = SITE_FOOTER_CSS.read_text(encoding="utf-8")

    required_selectors = [
        "footer",
        ".footer-inner",
        ".footer-col",
        ".footer-col--brand",
        ".footer-links-group",
        ".footer-bottom",
        ".footer-legal-links",
        "@media (max-width: 960px)",
        "@media (max-width: 560px)",
    ]
    for sel in required_selectors:
        assert sel in css, f"site-footer.css debe contener la regla o media query '{sel}'"


def test_all_pages_link_site_footer_css():
    """Todas las 35 páginas deben enlazar /site-footer.css en su <head>."""
    assert len(HTML_FILES_WITH_FOOTER) == 13, f"Se esperaban 13 páginas, encontradas {len(HTML_FILES_WITH_FOOTER)}"
    for html_file in HTML_FILES_WITH_FOOTER:
        content = html_file.read_text(encoding="utf-8")
        assert "site-footer.css" in content, f"{html_file.name} debe enlazar /site-footer.css"


def test_minimal_pages_have_3_column_footer_without_linkedin():
    """Las páginas usan footer índigo DS v3: 4 columnas en Home v2 (con NVIDIA) y 3 en internas, sin LinkedIn."""
    for html_file in HTML_FILES_WITH_FOOTER:
        content = html_file.read_text(encoding="utf-8")
        is_home = html_file == ROOT / "index.html"
        expected_class = "site-footer--home-v2" if is_home else "site-footer--minimal"
        expected_cols = 4 if is_home else 3
        assert expected_class in content, f"{html_file.name} debe usar .{expected_class}"
        assert "site-footer--paper" in content, f"{html_file.name} debe usar .site-footer--paper"
        assert "/logo-nav.png" in content, f"{html_file.name} debe usar /logo-nav.png"
        foot_start = content.rfind("<footer")
        assert foot_start != -1, f"{html_file.name} sin <footer>"
        foot_html = content[foot_start:]
        assert "linkedin" not in foot_html.lower(), f"{html_file.name} no debe contener LinkedIn en footer"
        assert "/privacidad" in foot_html, f"{html_file.name} debe enlazar /privacidad"
        assert "/terminos.html" in foot_html, f"{html_file.name} debe enlazar /terminos.html"
        assert "/confianza" in foot_html, f"{html_file.name} debe enlazar /confianza"
        assert "wa.me/12063858350" in foot_html, f"{html_file.name} debe enlazar WhatsApp +1 206 en footer"
        assert foot_html.count('class="footer-col') == expected_cols, f"{html_file.name} debe tener {expected_cols} .footer-col"


@pytest.mark.parametrize("path", ["/", "/servicios.html", "/precios.html", "/inmobiliaria"])
def test_footer_minimal_layout_playwright(desktop_page, mobile_page, path):
    """Verifica el footer índigo en desktop (4 cols Home v2, 3 bloques apilados internas) y sin overflow en mobile."""
    desktop_page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
    is_home = path == "/"
    sel = "footer.site-footer--home-v2" if is_home else "footer.site-footer--minimal"
    footer = desktop_page.locator(sel)
    assert footer.is_visible(), f"Footer {sel} no visible en {path}"
    cols = footer.locator(".footer-col")
    expected = 4 if is_home else 3
    assert cols.count() == expected, f"Se esperaban {expected} bloques en {path}, encontrados {cols.count()}"
    boxes = [cols.nth(i).bounding_box() for i in range(expected)]
    assert all(b is not None for b in boxes)
    if is_home:
        assert boxes[0]["x"] < boxes[1]["x"] < boxes[2]["x"] < boxes[3]["x"], "Footer Home v2 debe desplegar 4 columnas en desktop"
    else:
        assert boxes[0]["y"] < boxes[1]["y"] < boxes[2]["y"], f"Bloques del footer no apilados en columna única en {path}"
    assert footer.locator(".footer-bottom").is_visible()

    mobile_page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
    scroll_w = mobile_page.evaluate("document.documentElement.scrollWidth")
    inner_w = mobile_page.evaluate("window.innerWidth")
    assert scroll_w <= inner_w + 1, f"Overflow horizontal en {path}: {scroll_w} > {inner_w}"


def test_condensed_footer_and_hidden_sections_contract(desktop_page, mobile_page):
    """Verifica que las secciones redundantes de index.html no estén visibles en desktop y mobile."""
    for page, label in ((desktop_page, "desktop"), (mobile_page, "mobile")):
        page.goto(f"{BASE}/", wait_until="domcontentloaded")
        page.wait_for_timeout(150)
        assert not page.locator(".acompanamiento-section").is_visible(), (
            f".acompanamiento-section debe estar oculta en {label}"
        )
        assert not page.locator(".triada-productos-section").is_visible(), (
            f".triada-productos-section debe estar oculta en {label}"
        )
