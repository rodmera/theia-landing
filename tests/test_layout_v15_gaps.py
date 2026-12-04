"""Tests obligatorios v15: ritmo vertical, sin huecos vacíos, blog sin cajas anidadas, imágenes sin 404 y tablas móviles."""
from pathlib import Path
import re
import pytest
from conftest import BASE, ROOT

GAPS_JS = (Path(__file__).resolve().parent / "layout_gaps.js").read_text(encoding="utf-8")
UA_IPHONE = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1"
)

PAGES_12 = [
    "/",
    "/servicios.html",
    "/precios.html",
    "/orquestacion.html",
    "/casos.html",
    "/nosotros.html",
    "/confianza.html",
    "/auditoria-contactabilidad.html",
    "/inmobiliaria.html",
    "/privacidad.html",
    "/terminos.html",
    "/blog/",
]


def _scan(page, path, w, h, mobile):
    page.set_viewport_size({"width": w, "height": h})
    page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
    page.evaluate("() => document.fonts.ready")
    page.evaluate(
        "() => { const cb = document.getElementById('theia-cookie-banner'); if (cb) cb.remove(); document.body.style.paddingBottom = '0'; }"
    )
    page.evaluate("() => { for (let y = 0; y <= document.documentElement.scrollHeight; y += 400) window.scrollTo(0, y); window.scrollTo(0, 0); }")
    page.wait_for_timeout(80)
    return page.evaluate(f"({GAPS_JS})", {"mobile": mobile})


@pytest.mark.parametrize("path", PAGES_12)
def test_sin_huecos_verticales_vacios(mobile_page, desktop_page, path):
    """Criterios 1, 4, 5, 7 y 8 de v15 en 360, 390, 430 y 1280."""
    for vp_name, pg, w, h, mob in (
        ("360", mobile_page, 360, 780, True),
        ("390", mobile_page, 390, 844, True),
        ("430", mobile_page, 430, 932, True),
        ("1280", desktop_page, 1280, 800, False),
    ):
        res = _scan(pg, path, w, h, mob)
        assert not res["bigGaps"], f"{path}@{vp_name} huecos > umbral: {res['bigGaps']}"
        assert not res["emptyBlocks"], f"{path}@{vp_name} bloques vacíos: {res['emptyBlocks']}"
        assert not res["padViolations"], f"{path}@{vp_name} padding > máximo: {res['padViolations']}"
        assert not res["brokenImgs"], f"{path}@{vp_name} imágenes rotas (naturalWidth=0): {res['brokenImgs']}"
        assert not res["badTables"], f"{path}@{vp_name} tablas cortadas: {res['badTables']}"
        assert res["scrollW"] <= res["clientW"] + 1, f"{path}@{vp_name} overflow horizontal: {res['scrollW']} > {res['clientW']}"


def test_v15_blog_sin_cajas_anidadas(mobile_page, desktop_page):
    """Criterio 6: en /blog/ ningún hijo .post-card-* tiene borde ni fondo distinto a transparente."""
    for pg, w, h in ((mobile_page, 390, 844), (desktop_page, 1280, 800)):
        pg.set_viewport_size({"width": w, "height": h})
        pg.goto(f"{BASE}/blog/", wait_until="domcontentloaded")
        pg.wait_for_timeout(120)
        issues = pg.evaluate("""() => {
            const bad = [];
            const sels = '.post-card-title, .post-card-meta, .post-card-excerpt, .post-card-read, .post-card-body';
            for (const el of document.querySelectorAll(sels)) {
                const cs = getComputedStyle(el);
                if (parseFloat(cs.borderTopWidth) > 0 || parseFloat(cs.borderLeftWidth) > 0) {
                    bad.push(`${el.className}: border=${cs.borderTopWidth}`);
                }
                if (cs.backgroundColor && cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent') {
                    bad.push(`${el.className}: bg=${cs.backgroundColor}`);
                }
            }
            return bad;
        }""")
        assert not issues, f"/blog/ ({w}) cajas anidadas detectadas: {issues[:8]}"


def test_v15_imagenes_locales_publicables():
    """Criterio 7: toda ruta local de imagen en blog/index.html, _posts/*.md y _layouts/*.html existe y no está en exclude de _config.yml."""
    cfg = (ROOT / "_config.yml").read_text(encoding="utf-8")
    m_exc = re.search(r"^exclude:\s*\n((?:\s*-\s*.+\n)+)", cfg, re.M)
    excluded = []
    if m_exc:
        for line in m_exc.group(1).splitlines():
            item = line.strip().lstrip("-").strip().strip("\"'").rstrip("/")
            if item:
                excluded.append(item)

    files = [ROOT / "blog/index.html", *sorted((ROOT / "_posts").glob("*.md")), *sorted((ROOT / "_layouts").glob("*.html"))]
    errors = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        srcs = set()
        srcs.update(re.findall(r'<img\b[^>]*\bsrc=["\'](/[^"\']+)["\']', text))
        srcs.update(re.findall(r'^image:\s*(/\S+)', text, re.M))
        srcs.update(re.findall(r'!\[[^\]]*\]\((/[^)]+)\)', text))
        for src in sorted(srcs):
            if "{{" in src or "{%" in src:
                continue
            rel = src.lstrip("/")
            if not (ROOT / rel).exists():
                errors.append(f"{f.relative_to(ROOT)}: imagen inexistente {src}")
            for ex in excluded:
                if rel == ex or rel.startswith(ex + "/"):
                    errors.append(f"{f.relative_to(ROOT)}: imagen bajo carpeta excluida '{ex}': {src}")
    assert not errors, "Problemas con rutas locales de imágenes:\n" + "\n".join(errors)


def test_v15_confianza_tabla_apilada_y_auditoria_3_columnas(mobile_page, desktop_page):
    """Confianza en 360/390/430 muestra las 3 columnas sin recorte; Auditoría a 1280 tiene 3 tarjetas en fila ocupando 1016px."""
    for w, h in ((360, 780), (390, 844), (430, 932)):
        mobile_page.set_viewport_size({"width": w, "height": h})
        mobile_page.goto(f"{BASE}/confianza.html", wait_until="domcontentloaded")
        mobile_page.wait_for_timeout(80)
        res = mobile_page.evaluate("""() => {
            const cells = [...document.querySelectorAll('.subproc-table tbody td')];
            const outOfView = cells.filter(c => c.getBoundingClientRect().right > innerWidth + 1).length;
            return { total: cells.length, outOfView };
        }""")
        assert res["total"] == 9 and res["outOfView"] == 0, f"confianza@{w}: {res}"

    desktop_page.set_viewport_size({"width": 1280, "height": 800})
    desktop_page.goto(f"{BASE}/auditoria-contactabilidad.html", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(80)
    aud = desktop_page.evaluate("""() => {
        const cards = [...document.querySelectorAll('.alcance-grid > *')];
        const rects = cards.map(c => c.getBoundingClientRect());
        return {
            n: cards.length,
            tops: rects.map(r => Math.round(r.top)),
            left: Math.round(Math.min(...rects.map(r => r.left))),
            right: Math.round(Math.max(...rects.map(r => r.right))),
        };
    }""")
    assert aud["n"] == 3
    assert max(aud["tops"]) - min(aud["tops"]) <= 4, f"auditoria@1280 tarjetas no en 1 fila: {aud}"
    assert abs(aud["left"] - 132) <= 2 and abs(aud["right"] - 1148) <= 2, f"auditoria@1280 ancho != 132..1148: {aud}"
