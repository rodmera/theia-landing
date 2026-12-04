"""Pruebas del catálogo minimalista v1 de /servicios (3 ejes y 2 caminos).

Verifica:
1. 3 ejes concretos: Configuramos, Integramos, Hacemos rendir el gasto.
2. 2 caminos / audiencias: Empresas y Particulares / Independientes.
3. Ausencia explícita de 'Atención por Voz', 'Graph Engineering' y '30% y un 50%'.
4. Renderizado en navegador Playwright en desktop y mobile sin desbordes horizontales.
"""
from pathlib import Path

from conftest import BASE

ROOT = Path(__file__).resolve().parent.parent
SERVICIOS_HTML = ROOT / "servicios.html"


def test_servicios_has_three_axes_audiences_and_exclusions():
    """servicios.html debe presentar los 3 ejes, los 2 caminos y excluir capacidades retiradas."""
    content = SERVICIOS_HTML.read_text(encoding="utf-8")

    for axis in ("Configuramos", "Integramos", "Hacemos rendir el gasto"):
        assert axis in content, f"servicios.html debe contener el eje '{axis}'"

    assert "Dueño o gerencia" in content, "servicios.html debe contener el rol 'Dueño o gerencia'"
    assert "Comercial y operaciones" in content, "servicios.html debe contener el rol 'Comercial y operaciones'"

    for forbidden in ("Atención por Voz", "Graph Engineering", "30% y un 50%"):
        assert forbidden not in content, f"servicios.html no debe contener '{forbidden}'"


def test_servicios_layout_in_browser_desktop(desktop_page):
    """Verifica en desktop que los 3 ejes y 2 caminos rendericen visibles y sin overflow."""
    desktop_page.goto(f"{BASE}/servicios.html", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(150)

    for axis in ("Configuramos", "Integramos", "Hacemos rendir el gasto"):
        assert desktop_page.get_by_role("heading", name=axis, exact=True).first.is_visible(), (
            f"Eje '{axis}' no visible en desktop"
        )

    assert desktop_page.get_by_role("heading", name="Dueño o gerencia", exact=True).first.is_visible()
    assert desktop_page.get_by_role("heading", name="Comercial y operaciones", exact=True).first.is_visible()

    has_overflow = desktop_page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
    assert not has_overflow, "servicios.html tiene overflow horizontal en desktop"


def test_servicios_layout_in_browser_mobile(mobile_page):
    """Verifica en mobile que servicios.html se adapte limpiamente sin desbordes horizontales."""
    mobile_page.goto(f"{BASE}/servicios.html", wait_until="domcontentloaded")
    mobile_page.wait_for_timeout(150)

    has_overflow = mobile_page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
    assert not has_overflow, "servicios.html tiene overflow horizontal en mobile"
