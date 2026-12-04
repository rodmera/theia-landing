"""Regresiones UI/UX v14: hero de index en 2 columnas con conversación de ejemplo movida (sin duplicar)."""
from conftest import BASE


def _open(page, width, height):
    page.set_viewport_size({"width": width, "height": height})
    page.goto(f"{BASE}/", wait_until="domcontentloaded")
    page.evaluate("() => document.fonts.ready")
    page.evaluate(
        "() => { const cb = document.getElementById('theia-cookie-banner'); if (cb) cb.style.display='none'; document.body.style.paddingBottom='0'; }"
    )
    page.wait_for_timeout(120)


def test_v14_hero_two_columns_desktop_1280(desktop_page):
    """A 1280x800: hero en 2 columnas dentro de 132..1148, sin duplicar .example-dialogue ni overflow."""
    _open(desktop_page, 1280, 800)
    info = desktop_page.evaluate("""() => {
        const hero = document.getElementById('hero');
        const h1 = document.querySelector('#hero h1');
        const aside = document.querySelector('#hero #como-funciona');
        const dialogues = document.querySelectorAll('.example-dialogue');
        const turns = aside ? aside.querySelectorAll('.dialogue-turn').length : 0;
        const hr = hero.getBoundingClientRect();
        const h1r = h1.getBoundingClientRect();
        const ar = aside ? aside.getBoundingClientRect() : null;
        return {
            hasAside: !!aside,
            dialogueCount: dialogues.length,
            turns,
            h1Left: Math.round(h1r.left),
            heroTop: Math.round(hr.top),
            heroBot: Math.round(hr.bottom),
            asideLeft: ar ? Math.round(ar.left) : null,
            asideRight: ar ? Math.round(ar.right) : null,
            asideTop: ar ? Math.round(ar.top) : null,
            asideBot: ar ? Math.round(ar.bottom) : null,
            scrollW: document.documentElement.scrollWidth,
            clientW: document.documentElement.clientWidth,
        };
    }""")
    assert info["hasAside"], "Falta #como-funciona dentro de #hero"
    assert info["dialogueCount"] == 1, f"Se esperaba 1 .example-dialogue, hay {info['dialogueCount']}"
    assert info["turns"] == 3, f"Se esperaban 3 turnos en el ejemplo, hay {info['turns']}"
    assert abs(info["h1Left"] - 132) <= 1, f"h1.left={info['h1Left']} != 132"
    assert info["asideLeft"] > 600, f"aside.left={info['asideLeft']} debe ser > 600"
    assert info["asideRight"] <= 1148 + 1, f"aside.right={info['asideRight']} excede 1148"
    assert info["asideTop"] >= info["heroTop"] - 1 and info["asideBot"] <= info["heroBot"] + 1
    assert info["scrollW"] == info["clientW"], f"Overflow horizontal: {info['scrollW']} > {info['clientW']}"


def test_v14_hero_two_columns_1024(desktop_page):
    """A 1024x768: 2 columnas en el hero sin overflow horizontal."""
    _open(desktop_page, 1024, 768)
    info = desktop_page.evaluate("""() => {
        const h1 = document.querySelector('#hero h1').getBoundingClientRect();
        const aside = document.querySelector('#hero #como-funciona').getBoundingClientRect();
        return {
            h1Left: Math.round(h1.left),
            asideLeft: Math.round(aside.left),
            asideTop: Math.round(aside.top),
            h1Top: Math.round(h1.top),
            scrollW: document.documentElement.scrollWidth,
            clientW: document.documentElement.clientWidth,
        };
    }""")
    assert info["asideLeft"] > info["h1Left"] + 200, f"No está en 2 columnas a 1024: {info}"
    assert abs(info["asideTop"] - info["h1Top"]) <= 40, f"Desalineado verticalmente a 1024: {info}"
    assert info["scrollW"] == info["clientW"], f"Overflow horizontal a 1024: {info}"


def test_v14_hero_single_column_mobile_390(mobile_page):
    """A 390x844: 1 columna, conversación debajo del CTA, CTA visible en viewport, sin overflow ni solape con chat."""
    _open(mobile_page, 390, 844)
    info = mobile_page.evaluate("""() => {
        const h1 = document.querySelector('#hero h1').getBoundingClientRect();
        const cta = document.querySelector('#hero .btn-ink').getBoundingClientRect();
        const aside = document.querySelector('#hero #como-funciona').getBoundingClientRect();
        return {
            h1Left: Math.round(h1.left),
            ctaLeft: Math.round(cta.left),
            ctaBot: Math.round(cta.bottom),
            asideLeft: Math.round(aside.left),
            asideTop: Math.round(aside.top),
            scrollW: document.documentElement.scrollWidth,
            clientW: document.documentElement.clientWidth,
        };
    }""")
    assert abs(info["h1Left"] - 20) <= 1 and abs(info["ctaLeft"] - 20) <= 1
    assert abs(info["asideLeft"] - 20) <= 1, f"aside.left={info['asideLeft']} != 20"
    assert info["ctaBot"] <= 844, f"CTA fuera del primer viewport: bottom={info['ctaBot']}"
    assert info["asideTop"] > info["ctaBot"], f"Conversación debe ir debajo del CTA: {info}"
    assert info["scrollW"] == info["clientW"], f"Overflow horizontal en 390: {info}"
