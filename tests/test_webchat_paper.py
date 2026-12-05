"""Tests TDD Fase 1 — WebChat de theia.cl en Design System v2 (papel editorial)."""
import json
from pathlib import Path
import re

import pytest
from conftest import BASE, ROOT

WIDGET_JS = Path.home() / "projects/r2sport-whatsapp-bot/app/static/js/webchat-widget.js"
TOKENS = json.loads((ROOT / "docs/design-system/tokens.json").read_text(encoding="utf-8"))
UA_IPHONE = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1"
)


def _hex_to_rgb(h: str) -> str:
    h = h.lstrip("#")
    return f"rgb({int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)})"


def _parse_rgb(css_color: str) -> tuple[int, int, int]:
    nums = [int(float(x)) for x in re.findall(r"[\d.]+", css_color)]
    return (nums[0], nums[1], nums[2]) if len(nums) >= 3 else (0, 0, 0)


def _contrast(fg: str, bg: str) -> float:
    def _lum(rgb):
        vals = [c / 255.0 for c in rgb]
        lin = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in vals]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    l1, l2 = _lum(_parse_rgb(fg)), _lum(_parse_rgb(bg))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def test_webchat_cero_literales_de_color_en_css_y_js():
    """Ningún literal hex o rgba() en sección 11 WebChat de site-layout.css ni en webchat-cta.js."""
    css = (ROOT / "site-layout.css").read_text(encoding="utf-8")
    marker = "/* 11) WebChat"
    assert marker in css, "Falta sección '/* 11) WebChat' en site-layout.css"
    wc_css = css.split(marker, 1)[1]
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", wc_css), (
        f"Literales de color en sección WebChat de site-layout.css: {re.findall(r'#[0-9a-fA-F]{3,8}|rgba?\\([^)]*\\)', wc_css)[:6]}"
    )

    js = (ROOT / "webchat-cta.js").read_text(encoding="utf-8")
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|linear-gradient", js), (
        f"Literales de color/gradientes en webchat-cta.js: {re.findall(r'#[0-9a-fA-F]{3,8}|rgba?\\([^)]*\\)|linear-gradient', js)[:6]}"
    )


@pytest.mark.parametrize("w,h,mob", [(360, 780, True), (390, 844, True), (430, 932, True), (1280, 800, False)])
def test_webchat_paper_estados_tokens_contraste_y_tap_targets(browser, w, h, mob):
    """Valida WebChat v2 papel en cerrado, prechat y chat en 360/390/430/1280."""
    if not WIDGET_JS.exists():
        pytest.skip(f"No encontrado {WIDGET_JS}")

    ctx = browser.new_context(
        viewport={"width": w, "height": h},
        user_agent=UA_IPHONE if mob else None,
        is_mobile=mob,
        has_touch=mob,
        reduced_motion="reduce",
    )
    pg = ctx.new_page()
    pg.route("**/admin.theia.cl/static/js/webchat-widget.js", lambda r: r.fulfill(status=200, content_type="application/javascript", body=WIDGET_JS.read_text(encoding="utf-8")))
    pg.route("**/admin.theia.cl/api/**", lambda r: r.fulfill(
        status=200,
        content_type="application/json",
        body=json.dumps({
            "reply": "Hola, soy el asistente de TheIA. Puedo contarte cómo atendemos y cuánto cuesta.",
            "session_token": "mock",
            "quick_replies": ["Ver precios", "Cómo funciona", "Agendar demo"],
        }),
    ))

    colors = TOKENS["color"]
    exp_paper = _hex_to_rgb(colors["surface"]["value"])
    exp_paper_alt = _hex_to_rgb(colors["surface-tonal"]["value"])
    exp_card = _hex_to_rgb(colors["surface"]["value"])
    exp_ink = _hex_to_rgb(colors["ink"]["value"])
    exp_chrome_bg = _hex_to_rgb(colors["brand"]["value"])
    exp_chrome_text = _hex_to_rgb(colors["on-brand"]["value"])

    try:
        # 1) Cerrado
        pg.goto(f"{BASE}/", wait_until="domcontentloaded")
        pg.evaluate("() => document.fonts.ready")
        pg.evaluate("() => { const b = document.getElementById('theia-cookie-banner'); if (b) b.remove(); }")
        pg.wait_for_selector("#theia-widget-btn", timeout=8000)

        closed = pg.evaluate("""() => {
            const btn = document.getElementById('theia-widget-btn');
            const br = btn.getBoundingClientRect();
            const cs = getComputedStyle(btn);
            const over = [];
            const tw = document.createTreeWalker(document.querySelector('main'), NodeFilter.SHOW_TEXT);
            let n;
            while ((n = tw.nextNode())) {
                if (!n.textContent.trim()) continue;
                const rg = document.createRange(); rg.selectNodeContents(n);
                for (const r of rg.getClientRects()) {
                    if (r.width < 2) continue;
                    if (r.left < br.right && r.right > br.left && r.top < br.bottom && r.bottom > br.top) {
                        over.push(n.textContent.trim().slice(0, 30)); break;
                    }
                }
            }
            return {
                w: Math.round(br.width), h: Math.round(br.height),
                bg: cs.backgroundColor, shadow: cs.boxShadow, bgImg: cs.backgroundImage,
                over, sw: document.documentElement.scrollWidth, vw: innerWidth,
            };
        }""")
        assert closed["w"] >= 44 and closed["h"] >= 44, f"@{w} btn < 44: {closed}"
        assert closed["bg"] == exp_ink, f"@{w} btn bg={closed['bg']} != {exp_ink}"
        assert closed["shadow"] == "none", f"@{w} btn con sombra: {closed['shadow']}"
        assert "gradient" not in closed["bgImg"], f"@{w} btn con gradient: {closed['bgImg']}"
        assert not closed["over"], f"@{w} btn solapa texto: {closed['over']}"
        assert closed["sw"] <= closed["vw"] + 1

        # 2) Pre-chat
        pg.evaluate("() => window.theiaChatOpen('test-v2')")
        pg.wait_for_selector("#theia-prechat", state="visible", timeout=5000)
        pg.wait_for_timeout(150)

        pre = pg.evaluate("""() => {
            const info = (s) => {
                const e = document.querySelector(s); if (!e) return null;
                const r = e.getBoundingClientRect(), c = getComputedStyle(e);
                return { l: Math.round(r.left), r: Math.round(r.right), w: Math.round(r.width), h: Math.round(r.height), bg: c.backgroundColor, color: c.color, fs: parseFloat(c.fontSize), shadow: c.boxShadow, bgImg: c.backgroundImage, ta: c.textAlign, rad: c.borderRadius };
            };
            return {
                box: info('#theia-widget-box'),
                header: info('#theia-widget-header'),
                close: info('#theia-close-btn'),
                prechat: info('#theia-prechat'),
                preP: (() => { const o = info('#theia-prechat p'); if (o) o.text = (document.querySelector('#theia-prechat p')?.textContent || '').trim(); return o; })(),
                preName: info('#theia-prechat-name'),
                preBtn: info('#theia-prechat-btn'),
                sw: document.documentElement.scrollWidth, vw: innerWidth,
            };
        }""")
        assert pre["box"]["l"] >= 0 and pre["box"]["r"] <= w + 1, f"@{w} panel fuera de viewport: {pre['box']}"
        assert pre["sw"] <= pre["vw"] + 1, f"@{w} overflow en prechat"
        assert pre["box"]["bg"] == exp_paper, f"@{w} box bg={pre['box']['bg']} != {exp_paper}"
        assert pre["box"]["shadow"] == "none", f"@{w} box con sombra: {pre['box']['shadow']}"
        assert pre["header"]["bg"] == exp_chrome_bg and pre["header"]["color"] == exp_chrome_text
        assert pre["close"]["w"] >= 44 and pre["close"]["h"] >= 44, f"@{w} close < 44: {pre['close']}"
        assert pre["prechat"]["bg"] == exp_paper
        assert pre["preP"]["ta"] in ("left", "start") and pre["preP"]["fs"] >= 16.0
        assert "👋" not in pre["preP"]["text"], f"@{w} prechat conserva emoji: {pre['preP']['text']!r}"
        assert pre["preName"]["h"] >= 44 and pre["preName"]["fs"] >= 16.0
        assert pre["preBtn"]["h"] >= 48 and pre["preBtn"]["bg"] == exp_chrome_bg and pre["preBtn"]["color"] == exp_paper
        assert "gradient" not in pre["preBtn"]["bgImg"] and pre["preBtn"]["shadow"] == "none"

        # 3) Chat con mensajes y quick replies
        pg.fill("#theia-prechat-name", "Prueba")
        pg.fill("#theia-prechat-email", "prueba@example.com")
        pg.click("#theia-prechat-btn")
        pg.wait_for_selector(".theia-msg.bot", timeout=8000)
        pg.fill("#theia-msg-input", "¿Cuánto cuesta?")
        pg.click("#theia-send-btn")
        pg.wait_for_selector(".theia-msg.user", timeout=8000)
        pg.wait_for_timeout(150)

        chat = pg.evaluate("""() => {
            const info = (s) => {
                const e = document.querySelector(s); if (!e) return null;
                const r = e.getBoundingClientRect(), c = getComputedStyle(e);
                return { w: Math.round(r.width), h: Math.round(r.height), bg: c.backgroundColor, color: c.color, fs: parseFloat(c.fontSize), shadow: c.boxShadow, bgImg: c.backgroundImage, rad: c.borderRadius };
            };
            return {
                bot: info('.theia-msg.bot'),
                user: info('.theia-msg.user'),
                qr: info('.theia-quick-replies button'),
                inp: info('#theia-msg-input'),
                send: info('#theia-send-btn'),
                powered: info('#theia-powered'),
                sw: document.documentElement.scrollWidth, vw: innerWidth,
            };
        }""")
        assert chat["sw"] <= chat["vw"] + 1
        assert chat["bot"]["bg"] == exp_card and chat["bot"]["color"] == exp_ink and chat["bot"]["fs"] >= 16.0
        assert chat["user"]["bg"] == exp_ink and chat["user"]["color"] == exp_paper and chat["user"]["fs"] >= 16.0
        assert chat["inp"]["h"] >= 48 and chat["inp"]["fs"] >= 16.0
        assert chat["send"]["w"] >= 44 and chat["send"]["h"] >= 44 and chat["send"]["bg"] == exp_ink
        assert "gradient" not in chat["send"]["bgImg"]
        assert chat["powered"]["bg"] == exp_paper_alt and chat["powered"]["fs"] >= 14.0
        if chat["qr"]:
            assert chat["qr"]["h"] >= 44 and chat["qr"]["fs"] >= 16.0 and chat["qr"]["bg"] == exp_paper and chat["qr"]["color"] == exp_ink
            assert _contrast(chat["qr"]["color"], chat["qr"]["bg"]) >= 4.5

        for name, pair in (
            ("header", (pre["header"]["color"], pre["header"]["bg"])),
            ("preBtn", (pre["preBtn"]["color"], pre["preBtn"]["bg"])),
            ("bot", (chat["bot"]["color"], chat["bot"]["bg"])),
            ("user", (chat["user"]["color"], chat["user"]["bg"])),
            ("send", (chat["send"]["color"], chat["send"]["bg"])),
            ("powered", (chat["powered"]["color"], chat["powered"]["bg"])),
        ):
            cr = _contrast(pair[0], pair[1])
            assert cr >= 4.5, f"@{w} bajo contraste en {name}: {cr:.2f} ({pair})"
    finally:
        ctx.close()
