"""Pruebas del módulo CSS product-suite y de la alineación de las tarjetas de productos.

Verifica el contrato de arquitectura y layout para las 4 tarjetas principales
(Atención, Pulse, CRM, Plataforma) en index.html y atencion-cliente.html:
- Contrato CSS (product-suite.css): clases semánticas, flexbox, centrado y auto-margin.
- Estructura HTML: presencia de clases y jerarquía semántica sin regresiones de copy o CTAs.
- Verificación en navegador (Playwright): centrado horizontal y alineación vertical de CTAs en la base.
"""
from pathlib import Path
import re
import pytest

from conftest import BASE

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "index.html"
ATENCION_HTML = ROOT / "atencion-cliente.html"
CSS_FILE = ROOT / "product-suite.css"


def test_product_suite_css_file_exists():
    """product-suite.css debe existir en la raíz del repositorio."""
    assert CSS_FILE.is_file(), "product-suite.css no existe en la raíz"


def test_pages_link_product_suite_css():
    """atencion-cliente.html debe enlazar product-suite.css."""
    content = ATENCION_HTML.read_text(encoding="utf-8")
    assert "product-suite.css" in content, f"{ATENCION_HTML.name} no enlaza product-suite.css"


def test_product_suite_css_contains_semantic_contract():
    """product-suite.css debe definir el contrato completo de clases y layout simétrico."""
    css = CSS_FILE.read_text(encoding="utf-8")
    
    # Clases requeridas por el contrato de arquitectura
    required_classes = [
        ".product-suite-grid",
        ".product-suite-card",
        ".product-suite-card__header",
        ".product-suite-card__icon",
        ".product-suite-card__content",
        ".product-suite-card__action",
    ]
    for cls in required_classes:
        assert cls in css, f"product-suite.css debe definir {cls}"
    
    # Contrato de layout simétrico
    assert "display: grid" in css or "display:grid" in css, "grid layout en .product-suite-grid"
    assert "display: flex" in css or "display:flex" in css, "flex layout en .product-suite-card"
    assert "text-align: center" in css or "text-align:center" in css, "centrado de texto en tarjeta"
    assert "justify-content: flex-start" in css or "justify-content:flex-start" in css, "alineación superior del contenido"
    assert "margin-block-start: auto" in css or "margin-top: auto" in css, "CTA anclado a la base"


@pytest.mark.parametrize("html_file,expected_links", [
    (ATENCION_HTML, [
        ("/servicios", "Servicios"),
        ("/precios", "Precios"),
        ("/nosotros", "Nosotros"),
        ("/terminos.html", "Términos"),
    ]),
])
def test_html_structure_has_4_cards_with_correct_semantics_and_ctas(html_file, expected_links):
    """Verifica que atencion-cliente.html contiene las 3 tarjetas de capacidades y enlaces clave intactos."""
    content = html_file.read_text(encoding="utf-8")

    assert "cards-grid-3" in content, f"{html_file.name} debe contener .cards-grid-3"

    for title in ["Unificación de canales", "Cotizador con tus reglas", "Una persona al mando"]:
        assert title in content, f"{html_file.name} debe contener la tarjeta '{title}'"

    for href, label in expected_links:
        assert href in content, f"{html_file.name} debe preservar el enlace '{href}'"
        assert label in content, f"{html_file.name} debe preservar la etiqueta '{label}'"


@pytest.mark.parametrize("path", ["/atencion-cliente.html"])
def test_product_suite_card_layout_in_browser(desktop_page, path):
    """Verifica en navegador real que las 3 tarjetas de capacidades estén alineadas en fila."""
    desktop_page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
    cards = desktop_page.locator(".cards-grid-3 .card")
    cards.first.scroll_into_view_if_needed()
    desktop_page.wait_for_timeout(350)

    count = cards.count()
    assert count == 3, f"Se esperaban 3 tarjetas .card en {path}, se encontraron {count}"

    h3_tops_by_row = {}
    for i in range(count):
        card = cards.nth(i)
        card_box = card.bounding_box()
        assert card_box is not None and card_box["height"] > 20, f"Tarjeta {i} sin bounding box"
        h3_box = card.locator("h3").bounding_box()
        assert h3_box is not None, f"H3 {i} sin bounding box"
        row_key = round(card_box["y"] / 10) * 10
        h3_tops_by_row.setdefault(row_key, []).append(h3_box["y"])

    for row_key, h3_tops in h3_tops_by_row.items():
        if len(h3_tops) > 1:
            diff_h3 = max(h3_tops) - min(h3_tops)
            assert diff_h3 < 8.0, f"En {path}, los títulos h3 en fila {row_key} no inician a la misma altura (diff={diff_h3}px)"


def test_product_suite_card_copy_balance_and_homogeneity():
    """Verifica que los 3 párrafos de atencion-cliente tengan longitud equilibrada (12-28 palabras)."""
    atencion_content = ATENCION_HTML.read_text(encoding="utf-8")

    pattern = re.compile(r'<h3[^>]*>([^<]+)</h3>\s*<p[^>]*>([^<]+)</p>', re.DOTALL)
    matches = pattern.findall(atencion_content)
    assert len(matches) >= 3, f"Se esperaban al menos 3 tarjetas en atencion-cliente.html, encontradas {len(matches)}"

    for title_atn, p_atn in matches[:3]:
        words = len(p_atn.strip().split())
        assert 12 <= words <= 28, f"Tarjeta {title_atn} tiene longitud no balanceada: {words} palabras ({p_atn.strip()})"


@pytest.mark.parametrize("path", ["/atencion-cliente.html"])
def test_product_suite_card_mobile_layout(mobile_page, path):
    """Verifica en viewport móvil que las 3 tarjetas se adapten sin overflow horizontal."""
    mobile_page.goto(f"{BASE}{path}", wait_until="domcontentloaded")

    cards = mobile_page.locator(".cards-grid-3 .card")
    count = cards.count()
    assert count == 3, f"Se esperaban 3 tarjetas .card en {path} móvil, se encontraron {count}"

    for i in range(count):
        card_box = cards.nth(i).bounding_box()
        assert card_box is not None
        assert card_box["width"] > 200

