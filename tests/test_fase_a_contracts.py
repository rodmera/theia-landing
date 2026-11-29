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
    # B5: atencion-cliente usa helper con fallback openTheiaChat
    ac = (ROOT / "atencion-cliente.html").read_text(encoding="utf-8")
    assert "openTheiaChat('atencion-cliente-hero')" in ac
    assert "if(window.theiaChatOpen)" not in ac
    # B6: sin FAQPage JSON-LD invisible en index.html ni atencion-cliente.html
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    assert '"@type": "FAQPage"' not in idx
    assert '"@type": "FAQPage"' not in ac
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

    for fname in ("atencion-whatsapp.html", "seguimiento-equipo.html"):
        soup = BeautifulSoup((ROOT / fname).read_text(encoding="utf-8"), "html.parser")
        grid = soup.select_one("section.grid")
        assert grid is not None and grid.select_one("p.note") is None, f"{fname}: p.note sigue dentro de section.grid"
        assert "Así ayuda" not in soup.get_text()

    inmob = (ROOT / "inmobiliaria.html").read_text(encoding="utf-8")
    assert 'class="faq-list"' in inmob
    assert "openTheiaChat()" not in inmob
    assert "openTheiaChat('inmobiliaria')" in inmob

    # M6: skip-link presente en todas las páginas de contenido (excepto plataforma.html redirect)
    for p in ALL_HTML:
        if p.name == "plataforma.html":
            continue
        raw = p.read_text(encoding="utf-8")
        assert 'class="skip-link"' in raw, f"Falta .skip-link en {p.relative_to(ROOT)}"
        assert not re.search(r"--text-muted\s*:\s*rgba\(\s*255\s*,\s*255\s*,\s*255\s*,\s*0?\.4\s*\)", raw), f"Contraste bajo en {p.name}"


def test_m3_calculadora_recovered_never_exceeds_lost(desktop_page):
    desktop_page.goto(f"{BASE}/calculadora.html", wait_until="domcontentloaded")
    for inquiries, after_pct in [(50, 20), (200, 50), (800, 80)]:
        desktop_page.evaluate(
            """([inq, aft]) => {
                const s1 = document.getElementById('calc-inquiries');
                const s2 = document.getElementById('calc-after');
                s1.value = String(inq); s1.dispatchEvent(new Event('input'));
                s2.value = String(aft); s2.dispatchEvent(new Event('input'));
            }""",
            [inquiries, after_pct],
        )
        lost_txt = desktop_page.locator("#timeline-lost-val").inner_text()
        rec_txt = desktop_page.locator("#timeline-recov-val").inner_text()
        lost_num = int(re.sub(r"[^\d]", "", lost_txt))
        rec_num = int(re.sub(r"[^\d]", "", rec_txt))
        assert rec_num <= lost_num, f"recovered ({rec_num}) > lost ({lost_num}) para ({inquiries}, {after_pct})"


def test_m4_criterios_calc_conv_affects_output(desktop_page):
    desktop_page.goto(f"{BASE}/criterios.html", wait_until="networkidle")
    desktop_page.wait_for_timeout(300)
    desktop_page.evaluate(
        """() => {
            const c = document.getElementById('calc-conv');
            c.value = '500'; c.dispatchEvent(new Event('input'));
        }"""
    )
    val_500 = desktop_page.locator('[data-model="por-credito"]').inner_text()
    desktop_page.evaluate(
        """() => {
            const c = document.getElementById('calc-conv');
            c.value = '1500'; c.dispatchEvent(new Event('input'));
        }"""
    )
    val_1500 = desktop_page.locator('[data-model="por-credito"]').inner_text()
    assert val_500 != val_1500, f"#calc-conv sigue siendo placebo: {val_500} == {val_1500}"
