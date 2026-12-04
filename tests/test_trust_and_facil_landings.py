"""Pruebas de las landings de Centro de Confianza (HU-WEB-034) y Setup Fácil (HU-WEB-038)."""
from pathlib import Path
import pytest

from conftest import BASE

ROOT = Path(__file__).resolve().parent.parent
CONFIANZA_HTML = ROOT / "confianza.html"
FACIL_HTML = ROOT / "facil.html"


def test_confianza_html_structure_and_metadata():
    assert CONFIANZA_HTML.is_file(), "confianza.html debe existir"
    content = CONFIANZA_HTML.read_text(encoding="utf-8")

    assert "<title>Centro de Confianza & Legal" in content
    assert 'canonical" href="https://theia.cl/confianza"' in content
    assert "Términos de Servicio" in content
    assert "Política de Privacidad" in content
    assert "Anexo de Tratamiento de Datos" in content or "DPA" in content
    assert "Subprocesadores" in content

    # Categorías generales de proveedores (sin listas nominales ni región de servidores)
    assert "acuerdos de confidencialidad y tratamiento de datos" in content
    assert "WhatsApp Business" in content
    assert "Modelos de inteligencia artificial" in content
    assert "Infraestructura en la nube" in content


def test_facil_html_structure_and_metadata():
    assert FACIL_HTML.is_file(), "facil.html debe existir"
    content = FACIL_HTML.read_text(encoding="utf-8")

    assert "<title>Tu Agente de WhatsApp en 3 Audios" in content
    assert 'canonical" href="https://theia.cl/facil"' in content
    assert "3 Audios" in content
    assert "1. Compartes tus reglas" in content
    assert "2. Cargamos tus canales" in content
    assert "3. Validamos contigo" in content
    assert "Agendar demo de 30 min" in content
    assert 'href="/precios"' in content


def test_confianza_and_facil_design_system_conformance():
    for f in [CONFIANZA_HTML, FACIL_HTML]:
        content = f.read_text(encoding="utf-8")
        assert "Merriweather" in content
        assert "Plus Jakarta Sans" in content
        assert "drop-shadow(" not in content


def test_confianza_and_facil_navigation_in_browser(mobile_page):
    mobile_page.goto(f"{BASE}/confianza.html", wait_until="domcontentloaded")
    assert mobile_page.is_visible("text=Centro de Confianza y Seguridad")
    assert mobile_page.is_visible("text=Proveedores de Infraestructura")

    mobile_page.goto(f"{BASE}/facil.html", wait_until="domcontentloaded")
    assert mobile_page.is_visible("text=Puesta en marcha asistida")
    assert mobile_page.is_visible("text=1. Compartes tus reglas")
