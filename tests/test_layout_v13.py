"""Regresiones UI/UX v13: pie móvil apilado, precios intro + 2 columnas desktop, viudas 3w, chat sin solape, leyendas >=14px y skip-link >=44px."""
import pytest
from conftest import BASE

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


def _open(page, path, width, height):
    page.set_viewport_size({"width": width, "height": height})
    page.goto(f"{BASE}{path}", wait_until="domcontentloaded")
    page.evaluate("() => document.fonts.ready")
    page.evaluate(
        "() => { const cb = document.getElementById('theia-cookie-banner'); if (cb) cb.style.display='none'; document.body.style.paddingBottom='0'; }"
    )
    page.wait_for_timeout(120)


@pytest.mark.parametrize("path", PAGES_11)
def test_v13_footer_brand_stacked_mobile(mobile_page, path):
    """Pie móvil: logo y bajada con el mismo left (20px) y bajada debajo del logo."""
    _open(mobile_page, path, 390, 844)
    res = mobile_page.evaluate("""() => {
        const logo = document.querySelector('footer .footer-col--brand .logo');
        const p = document.querySelector('footer .footer-col--brand p');
        if (!logo || !p) return null;
        const lr = logo.getBoundingClientRect();
        const pr = p.getBoundingClientRect();
        return { logoL: Math.round(lr.left), logoBot: Math.round(lr.bottom), pL: Math.round(pr.left), pTop: Math.round(pr.top) };
    }""")
    assert res is not None, f"{path}: falta .footer-col--brand"
    assert abs(res["logoL"] - res["pL"]) <= 1, f"{path}: logoL={res['logoL']} != pL={res['pL']}"
    assert abs(res["logoL"] - 20) <= 1, f"{path}: logoL={res['logoL']} != 20"
    assert res["pTop"] >= res["logoBot"] - 1, f"{path}: bajada comparte línea con logo ({res})"


def test_v13_precios_tagline_two_columns_and_legends(mobile_page, desktop_page):
    """Precios: tagline left == h1.left, 2 columnas en 1280, leyendas >= 14px."""
    for pg, w, h, label in ((mobile_page, 390, 844, "390"), (desktop_page, 1280, 800, "1280")):
        _open(pg, "/precios.html", w, h)
        info = pg.evaluate("""() => {
            const h1 = document.querySelector('h1');
            const tg = document.querySelector('.price-tagline');
            const cards = [...document.querySelectorAll('.price-card')];
            const legends = [...document.querySelectorAll('.price-type, .price-clp')].map(e => parseFloat(getComputedStyle(e).fontSize));
            return {
                h1L: Math.round(h1.getBoundingClientRect().left),
                tgL: Math.round(tg.getBoundingClientRect().left),
                tgTA: getComputedStyle(tg).textAlign,
                cardTops: cards.map(c => Math.round(c.getBoundingClientRect().top)),
                minLegend: Math.min(...legends),
            };
        }""")
        assert info["tgTA"] in ("left", "start"), f"precios ({label}): tagline textAlign={info['tgTA']}"
        assert abs(info["tgL"] - info["h1L"]) <= 1, f"precios ({label}): tgL={info['tgL']} != h1L={info['h1L']}"
        assert info["minLegend"] >= 14.0, f"precios ({label}): leyenda < 14px ({info['minLegend']})"
        if w == 1280:
            assert len(info["cardTops"]) == 2
            assert abs(info["cardTops"][0] - info["cardTops"][1]) <= 8, f"precios 1280 cards no en misma fila: {info['cardTops']}"


@pytest.mark.parametrize("path", PAGES_11)
def test_v13_chat_no_overlap_mobile_at_rest(mobile_page, path):
    """Chat flotante visible en reposo en 390px: 0 intersecciones con texto (barrido clean.py)."""
    _open(mobile_page, path, 390, 844)
    total_h = mobile_page.evaluate("() => document.documentElement.scrollHeight")
    hits = {}
    y = 0
    while y < total_h:
        mobile_page.evaluate(f"window.scrollTo(0, {y})")
        mobile_page.evaluate("() => { const b = document.getElementById('theia-widget-btn'); if (b) b.classList.remove('theia-scroll-hidden'); }")
        found = mobile_page.evaluate(r"""() => {
            const b = document.getElementById('theia-widget-btn');
            if (!b) return [];
            const r = b.getBoundingClientRect();
            const out = [];
            document.querySelectorAll('p,li,h1,h2,h3,a,button,summary,span,td,th').forEach(e => {
                if (e === b || b.contains(e) || e.closest('#theia-cookie-banner,#theia-widget-box,nav,.site-nav')) return;
                const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1) || e.matches('a,button,summary');
                if (!own) return;
                const range = document.createRange();
                range.selectNodeContents(e);
                for (const q of range.getClientRects()) {
                    if (q.width < 2) continue;
                    const ix = Math.min(q.right, r.right) - Math.max(q.left, r.left);
                    const iy = Math.min(q.bottom, r.bottom) - Math.max(q.top, r.top);
                    if (ix > 1 && iy > 1) { out.push((e.innerText || '').trim().slice(0, 40)); break; }
                }
            });
            return out;
        }""")
        for t in found:
            hits.setdefault(t, y)
        y += 200
    assert not hits, f"{path} (390) chat en reposo solapa texto: {hits}"


def test_v13_skip_link_and_cookie_banner_copy(mobile_page):
    """Skip-link >= 44px y banner de cookies conserva copy 'Usamos cookies.' en 1 fila en 360px."""
    mobile_page.set_viewport_size({"width": 360, "height": 640})
    mobile_page.goto(f"{BASE}/", wait_until="domcontentloaded")
    mobile_page.wait_for_timeout(150)
    skip_h = mobile_page.evaluate("() => document.querySelector('.skip-link').getBoundingClientRect().height")
    assert skip_h >= 44, f"skip-link alto={skip_h} < 44"
    banner_info = mobile_page.evaluate("""() => {
        const b = document.getElementById('theia-cookie-banner');
        return b ? { text: b.innerText, h: b.getBoundingClientRect().height } : null;
    }""")
    assert banner_info is not None
    assert "Usamos cookies." in banner_info["text"], f"Copy banner alterado: {banner_info['text']}"
    assert banner_info["h"] <= 64, f"Banner > 1 fila en 360px: {banner_info['h']}px"
