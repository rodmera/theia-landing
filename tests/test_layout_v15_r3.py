"""Tests v15 ronda 3 (A1-A5, B1-B4): deben fallar contra 89dd3e6 y pasar tras el fix."""
import re
import pytest
from conftest import BASE, ROOT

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

VPS_ALL = (("360", 360, 780, True), ("390", 390, 844, True), ("430", 430, 932, True), ("1280", 1280, 800, False))


def _open(page, path, w, h):
    page.set_viewport_size({"width": w, "height": h})
    page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
    page.evaluate("() => document.fonts.ready")
    page.evaluate(
        "() => { const cb = document.getElementById('theia-cookie-banner'); if (cb) cb.remove(); document.body.style.paddingBottom = '0'; }"
    )
    page.wait_for_timeout(80)


def test_cards_visibles_y_alineadas(mobile_page, desktop_page):
    """A1: toda tarjeta (.lean-card incluida) tiene borde > 0, fondo distinto al de su banda y left == eje del título."""
    for pg, w, h, lbl in ((mobile_page, 390, 844, "390"), (desktop_page, 1280, 800, "1280")):
        _open(pg, "/orquestacion.html", w, h)
        issues = pg.evaluate("""() => {
            const errs = [];
            const sec = document.querySelector('.lean-card')?.closest('section');
            const h2 = sec ? sec.querySelector('h2') : null;
            const secBg = sec ? getComputedStyle(sec).backgroundColor : '';
            const h2Left = h2 ? Math.round(h2.getBoundingClientRect().left) : null;
            const cards = [...document.querySelectorAll('.lean-card')];
            if (!cards.length) return ['sin .lean-card'];
            cards.forEach((c, idx) => {
                const cs = getComputedStyle(c);
                const r = c.getBoundingClientRect();
                const bw = parseFloat(cs.borderTopWidth);
                if (bw <= 0) errs.push(`.lean-card[${idx}] border=0`);
                if (cs.backgroundColor === 'rgba(0, 0, 0, 0)' || cs.backgroundColor === secBg) {
                    errs.push(`.lean-card[${idx}] bg igual a banda (${cs.backgroundColor})`);
                }
                if (idx === 0 && h2Left !== null && Math.abs(Math.round(r.left) - h2Left) > 1) {
                    errs.push(`.lean-card[0].left=${Math.round(r.left)} != h2.left=${h2Left}`);
                }
            });
            return errs;
        }""")
        assert not issues, f"/orquestacion.html@{lbl} A1 falló: {issues}"


def test_cta_final_padding_igual_secciones(mobile_page, desktop_page):
    """A2a: .cta-final y .trust-contact-section tienen mismo padding-top/bottom que las demás secciones."""
    targets = [
        ("/inmobiliaria.html", ".cta-final"),
        ("/auditoria-contactabilidad.html", ".cta-final"),
        ("/confianza.html", ".trust-contact-section"),
    ]
    for pg, w, h, lbl in ((mobile_page, 390, 844, "390"), (desktop_page, 1280, 800, "1280")):
        for path, sel in targets:
            _open(pg, path, w, h)
            info = pg.evaluate(f"""() => {{
                const secs = [...document.querySelectorAll('main > section')];
                const target = document.querySelector('{sel}');
                const ref = secs.find(s => s !== target && !s.matches('.hero,.trust-hero,.srv-hero,.home-section--hero'));
                if (!target || !ref) return null;
                const tcs = getComputedStyle(target), rcs = getComputedStyle(ref);
                return {{
                    tpt: Math.round(parseFloat(tcs.paddingTop)),
                    tpb: Math.round(parseFloat(tcs.paddingBottom)),
                    rpt: Math.round(parseFloat(rcs.paddingTop)),
                    rpb: Math.round(parseFloat(rcs.paddingBottom)),
                }};
            }}""")
            assert info is not None, f"{path}@{lbl}: faltan secciones"
            assert abs(info["tpt"] - info["rpt"]) <= 1, f"{path}@{lbl} {sel} pt={info['tpt']} != ref pt={info['rpt']}"
            assert abs(info["tpb"] - info["rpb"]) <= 1, f"{path}@{lbl} {sel} pb={info['tpb']} != ref pb={info['rpb']}"


def test_cta_card_ritmo_titulo_parrafo(mobile_page, desktop_page):
    """A2b: en /auditoria-contactabilidad, h2 de .abono-box <= 2 líneas en 390 y gap h2->p <= 28px."""
    for pg, w, h, lbl in ((mobile_page, 390, 844, "390"), (desktop_page, 1280, 800, "1280")):
        _open(pg, "/auditoria-contactabilidad.html", w, h)
        info = pg.evaluate("""() => {
            const box = document.querySelector('.abono-box');
            const h2 = box?.querySelector('h2');
            const p = box?.querySelector('p');
            if (!h2 || !p) return null;
            const hr = h2.getBoundingClientRect(), pr = p.getBoundingClientRect();
            const lh = parseFloat(getComputedStyle(h2).lineHeight);
            const lines = Math.round(hr.height / lh);
            return { gap: Math.round(pr.top - hr.bottom), lines };
        }""")
        assert info is not None
        assert info["gap"] <= 28, f"/auditoria@{lbl} gap h2->p={info['gap']} > 28"
        if w == 390:
            assert info["lines"] <= 2, f"/auditoria@390 h2 tiene {info['lines']} líneas (>2)"


@pytest.mark.parametrize("path", ["/terminos.html", "/privacidad.html"])
def test_paginas_legales_un_solo_eje(mobile_page, desktop_page, path):
    """A3 & A4: en /terminos y /privacidad, h1, badge, .updated, h2, p/li primer nivel y borde del callout comparten eje left."""
    for lbl, w, h, mob in VPS_ALL:
        pg = mobile_page if mob else desktop_page
        _open(pg, path, w, h)
        issues = pg.evaluate("""() => {
            const h1 = document.querySelector('main h1');
            if (!h1) return ['sin h1'];
            const base = Math.round(h1.getBoundingClientRect().left);
            const errs = [];
            const check = (sel, name) => {
                document.querySelectorAll(sel).forEach((el, i) => {
                    const r = el.getBoundingClientRect();
                    if (r.width === 0 || r.height === 0) return;
                    const l = Math.round(r.left);
                    if (Math.abs(l - base) > 1) errs.push(`${name}[${i}].left=${l} != h1.left=${base}`);
                });
            };
            check('main .dash-badge', 'badge');
            check('main .updated', 'updated');
            check('main h2', 'h2');
            check('main > p, main > section > p, main > .legal-section > p', 'p');
            check('main .notice, main .callout', 'callout');
            return errs;
        }""")
        assert not issues, f"{path}@{lbl} A3/A4 desalineados: {issues[:8]}"


def test_footer_bottom_alineado_y_unico(mobile_page, desktop_page):
    """A5: sin .footer-bottom en <style> inline de HTMLs; móvil legal left == © left; 1280 © left y legal right idénticos en todas."""
    inline_hits = []
    for f in sorted(ROOT.glob("*.html")):
        txt = f.read_text(encoding="utf-8")
        for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", txt, re.S | re.I):
            if ".footer-bottom" in m.group(1):
                inline_hits.append(f.name)
    assert not inline_hits, f"HTMLs raíz con .footer-bottom en <style> inline: {inline_hits}"

    desktop_coords = {}
    for path in PAGES_12:
        _open(mobile_page, path, 390, 844)
        m_info = mobile_page.evaluate("""() => {
            const c = document.querySelector('footer .footer-copy');
            const a = document.querySelector('footer .footer-legal-links a');
            if (!c || !a) return null;
            return { cL: Math.round(c.getBoundingClientRect().left), aL: Math.round(a.getBoundingClientRect().left) };
        }""")
        assert m_info is not None and abs(m_info["cL"] - m_info["aL"]) <= 1, f"{path}@390 footer-bottom desalineado: {m_info}"

        _open(desktop_page, path, 1280, 800)
        d_info = desktop_page.evaluate("""() => {
            const c = document.querySelector('footer .footer-copy');
            const links = [...document.querySelectorAll('footer .footer-legal-links a')];
            if (!c || !links.length) return null;
            const last = links[links.length - 1];
            return { cL: Math.round(c.getBoundingClientRect().left), lR: Math.round(last.getBoundingClientRect().right) };
        }""")
        assert d_info is not None
        desktop_coords[path] = d_info

    c_lefts = {v["cL"] for v in desktop_coords.values()}
    l_rights = {v["lR"] for v in desktop_coords.values()}
    assert max(c_lefts) - min(c_lefts) <= 2, f"footer-copy left inconsistente en 1280: {desktop_coords}"
    assert max(l_rights) - min(l_rights) <= 2, f"footer-legal right inconsistente en 1280: {desktop_coords}"


def test_h1_legales_sin_viudas(mobile_page):
    """B1: h1 de /privacidad y /terminos sin viuda en 360/390/430."""
    for path in ("/privacidad.html", "/terminos.html"):
        for w, h in ((360, 780), (390, 844), (430, 932)):
            _open(mobile_page, path, w, h)
            widow = mobile_page.evaluate(r"""() => {
                const h1 = document.querySelector('main h1');
                if (!h1) return null;
                const tops = [];
                const tw = document.createTreeWalker(h1, NodeFilter.SHOW_TEXT);
                let n;
                while ((n = tw.nextNode())) {
                    for (const m of n.textContent.matchAll(/\S+/g)) {
                        const rg = document.createRange();
                        rg.setStart(n, m.index); rg.setEnd(n, m.index + m[0].length);
                        const bb = rg.getBoundingClientRect();
                        if (bb.width > 0) tops.push(Math.round(bb.top + scrollY));
                    }
                }
                const mx = Math.max(...tops), mn = Math.min(...tops);
                if (mx - mn < 8) return null;
                return tops.filter(t => Math.abs(t - mx) < 5).length === 1 ? h1.innerText.trim() : null;
            }""")
            assert widow is None, f"{path}@{w} h1 con viuda: {widow}"


def test_parrafos_con_enlaces_line_height_uniforme(mobile_page, desktop_page):
    """B3: en cada p con <a> inline (ej. /nosotros), el enlace no infla la altura de línea (min-height/padding)."""
    for pg, w, h, lbl in ((mobile_page, 390, 844, "390"), (desktop_page, 1280, 800, "1280")):
        _open(pg, "/nosotros.html", w, h)
        issues = pg.evaluate("""() => {
            const errs = [];
            for (const p of document.querySelectorAll('main p')) {
                const a = p.querySelector('a');
                if (!a) continue;
                const pcs = getComputedStyle(p), acs = getComputedStyle(a);
                const plh = parseFloat(pcs.lineHeight);
                const ah = a.getBoundingClientRect().height;
                if (ah > plh + 6) {
                    errs.push(`<a> en <p> mide h=${Math.round(ah)}px > p.lineHeight=${Math.round(plh)}px (display=${acs.display}, minH=${acs.minHeight})`);
                }
            }
            return errs;
        }""")
        assert not issues, f"/nosotros@{lbl} B3 falló: {issues}"


def test_precios_incluido_sin_vacio_derecho(desktop_page):
    """B4: en /precios a 1280, la tarjeta 'Incluido en tu suscripción' ocupa >= 85% de su ancho interior."""
    _open(desktop_page, "/precios.html", 1280, 800)
    info = desktop_page.evaluate("""() => {
        const box = document.querySelector('.pricing-features-box');
        if (!box) return null;
        const br = box.getBoundingClientRect();
        const bcs = getComputedStyle(box);
        const innerW = br.width - parseFloat(bcs.paddingLeft) - parseFloat(bcs.paddingRight);
        const innerLeft = br.left + parseFloat(bcs.paddingLeft);
        let maxR = innerLeft;
        box.querySelectorAll('li, p').forEach(el => {
            const r = el.getBoundingClientRect();
            if (r.right > maxR) maxR = r.right;
        });
        const usedRatio = (maxR - innerLeft) / innerW;
        return { innerW: Math.round(innerW), usedW: Math.round(maxR - innerLeft), usedRatio: Math.round(usedRatio * 100) };
    }""")
    assert info is not None
    assert info["usedRatio"] >= 85, f"/precios@1280 .pricing-features-box solo usa {info['usedRatio']}% (<85%): {info}"


def test_r1_footer_divider_alineado_1280(desktop_page):
    """R1: a 1280, el filete (border-top) de .footer-bottom mide exactamente 132..1148 (== © left y último enlace right)."""
    for path in PAGES_12:
        _open(desktop_page, path, 1280, 800)
        info = desktop_page.evaluate("""() => {
            const fb = document.querySelector('footer .footer-bottom');
            const fi = document.querySelector('footer .footer-inner');
            const c = document.querySelector('footer .footer-copy');
            const links = [...document.querySelectorAll('footer .footer-legal-links a')];
            if (!fb || !fi || !c || !links.length) return null;
            const fbr = fb.getBoundingClientRect();
            const fir = fi.getBoundingClientRect();
            const fics = getComputedStyle(fi);
            const fiLeft = Math.round(fir.left + parseFloat(fics.paddingLeft));
            const fiRight = Math.round(fir.right - parseFloat(fics.paddingRight));
            const cL = Math.round(c.getBoundingClientRect().left);
            const lR = Math.round(links[links.length - 1].getBoundingClientRect().right);
            return { fbL: Math.round(fbr.left), fbR: Math.round(fbr.right), fiLeft, fiRight, cL, lR };
        }""")
        assert info is not None
        assert abs(info["fbL"] - info["cL"]) <= 1 and abs(info["fbL"] - info["fiLeft"]) <= 1, f"{path}@1280 R1 left: {info}"
        assert abs(info["fbR"] - info["lR"]) <= 1 and abs(info["fbR"] - info["fiRight"]) <= 1, f"{path}@1280 R1 right: {info}"


def test_r2_precios_nota_whatsapp_ancho_1280(desktop_page):
    """R2: en /precios a 1280, la nota de WhatsApp bajo 'Incluido' es 1 párrafo continuo (columnCount=1) y ancho >= 60%."""
    _open(desktop_page, "/precios.html", 1280, 800)
    info = desktop_page.evaluate("""() => {
        const box = document.querySelector('.pricing-features-box');
        const note = box ? box.querySelector('p.price-note') : null;
        if (!box || !note) return null;
        const br = box.getBoundingClientRect();
        const bcs = getComputedStyle(box);
        const innerW = br.width - parseFloat(bcs.paddingLeft) - parseFloat(bcs.paddingRight);
        const nr = note.getBoundingClientRect();
        const ncs = getComputedStyle(note);
        const pcs = getComputedStyle(note.parentElement);
        const colNote = parseInt(ncs.columnCount, 10) || 1;
        const colParent = parseInt(pcs.columnCount, 10) || 1;
        return {
            innerW: Math.round(innerW),
            noteW: Math.round(nr.width),
            ratio: Math.round((nr.width / innerW) * 100),
            colNote,
            colParent,
        };
    }""")
    assert info is not None
    assert info["colNote"] == 1 and info["colParent"] == 1, f"/precios@1280 R2 nota partida en columnas: {info}"
    assert info["ratio"] >= 60, f"/precios@1280 R2 nota WhatsApp < 60%: {info}"
