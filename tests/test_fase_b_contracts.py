"""Contratos de Fase B (auditoría t-0ea97cb2): precio único $250.000 + IVA/mes con CRM incluido y textos legales coherentes."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
LEGAL_FILES = ("privacidad.html", "confianza.html", "cumplimiento.html", "criterios.html", "nosotros.html")
PRICE_SURFACES = (
    "precios.html",
    "pricing.md",
    "index.html",
    "alternativa-crm.html",
    "pulse.html",
    "inmobiliaria.html",
    "cerebro.html",
    "auditoria-contactabilidad.html",
    "llms.txt",
    "llms-full.txt",
)


def test_fase_b_unified_pricing_no_conflicting_tiers():
    for fname in PRICE_SURFACES:
        raw = (ROOT / fname).read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")
        for forbidden in ("$9.000", "$79.000", "$150.000", "$49.000", "$450.000", "500 conversaciones", "750 conversaciones", "Plan Asistente", "Plan Pro", "Plan Empresa"):
            assert forbidden not in raw, f"{fname} todavía contiene tarifa/plan contradictorio: {forbidden}"

    precios = (ROOT / "precios.html").read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")
    assert "$50.000" in precios
    assert "100% abonable" in precios.lower()
    assert "desde $250.000" in precios.lower()
    assert "crm incluido" in precios.lower()
    assert "30% y un 50%" not in precios

    aud = (ROOT / "auditoria-contactabilidad.html").read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")
    assert "$50.000" in aud
    assert "100% abonable" in aud.lower()
    assert "en 15 min" not in aud
    assert "Agenda una demo" in aud

    pulse = (ROOT / "pulse.html").read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")
    assert "incluido en todos los planes" not in pulse.lower()


def test_fase_b_legal_coherent_no_hosting_region_or_nominal_subprocessors():
    for fname in LEGAL_FILES:
        raw = (ROOT / fname).read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")
        for forbidden in ("Estados Unidos", "residencia local", "Vertex AI", "Langfuse", "Google Apps Script", "Google Analytics"):
            assert forbidden not in raw, f"{fname} todavía declara región o subprocesador nominal: {forbidden}"
    nos = (ROOT / "nosotros.html").read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")
    assert "baja latencia en Chile" not in nos
    priv = (ROOT / "privacidad.html").read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")
    conf = (ROOT / "confianza.html").read_text(encoding="utf-8").replace("\u00a0", " ").replace("&nbsp;", " ")
    assert "acuerdos de confidencialidad y tratamiento de datos" in priv
    assert "acuerdos de confidencialidad y tratamiento de datos" in conf
    assert "enmascaramiento" in priv.lower()
    assert "Ley 21.719" in priv
    assert "Santiago de Chile" not in conf
