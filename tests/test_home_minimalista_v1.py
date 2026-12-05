"""Contratos de la Home Minimalista v2 (papel cálido + 1 sección oscura, 6 bloques compactos)."""
from pathlib import Path
import re
import subprocess
import sys

from conftest import BASE, ROOT

INDEX_HTML = ROOT / "index.html"

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F5FF"
    "\U0001F600-\U0001F64F"
    "\U0001F680-\U0001F6FF"
    "\U0001F700-\U0001F77F"
    "\U0001F780-\U0001F7FF"
    "\U0001F800-\U0001F8FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA00-\U0001FA6F"
    "\U0001FA70-\U0001FAFF"
    "\u2600-\u26FF"
    "\u2700-\u27BF"
    "]+",
    flags=re.UNICODE,
)


def test_home_has_6_compact_sections_and_required_ids():
    html = INDEX_HTML.read_text(encoding="utf-8")
    sections = re.findall(r'<section\b[^>]*id="([^"]+)"', html)
    expected = [
        "hero",
        "que-hacemos",
        "como-trabajamos",
        "precios",
        "faq",
        "cierre",
    ]
    assert sections == expected, f"Se esperaban 6 secciones {expected}, encontradas {sections}"
    assert len(re.findall(r"<section\b", html)) == 6
    m_hero = re.search(r'<section\b[^>]*id="hero"[^>]*>.*?</section>', html, re.S)
    assert m_hero is not None and 'id="como-funciona"' in m_hero.group(0), (
        'El aside id="como-funciona" debe vivir dentro de #hero'
    )
    assert html.count('id="como-funciona"') == 1


def test_home_hero_cta_above_the_fold_and_height_mobile(mobile_page):
    for width, height in ((360, 640), (390, 844)):
        mobile_page.set_viewport_size({"width": width, "height": height})
        mobile_page.goto(f"{BASE}/", wait_until="domcontentloaded")
        mobile_page.wait_for_timeout(150)

        cta = mobile_page.locator("#hero .btn-ink").first
        assert cta.is_visible(), f"CTA .btn-ink no visible en {width}x{height}"
        box = cta.bounding_box()
        assert box is not None
        assert box["y"] >= 0, f"CTA fuera por arriba en {width}x{height}: {box}"
        assert box["y"] + box["height"] <= height, (
            f"CTA no cabe above-the-fold en {width}x{height}: bottom={box['y'] + box['height']}"
        )

        banner = mobile_page.locator("#theia-cookie-banner")
        if banner.is_visible():
            bbox = banner.bounding_box()
            assert bbox is not None and bbox["height"] <= 64, f"Banner de cookies muy alto en {width}px: {bbox}"

        assert mobile_page.locator("#theia-wa-float").count() == 0, "Home v2 usa 1 solo widget flotante (sin #theia-wa-float)"

        if width == 390:
            full_h = mobile_page.evaluate("() => document.documentElement.scrollHeight")
            # DS v3: columna única centrada con padding generoso clamp(4rem,9vw,7rem) + 6 secciones apiladas
            assert full_h <= 6400, f"home-390 demasiado larga: {full_h}px (meta DS v3 <= 6400px)"


def test_audit_unificacion_35_pages():
    res = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "audit-unificacion.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, f"audit-unificacion.py falló:\n{res.stdout}\n{res.stderr}"


def test_home_pricing_faq_and_exclusions(desktop_page):
    html = INDEX_HTML.read_text(encoding="utf-8")
    low = html.lower()

    assert "exit-overlay" not in low
    assert "linkedin" not in low
    assert not re.search(r"\b(OpenAI|LangChain|Ollama|DeepSeek)\b", html), (
        "index.html no debe mostrar franja de modelos (OpenAI|LangChain|Ollama|DeepSeek)"
    )

    visible_html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    assert not EMOJI_RE.search(visible_html), "index.html no debe contener emojis"

    desktop_page.goto(f"{BASE}/", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(150)

    precios = desktop_page.locator("#precios")
    assert precios.is_visible()
    precios_text = precios.inner_text()
    assert "$50.000" in precios_text and "Pack Despegue" in precios_text
    assert "$250.000" in precios_text and "CRM" in precios_text

    faq = desktop_page.locator("#faq")
    faq_items = faq.locator("details.faq-item")
    assert faq_items.count() == 3, f"Se esperaban 3 <details class='faq-item'>, encontrados {faq_items.count()}"
    assert "Pack Despegue" not in faq.inner_text(), "Pack Despegue solo debe mostrarse en hero y precios, no en FAQ"


def test_home_minimal_nav_desktop(desktop_page):
    desktop_page.goto(f"{BASE}/", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(150)

    assert desktop_page.locator(".site-nav__popover, .site-nav__trigger").count() == 0, (
        "El nav minimalista no debe tener megamenú ni triggers de dropdown"
    )
    links = desktop_page.locator(".site-nav > .site-nav__link")
    assert links.count() == 3, f"Se esperaban 3 .site-nav__link directos, encontrados {links.count()}"
    for i in range(3):
        assert links.nth(i).is_visible(), f"Enlace {i} de .site-nav__link no visible en desktop"

    nav_bg = desktop_page.locator("nav.site-header--paper").evaluate("el => getComputedStyle(el).backgroundColor")
    link_fg = links.first.evaluate("el => getComputedStyle(el).color")
    assert nav_bg == "rgb(72, 57, 132)", f"Fondo navbar índigo DS v3 inesperado: {nav_bg}"
    assert link_fg in ("rgb(228, 225, 245)", "rgb(255, 255, 255)"), f"Color link navbar DS v3 inesperado: {link_fg}"


def test_home_minimal_mobile_drawer_exposes_all_links(mobile_page):
    """DS v3: en móvil (390px) los links colapsan y quedan logo + CTA dorado visibles sin .menu-toggle."""
    mobile_page.set_viewport_size({"width": 390, "height": 844})
    mobile_page.goto(f"{BASE}/", wait_until="domcontentloaded")
    mobile_page.wait_for_timeout(150)

    assert not mobile_page.locator(".menu-toggle").is_visible()
    assert mobile_page.locator("nav.site-header .logo img").first.is_visible()
    assert mobile_page.locator("nav.site-header .site-nav__demo").first.is_visible()


def test_audit_redundancia_and_no_72h_across_site():
    import subprocess
    import sys

    res = subprocess.run(
        [sys.executable, str(ROOT / "tools/audit-redundancia.py"), "--strict-cross"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, f"audit-redundancia falló:\n{res.stdout}\n{res.stderr}"

    res_u = subprocess.run(
        [sys.executable, str(ROOT / "tools/audit-unificacion.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_u.returncode == 0, f"audit-unificacion falló:\n{res_u.stdout}\n{res_u.stderr}"

    for p in list(ROOT.glob("*.html")) + [ROOT / "blog/index.html", ROOT / "_layouts/post.html", ROOT / "pricing.md", ROOT / "llms.txt", ROOT / "llms-full.txt"]:
        txt = p.read_text(encoding="utf-8")
        assert not re.search(r"\b72\s*(?:h|horas)\b", txt, re.I), f"{p.name} conserva mención de plazo 72 h"


def test_v9_stubs_redirect_and_no_internal_links_to_stubs():
    """Todos los stubs de STUB_DESTINATIONS redirigen con meta refresh + canonical + noindex
    y ninguna de las 12 páginas activas ni _layouts/post.html enlaza a un stub."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("audit_unificacion", ROOT / "tools/audit-unificacion.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    stub_destinations: dict[str, str] = mod.STUB_DESTINATIONS
    stub_slugs = {k.replace(".html", "") for k in stub_destinations}

    for fname, dest in stub_destinations.items():
        stub_path = ROOT / fname
        assert stub_path.is_file(), f"Falta archivo stub {fname}"
        html = stub_path.read_text(encoding="utf-8")
        assert re.search(rf'http-equiv=["\']refresh["\'][^>]*url={re.escape(dest)}["\']', html, re.I), (
            f"{fname} debe tener meta refresh a {dest}"
        )
        assert re.search(rf'rel=["\']canonical["\'][^>]*href=["\']https://theia\.cl{re.escape(dest)}["\']', html, re.I), (
            f"{fname} debe tener canonical a https://theia.cl{dest}"
        )
        assert re.search(r'name=["\']robots["\'][^>]*content=["\']noindex', html, re.I), (
            f"{fname} debe tener meta robots noindex"
        )

    active_pages = [
        "index.html", "servicios.html", "precios.html", "orquestacion.html",
        "casos.html", "nosotros.html", "auditoria-contactabilidad.html",
        "inmobiliaria.html", "confianza.html", "terminos.html", "privacidad.html",
        "blog/index.html", "_layouts/post.html",
    ]
    for rel in active_pages:
        html = (ROOT / rel).read_text(encoding="utf-8")
        for href in re.findall(r'<a\b[^>]*\bhref=["\']([^"\']+)["\']', html, re.I):
            clean = href.split("#", 1)[0].split("?", 1)[0]
            if not clean.startswith("/"):
                continue
            slug = clean.lstrip("/").removesuffix(".html")
            assert slug not in stub_slugs, f"{rel} enlaza a stub prohibido: {href}"


def test_home_v11_mobile_viewport_and_copy_contracts(mobile_page):
    """Valida contratos v11 en 390x844 (hero <= 75% viewport, h1 <= 6 palabras, alturas y exclusiones)."""
    mobile_page.set_viewport_size({"width": 390, "height": 844})
    mobile_page.goto(f"{BASE}/", wait_until="domcontentloaded")
    mobile_page.wait_for_timeout(150)

    hero_box = mobile_page.locator("#hero .hero-grid > div").first.bounding_box()
    assert hero_box is not None and (hero_box["y"] + hero_box["height"]) <= 633, (
        f"Hero móvil (h1+bajada+CTA+proof) debe terminar <= 633px (75% de 844px), es {hero_box}"
    )
    h1_words = mobile_page.locator("#hero h1").inner_text().strip().split()
    assert len(h1_words) <= 6, f"H1 debe tener <= 6 palabras, tiene {len(h1_words)}: {h1_words}"

    mobile_page.evaluate(
        "() => { const b = document.getElementById('theia-cookie-banner'); if (b) b.style.display = 'none'; document.body.style.paddingBottom = '0'; }"
    )
    index_h = mobile_page.evaluate("() => document.documentElement.scrollHeight")
    # Tope DS v3: columna única centrada con padding generoso clamp(4rem,9vw,7rem) + 6 secciones apiladas
    assert index_h <= 6400, f"Altura móvil de index.html debe ser <= 6400px (DS v3), es {index_h}px"

    index_html = INDEX_HTML.read_text(encoding="utf-8")
    assert "Ejemplo ilustrativo" in index_html
    assert "Hacemos rendir el gasto" not in index_html

    mobile_page.goto(f"{BASE}/servicios.html", wait_until="domcontentloaded")
    mobile_page.wait_for_timeout(150)
    mobile_page.evaluate(
        "() => { const b = document.getElementById('theia-cookie-banner'); if (b) b.style.display = 'none'; document.body.style.paddingBottom = '0'; }"
    )
    servicios_h = mobile_page.evaluate("() => document.documentElement.scrollHeight")
    assert servicios_h <= 6500, f"Altura móvil de servicios.html debe ser <= 6500px (DS v3), es {servicios_h}px"

    nosotros_html = (ROOT / "nosotros.html").read_text(encoding="utf-8")
    for forbidden in ("78.474.636-4", "Equipo TheIA", "Más de 20 años", "+20 años"):
        assert forbidden not in nosotros_html, f"nosotros.html no debe contener '{forbidden}'"
