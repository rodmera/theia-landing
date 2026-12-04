"""Tests del Design System TheIA v2 (A4): tokens sincronizados, paleta CSS == tokens.json, sin literales sueltos, valores computados y docs."""
import json
from pathlib import Path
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


def test_ds_v2_sync_check():
    """1. sync-design-tokens.py --check sale 0 (bloque CSS, tabla MD y referencia.html sincronizados)."""
    res = subprocess.run(
        [sys.executable, str(ROOT / "tools/sync-design-tokens.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, f"sync-design-tokens --check falló:\n{res.stdout}\n{res.stderr}"


def test_ds_v2_paleta_css_coincide_con_tokens_json():
    """2. Paleta de paper-theme.css y tokens-minimal.css coincide con tokens.json."""
    colors = _load_tokens()["color"]
    paper_css = (ROOT / "paper-theme.css").read_text(encoding="utf-8")
    min_css = (ROOT / "tokens-minimal.css").read_text(encoding="utf-8")

    def _extract_vars(css: str) -> dict[str, str]:
        return {m.group(1): m.group(2).strip().lower() for m in re.finditer(r"(?<![a-z0-9_-])(--[a-z0-9-]+)\s*:\s*([^;{}]+);", css)}

    p_vars = _extract_vars(paper_css)
    m_vars = _extract_vars(min_css)

    shared = ("paper", "paper-alt", "ink", "ink-sub", "ink-muted", "gold-ink", "rule")
    for name in shared:
        expected = colors[name]["value"].lower()
        assert p_vars.get(f"--{name}") == expected, f"paper-theme.css --{name}={p_vars.get(f'--{name}')} != {expected}"
        assert m_vars.get(f"--{name}") == expected, f"tokens-minimal.css --{name}={m_vars.get(f'--{name}')} != {expected}"

    for name in ("chrome-bg", "chrome-text", "chrome-sub", "chrome-gold", "chrome-gold-hover"):
        expected = colors[name]["value"].lower()
        assert p_vars.get(f"--{name}") == expected, f"paper-theme.css --{name}={p_vars.get(f'--{name}')} != {expected}"


def test_ds_v2_site_layout_sin_literales_repetidos():
    """3. site-layout.css no contiene fuera del bloque generado literales que ya son tokens."""
    txt = SITE_LAYOUT_CSS.read_text(encoding="utf-8")
    end_marker = "/* ds:tokens:end */"
    assert end_marker in txt
    after = txt.split(end_marker, 1)[1]
    forbidden = ("#855e00", "#f3efe6", "rgba(15, 23, 42, 0.14)", "border-radius: 10px", "#0f172a", "#1e293b")
    found = [lit for lit in forbidden if lit in after]
    assert not found, f"Literales prohibidos fuera de ds:tokens en site-layout.css: {found}"


@pytest.mark.parametrize("path", PAGES_11)
def test_ds_v2_valores_computados_en_navegador(mobile_page, desktop_page, path):
    """4. Playwright 390 y 1280 en las 11 páginas: valores computados == tokens.json."""
    for pg, w, h, exp_h1, exp_h2, exp_axis, exp_pad in (
        (mobile_page, 390, 844, 30.0, 24.0, 20.0, 24.0),
        (desktop_page, 1280, 800, 48.0, 34.0, 132.0, 40.0),
    ):
        pg.set_viewport_size({"width": w, "height": h})
        pg.goto(f"{BASE}{path}", wait_until="domcontentloaded")
        pg.evaluate("() => document.fonts.ready")
        pg.evaluate("() => { const b = document.getElementById('theia-cookie-banner'); if (b) b.remove(); }")
        info = pg.evaluate("""() => {
            const h1 = document.querySelector('main h1');
            const h2 = document.querySelector('main h2');
            const p = document.querySelector('main p');
            const btn = document.querySelector('main .btn');
            const sec = [...document.querySelectorAll('main > section')].find(s => !s.matches('.hero,.home-section--hero,.srv-hero,.orq-hero,.trust-hero,.pricing,.about-hero'));
            return {
                h1Fs: h1 ? parseFloat(getComputedStyle(h1).fontSize) : null,
                h1Left: h1 ? h1.getBoundingClientRect().left : null,
                h2Fs: h2 ? parseFloat(getComputedStyle(h2).fontSize) : null,
                pFs: p ? parseFloat(getComputedStyle(p).fontSize) : null,
                btnH: btn ? btn.getBoundingClientRect().height : null,
                btnR: btn ? getComputedStyle(btn).borderRadius : null,
                secPt: sec ? parseFloat(getComputedStyle(sec).paddingTop) : null,
            };
        }""")
        assert abs(info["h1Fs"] - exp_h1) <= 0.5, f"{path}@{w} h1={info['h1Fs']} != {exp_h1}"
        assert abs(info["h1Left"] - exp_axis) <= 1.0, f"{path}@{w} h1Left={info['h1Left']} != {exp_axis}"
        if info["h2Fs"] is not None:
            assert abs(info["h2Fs"] - exp_h2) <= 0.5, f"{path}@{w} h2={info['h2Fs']} != {exp_h2}"
        if info["pFs"] is not None:
            assert info["pFs"] >= 16.0 - 0.5, f"{path}@{w} p={info['pFs']} < 16"
        if info["btnH"] is not None:
            assert abs(info["btnH"] - 48.0) <= 0.5 and info["btnR"] == "8px", f"{path}@{w} btn={info}"
        if info["secPt"] is not None:
            assert abs(info["secPt"] - exp_pad) <= 0.5, f"{path}@{w} secPt={info['secPt']} != {exp_pad}"


def test_ds_v2_documentacion_y_rutas_canonicas():
    """5. Archivos canónicos existen y DESIGN-SYSTEM.md menciona cada token de tokens.json."""
    for p in (TOKENS_PATH, DESIGN_DOC, TOKENS_MD, REFERENCIA_HTML, ROOT / "tools/sync-design-tokens.py"):
        assert p.exists(), f"Falta archivo canónico: {p}"
    doc = DESIGN_DOC.read_text(encoding="utf-8")
    tokens = _load_tokens()
    missing = []
    for grp in ("color", "font", "type", "space", "radius", "size", "shadow", "breakpoints"):
        for name in tokens.get(grp, {}):
            if name not in doc:
                missing.append(f"{grp}.{name}")
    assert not missing, f"Tokens de tokens.json sin mencionar en DESIGN-SYSTEM.md: {missing}"


def test_ds_v2_agents_md_sin_reglas_obsoletas():
    """6. AGENTS.md y CLAUDE.md apuntan a DESIGN-SYSTEM.md y no afirman reglas v1 obsoletas."""
    for fn in ("AGENTS.md", "CLAUDE.md"):
        txt = (ROOT / fn).read_text(encoding="utf-8")
        assert "docs/design-system/DESIGN-SYSTEM.md" in txt, f"{fn} no enlaza DESIGN-SYSTEM.md"
        assert "text-align: center" not in txt, f"{fn} aún contiene 'text-align: center'"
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
    """B2: en /precios (360/390/430/1280), última línea de la nota WhatsApp tiene >= 3 palabras reales (no 'de Servicio.')."""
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
    """B3: en los 8 posts renderizados a 390px, ningún <pre> tiene scrollWidth > clientWidth ni desborda la página."""
    import http.server, importlib.util, socketserver, threading

    if importlib.util.find_spec("markdown") is None or importlib.util.find_spec("yaml") is None:
        pytest.skip("Módulo markdown/pyyaml no instalado en este entorno")

    spec = importlib.util.spec_from_file_location("render_posts_preview", ROOT / "tools/render-posts-preview.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    slugs = mod.render_posts(ROOT, tmp_path)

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
    try:
        mobile_page.set_viewport_size({"width": 390, "height": 844})
        for slug in slugs:
            mobile_page.goto(f"http://127.0.0.1:{port}/blog/{slug}/", wait_until="domcontentloaded")
            mobile_page.evaluate("() => document.fonts.ready")
            bad = mobile_page.evaluate("""() => {
                const errs = [];
                if (document.documentElement.scrollWidth > document.documentElement.clientWidth + 1) {
                    errs.push(`page overflow ${document.documentElement.scrollWidth}>${document.documentElement.clientWidth}`);
                }
                document.querySelectorAll('.post-content pre').forEach((pre, i) => {
                    if (pre.scrollWidth > pre.clientWidth + 1) {
                        errs.push(`pre[${i}] scrollWidth=${pre.scrollWidth} > clientWidth=${pre.clientWidth}`);
                    }
                });
                return errs;
            }""")
            assert not bad, f"post {slug}@390 B3: {bad}"
    finally:
        httpd.shutdown()
        httpd.server_close()
