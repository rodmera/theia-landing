"""Contrato actualizado (Fase A M1): el sitio comercial muestra modelos y estándares reales sin tooling interno."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_commercial_pages_show_models_without_internal_dev_tooling():
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    for public_item in ("DeepSeek", "Meta Llama", "LangChain", "MCP", "Ollama"):
        assert public_item in idx, f"Falta {public_item} en index.html"
    for internal_tool in ("<span>Hermes Agent</span>", "<span>Herdr</span>", "<span>Pi</span>", "<span>OpenCode</span>", "<span>Claude Code</span>"):
        assert internal_tool not in idx, f"Tooling interno expuesto en index.html: {internal_tool}"
    assert "memoria compartida" in idx.lower()

    orq = (ROOT / "orquestacion.html").read_text(encoding="utf-8")
    assert "Herdr" not in orq
    assert "Gate 2" not in orq

    srv = (ROOT / "servicios.html").read_text(encoding="utf-8")
    assert "orquestación Herdr" not in srv
    assert "Agent Harness" not in srv
