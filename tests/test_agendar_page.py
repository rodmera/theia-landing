"""Tests de regresión para /agendar/ (página de agendamiento sin iframe)."""
from pathlib import Path
import re
import urllib.request

from bs4 import BeautifulSoup
import pytest

from conftest import BASE

ROOT = Path(__file__).resolve().parent.parent
AGENDAR_HTML = ROOT / "agendar" / "index.html"
SHORT_CALENDAR_URL = "https://calendar.app.google/ZDjEtqCXTJVxzi7bA"
WA_URL = "https://wa.me/12063858350"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def test_agendar_routes_resolve_in_local_server():
    """/agendar/ responde 200 y /agendar redirige a /agendar/ (o resuelve 200)."""
    with urllib.request.urlopen(f"{BASE}/agendar/", timeout=5) as resp:
        assert resp.status == 200
        body = resp.read().decode("utf-8")
    assert "Agenda una reunión con" in body

    opener = urllib.request.build_opener(_NoRedirect)
    try:
        with opener.open(f"{BASE}/agendar", timeout=5) as resp:
            assert resp.status == 200
    except urllib.error.HTTPError as exc:
        assert exc.code in {301, 302, 308}, f"Esperaba redirección en /agendar, obtuve {exc.code}"
        location = exc.headers.get("Location", "")
        assert location.endswith("/agendar/"), f"Redirección inesperada para /agendar: {location!r}"


def test_agendar_html_contracts_and_isolation():
    """Valida title, noindex, canonical, <h1>, sin iframe/frame-src/nombre personal, botón primario, WhatsApp y exclusión de sitemap/llms."""
    raw = AGENDAR_HTML.read_text(encoding="utf-8")
    soup = BeautifulSoup(raw, "html.parser")

    assert soup.title and soup.title.get_text(strip=True) == "Agendar reunión — TheIA"

    robots = soup.find("meta", attrs={"name": "robots"})
    assert robots is not None and robots.get("content", "").replace(" ", "").lower() == "noindex,follow"

    canonical = soup.find("link", attrs={"rel": "canonical"})
    assert canonical is not None and canonical.get("href") == "https://theia.cl/agendar/"

    h1s = soup.find_all("h1")
    assert len(h1s) == 1
    assert h1s[0].get_text(" ", strip=True).replace("\u00a0", " ") == "Agenda una reunión con TheIA"

    assert soup.find("meta", attrs={"http-equiv": lambda v: v and v.lower() == "refresh"}) is None
    assert soup.find("iframe") is None, "/agendar/ no debe contener <iframe>"
    assert "calendar.google.com" not in raw.lower(), "/agendar/ no debe referenciar calendar.google.com"
    assert not re.search(r"rodrigo|mera", raw, re.I), "/agendar/ no debe contener nombre personal"

    csp = soup.find("meta", attrs={"http-equiv": "Content-Security-Policy"})
    assert csp is not None
    assert "frame-src" not in (csp.get("content") or "").lower(), "/agendar/ no debe incluir excepción frame-src"

    primary_cta = soup.find("a", string=lambda s: s and s.strip() == "Abrir el calendario")
    assert primary_cta is not None
    assert "pv2-btn-p" in (primary_cta.get("class") or []), "'Abrir el calendario' debe ser botón primario (pv2-btn-p)"
    assert primary_cta.get("href") == SHORT_CALENDAR_URL
    assert primary_cta.get("target") == "_blank"
    assert "noopener" in (primary_cta.get("rel") or [])

    wa_links = [a for a in soup.find_all("a", href=WA_URL) if a.find_parent("main")]
    assert wa_links, "Falta enlace a WhatsApp en <main> de /agendar/"

    for idx_file in ("sitemap.xml", "llms.txt", "llms-full.txt"):
        content = (ROOT / idx_file).read_text(encoding="utf-8")
        assert "/agendar" not in content, f"{idx_file} no debe listar /agendar/"


@pytest.mark.parametrize("width", [360, 390, 430, 1280])
def test_agendar_responsive_layout_and_primary_cta(mobile_page, width):
    """Sin desborde horizontal, sin iframe, botón primario >= 52px con fondo de marca y sin nombre personal."""
    prev = mobile_page.viewport_size
    try:
        mobile_page.set_viewport_size({"width": width, "height": 844 if width < 768 else 900})
        mobile_page.goto(f"{BASE}/agendar/", wait_until="domcontentloaded")
        mobile_page.wait_for_timeout(200)

        overflow = mobile_page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth + 1")
        assert not overflow, f"/agendar/ tiene desborde horizontal a {width}px"
        assert mobile_page.locator("iframe").count() == 0

        body_text = mobile_page.evaluate("() => document.body.innerText")
        assert not re.search(r"rodrigo|mera", body_text, re.I)

        btn = mobile_page.locator("a.pv2-btn-p", has_text="Abrir el calendario")
        btn_box = btn.bounding_box()
        assert btn_box is not None and btn_box["height"] >= 52, (
            f"Botón primario 'Abrir el calendario' < 52px a {width}px: {btn_box}"
        )
        h1_box = mobile_page.locator("main h1").bounding_box()
        assert h1_box is not None
        h1_cx = h1_box["x"] + h1_box["width"] / 2
        btn_cx = btn_box["x"] + btn_box["width"] / 2
        assert abs(btn_cx - h1_cx) <= 2, (
            f"Botón 'Abrir el calendario' descentrado vs H1 a {width}px: btn_cx={btn_cx:.1f}, h1_cx={h1_cx:.1f}"
        )
        bg = btn.evaluate("el => getComputedStyle(el).backgroundColor")
        assert bg == "rgb(72, 57, 132)", f"Fondo esperado #483984 (rgb(72, 57, 132)), obtuve {bg}"
    finally:
        if prev:
            mobile_page.set_viewport_size(prev)


def _find_disallowed_calendar_links(root: Path) -> list[str]:
    """Retorna archivos del sitio/blog que enlazan a calendar.app.google fuera de agendar/index.html."""
    skip_dirs = {".git", ".venv", ".venv-test", "__pycache__", "screenshots", "docs", "tests", "tools", "_site"}
    allowed_exts = {".html", ".md", ".js", ".yml", ".yaml"}
    violations: list[str] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel_path = path.relative_to(root)
        if any(part in skip_dirs for part in rel_path.parts):
            continue
        if path.suffix.lower() not in allowed_exts:
            continue
        rel = rel_path.as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        occurrences = text.lower().count("calendar.app.google")
        if occurrences == 0:
            continue
        if rel == "agendar/index.html":
            soup = BeautifulSoup(text, "html.parser")
            cal_links = [
                a for a in soup.find_all("a", href=True) if "calendar.app.google" in a["href"].lower()
            ]
            if occurrences != 1 or len(cal_links) != 1 or cal_links[0].get_text(strip=True) != "Abrir el calendario":
                violations.append(
                    f"{rel}: referencias inesperadas a calendar.app.google (total={occurrences}, links={len(cal_links)})"
                )
        else:
            violations.append(f"{rel}: contiene referencia prohibida a calendar.app.google")
    return violations


def test_no_calendar_app_google_links_outside_agendar(tmp_path):
    """Ninguna página, include, layout, script ni post puede enlazar a calendar.app.google fuera de agendar/index.html."""
    # Autoverificación negativa: detecta violaciones en HTML, JS, agendar/index.html y bajo un ancestro llamado 'tests'.
    fake_root = tmp_path / "tests" / "repo"
    (fake_root / "agendar").mkdir(parents=True)
    (fake_root / "servicios.html").write_text('<a href="https://calendar.app.google/X">Demo</a>', encoding="utf-8")
    (fake_root / "site-nav.js").write_text('const u = "https://calendar.app.google/X";', encoding="utf-8")
    (fake_root / "agendar" / "index.html").write_text(
        '<a href="https://calendar.app.google/X" onclick="open(\'https://calendar.app.google/X\')">Abrir el calendario</a>',
        encoding="utf-8",
    )
    bad = _find_disallowed_calendar_links(fake_root)
    assert any("servicios.html" in v for v in bad), bad
    assert any("site-nav.js" in v for v in bad), bad
    assert any("agendar/index.html" in v for v in bad), bad

    violations = _find_disallowed_calendar_links(ROOT)
    assert not violations, "Enlaces prohibidos a calendar.app.google:\n- " + "\n- ".join(violations)

