"""Contrato de los servicios de Gestión de solicitudes y cotizaciones + Asesor comercial con IA."""
from pathlib import Path
import re
import urllib.request

from conftest import BASE

ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = ROOT / "index.html"
COTIZ_HTML = ROOT / "cotizaciones-agendamiento.html"


def test_home_features_solicitudes_and_asesor_comercial_cards():
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert "Cotiza más rápido sin perder correos" in html
    assert "Convierte más consultas en cotizaciones" in html
    assert "Ver cómo cotizar más rápido" in html
    assert "Ver cómo funciona el asesor" in html
    assert 'href="/cotizaciones-agendamiento"' in html
    assert "Valora Design" not in html


def test_cotizaciones_agendamiento_explains_both_services_and_human_review():
    html = COTIZ_HTML.read_text(encoding="utf-8")
    low = html.lower()
    for term in (
        "cotiza más rápido y no pierdas consultas",
        "cotizaciones listas para revisar, sin perder correos",
        "asesor comercial con ia",
        "correo",
        "adjunt",
        "planos",
        "fotos",
        "medidas",
        "revisión humana",
        "webchat",
        "whatsapp",
        "planillas",
        "catálogo",
        "crm",
        "openTheiaChat('cotizaciones-agendamiento')".lower(),
    ):
        assert term in low, f"Falta '{term}' en cotizaciones-agendamiento.html"
    assert "valora design" not in low
    assert "gestión inteligente" not in low
    assert "asesora mejor" not in low
    # Sin cifras inventadas de clientes (ej. "+100 clientes", "500 empresas")
    assert not re.search(r"\b\d+\+?\s*(clientes|empresas|pymes)\s+(activos|conf[ií]an|usan)\b", low)


def test_vertical_pages_remain_alive_and_internal_links_return_200(site_server):
    # Las verticales que salieron de la home siguen publicadas
    for path in ("/salud.html", "/automotriz.html", "/salud-publica.html", "/mercado-publico.html", "/cotizaciones-agendamiento.html"):
        assert (ROOT / path.lstrip("/")).is_file(), f"Página vertical faltante: {path}"

    # Todos los enlaces internos tocados en home y cotizaciones-agendamiento responden 200
    checked = set()
    for src_file in (INDEX_HTML, COTIZ_HTML):
        html = src_file.read_text(encoding="utf-8")
        for href in re.findall(r'href="(/[^"#?]*)"', html):
            if href in checked or href.endswith((".css", ".png", ".ico", ".svg", ".xml", ".json", ".webmanifest")):
                continue
            checked.add(href)
            # En python3 -m http.server las rutas limpias tipo /salud se sirven como /salud.html si existe
            target = href
            if not target.endswith("/") and not Path(target).suffix and (ROOT / f"{target.lstrip('/')}.html").is_file():
                target = f"{target}.html"
            with urllib.request.urlopen(f"{BASE}{target}", timeout=5) as resp:
                assert resp.status == 200, f"{href} devolvió HTTP {resp.status}"
