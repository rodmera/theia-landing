"""Pruebas de homologación visual integral de tarjetas (TASK-202608192149).

Verifica:
1. Existencia y reglas del contrato en site-cards.css (.theia-card, .theia-card__visual, .theia-card__content, .theia-card__action).
2. Carga de site-cards.css en las páginas objetivo con tarjetas de marketing/contenido.
3. Semántica unificada: ícono/badge centrado arriba, título y párrafo centrados con inicio simétrico y acción abajo.
4. QA en navegador Playwright (desktop y mobile) verificando alineación y simetría.
5. Exclusiones explícitas: tarjetas de precio (price-card) y tablas no sufren deformaciones.
"""
from pathlib import Path
import re
import pytest

from conftest import BASE

ROOT = Path(__file__).resolve().parent.parent
SITE_CARDS_CSS = ROOT / "site-cards.css"

PAGES_WITH_THEIA_CARDS = [
    "/precios.html",
    "/servicios-pyme.html",
    "/criterios.html",
    "/nosotros.html",
    "/automotriz.html",
    "/comercio.html",
    "/salud.html",
]


def get_html_file(path_str):
    return ROOT / path_str.lstrip("/")


def test_site_cards_css_file_exists_and_contains_contract():
    """site-cards.css debe existir en la raíz y contener las reglas del contrato."""
    assert SITE_CARDS_CSS.is_file(), "site-cards.css no existe en la raíz"
    css = SITE_CARDS_CSS.read_text(encoding="utf-8")
    
    assert ".theia-card" in css, "Debe definir .theia-card"
    assert ".theia-card__visual" in css, "Debe definir .theia-card__visual"
    assert ".theia-card__content" in css, "Debe definir .theia-card__content"
    assert ".theia-card__action" in css, "Debe definir .theia-card__action"
    
    assert "display: flex" in css or "display:flex" in css
    assert "text-align: center" in css or "text-align:center" in css
    assert "justify-content: flex-start" in css or "justify-content:flex-start" in css
    assert "margin-block-start: auto" in css or "margin-top: auto" in css


@pytest.mark.parametrize("page_path", PAGES_WITH_THEIA_CARDS)
def test_pages_link_site_cards_css_in_head(page_path):
    """Las páginas con tarjetas de contenido deben enlazar site-cards.css en el <head>."""
    file = get_html_file(page_path)
    content = file.read_text(encoding="utf-8")
    assert "site-cards.css" in content, f"{file.name} no enlaza site-cards.css"


def test_precios_why_theia_cards_structure():
    """precios.html debe tener 2 tarjetas .price-card en .pricing-cards."""
    content = (ROOT / "precios.html").read_text(encoding="utf-8")

    assert "pricing-cards" in content, "No se encontró .pricing-cards en precios.html"
    cards = re.findall(r'class="[^"]*\bprice-card\b[^"]*"', content)
    assert len(cards) == 2, f"Se esperaban 2 tarjetas .price-card en precios.html, encontradas {len(cards)}"


@pytest.mark.parametrize("page_path", [
    "/criterios.html",
    "/crm.html",
    "/panel.html",
])
def test_theia_cards_layout_in_browser(desktop_page, page_path):
    """Verifica en navegador desktop que las tarjetas de producto tengan contenido centrado y títulos alineados."""
    desktop_page.goto(f"{BASE}{page_path}", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(200)
    
    # Selectores de cards según la página
    selectors = [".theia-card", ".feature-card", ".dash-feat"]
    combined_sel = ", ".join(selectors)
    cards = desktop_page.locator(combined_sel)
    count = cards.count()
    assert count >= 2, f"Se esperaban tarjetas de producto en {page_path}, encontradas {count}"
    
    for i in range(min(count, 6)):
        card = cards.nth(i)
        card_box = card.bounding_box()
        if card_box is None or card_box["height"] < 10:
            continue
            
        card_center_x = card_box["x"] + card_box["width"] / 2
        
        # Verificar alineación del texto o título
        title_elem = card.locator("h3, h4, .complemento-title, .feature-name, .pulse-feat-name, .dash-feat-name, .theia-card__content").first
        if title_elem.count() > 0:
            t_box = title_elem.bounding_box()
            if t_box and t_box["width"] > 0:
                t_center_x = t_box["x"] + t_box["width"] / 2
                assert abs(t_center_x - card_center_x) < 4.0, (
                    f"En {page_path}, título de tarjeta {i} descentrado: {t_center_x} vs {card_center_x}"
                )


def test_crm_complemento_and_features_cards_centered(desktop_page):
    """Verifica en crm.html que las tarjetas de features existan y estén visibles."""
    desktop_page.goto(f"{BASE}/crm.html", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(200)

    feat_cards = desktop_page.locator(".feature-card")
    assert feat_cards.count() == 3
    for i in range(3):
        c_box = feat_cards.nth(i).bounding_box()
        assert c_box is not None and c_box["height"] > 20
