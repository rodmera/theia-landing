"""Regresiones de los modos de falla de las reglas de footer minimalista del FrontendUXAuditor.

La variante `.site-footer--minimal` (v1, decisión 2026-12-03) admite 3 columnas y prohíbe
LinkedIn. Estos tests verifican que el auditor falla cuando la estructura se degrada,
para que la regla no quede como un chequeo de camino feliz.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".agents" / "skills" / "frontend-ux-review" / "scripts"))

from audit_frontend_ux import FrontendUXAuditor  # noqa: E402


def _footer(cols: int, contacto_links: int, linkedin: bool = False, con_contacto: bool = True) -> str:
    columnas = ['<div class="footer-col footer-col--brand"><a href="/">Marca</a></div>']
    columnas += ['<div class="footer-col"><h4>Navegación</h4><div class="footer-links-group"><a href="/precios">Precios</a></div></div>'] * (cols - 2)
    if con_contacto:
        links = ['<a href="mailto:hola@theia.cl">hola@theia.cl</a>',
                 '<a href="https://wa.me/12063858350">WhatsApp</a>',
                 '<a href="https://instagram.com/theiacl_">Instagram</a>'][:contacto_links]
        if linkedin:
            links.append('<a href="https://www.linkedin.com/company/theia">LinkedIn</a>')
        columnas.append(
            '<div class="footer-col"><h4>Contacto</h4><div class="footer-links-group">'
            + "".join(links) + "</div></div>"
        )
    return (
        '<footer class="site-footer site-footer--minimal"><div class="footer-inner">'
        + "".join(columnas)
        + '</div><div class="footer-bottom"><div class="footer-legal-links">'
        '<a href="/privacidad">Privacidad</a><a href="/terminos.html">Términos</a>'
        '<a href="/confianza">Confianza</a></div></div></footer>'
    )


def _errores_minimal(tmp_path: Path, footer_html: str) -> list[str]:
    pagina = tmp_path / "index.html"
    pagina.write_text(
        '<!DOCTYPE html><html lang="es"><head><link rel="stylesheet" href="/site-footer.css"></head>'
        f"<body>{footer_html}</body></html>",
        encoding="utf-8",
    )
    auditor = FrontendUXAuditor(tmp_path)
    auditor.html_files = [pagina]
    auditor.css_files = []
    auditor.audit_footer_consistency()
    return [e for e in auditor.errors if "footer" in e.lower()]


def test_minimal_footer_valido_no_reporta_errores(tmp_path):
    assert _errores_minimal(tmp_path, _footer(cols=3, contacto_links=3)) == []


def test_minimal_footer_con_columnas_incorrectas_falla(tmp_path):
    errores = _errores_minimal(tmp_path, _footer(cols=4, contacto_links=3))
    assert any("FOOTER-INVALID-COLUMN-COUNT" in e for e in errores)


def test_minimal_footer_sin_contacto_falla(tmp_path):
    errores = _errores_minimal(tmp_path, _footer(cols=3, contacto_links=3, con_contacto=False))
    assert any("FOOTER-MISSING-SOCIAL-LINKS" in e for e in errores)


def test_minimal_footer_con_menos_de_tres_enlaces_falla(tmp_path):
    for cantidad in (0, 1, 2):
        errores = _errores_minimal(tmp_path, _footer(cols=3, contacto_links=cantidad))
        assert any("FOOTER-MISSING-SOCIAL-LINKS" in e for e in errores), cantidad


def test_minimal_footer_con_linkedin_falla(tmp_path):
    errores = _errores_minimal(tmp_path, _footer(cols=3, contacto_links=3, linkedin=True))
    assert any("FOOTER-LINKEDIN-PROHIBIDO" in e for e in errores)
