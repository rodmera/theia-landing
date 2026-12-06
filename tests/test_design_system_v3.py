"""Tests del Design System TheIA v3 (Índigo & Dorado Minimalista): tokens sincronizados, paleta CSS == tokens.json, sin literales sueltos, valores computados y docs."""
import json
import re
import subprocess
import sys

import pytest
from conftest import BASE, ROOT

TOKENS_PATH = ROOT / "docs/design-system/tokens.json"
DESIGN_DOC = ROOT / "docs/design-system/DESIGN-SYSTEM.md"
TOKENS_MD = ROOT / "docs/design-system/tokens.generated.md"
REFERENCIA_HTML = ROOT / "docs/design-system/referencia.html"
SITE_LAYOUT_CSS = ROOT / "site-layout.css"

PAGES_11 = [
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
]


def _load_tokens() -> dict:
    return json.loads(TOKENS_PATH.read_text(encoding="utf-8"))


def test_ds_v3_sync_check():
    """1. sync-design-tokens.py --check sale 0 (bloque CSS, tabla MD y referencia.html sincronizados)."""
    res = subprocess.run(
        [sys.executable, str(ROOT / "tools/sync-design-tokens.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, f"sync-design-tokens --check falló:\n{res.stdout}\n{res.stderr}"


def test_ds_v3_paleta_css_coincide_con_tokens_json():
    """2. Paleta de paper-theme.css y tokens-minimal.css coincide con tokens.json v3."""
    colors = _load_tokens()["color"]
    paper_css = (ROOT / "paper-theme.css").read_text(encoding="utf-8")
    min_css = (ROOT / "tokens-minimal.css").read_text(encoding="utf-8")

    def _extract_vars(css: str) -> dict[str, str]:
        return {m.group(1): m.group(2).strip().lower() for m in re.finditer(r"(?<![a-z0-9_-])(--[a-z0-9-]+)\s*:\s*([^;{}]+);", css)}

    p_vars = _extract_vars(paper_css)
    m_vars = _extract_vars(min_css)

    mapping = {
        "--paper": colors["surface"]["value"].lower(),
        "--paper-alt": colors["surface-tonal"]["value"].lower(),
        "--ink": colors["ink"]["value"].lower(),
        "--ink-sub": colors["muted"]["value"].lower(),
        "--ink-muted": colors["muted"]["value"].lower(),
        "--gold-ink": colors["gold-ink"]["value"].lower(),
        "--rule": colors["border"]["value"].lower(),
    }
    for var_name, expected in mapping.items():
        assert p_vars.get(var_name) == expected, f"paper-theme.css {var_name}={p_vars.get(var_name)} != {expected}"
        assert m_vars.get(var_name) == expected, f"tokens-minimal.css {var_name}={m_vars.get(var_name)} != {expected}"

    chrome_map = {
        "--chrome-bg": colors["brand"]["value"].lower(),
        "--chrome-text": colors["on-brand"]["value"].lower(),
        "--chrome-sub": colors["on-brand-nav"]["value"].lower(),
        "--chrome-gold": colors["gold"]["value"].lower(),
        "--chrome-gold-hover": colors["gold-hover"]["value"].lower(),
    }
    for var_name, expected in chrome_map.items():
        assert p_vars.get(var_name) == expected, f"paper-theme.css {var_name}={p_vars.get(var_name)} != {expected}"


def test_ds_v3_site_layout_sin_literales_repetidos():
    """3. site-layout.css no contiene fuera del bloque generado literales v2/v3 que ya son tokens."""
    txt = SITE_LAYOUT_CSS.read_text(encoding="utf-8")
    end_marker = "/* ds:tokens:end */"
    assert end_marker in txt
    after = txt.split(end_marker, 1)[1]
    forbidden = ("#855e00", "#f3efe6", "rgba(15, 23, 42, 0.14)", "border-radius: 10px", "#0f172a", "#1e293b", "#483984", "#d2b166")
    found = [lit for lit in forbidden if lit in after]
    assert not found, f"Literales prohibidos fuera de ds:tokens en site-layout.css: {found}"


@pytest.mark.parametrize("path", PAGES_11)
def test_ds_v3_valores_computados_en_navegador(mobile_page, desktop_page, path):
    """4. Playwright 390 y 1280 en las 11 páginas: valores computados == tokens.json v3."""
    for pg, w, h in ((mobile_page, 390, 844), (desktop_page, 1280, 800)):
        pg.set_viewport_size({"width": w, "height": h})
        pg.goto(f"{BASE}{path}", wait_until="domcontentloaded")
        pg.evaluate("() => document.fonts.ready")
        pg.evaluate("() => { const b = document.getElementById('theia-cookie-banner'); if (b) b.remove(); }")
        info = pg.evaluate("""() => {
            const h1 = document.querySelector('main h1');
            const h2 = document.querySelector('main h2');
            const p = document.querySelector('main p');
            const btn = document.querySelector('main .btn');
            const nav = document.querySelector('nav.site-header');
            const footer = document.querySelector('footer.site-footer');
            const logo = nav ? nav.querySelector('.logo img') : null;
            const navBtn = nav ? nav.querySelector('.site-nav__demo') : null;
            const nr = nav ? nav.getBoundingClientRect() : null;
            const lr = logo ? logo.getBoundingClientRect() : null;
            const br = navBtn ? navBtn.getBoundingClientRect() : null;
            return {
                h1Fs: h1 ? parseFloat(getComputedStyle(h1).fontSize) : null,
                h1Fw: h1 ? parseInt(getComputedStyle(h1).fontWeight, 10) : null,
                h1Ff: h1 ? getComputedStyle(h1).fontFamily : '',
                h2Fs: h2 ? parseFloat(getComputedStyle(h2).fontSize) : null,
                pFs: p ? parseFloat(getComputedStyle(p).fontSize) : null,
                bodyFf: getComputedStyle(document.body).fontFamily,
                btnH: btn ? btn.getBoundingClientRect().height : null,
                btnR: btn ? getComputedStyle(btn).borderRadius : null,
                navBg: nav ? getComputedStyle(nav).backgroundColor : null,
                navH: nr ? Math.round(nr.height) : null,
                logoH: lr ? Math.round(lr.height) : null,
                logoAirTop: (nr && lr) ? Math.round(lr.top - nr.top) : null,
                logoAirBot: (nr && lr) ? Math.round(nr.bottom - lr.bottom) : null,
                navBtnCenterDy: (lr && br) ? Math.round(Math.abs((lr.top + lr.bottom) / 2 - (br.top + br.bottom) / 2)) : null,
                footerBg: footer ? getComputedStyle(footer).backgroundColor : null,
                overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
            };
        }""")
        assert not info["overflow"], f"{path}@{w} tiene overflow horizontal"
        assert info["navH"] is not None and info["navH"] >= 79, f"{path}@{w} navH={info['navH']} < 80"
        assert info["logoH"] == 52, f"{path}@{w} logoH={info['logoH']} != 52"
        assert info["logoAirTop"] >= 13 and info["logoAirBot"] >= 13, f"{path}@{w} logo air=({info['logoAirTop']}, {info['logoAirBot']}) < 14"
        assert info["navBtnCenterDy"] <= 2, f"{path}@{w} navBtnCenterDy={info['navBtnCenterDy']} > 2"
        if w == 390:
            assert 33.5 <= info["h1Fs"] <= 42.0, f"{path}@390 h1={info['h1Fs']} fuera de [34, 42]"
        else:
            assert 52.0 <= info["h1Fs"] <= 60.5, f"{path}@1280 h1={info['h1Fs']} fuera de [52, 60]"
        assert info["h1Fw"] == 700, f"{path}@{w} h1 weight={info['h1Fw']} != 700"
        assert "merriweather" in info["h1Ff"].lower(), f"{path}@{w} h1 font={info['h1Ff']}"
        assert "inter" in info["bodyFf"].lower(), f"{path}@{w} body font={info['bodyFf']}"
        if info["h2Fs"] is not None:
            assert 25.5 <= info["h2Fs"] <= 36.5, f"{path}@{w} h2={info['h2Fs']} fuera de [26, 36]"
        if info["pFs"] is not None:
            assert info["pFs"] >= 15.5, f"{path}@{w} p={info['pFs']} < 16"
        if info["btnH"] is not None:
            assert 51.5 <= info["btnH"] <= 58.0 and info["btnR"] == "999px", f"{path}@{w} btn={info}"
        assert info["navBg"] == "rgb(72, 57, 132)", f"{path}@{w} navBg={info['navBg']}"
        assert info["footerBg"] == "rgb(72, 57, 132)", f"{path}@{w} footerBg={info['footerBg']}"


def test_ds_v3_documentacion_y_rutas_canonicas():
    """5. Archivos canónicos existen y DESIGN-SYSTEM.md menciona cada token de tokens.json."""
    for p in (TOKENS_PATH, DESIGN_DOC, TOKENS_MD, REFERENCIA_HTML, ROOT / "tools/sync-design-tokens.py"):
        assert p.exists(), f"Falta archivo canónico: {p}"
    doc = DESIGN_DOC.read_text(encoding="utf-8")
    assert "workspace/tmp" not in doc, "DESIGN-SYSTEM.md no debe citar rutas efímeras en workspace/tmp"
    tokens = _load_tokens()
    missing = []
    for grp in ("color", "font", "type", "space", "radius", "size", "shadow", "breakpoints"):
        for name in tokens.get(grp, {}):
            if name not in doc:
                missing.append(f"{grp}.{name}")
    assert not missing, f"Tokens de tokens.json sin mencionar en DESIGN-SYSTEM.md: {missing}"


def test_ds_v3_agents_md_sin_reglas_obsoletas():
    """6. AGENTS.md y CLAUDE.md apuntan a DESIGN-SYSTEM.md y no afirman reglas v1 obsoletas."""
    for fn in ("AGENTS.md", "CLAUDE.md"):
        txt = (ROOT / fn).read_text(encoding="utf-8")
        assert "docs/design-system/DESIGN-SYSTEM.md" in txt, f"{fn} no enlaza DESIGN-SYSTEM.md"
        assert "52px × 52px" not in txt, f"{fn} aún contiene '52px × 52px'"
        assert "modo OSCURO" not in txt, f"{fn} aún contiene 'modo OSCURO'"


def test_b1_footer_pack_despegue_una_linea_movil(mobile_page):
    """B1: 'Pack Despegue' en footer usa nowrap/nbsp, mide 1 línea en 360/390/430 y no causa overflow."""
    for w, h in ((360, 780), (390, 844), (430, 932)):
        mobile_page.set_viewport_size({"width": w, "height": h})
        mobile_page.goto(f"{BASE}/", wait_until="domcontentloaded")
        mobile_page.evaluate("() => document.fonts.ready")
        info = mobile_page.evaluate("""() => {
            const a = document.querySelector('footer a[href="/auditoria-contactabilidad"]');
            if (!a) return null;
            const rg = document.createRange();
            rg.selectNodeContents(a);
            const ys = [...new Set([...rg.getClientRects()].filter(r => r.width > 2).map(r => Math.round(r.top / 4)))];
            return {
                lines: ys.length,
                hasNbspOrNowrap: a.textContent.includes('\\u00a0') || getComputedStyle(a).whiteSpace === 'nowrap',
                sw: document.documentElement.scrollWidth,
                cw: document.documentElement.clientWidth,
            };
        }""")
        assert info is not None
        assert info["hasNbspOrNowrap"], f"footer Pack Despegue@{w} sin &nbsp; ni white-space:nowrap"
        assert info["lines"] == 1, f"footer Pack Despegue@{w} se partió en {info['lines']} líneas"
        assert info["sw"] <= info["cw"] + 1, f"footer@{w} overflow: {info}"


def test_b2_precios_nota_whatsapp_sin_viuda_ultima_linea(mobile_page, desktop_page):
    """B2: en /precios (360/390/430/1280), última línea de la nota WhatsApp tiene >= 3 palabras reales."""
    for pg, w, h in ((mobile_page, 360, 780), (mobile_page, 390, 844), (mobile_page, 430, 932), (desktop_page, 1280, 800)):
        pg.set_viewport_size({"width": w, "height": h})
        pg.goto(f"{BASE}/precios.html", wait_until="domcontentloaded")
        pg.evaluate("() => document.fonts.ready")
        info = pg.evaluate(r"""() => {
            const p = document.querySelector('.pricing-features-box p.price-note');
            if (!p) return null;
            const pw = p.getBoundingClientRect().width;
            const tokens = [];
            const tw = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
            let n;
            while ((n = tw.nextNode())) {
                for (const m of n.textContent.matchAll(/\S+/g)) {
                    if (!/[A-Za-zÁÉÍÓÚÑáéíóúñ0-9]/.test(m[0])) continue;
                    const rg = document.createRange();
                    rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length);
                    const bb = rg.getBoundingClientRect();
                    if (bb.width > 0) tokens.push({ y: Math.round(bb.top), l: bb.left, r: bb.right, t: m[0] });
                }
            }
            const maxY = Math.max(...tokens.map(x => x.y));
            const last = tokens.filter(x => Math.abs(x.y - maxY) <= 4);
            const lastW = Math.max(...last.map(x => x.r)) - Math.min(...last.map(x => x.l));
            return { words: last.length, text: last.map(x => x.t).join(' '), ratio: Math.round((lastW / pw) * 100) };
        }""")
        assert info is not None
        assert info["words"] >= 3, f"/precios@{w} B2 última línea < 3 palabras: {info}"


def test_b3_posts_pre_code_sin_desborde(mobile_page, tmp_path):
    """B3: en los posts renderizados a 390px, ningún <pre> tiene scrollWidth > clientWidth ni desborda la página."""
    import http.server, importlib.util, posixpath, threading, urllib.parse

    if importlib.util.find_spec("markdown") is None or importlib.util.find_spec("yaml") is None:
        pytest.skip("Módulo markdown/pyyaml no instalado en este entorno")

    spec = importlib.util.spec_from_file_location("render_posts_preview", ROOT / "tools/render-posts-preview.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    slugs = mod.render_posts(ROOT, tmp_path)
    assert len(slugs) > 0, "render_posts devolvió lista vacía"

    tmp_resolved = tmp_path.resolve()
    root_resolved = ROOT.resolve()

    class OverlayHandler(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, path):
            raw = urllib.parse.unquote(path.split("#", 1)[0].split("?", 1)[0])
            norm = posixpath.normpath(raw).lstrip("/")
            for base_dir in (tmp_resolved, root_resolved):
                cand = (base_dir / norm).resolve()
                if not cand.is_relative_to(base_dir):
                    continue
                if cand.is_dir():
                    cand = (cand / "index.html").resolve()
                if cand.is_relative_to(base_dir) and cand.exists():
                    return str(cand)
            return str(tmp_resolved / "__not_found__")

        def log_message(self, *a):
            pass

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), OverlayHandler)
    httpd.daemon_threads = True
    srv_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    srv_thread.start()
    try:
        port = httpd.server_address[1]
        mobile_page.set_viewport_size({"width": 390, "height": 844})
        total_pre = 0
        for slug in slugs:
            resp = mobile_page.goto(f"http://127.0.0.1:{port}/blog/{slug}/", wait_until="load")
            assert resp is not None and resp.status == 200, f"post {slug} devolvió status={getattr(resp, 'status', None)}"
            mobile_page.evaluate("() => document.fonts.ready")
            res = mobile_page.evaluate("""() => {
                const errs = [];
                if (document.documentElement.scrollWidth > document.documentElement.clientWidth + 1) {
                    errs.push(`page overflow ${document.documentElement.scrollWidth}>${document.documentElement.clientWidth}`);
                }
                const pres = document.querySelectorAll('.post-content pre');
                pres.forEach((pre, i) => {
                    if (pre.scrollWidth > pre.clientWidth + 1) {
                        errs.push(`pre[${i}] scrollWidth=${pre.scrollWidth} > clientWidth=${pre.clientWidth}`);
                    }
                });
                return {errs, preCount: pres.length};
            }""")
            assert not res["errs"], f"post {slug}@390 B3: {res['errs']}"
            total_pre += res["preCount"]
        assert total_pre > 0, "No se encontró ningún bloque .post-content pre en los posts renderizados"
    finally:
        httpd.shutdown()
        httpd.server_close()
        srv_thread.join(timeout=5)
