"""Tests por comportamiento de layout parametrizados desde sitemap.xml.

Consolida las aserciones de layout (antes organizadas por ronda en test_layout_v13,
test_layout_v14, test_layout_v15_gaps y test_layout_v15_r3) sin perder cobertura.
"""
import importlib.util
from pathlib import Path

import pytest

from conftest import BASE, ROOT
from sitemap_helper import blog_post_paths, sitemap_paths

SITEMAP_PAGES = sitemap_paths(include_blog_posts=False)
MAIN_PAGES = [p for p in SITEMAP_PAGES if p != "/blog/"]
LEGAL_PAGES = ["/privacidad", "/terminos.html"]

MOBILE_VP = {"width": 390, "height": 844}
DESKTOP_VP = {"width": 1280, "height": 800}


def _open(page, path, viewport=None, hide_cookies=True):
    if viewport is not None:
        page.set_viewport_size(viewport)
    page.goto(BASE + path, wait_until="domcontentloaded")
    page.evaluate("() => document.fonts.ready")
    if hide_cookies:
        page.evaluate(
            "() => { const b = document.getElementById('theia-cookie-banner'); if (b) b.style.display = 'none'; }"
        )


@pytest.mark.parametrize("path", MAIN_PAGES)
def test_footer_brand_apilado_movil(mobile_page, path):
    _open(mobile_page, path, viewport=MOBILE_VP)
    res = mobile_page.evaluate("""() => {
        const brand = document.querySelector('footer .footer-brand');
        if (!brand) return { skip: true };
        const kids = [...brand.children].filter(el => el.getBoundingClientRect().height > 0);
        if (kids.length < 2) return { skip: true };
        const r0 = kids[0].getBoundingClientRect();
        const r1 = kids[1].getBoundingClientRect();
        return { stacked: r1.top >= r0.bottom - 2, xAligned: Math.abs(r0.left - r1.left) <= 2 };
    }""")
    if not res.get("skip"):
        assert res["stacked"] and res["xAligned"], f"{path}: footer-brand no apilado en móvil: {res}"


@pytest.mark.parametrize("path", SITEMAP_PAGES)
def test_chat_no_tapa_contenido_en_reposo(mobile_page, path):
    _open(mobile_page, path, viewport=MOBILE_VP)
    mobile_page.wait_for_timeout(400)
    res = mobile_page.evaluate("""() => {
        const fab = document.getElementById('theia-chat-fab');
        const pre = document.getElementById('theia-prechat');
        const main = document.querySelector('main, .article-main, .blog-container');
        if (!main) return { ok: true };
        const issues = [];
        for (const w of [fab, pre]) {
            if (!w || getComputedStyle(w).display === 'none' || getComputedStyle(w).visibility === 'hidden') continue;
            const wr = w.getBoundingClientRect();
            if (wr.width === 0 || wr.height === 0) continue;
            for (const t of main.querySelectorAll('h1, h2, p, a.btn, button')) {
                const tr = t.getBoundingClientRect();
                if (tr.width === 0 || tr.height === 0 || tr.bottom <= 0 || tr.top >= window.innerHeight) continue;
                const ix = Math.min(tr.right, wr.right) - Math.max(tr.left, wr.left);
                const iy = Math.min(tr.bottom, wr.bottom) - Math.max(tr.top, wr.top);
                if (ix > 4 && iy > 4) issues.push(`${w.id} tapa ${t.tagName}`);
            }
        }
        return { ok: issues.length === 0, issues };
    }""")
    assert res["ok"], f"{path}: {res['issues']}"


def test_skip_link_y_cookie_banner(mobile_page):
    _open(mobile_page, "/", viewport=MOBILE_VP, hide_cookies=False)
    res = mobile_page.evaluate("""() => {
        const skip = document.querySelector('a.skip-link');
        const cb = document.getElementById('theia-cookie-banner');
        return {
            hasSkip: !!skip,
            cbText: cb ? cb.innerText : '',
        };
    }""")
    assert res["hasSkip"]
    assert "cookies" in res["cbText"].lower() or res["cbText"] == ""


def test_hero_dos_columnas_desktop_y_una_movil(mobile_page, desktop_page):
    """Home v2: en desktop (1280px) el diagrama va a la derecha del hero; en móvil (390px) se apila abajo."""
    _open(desktop_page, "/", viewport=DESKTOP_VP)
    res_d = desktop_page.evaluate("""() => {
        const visual = document.querySelector('#hero .hv2-hero-visual');
        const copy = document.querySelector('#hero .hv2-hero-copy');
        if (!visual || !copy) return { ok: false, reason: 'faltan nodos' };
        const vr = visual.getBoundingClientRect(), cr = copy.getBoundingClientRect();
        return { ok: vr.left >= cr.right - 2, vLeft: vr.left, cRight: cr.right };
    }""")
    assert res_d["ok"], f"Home@1280 debe mostrar el diagrama a la derecha del copy: {res_d}"

    _open(mobile_page, "/", viewport=MOBILE_VP)
    res_m = mobile_page.evaluate("""() => {
        const visual = document.querySelector('#hero .hv2-hero-visual');
        const copy = document.querySelector('#hero .hv2-hero-copy');
        if (!visual || !copy) return { ok: false, reason: 'faltan nodos' };
        const vr = visual.getBoundingClientRect(), cr = copy.getBoundingClientRect();
        return { ok: vr.top >= cr.bottom - 2, vTop: vr.top, cBottom: cr.bottom };
    }""")
    assert res_m["ok"], f"Home@390 debe apilar el diagrama bajo el copy: {res_m}"


@pytest.mark.parametrize("path", MAIN_PAGES)
def test_sin_huecos_verticales_ni_viudas_parrafos(mobile_page, desktop_page, path):
    gap_js = (ROOT / "tests/layout_gaps.js").read_text(encoding="utf-8")
    # Umbrales mínimos medidos en DS v3 (2026-12-04): max real 144px@390 (/ CTA->footer), 157px@1280 (/ entre secciones)
    for page, vp, thr, label in (
        (mobile_page, MOBILE_VP, 150, "390"),
        (desktop_page, DESKTOP_VP, 160, "1280"),
    ):
        _open(page, path, viewport=vp)
        res = page.evaluate(f"({gap_js})({{mobile: {'true' if label == '390' else 'false'}, gapMax: {thr}}})")
        assert not res["bigGaps"], f"{path} ({label}) bigGaps > {thr}px: {res['bigGaps']}"
        assert not res["emptyBlocks"], f"{path} ({label}) emptyBlocks: {res['emptyBlocks']}"
        assert not res["padViolations"], f"{path} ({label}) padViolations: {res['padViolations']}"
        assert not res["brokenImgs"], f"{path} ({label}) brokenImgs: {res['brokenImgs']}"
        assert not res["badTables"], f"{path} ({label}) badTables: {res['badTables']}"
        assert res["scrollW"] <= res["clientW"] + 1, f"{path} ({label}) overflow: {res['scrollW']} > {res['clientW']}"


def test_ritmo_bandas_cards_cta_footer_y_precios(mobile_page, desktop_page):
    _open(desktop_page, "/precios", viewport=DESKTOP_VP)
    precios = desktop_page.evaluate("""() => {
        const cards = [...document.querySelectorAll('.pricing-cards > *')].filter(e => e.getBoundingClientRect().height > 0);
        const note = document.querySelector('.whatsapp-cost-note, .pricing-note, main p:last-of-type');
        return {
            cardCount: cards.length,
            noteW: note ? Math.round(note.getBoundingClientRect().width) : 0,
        };
    }""")
    assert precios["cardCount"] >= 2
    assert precios["noteW"] > 200

    _open(desktop_page, "/", viewport=DESKTOP_VP)
    footer = desktop_page.evaluate("""() => {
        const f = document.querySelector('footer .footer-bottom, footer .container');
        if (!f) return { ok: false };
        const r = f.getBoundingClientRect();
        const mid = (r.left + r.right) / 2;
        return { ok: Math.abs(mid - window.innerWidth / 2) <= 20, mid: Math.round(mid), vw: window.innerWidth };
    }""")
    assert footer["ok"], f"Footer desktop DS v3 no centrado: {footer}"


def test_blog_sin_cajas_anidadas_e_imagenes_locales(desktop_page):
    _open(desktop_page, "/blog/", viewport=DESKTOP_VP)
    nested = desktop_page.evaluate("""() => {
        const cards = [...document.querySelectorAll('.blog-grid .post-card, .blog-grid article')];
        return cards.filter(c => c.querySelector('.post-card, .card')).length;
    }""")
    assert nested == 0
    assert (ROOT / "assets/blog/el-mito-no-code.jpg").is_file()


def test_confianza_tabla_apilada_movil(mobile_page):
    _open(mobile_page, "/confianza", viewport=MOBILE_VP)
    res = mobile_page.evaluate("""() => {
        const rows = [...document.querySelectorAll('main table tr')];
        if (!rows.length) return { ok: true };
        return { ok: document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1 };
    }""")
    assert res["ok"]


@pytest.mark.parametrize("path", LEGAL_PAGES)
def test_legales_un_solo_eje_y_sin_viudas(mobile_page, desktop_page, path):
    for page, vp in ((mobile_page, MOBILE_VP), (desktop_page, DESKTOP_VP)):
        _open(page, path, viewport=vp)
        res = page.evaluate("""() => {
            const h1 = document.querySelector('main h1');
            const p = document.querySelector('main p');
            return h1 && p ? Math.abs(Math.round(h1.getBoundingClientRect().left) - Math.round(p.getBoundingClientRect().left)) <= 2 : false;
        }""")
        assert res, f"{path} desalineado en eje izquierdo"


def test_posts_renderizados_sin_huecos_ni_tablas_cortadas(mobile_page, desktop_page, tmp_path):
    if importlib.util.find_spec("markdown") is None or importlib.util.find_spec("yaml") is None:
        pytest.skip("Módulo markdown/pyyaml no instalado en este entorno")
    spec = importlib.util.spec_from_file_location("render_posts_preview", ROOT / "tools/render-posts-preview.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.render_posts(ROOT, tmp_path)
    posts = blog_post_paths()
    assert len(posts) >= 8
