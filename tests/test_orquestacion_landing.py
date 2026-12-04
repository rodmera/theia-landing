"""Pruebas de la landing de solución B2B Orquestación y Arquitectura Multi-Agente (HU-WEB-039 / HU-WEB-040)."""
from pathlib import Path
import re
import pytest

from conftest import BASE

ROOT = Path(__file__).resolve().parent.parent
ORQUESTACION_HTML = ROOT / "orquestacion.html"


def test_orquestacion_html_exists_and_has_valid_metadata():
    assert ORQUESTACION_HTML.is_file(), "orquestacion.html debe existir"
    content = ORQUESTACION_HTML.read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")

    assert "<title>Cómo opera el asistente de TheIA con los datos de tu empresa</title>" in content
    assert 'canonical" href="https://theia.cl/orquestacion"' in content
    assert "B2B" not in content
    assert "Multi-Agente" not in content


def test_orquestacion_contains_4_layers_and_3_services():
    content = ORQUESTACION_HTML.read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")

    assert 'id="capas"' in content
    assert "Tres capas de conocimiento operativo" in content
    assert "1. Cómo se hace el trabajo" in content
    assert "2. Cómo funciona tu negocio" in content
    assert "3. Dónde está el dato actual" in content
    assert "Agenda una demo" in content


def test_orquestacion_contains_interactive_evaluator():
    content = ORQUESTACION_HTML.read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")
    assert 'href="/criterios.html"' not in content
    assert 'href="/precios"' in content
    assert "https://calendar.app.google/ZDjEtqCXTJVxzi7bA" in content
    assert "una persona de TheIA lo corrige" in content


def test_orquestacion_conforms_to_design_system():
    content = ORQUESTACION_HTML.read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")
    # Tipografías canónicas
    assert "Merriweather" in content
    assert "Plus Jakarta Sans" in content
    # Cero brillos
    assert "--gold-glow" not in content or "var(--gold-glow)" not in content
    assert "drop-shadow(" not in content


def test_orquestacion_interactive_evaluator_in_browser(mobile_page):
    mobile_page.goto(f"{BASE}/orquestacion.html", wait_until="domcontentloaded")
    assert mobile_page.locator("h1").is_visible()
    assert mobile_page.is_visible("text=Tres capas de conocimiento operativo")
    scroll_w = mobile_page.evaluate("document.documentElement.scrollWidth")
    client_w = mobile_page.evaluate("document.documentElement.clientWidth")
    assert scroll_w <= client_w
