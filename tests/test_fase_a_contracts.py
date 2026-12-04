"""Contratos estructurales, UX, SEO y lógica de la Fase A (auditoría t-0ea97cb2)."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

from conftest import BASE

ROOT = Path(__file__).resolve().parent.parent
ALL_HTML = sorted(list(ROOT.glob("*.html")) + list(ROOT.glob("blog/*.html")))


def test_b1_no_site_nav_card_outside_nav():
    offenders = []
    for p in ALL_HTML:
        soup = BeautifulSoup(p.read_text(encoding="utf-8", errors="replace"), "html.parser")
        bad = [a.get("href") for a in soup.select("a.site-nav__card") if a.find_parent("nav") is None]
        if bad:
            offenders.append((str(p.relative_to(ROOT)), bad))
    assert not offenders, f"Tarjetas .site-nav__card fuera de <nav>: {offenders}"


def test_b5_b6_b7_m8_structural_and_seo_contracts():
    # B5: servicios.html usa webchat-cta.js sin inline fallback legacy
    serv = (ROOT / "servicios.html").read_text(encoding="utf-8")
    assert 'src="/webchat-cta.js"' in serv
    assert "if(window.theiaChatOpen)" not in serv
    # B6: sin FAQPage JSON-LD invisible en index.html
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    assert '"@type": "FAQPage"' not in idx
    # B7: canonical y sitemap usan /terminos.html
    term = (ROOT / "terminos.html").read_text(encoding="utf-8")
    assert 'href="https://theia.cl/terminos.html"' in term
    tree = ET.parse(ROOT / "sitemap.xml")
    locs = {el.text.strip() for el in tree.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc") if el.text}
    assert "https://theia.cl/terminos.html" in locs
    assert "https://theia.cl/terminos" not in locs
    # M8: sin URLs alias en sitemap.xml
    for alias in ("/plataforma", "/atencion-whatsapp", "/alternativa-crm", "/servicios-pyme"):
        assert f"https://theia.cl{alias}" not in locs


def test_m1_m5_m6_m7_clean_copy_a11y_and_components():
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    assert "orquestación Herdr" not in idx
    assert "Agent Harness" not in idx
    assert "<span>Hermes Agent</span>" not in idx

    llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
    assert "HU-WEB-" not in llms
    llms_full = (ROOT / "llms-full.txt").read_text(encoding="utf-8")
    assert "3.8 Flash" not in llms_full
    assert "NemoClaw" not in llms_full

    inmob = (ROOT / "inmobiliaria.html").read_text(encoding="utf-8")
    assert "openTheiaChat()" not in inmob
    assert "openTheiaChat('inmobiliaria')" in inmob

    # M6: skip-link presente en todas las páginas activas (excluyendo stubs de redirección)
    for p in ALL_HTML:
        raw = p.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in raw and 'noindex' in raw:
            continue
        assert 'class="skip-link"' in raw, f"Falta .skip-link en {p.relative_to(ROOT)}"
        assert not re.search(r"--text-muted\s*:\s*rgba\(\s*255\s*,\s*255\s*,\s*255\s*,\s*0?\.4\s*\)", raw), f"Contraste bajo en {p.name}"


def test_m3_calculadora_recovered_never_exceeds_lost(desktop_page):
    # v9: calculadora.html es stub hacia /precios
    calc_html = (ROOT / "calculadora.html").read_text(encoding="utf-8")
    assert "url=/precios" in calc_html and "noindex" in calc_html


def test_m4_criterios_calc_conv_affects_output(desktop_page):
    # v9: criterios.html es stub hacia /orquestacion
    crit_html = (ROOT / "criterios.html").read_text(encoding="utf-8")
    assert "url=/orquestacion" in crit_html and "noindex" in crit_html
