"""Tests obligatorios v15 (ronda 2): ritmo vertical estricto, viudas 0 en p/li/summary, blog, imágenes, tablas y 8 posts."""
import http.server
import importlib.util
from pathlib import Path
import re
import socketserver
import threading
import pytest
from conftest import BASE, ROOT

GAPS_JS = (Path(__file__).resolve().parent / "layout_gaps.js").read_text(encoding="utf-8")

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


def _scan(page, path, w, h, mobile, base_url=BASE):
    page.set_viewport_size({"width": w, "height": h})
    page.goto(f"{base_url}{path}", wait_until="domcontentloaded")
    page.evaluate("() => document.fonts.ready")
    page.evaluate(
        "() => { const cb = document.getElementById('theia-cookie-banner'); if (cb) cb.remove(); document.body.style.paddingBottom = '0'; }"
    )
    page.evaluate("() => { for (let y = 0; y <= document.documentElement.scrollHeight; y += 400) window.scrollTo(0, y); window.scrollTo(0, 0); }")
    page.wait_for_timeout(80)
    return page.evaluate(f"({GAPS_JS})", {"mobile": mobile})


@pytest.mark.parametrize("path", PAGES_12)
def test_sin_huecos_verticales_vacios(mobile_page, desktop_page, path):
    """Criterios 1, 2, 4, 5, 7 y 8 de v15 en 360, 390, 430 y 1280."""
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
        assert not res["brokenImgs"], f"{path}@{vp_name} imágenes rotas: {res['brokenImgs']}"
        assert not res["badTables"], f"{path}@{vp_name} tablas cortadas: {res['badTables']}"
        assert res["scrollW"] <= res["clientW"] + 1, f"{path}@{vp_name} overflow: {res['scrollW']} > {res['clientW']}"


@pytest.mark.parametrize("path", PAGES_12)
def test_v15_cero_viudas_parrafos_movil(mobile_page, path):
    """Criterio 9: 0 últimas líneas de una sola palabra en p/li/summary de main a 360/390/430 (bloques >3 palabras)."""
    for vp_name, w, h in (("360", 360, 780), ("390", 390, 844), ("430", 430, 932)):
        mobile_page.set_viewport_size({"width": w, "height": h})
        mobile_page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
        mobile_page.evaluate("() => document.fonts.ready")
        mobile_page.evaluate(
            "() => { const cb = document.getElementById('theia-cookie-banner'); if (cb) cb.remove(); document.body.style.paddingBottom = '0'; }"
        )
        widows = mobile_page.evaluate(r"""() => {
            const hiddenAnc = (e) => {
                for (let n = e; n && n !== document.documentElement; n = n.parentElement) {
                    const cs = getComputedStyle(n);
                    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) return true;
                    if (n.parentElement && n.parentElement.tagName === 'DETAILS' && !n.parentElement.open && n.tagName !== 'SUMMARY') return true;
                }
                return false;
            };
            const out = [];
            for (const e of document.querySelectorAll('main p, main li, main summary')) {
                if (hiddenAnc(e)) continue;
                const txt = (e.innerText || '').trim();
                const words = txt.split(/\s+/).filter(Boolean);
                if (words.length <= 3) continue;
                const tops = [];
                const w2 = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
                let m;
                while ((m = w2.nextNode())) {
                    const re = /\S+/g;
                    let k;
                    while ((k = re.exec(m.textContent))) {
                        const rg = document.createRange();
                        rg.setStart(m, k.index);
                        rg.setEnd(m, k.index + k[0].length);
                        const bb = rg.getBoundingClientRect();
                        if (bb.width > 0) tops.push(Math.round(bb.top + scrollY));
                    }
                }
                if (!tops.length) continue;
                const mx = Math.max(...tops), mn = Math.min(...tops);
                if (mx - mn < 8) continue;
                if (tops.filter(t => Math.abs(t - mx) < 5).length === 1) {
                    out.push(`<${e.tagName.toLowerCase()}> "${txt.slice(0, 60)}" (last=${words[words.length - 1]})`);
                }
            }
            return out;
        }""")
        assert not widows, f"{path}@{vp_name} viudas en p/li/summary:\n" + "\n".join(widows[:8])


def test_v15_consistencia_ritmo_entre_bandas(mobile_page, desktop_page):
    """Criterios 2 y 3: ritmo consistente entre bandas ([48,72] móvil / [80,112] escritorio) y hero->sección consistente."""
    hero_pages = ["/", "/servicios.html", "/precios.html", "/orquestacion.html", "/casos.html", "/confianza.html", "/auditoria-contactabilidad.html", "/inmobiliaria.html"]
    for vp_name, pg, w, h, mob, max_diff, lo, hi in (
        ("390", mobile_page, 390, 844, True, 12, 48, 72),
        ("1280", desktop_page, 1280, 800, False, 16, 80, 112),
    ):
        hero_gaps = {}
        for path in hero_pages:
            pg.set_viewport_size({"width": w, "height": h})
            pg.goto(f"{BASE}{path}", wait_until="domcontentloaded")
            pg.evaluate("() => document.fonts.ready")
            pg.evaluate("() => { const cb = document.getElementById('theia-cookie-banner'); if (cb) cb.remove(); }")
            gap = pg.evaluate("""() => {
                const hero = document.querySelector('main > header, main > section');
                const next = hero ? hero.nextElementSibling : null;
                if (!hero || !next) return null;
                const hcs = getComputedStyle(hero), ncs = getComputedStyle(next);
                return Math.round(parseFloat(hcs.paddingBottom) + parseFloat(ncs.paddingTop));
            }""")
            if gap is not None:
                hero_gaps[path] = gap
                assert lo <= gap <= hi, f"{path}@{vp_name} hero->sec pb+pt={gap}px fuera de [{lo},{hi}]"
        diff = max(hero_gaps.values()) - min(hero_gaps.values())
        assert diff <= max_diff, f"Inconsistencia hero->sec @{vp_name} (diff={diff} > {max_diff}): {hero_gaps}"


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
    excluded = [line.strip().lstrip("-").strip().strip("\"'").rstrip("/") for line in (m_exc.group(1).splitlines() if m_exc else []) if line.strip()]

    files = [ROOT / "blog/index.html", *sorted((ROOT / "_posts").glob("*.md")), *sorted((ROOT / "_layouts").glob("*.html"))]
    errors = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        srcs = set(re.findall(r'<img\b[^>]*\bsrc=["\'](/[^"\']+)["\']', text))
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


def test_v15_posts_renderizados_sin_huecos_ni_tablas_cortadas(mobile_page, desktop_page, tmp_path):
    """Renderiza los 8 posts con tools/render-posts-preview.py y verifica gaps, tablas e imágenes en 360/390/430/1280."""
    if importlib.util.find_spec("markdown") is None or importlib.util.find_spec("yaml") is None:
        pytest.skip("Módulo markdown/pyyaml no instalado en este entorno")

    spec = importlib.util.spec_from_file_location("render_posts_preview", ROOT / "tools/render-posts-preview.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    slugs = mod.render_posts(ROOT, tmp_path)
    assert len(slugs) >= 8

    class OverlayHandler(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, path):
            clean = path.split("?", 1)[0].lstrip("/")
            cand = tmp_path / clean
            if cand.is_dir():
                cand = cand / "index.html"
            return str(cand if cand.exists() else ROOT / clean)
        def log_message(self, *a):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), OverlayHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base_url = f"http://127.0.0.1:{port}"
    try:
        for vp_name, pg, w, h, mob in (
            ("360", mobile_page, 360, 780, True),
            ("390", mobile_page, 390, 844, True),
            ("430", mobile_page, 430, 932, True),
            ("1280", desktop_page, 1280, 800, False),
        ):
            for slug in slugs:
                res = _scan(pg, f"/blog/{slug}/", w, h, mob, base_url=base_url)
                assert not res["bigGaps"], f"post {slug}@{vp_name} bigGaps: {res['bigGaps']}"
                if mob:
                    assert res["maxGap"] <= 90, f"post {slug}@{vp_name} maxGap={res['maxGap']}px > 90px (B2)"
                assert not res["brokenImgs"], f"post {slug}@{vp_name} brokenImgs: {res['brokenImgs']}"
                assert not res["badTables"], f"post {slug}@{vp_name} badTables: {res['badTables']}"
                assert res["scrollW"] <= res["clientW"] + 1, f"post {slug}@{vp_name} overflow"
    finally:
        httpd.shutdown()
        httpd.server_close()
