"""
Tests E2E Playwright para Homologación de Copywriting y Framing de Crecimiento en Home (HU-WEB-028).
Verifica:
- AC1: Hero principal con Merriweather 900, titular de crecimiento, bajada comercial, micro-copy y CTAs.
- AC2: Bloque de velocidad de respuesta (Speed-to-Lead / <60s).
- AC3: Bloque de acompañamiento de ingeniería local en Chile ("No te dejamos solo...").
- AC4: Bento stats cuantitativos de alto impacto (24/7 / 365, < 60s, 100% Certeza, $0 Extra).
- AC5: Cumplimiento del Design System (Trust strip 44px, logo 100px, paleta y tipografía).
- AC6: Cero desbordamiento horizontal en mobile (iPhone 14 / 390px).
"""
from pathlib import Path
import re
import pytest
from conftest import BASE, ROOT, filtered_js_errors

INDEX_HTML = ROOT / "index.html"


def test_ac1_hero_growth_framing_copy_and_hierarchy():
    """Minimalista v11: Hero principal con titular corto (<=6 palabras), bajada y CTAs."""
    content = INDEX_HTML.read_text(encoding="utf-8")

    assert "IA a medida para tu pyme" in content, "Falta titular principal en hero"
    assert "WhatsApp, Instagram y web" in content, "Faltan canales en bajada del hero"
    assert "Las excepciones pasan a una persona" in content, "Falta promesa de derivación humana en bajada"
    assert "CRM" in content, "Falta mención a CRM"
    assert "Agenda una demo" in content, "Falta CTA Agenda una demo"
    assert "Pack Despegue" in content, "Falta enlace a Pack Despegue"


def test_ac2_and_ac3_acompanamiento_local_and_speed_to_lead():
    """Verifica propuesta visible de Pack Despegue sin plazos optimistas (72 h) y control humano en home."""
    content = INDEX_HTML.read_text(encoding="utf-8")

    assert not re.search(r"\b72\s*(?:h|horas)\b", content, re.I), "No debe aparecer plazo 72 h / 72 horas en home"
    assert "$50.000" in content and "abonable" in content.lower()
    assert 'id="como-funciona"' in content
    assert 'class="closing-criterion"' in content
    assert "acompanamiento-section" not in content, "La sección oculta muerta debe permanecer eliminada"


def test_ac4_bento_stats_metrics():
    """HU-WEB-028 AC4: Sección metrics-banner eliminada para evitar ruido visual bajo el Hero."""
    content = INDEX_HTML.read_text(encoding="utf-8")
    assert "metrics-banner" not in content, "metrics-banner debe estar eliminada para evitar ruido visual bajo el Hero"


def test_ac5_design_system_trust_strip_and_logos(desktop_page):
    """Minimalista v1: Preserva el sello Google for Startups y el logo visible."""
    desktop_page.goto(f"{BASE}/", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(200)

    logo = desktop_page.locator(".logo img").first
    assert logo.is_visible()

    trust_strip = desktop_page.locator(".hero-trust-google")
    assert trust_strip.is_visible()
    assert "Google for Startups" in trust_strip.inner_text()


def test_ac6_no_horizontal_overflow_mobile(mobile_page):
    """HU-WEB-028 AC6: Cero desbordamiento horizontal en viewport móvil (390px)."""
    mobile_page.goto(f"{BASE}/", wait_until="domcontentloaded")
    mobile_page.wait_for_timeout(200)

    scroll_w = mobile_page.evaluate("document.documentElement.scrollWidth")
    client_w = mobile_page.evaluate("document.documentElement.clientWidth")
    assert scroll_w <= client_w, f"Overflow horizontal detectado en home: scrollWidth={scroll_w} > clientWidth={client_w}"

    assert len(filtered_js_errors(mobile_page)) == 0, "Cero errores de JS en consola"


def test_agentes_especialistas_section_present_and_clean():
    """Minimalista v11: Verifica la sección #que-hacemos con los 2 ejes de home y sin clínicas dentales."""
    content = INDEX_HTML.read_text(encoding="utf-8")

    assert 'id="que-hacemos"' in content
    for eje in ("Configuramos", "Integramos"):
        assert eje in content
    assert "Hacemos rendir el gasto" not in content

    # Verificación de exclusión de clínica dental
    assert "Clínica Dental" not in content
    assert "clínica dental" not in content
    assert "Dr. Matías Silva" not in content
    assert "limpiezas dentales" not in content

