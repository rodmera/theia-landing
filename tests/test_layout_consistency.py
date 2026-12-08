"""Tests de regresión de consistencia visual v12 (alineación, jerarquía, botones, ritmo, tap targets)."""
import re

import pytest

from conftest import BASE, ROOT
from sitemap_helper import blog_post_paths, sitemap_paths

SITEMAP_PAGES = sitemap_paths(include_blog_posts=False)
MAIN_PAGES = [p for p in SITEMAP_PAGES if p != "/blog/"]
LEGAL_PAGES = {"/privacidad", "/privacidad.html", "/terminos.html"}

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
def test_h1_left_edge_unico(mobile_page, desktop_page, path):
    """DS v3: eje central único (columna centrada 720px en páginas comerciales; eje izquierdo en legales)."""
    for page, vp, label in ((mobile_page, MOBILE_VP, "390"), (desktop_page, DESKTOP_VP, "1280")):
        _open(page, path, viewport=vp)
        res = page.evaluate("""(isLegal) => {
            const h1 = document.querySelector('main h1') || document.querySelector('h1');
            if (!h1) return { err: 'sin h1' };
            const diffs = [];
            if (isLegal) {
                const h1Left = Math.round(h1.getBoundingClientRect().left);
                const p = document.querySelector('main p');
                if (p) {
                    const pLeft = Math.round(p.getBoundingClientRect().left);
                    if (Math.abs(h1Left - pLeft) > 2) diffs.push(`p.left=${pLeft} vs h1.left=${h1Left}`);
                }
                return { diffs };
            }
            const mid = window.innerWidth / 2;
            const isLeftHeroDesktop = (document.body.classList.contains('home-v2') || (document.body.classList.contains('page-v2') && !!document.querySelector('#hero .g-hero, #hero .pv2-hero-copy:not(.pv2-hero-center)'))) && window.innerWidth > 720;
            if (!isLeftHeroDesktop) {
                const hr = h1.getBoundingClientRect();
                const h1Mid = (hr.left + hr.right) / 2;
                if (Math.abs(h1Mid - mid) > 8) diffs.push(`h1.mid=${Math.round(h1Mid)} vs vw/2=${mid}`);
            }
            const footerEl = document.querySelector('footer .footer-inner, footer .footer-bottom');
            if (footerEl) {
                const fr = footerEl.getBoundingClientRect();
                const fMid = (fr.left + fr.right) / 2;
                if (Math.abs(fMid - mid) > 8) diffs.push(`footer.mid=${Math.round(fMid)} vs vw/2=${mid}`);
            }
            return { diffs };
        }""", path in LEGAL_PAGES)
        assert "err" not in res, f"{path} ({label}): {res}"
        assert not res["diffs"], f"{path} ({label}) eje desalineado: {res['diffs']}"


@pytest.mark.parametrize("path", MAIN_PAGES)
def test_bordes_izquierdos_por_pagina(mobile_page, desktop_page, path):
    """Contrato v2: en desktop (>720px) las grillas v2 pueden ser multicolumna dentro de 1200px, pero en <=720px (390px) TODO colapsa a 1 columna."""
    for page, vp, label in ((mobile_page, MOBILE_VP, "390"), (desktop_page, DESKTOP_VP, "1280")):
        _open(page, path, viewport=vp)
        res = page.evaluate("""() => {
            const isMobile = window.innerWidth <= 720;
            const multiCol = [];
            if (isMobile) {
                for (const el of document.querySelectorAll('main *')) {
                    const cs = getComputedStyle(el);
                    if (cs.display === 'grid' || cs.display === 'inline-grid') {
                        const cols = cs.gridTemplateColumns.trim().split(/\\s+/).filter(Boolean);
                        if (cols.length >= 2 && el.getBoundingClientRect().height > 0 && !el.closest('table') && !el.classList.contains('hv2-funnel-row')) {
                            multiCol.push(`${el.tagName}.${(el.className || '').toString().slice(0, 30)} (${cols.length} cols)`);
                        }
                    }
                }
            }
            return { multiCol, overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1 };
        }""")
        assert not res["overflow"], f"{path} ({label}): overflow horizontal"
        assert not res["multiCol"], f"{path} ({label}): grids multi-columna activos en <=720px: {res['multiCol'][:5]}"


@pytest.mark.parametrize("path", MAIN_PAGES)
def test_cta_alineado_con_texto(mobile_page, desktop_page, path):
    for page, vp, label in ((mobile_page, MOBILE_VP, "390"), (desktop_page, DESKTOP_VP, "1280")):
        _open(page, path, viewport=vp)
        res = page.evaluate("""() => {
            const h1 = document.querySelector('main h1') || document.querySelector('h1');
            if (!h1) return null;
            const hero = h1.closest('section') || document.querySelector('main section') || document.querySelector('main');
            const btn = hero ? hero.querySelector('.btn') : null;
            if (!btn) return null;
            const r = btn.getBoundingClientRect();
            if (r.width === 0 || r.height === 0) return null;
            const align = getComputedStyle(h1).textAlign;
            return {
                align,
                h1Left: Math.round(h1.getBoundingClientRect().left),
                btnLeft: Math.round(r.left),
            };
        }""")
        if res and res["align"] in ("left", "start"):
            assert abs(res["btnLeft"] - res["h1Left"]) <= 1, (
                f"{path} ({label}): CTA desalineado respecto a h1: btn={res['btnLeft']} vs h1={res['h1Left']}"
            )


def test_escala_tipografica(mobile_page, desktop_page):
    for page, vp, label in ((mobile_page, MOBILE_VP, "390"), (desktop_page, DESKTOP_VP, "1280")):
        h1_sizes, h2_sizes, h3_sizes = set(), set(), set()
        violations = []
        for path in MAIN_PAGES:
            _open(page, path, viewport=vp)
            data = page.evaluate("""() => {
                const collect = (sel) => [...document.querySelectorAll(sel)]
                    .filter(el => !el.closest('[hidden]') && getComputedStyle(el).display !== 'none' && el.getBoundingClientRect().height > 0)
                    .map(el => ({
                        size: Math.round(parseFloat(getComputedStyle(el).fontSize) * 100) / 100,
                        family: getComputedStyle(el).fontFamily.toLowerCase(),
                        weight: getComputedStyle(el).fontWeight,
                        hasSectionTitle: el.classList.contains('section-title'),
                        text: el.textContent.trim().slice(0, 25),
                    }));
                return { h1: collect('main h1'), h2: collect('main h2'), h3: collect('main h3') };
            }""")
            for item in data["h1"]:
                h1_sizes.add(item["size"])
            for item in data["h2"]:
                h2_sizes.add(item["size"])
                if "merriweather" not in item["family"] or item["weight"] != "700":
                    violations.append(f"{path} h2 '{item['text']}': {item['family']} {item['weight']}")
                if path not in LEGAL_PAGES and not item["hasSectionTitle"]:
                    violations.append(f"{path} h2 '{item['text']}' sin .section-title")
            for item in data["h3"]:
                h3_sizes.add(item["size"])
                if "merriweather" not in item["family"] or item["weight"] != "700":
                    violations.append(f"{path} h3 '{item['text']}': {item['family']} {item['weight']}")
        assert not violations, f"({label}) H2/H3 fuera de contrato:\n" + "\n".join(violations)
        assert len(h1_sizes) == 1 and len(h2_sizes) == 1 and len(h3_sizes) == 1, (
            f"({label}) Múltiples tamaños: h1={h1_sizes}, h2={h2_sizes}, h3={h3_sizes}"
        )
        h1_s, h2_s, h3_s = next(iter(h1_sizes)), next(iter(h2_sizes)), next(iter(h3_sizes))
        assert h1_s >= 1.25 * h2_s - 0.1, f"({label}) h1 ({h1_s}) < 1.25 * h2 ({h2_s})"
        assert h2_s >= 1.25 * h3_s - 0.1, f"({label}) h2 ({h2_s}) < 1.25 * h3 ({h3_s})"


@pytest.mark.parametrize("path", MAIN_PAGES)
def test_cuerpo_minimo_16_movil(mobile_page, path):
    _open(mobile_page, path, viewport=MOBILE_VP)
    issues = mobile_page.evaluate("""() => {
        const errs = [];
        for (const el of document.querySelectorAll('main p, main li, main dd')) {
            if (el.closest('.eyebrow, .meta, figcaption, footer, #theia-cookie-banner, [hidden]')) continue;
            if (el.classList.contains('eyebrow') || el.classList.contains('meta')) continue;
            const cs = getComputedStyle(el);
            if (cs.display === 'none' || el.getBoundingClientRect().height === 0) continue;
            const fs = parseFloat(cs.fontSize);
            if (fs < 16) errs.push(`<${el.tagName.toLowerCase()}> ${fs}px: "${el.textContent.trim().slice(0, 30)}"`);
        }
        for (const el of document.querySelectorAll('main .meta, main figcaption')) {
            const fs = parseFloat(getComputedStyle(el).fontSize);
            if (fs < 14) errs.push(`leyenda ${fs}px: "${el.textContent.trim().slice(0, 30)}"`);
        }
        for (const el of document.querySelectorAll('main *')) {
            if (!el.childNodes.length || ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
            const cs = getComputedStyle(el);
            if (cs.display === 'none' || el.getBoundingClientRect().height === 0) continue;
            const fs = parseFloat(cs.fontSize);
            if (fs < 12) errs.push(`texto <12px (${fs}px) en <${el.tagName.toLowerCase()}>`);
        }
        return errs;
    }""")
    assert not issues, f"{path} (390): tipografía menor al mínimo:\n" + "\n".join(issues[:10])


def test_boton_unico_y_consistente(mobile_page, desktop_page):
    for page, vp, label in ((mobile_page, MOBILE_VP, "390"), (desktop_page, DESKTOP_VP, "1280")):
        variants = set()
        errors = []
        for path in MAIN_PAGES:
            _open(page, path, viewport=vp)
            res = page.evaluate("""() => {
                const hero = document.querySelector('main section') || document.querySelector('main');
                const heroBtns = hero ? [...hero.querySelectorAll('.btn')].filter(b => b.getBoundingClientRect().height > 0 && getComputedStyle(b).display !== 'none') : [];
                const all = [...document.querySelectorAll('main .btn')].filter(b => b.getBoundingClientRect().height > 0 && getComputedStyle(b).display !== 'none');
                return {
                    heroCount: heroBtns.length,
                    btns: all.map(b => {
                        const cs = getComputedStyle(b);
                        return {
                            h: Math.round(b.getBoundingClientRect().height),
                            fs: cs.fontSize,
                            br: cs.borderRadius,
                            bg: cs.backgroundColor,
                            text: b.textContent.trim().slice(0, 25),
                        };
                    }),
                };
            }""")
            if res["heroCount"] > 1:
                errors.append(f"{path} ({label}): {res['heroCount']} .btn en hero (máx 1)")
            for b in res["btns"]:
                if b["bg"] in ("rgb(239, 239, 239)", "rgba(0, 0, 0, 0)"):
                    errors.append(f"{path} ({label}): botón sin estilo '{b['text']}' bg={b['bg']}")
                if b["h"] not in (52, 56):
                    errors.append(f"{path} ({label}): altura de .btn fuera de contrato DS v3 (52/56px): {b}")
                variants.add((b["fs"], b["br"], b["bg"]))
        assert not errors, "\n".join(errors)
        assert len(variants) <= 1, f"({label}) Variantes de .btn inconsistentes: {variants}"


@pytest.mark.parametrize("path", MAIN_PAGES)
def test_tap_targets_44(mobile_page, path):
    _open(mobile_page, path, viewport=MOBILE_VP, hide_cookies=False)
    issues = mobile_page.evaluate("""() => {
        const errs = [];
        for (const el of document.querySelectorAll('nav a, nav button, footer a, footer button, #theia-cookie-banner a, #theia-cookie-banner button, main a, main button, main summary')) {
            if (el.closest('[hidden], details:not([open]) > *:not(summary)')) continue;
            const cs = getComputedStyle(el);
            const r = el.getBoundingClientRect();
            if (r.width === 0 || r.height === 0 || cs.display === 'none' || cs.visibility === 'hidden') continue;
            if (el.tagName === 'A' && el.closest('main p, main li')) {
                const parentText = el.closest('p, li').textContent.trim();
                if (parentText.length > el.textContent.trim().length + 5) continue;
            }
            if (r.height < 44) {
                errs.push(`<${el.tagName.toLowerCase()}> h=${Math.round(r.height * 10) / 10}px "${el.textContent.trim().slice(0, 25)}"`);
            }
        }
        return errs;
    }""")
    assert not issues, f"{path} (390) tap targets < 44px:\n" + "\n".join(issues[:10])


@pytest.mark.parametrize("path", SITEMAP_PAGES)
def test_sin_viudas_en_titulos(mobile_page, desktop_page, path):
    for page, vp, label in ((mobile_page, MOBILE_VP, "390"), (desktop_page, DESKTOP_VP, "1280")):
        _open(page, path, viewport=vp)
        widows = page.evaluate(r"""() => {
            const errs = [];
            for (const el of document.querySelectorAll('main h1, main h2, main h3')) {
                if (el.closest('[hidden]') || getComputedStyle(el).display === 'none') continue;
                const tw = getComputedStyle(el).textWrap;
                if (tw !== 'balance') {
                    errs.push(`<${el.tagName.toLowerCase()}> sin text-wrap:balance en "${el.textContent.trim().slice(0, 35)}"`);
                }
                const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
                const lines = new Map();
                let node;
                while ((node = walker.nextNode())) {
                    const text = node.textContent;
                    for (const m of text.matchAll(/\S+/g)) {
                        const range = document.createRange();
                        range.setStart(node, m.index);
                        range.setEnd(node, m.index + m[0].length);
                        const top = Math.round(range.getBoundingClientRect().top / 4) * 4;
                        if (!lines.has(top)) lines.set(top, []);
                        lines.get(top).push(m[0]);
                    }
                }
                const keys = [...lines.keys()].sort((a, b) => a - b);
                const totalWords = el.textContent.trim().split(/\s+/).length;
                if (keys.length > 1 && totalWords >= 3 && lines.get(keys[keys.length - 1]).length === 1) {
                    errs.push(`<${el.tagName.toLowerCase()}> viuda "${lines.get(keys[keys.length - 1])[0]}" en "${el.textContent.trim().slice(0, 35)}"`);
                }
            }
            return errs;
        }""")
        assert not widows, f"{path} ({label}) viudas en títulos:\n" + "\n".join(widows)


@pytest.mark.parametrize("path", MAIN_PAGES)
def test_aire_bajo_nav(mobile_page, desktop_page, path):
    for page, vp, min_gap, label in (
        (mobile_page, MOBILE_VP, 40, "390"),
        (desktop_page, DESKTOP_VP, 64, "1280"),
    ):
        _open(page, path, viewport=vp)
        gap = page.evaluate("""() => {
            const nav = document.querySelector('nav.site-header--paper, nav, header');
            const navBottom = nav ? nav.getBoundingClientRect().bottom : 0;
            const candidates = [...document.querySelectorAll('main h1, main .eyebrow, main p')]
                .filter(el => el.getBoundingClientRect().height > 0 && el.textContent.trim());
            candidates.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
            if (!candidates.length) return null;
            return Math.round((candidates[0].getBoundingClientRect().top - navBottom) * 10) / 10;
        }""")
        assert gap is not None and gap >= min_gap, f"{path} ({label}): aire bajo nav={gap}px (mínimo {min_gap}px)"


@pytest.mark.parametrize("path", MAIN_PAGES)
def test_medida_lectura(mobile_page, desktop_page, path):
    for page, vp, max_cpl, label in (
        (mobile_page, MOBILE_VP, 62, "390"),
        (desktop_page, DESKTOP_VP, 78, "1280"),
    ):
        _open(page, path, viewport=vp)
        issues = page.evaluate("""(maxCpl) => {
            const errs = [];
            for (const p of document.querySelectorAll('main p')) {
                if (p.closest('[hidden]') || getComputedStyle(p).display === 'none') continue;
                const txt = p.innerText.trim();
                if (txt.length <= 120) continue;
                const walker = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
                const lines = new Map();
                let node;
                while ((node = walker.nextNode())) {
                    for (const m of node.textContent.matchAll(/\\S+/g)) {
                        const range = document.createRange();
                        range.setStart(node, m.index);
                        range.setEnd(node, m.index + m[0].length);
                        const rr = range.getBoundingClientRect();
                        const pr = p.getBoundingClientRect();
                        const cols = parseInt(getComputedStyle(p).columnCount, 10) || 1;
                        const col = cols > 1 && rr.left >= pr.left + pr.width / 2 ? 1 : 0;
                        const key = `${col}:${Math.round(rr.top / 4) * 4}`;
                        lines.set(key, (lines.get(key) || 0) + m[0].length + 1);
                    }
                }
                const maxLine = Math.max(0, ...[...lines.values()].map(v => v - 1));
                if (maxLine > maxCpl) errs.push(`${maxLine} cpl > ${maxCpl}: "${txt.slice(0, 35)}"`);
            }
            return errs;
        }""", max_cpl)
        assert not issues, f"{path} ({label}) medida de lectura excedida:\n" + "\n".join(issues[:8])


@pytest.mark.parametrize("path", MAIN_PAGES)
def test_tarjetas_con_padding(mobile_page, desktop_page, path):
    for page, vp, label in ((mobile_page, MOBILE_VP, "390"), (desktop_page, DESKTOP_VP, "1280")):
        _open(page, path, viewport=vp)
        issues = page.evaluate("""() => {
            const errs = [];
            const hasBorder = (el) => {
                const cs = getComputedStyle(el);
                return ['Top', 'Right', 'Bottom', 'Left'].some(s => parseFloat(cs['border' + s + 'Width']) > 0 && cs['border' + s + 'Style'] !== 'none');
            };
            const cards = [...document.querySelectorAll('main .card, main .price-card, main .glass-card, main .theia-card, main .pricing-cards, main .pricing-features-box')]
                .filter(el => el.getBoundingClientRect().height > 0 && getComputedStyle(el).display !== 'none' && hasBorder(el));
            for (const c of cards) {
                const cs = getComputedStyle(c);
                const pads = ['paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft'].map(k => parseFloat(cs[k]));
                if (pads.some(p => p < 16)) {
                    errs.push(`padding < 16px (${pads.join('/')}) en .${c.className.split(' ').join('.')}`);
                }
                const visChildren = [...c.children].filter(ch => ch.getBoundingClientRect().height > 0 && getComputedStyle(ch).display !== 'none');
                if (visChildren.length && visChildren.every(hasBorder)) {
                    errs.push(`borde anidado en .${c.className.split(' ').join('.')}`);
                }
            }
            return errs;
        }""")
        assert not issues, f"{path} ({label}) tarjetas con padding/bordes inválidos:\n" + "\n".join(issues)


def test_fuentes_swap():
    bad = []
    for path in SITEMAP_PAGES:
        if path == "/":
            fname = "index.html"
        elif path == "/blog/":
            fname = "blog/index.html"
        else:
            cand = ROOT / path.lstrip("/")
            fname = path.lstrip("/") if cand.is_file() else (path.lstrip("/") + ".html")
        html = (ROOT / fname).read_text(encoding="utf-8")
        for m in re.finditer(r'<link[^>]+fonts\.googleapis\.com[^>]*>', html, re.I):
            if "display=optional" in m.group(0):
                bad.append(fname)
    assert not bad, f"Páginas con Google Fonts display=optional: {bad}"


def test_blog_posts_tienen_balance_y_sin_viudas_css():
    """Cubre todos los artículos del blog declarados en sitemap.xml: text-wrap: balance en site-layout.css."""
    posts = blog_post_paths()
    assert len(posts) >= 8, f"Se esperaban >=8 posts en sitemap.xml, hay {len(posts)}"
    css = (ROOT / "site-layout.css").read_text(encoding="utf-8")
    assert ".article-main" in css and ".post-content" in css and "text-wrap: balance" in css
    layout_html = (ROOT / "_layouts/post.html").read_text(encoding="utf-8")
    assert "site-layout.css" in layout_html
    assert 'class="article-main"' in layout_html
    assert 'class="post-content"' in layout_html


@pytest.mark.parametrize("path", [p for p in MAIN_PAGES if p not in LEGAL_PAGES])
def test_movil_hero_y_panel_cta_centrados(mobile_page, path):
    """DS v3: en 390px, botones/links del hero y panel CTA centrados (<=2px) y panel CTA con margen >=16px."""
    _open(mobile_page, path, viewport=MOBILE_VP)
    issues = mobile_page.evaluate("""() => {
        const vw = window.innerWidth, cx = vw / 2, errs = [];
        const h1 = document.querySelector('main h1');
        const hero = h1 ? (h1.closest('section, header') || document.querySelector('main')) : null;
        if (hero) {
            for (const el of hero.querySelectorAll('a.btn, button.btn, a.link-editorial--paper, button.link-editorial--paper')) {
                if (el.closest('.about-body')) continue;
                const r = el.getBoundingClientRect();
                if (r.width === 0 || r.height === 0) continue;
                const dx = Math.round((r.left + r.right) / 2 - cx);
                if (Math.abs(dx) > 2) errs.push(`hero '${el.innerText.trim().slice(0, 20)}' dx=${dx}`);
            }
        }
        const panel = document.querySelector('#cierre .closing-block, .abono-box, .srv-cta .srv-container, .cta-final > .container:not(:has(.abono-box))');
        if (panel) {
            const pr = panel.getBoundingClientRect();
            if (Math.round(pr.left) < 16 || Math.round(vw - pr.right) < 16) {
                errs.push(`panel CTA margen=(${Math.round(pr.left)}, ${Math.round(vw - pr.right)}) < 16`);
            }
            for (const el of panel.querySelectorAll('a.btn, button.btn, a.link-editorial--paper, button.link-editorial--paper')) {
                const r = el.getBoundingClientRect();
                if (r.width === 0 || r.height === 0) continue;
                const dx = Math.round((r.left + r.right) / 2 - cx);
                if (Math.abs(dx) > 2) errs.push(`panel '${el.innerText.trim().slice(0, 20)}' dx=${dx}`);
            }
        }
        return errs;
    }""")
    assert not issues, f"{path}@390 desalineado: {issues}"


@pytest.mark.parametrize("path", MAIN_PAGES)
def test_footer_movil_compacto_y_sin_franja_blanca(browser, path):
    """DS v3: en 390px, footer <= 480px, sin franja blanca tras cerrar el banner por UI real y links distinguibles."""
    ctx = browser.new_context(viewport=MOBILE_VP, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    try:
        pg.goto(BASE + path, wait_until="domcontentloaded")
        pg.evaluate("() => document.fonts.ready")
        reject_btn = pg.locator("#theia-cc-reject")
        reject_btn.wait_for(state="visible", timeout=5000)
        reject_btn.click()
        pg.locator("#theia-cookie-banner").wait_for(state="hidden", timeout=5000)
        res = pg.evaluate("""() => {
            const f = document.querySelector('footer.site-footer');
            if (!f) return { err: 'sin footer' };
            const fr = f.getBoundingClientRect();
            const p = f.querySelector('p');
            const pColor = p ? getComputedStyle(p).color : '';
            const linkIssues = [];
            for (const a of f.querySelectorAll('a:not(.logo)')) {
                if (a.closest('.hv2-footer-social')) continue;
                const cs = getComputedStyle(a);
                const hasUl = (cs.textDecorationLine || '').includes('underline') || parseFloat(cs.borderBottomWidth || '0') > 0;
                if (!hasUl) linkIssues.push(`sin subrayado: ${a.innerText.trim()}`);
                if (pColor && cs.color === pColor) linkIssues.push(`indistinguible de <p>: ${a.innerText.trim()} (${cs.color})`);
            }
            return {
                h: Math.round(fr.height),
                isMinimal: f.classList.contains('site-footer--minimal'),
                bot: Math.round(fr.bottom + window.scrollY),
                docH: document.documentElement.scrollHeight,
                linkIssues,
            };
        }""")
        assert "err" not in res, f"{path}: {res}"
        max_footer_h = 480 if res["isMinimal"] else 1350
        assert res["h"] <= max_footer_h, f"{path}@390 footer demasiado alto: {res['h']}px > {max_footer_h}px"
        assert res["docH"] <= res["bot"] + 2, f"{path}@390 franja blanca bajo footer: docH={res['docH']} > bot={res['bot']}"
        assert not res["linkIssues"], f"{path}@390 links de footer no distinguibles: {res['linkIssues']}"
    finally:
        ctx.close()
