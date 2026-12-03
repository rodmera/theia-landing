"""Contratos de la Home Minimalista v1 (docs/backlog-minimalista.md)."""
from pathlib import Path
import re

from conftest import BASE, ROOT

INDEX_HTML = ROOT / "index.html"

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F5FF"
    "\U0001F600-\U0001F64F"
    "\U0001F680-\U0001F6FF"
    "\U0001F700-\U0001F77F"
    "\U0001F780-\U0001F7FF"
    "\U0001F800-\U0001F8FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA00-\U0001FA6F"
    "\U0001FA70-\U0001FAFF"
    "\u2600-\u26FF"
    "\u2700-\u27BF"
    "]+",
    flags=re.UNICODE,
)


def test_home_has_8_sections_and_required_ids():
    html = INDEX_HTML.read_text(encoding="utf-8")
    sections = re.findall(r'<section\b[^>]*id="([^"]+)"', html)
    expected = [
        "hero",
        "para-quien",
        "servicios",
        "como-funciona",
        "precios",
        "control-humano",
        "faq",
        "cierre",
    ]
    assert sections == expected, f"Se esperaban 8 secciones {expected}, encontradas {sections}"
    assert len(re.findall(r"<section\b", html)) == 8


def test_home_hero_cta_above_the_fold_mobile(mobile_page):
    for width, height in ((360, 640), (390, 844)):
        mobile_page.set_viewport_size({"width": width, "height": height})
        mobile_page.goto(f"{BASE}/", wait_until="domcontentloaded")
        mobile_page.wait_for_timeout(150)

        cta = mobile_page.locator("#hero .btn-gold").first
        assert cta.is_visible(), f"CTA .btn-gold no visible en {width}x{height}"
        box = cta.bounding_box()
        assert box is not None
        assert box["y"] >= 0, f"CTA .btn-gold fuera por arriba en {width}x{height}: {box}"
        assert box["y"] + box["height"] <= height, (
            f"CTA .btn-gold no cabe above-the-fold en {width}x{height}: bottom={box['y'] + box['height']}"
        )


def test_home_pricing_faq_and_exclusions(desktop_page):
    html = INDEX_HTML.read_text(encoding="utf-8")
    low = html.lower()

    assert "exit-overlay" not in low
    assert "linkedin" not in low
    assert not re.search(r"\b(OpenAI|LangChain|Ollama|DeepSeek)\b", html), (
        "index.html no debe mostrar franja de modelos (OpenAI|LangChain|Ollama|DeepSeek)"
    )

    visible_html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    assert not EMOJI_RE.search(visible_html), "index.html no debe contener emojis"

    desktop_page.goto(f"{BASE}/", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(150)

    precios = desktop_page.locator("#precios")
    assert precios.is_visible()
    precios_text = precios.inner_text()
    assert "$50.000" in precios_text and "Pack Despegue" in precios_text
    assert "$250.000" in precios_text and "CRM" in precios_text

    faq_items = desktop_page.locator("#faq details.faq-item")
    assert faq_items.count() == 5, f"Se esperaban 5 <details class='faq-item'>, encontrados {faq_items.count()}"


def test_home_minimal_nav_desktop(desktop_page):
    desktop_page.goto(f"{BASE}/", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(150)

    assert desktop_page.locator(".site-nav__popover, .site-nav__trigger").count() == 0, (
        "El nav minimalista no debe tener megamenú ni triggers de dropdown"
    )
    links = desktop_page.locator(".site-nav > .site-nav__link")
    assert links.count() == 3, f"Se esperaban 3 .site-nav__link directos, encontrados {links.count()}"
    for i in range(3):
        assert links.nth(i).is_visible(), f"Enlace {i} de .site-nav__link no visible en desktop"
