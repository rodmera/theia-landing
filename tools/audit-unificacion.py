#!/usr/bin/env python3
"""Auditor determinista de unificación v3 para las 35 páginas de theia.cl.

Comprueba para cada HTML (33 raíz + blog/index.html + _layouts/post.html):
1. Hojas de estilo compartidas (tokens-minimal.css, site-nav.css, site-footer.css, paper-theme.css).
2. Mismo bloque nav (.site-header--minimal.site-header--paper) y footer (.site-footer--minimal.site-footer--paper).
3. Logo con margen completo (/logo-nav.png) en nav y footer sobre fondo oscuro #0f172a (sin logo-dark.png ni logo-tight.png).
4. Sin LinkedIn en footer y con /terminos.html con extensión.
5. Sin enlaces internos rotos (href="/...").
6. Presencia de canonical y cc-init.js (en páginas HTML completas).
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ACTIVE_PAGE_NAMES = [
    "index.html",
    "servicios.html",
    "precios.html",
    "orquestacion.html",
    "casos.html",
    "nosotros.html",
    "auditoria-contactabilidad.html",
    "inmobiliaria.html",
    "confianza.html",
    "terminos.html",
    "privacidad.html",
    "blog/index.html",
    "_layouts/post.html",
]
TARGET_PAGES = [ROOT / p for p in ACTIVE_PAGE_NAMES if (ROOT / p).exists()]

STUB_DESTINATIONS: dict[str, str] = {
    "funciones.html": "/servicios",
    "crm.html": "/servicios",
    "panel.html": "/servicios",
    "plataforma.html": "/servicios",
    "pulse.html": "/servicios",
    "cerebro.html": "/servicios",
    "facil.html": "/servicios",
    "atencion-whatsapp.html": "/servicios",
    "atencion-cliente.html": "/servicios",
    "cotizaciones-agendamiento.html": "/servicios",
    "seguimiento-equipo.html": "/servicios",
    "servicios-pyme.html": "/servicios",
    "salud.html": "/servicios",
    "salud-publica.html": "/servicios",
    "comercio.html": "/servicios",
    "automotriz.html": "/servicios",
    "calculadora.html": "/precios",
    "alternativa-crm.html": "/precios",
    "migracion.html": "/precios",
    "criterios.html": "/orquestacion",
    "mercado-publico.html": "/auditoria-contactabilidad",
    "cumplimiento.html": "/confianza",
}
STUB_SLUGS = {k.replace(".html", "") for k in STUB_DESTINATIONS}

REQUIRED_CSS = ("tokens-minimal.css", "site-nav.css", "site-footer.css", "paper-theme.css")


def _internal_link_exists(href: str) -> bool:
    clean = href.split("#", 1)[0].split("?", 1)[0]
    if not clean or clean == "/" or clean.startswith("/blog/"):
        return True
    rel = clean.lstrip("/")
    if (ROOT / rel).exists():
        return True
    if not rel.endswith(".html") and (ROOT / f"{rel}.html").exists():
        return True
    if (ROOT / rel / "index.html").exists():
        return True
    return False


def audit_page(page: pathlib.Path) -> list[str]:
    errs: list[str] = []
    rel = page.relative_to(ROOT).as_posix()
    html = page.read_text(encoding="utf-8")

    # 1. Hojas de estilo compartidas
    for css in REQUIRED_CSS:
        if css not in html:
            errs.append(f"{rel}: falta hoja compartida {css}")
    if "paper-theme.css" in html:
        pos_paper = html.rfind("paper-theme.css")
        pos_head_end = html.lower().find("</head>")
        if pos_head_end != -1 and pos_paper > pos_head_end:
            errs.append(f"{rel}: paper-theme.css fuera de <head>")
        pos_last_style = html.lower().rfind("</style>", 0, pos_head_end if pos_head_end != -1 else len(html))
        if pos_last_style != -1 and pos_paper < pos_last_style:
            errs.append(f"{rel}: paper-theme.css debe cargarse después del último </style>")

    # 2. Body theme-paper + widget único
    if "theme-paper" not in html:
        errs.append(f"{rel}: falta class='theme-paper' en <body>")
    if 'data-no-wa-float="1"' not in html:
        errs.append(f"{rel}: falta data-no-wa-float='1' en <body>")

    # 3. Nav unificado y logo oscuro
    m_nav = re.search(r"<nav\b[^>]*>.*?</nav>", html, re.DOTALL | re.IGNORECASE)
    if not m_nav:
        errs.append(f"{rel}: falta <nav>")
    else:
        nav_html = m_nav.group(0)
        if "site-header--minimal" not in nav_html or "site-header--paper" not in nav_html:
            errs.append(f"{rel}: <nav> no usa variante site-header--minimal site-header--paper")
        if 'src="/logo-nav.png"' not in nav_html:
            errs.append(f"{rel}: <nav> no usa /logo-nav.png sobre fondo oscuro")
        if "logo-dark.png" in nav_html or "logo-tight.png" in nav_html or 'src="/logo.png"' in nav_html:
            errs.append(f"{rel}: <nav> aún referencia logo.png, logo-dark.png o logo-tight.png")

    # 4. Footer unificado oscuro (#0f172a), logo /logo-nav.png, sin LinkedIn, con /terminos.html
    m_foot = re.search(r"<footer\b[^>]*>.*?</footer>", html, re.DOTALL | re.IGNORECASE)
    if not m_foot:
        errs.append(f"{rel}: falta <footer>")
    else:
        foot_html = m_foot.group(0)
        has_valid_footer = (
            ("site-footer--minimal" in foot_html or "site-footer--home-v2" in foot_html)
            and "site-footer--paper" in foot_html
        )
        if not has_valid_footer:
            errs.append(f"{rel}: <footer> no usa variante site-footer--minimal/home-v2 site-footer--paper")
        if 'src="/logo-nav.png"' not in foot_html:
            errs.append(f"{rel}: <footer> no usa /logo-nav.png sobre fondo oscuro")
        if "logo-dark.png" in foot_html or "logo-tight.png" in foot_html or 'src="/logo.png"' in foot_html:
            errs.append(f"{rel}: <footer> aún referencia logo.png, logo-dark.png o logo-tight.png")
        if "linkedin" in foot_html.lower():
            errs.append(f"{rel}: <footer> contiene mención/enlace a LinkedIn")
        if "/terminos.html" not in foot_html:
            errs.append(f"{rel}: <footer> no enlaza a /terminos.html")

    # 5. Enlaces internos rotos o apuntando a stubs podados (excluyendo liquid tags {{ ... }})
    for href in re.findall(r'href="(/[^"]*)"', html):
        if "{{" in href or "{%" in href:
            continue
        if not _internal_link_exists(href):
            errs.append(f"{rel}: enlace interno roto '{href}'")
        slug = href.split("#", 1)[0].split("?", 1)[0].lstrip("/").replace(".html", "")
        if slug in STUB_SLUGS:
            errs.append(f"{rel}: enlace interno apunta a stub eliminado '{href}'")

    # 6. Canonical, cc-init.js y exactamente 1 skip-link
    if 'rel="canonical"' not in html:
        errs.append(f"{rel}: falta rel='canonical'")
    if "cc-init.js" not in html:
        errs.append(f"{rel}: falta cc-init.js")
    skip_count = len(re.findall(r'class="skip-link"', html))
    if skip_count != 1:
        errs.append(f"{rel}: se esperaba exactamente 1 skip-link, encontrados {skip_count}")

    # 7. Sin gradientes índigo ni radial-gradient decorativos en <style> inline
    for m_st in re.finditer(r"<style\b[^>]*>(.*?)</style>", html, re.DOTALL | re.IGNORECASE):
        css = m_st.group(1)
        if re.search(r"79\s*,\s*70\s*,\s*229|4f46e5|6366f1|radial-gradient", css, re.IGNORECASE):
            errs.append(f"{rel}: contiene gradiente índigo o radial-gradient decorativo en <style>")
            break

    # 8. Hero unificado: sin botón WhatsApp verde como primer CTA principal del hero
    m_hero = re.search(r'<(?:section|header)\b[^>]*class="[^"]*hero[^"]*"[^>]*>(.*?)</(?:section|header)>', html, re.DOTALL | re.IGNORECASE)
    if m_hero:
        first_btn = re.search(r'<(?:a|button)\b[^>]*class="([^"]*btn[^"]*)"', m_hero.group(1), re.IGNORECASE)
        if first_btn and "btn-whatsapp" in first_btn.group(1).lower():
            errs.append(f"{rel}: CTA principal del hero usa btn-whatsapp en lugar de botón primario tinta")

    # 9. Sin colores índigo/morado residuales en diagramas SVG
    for m_svg in re.finditer(r"<svg\b[^>]*>.*?</svg>", html, re.DOTALL | re.IGNORECASE):
        if re.search(r"79\s*,\s*70\s*,\s*229|4f46e5|6366f1|818cf8|a5b4fc|c7d2fe|a78bfa|7c3aed|8b5cf6|a855f7", m_svg.group(0), re.IGNORECASE):
            errs.append(f"{rel}: SVG contiene color índigo/morado residual")
            break

    # 10. Prohibición de promesas de plazo '72 h' / '72 horas' (HTML visible, meta y JSON-LD)
    if re.search(r"\b72\s*(?:h|horas)\b", html, re.IGNORECASE):
        errs.append(f"{rel}: contiene promesa de plazo '72 h' / '72 horas' (retirada en v7)")

    return errs


_JS_EFFECTIVE_CONTRAST = """() => {
    function parseRgba(str) {
        const m = (str || '').match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
        if (!m) return [0, 0, 0, 0];
        return [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : parseFloat(m[4])];
    }
    function blend(fg, bg) {
        const a = fg[3];
        return [fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a), 1];
    }
    function effectiveBg(el) {
        const chain = [];
        let cur = el;
        while (cur && cur.nodeType === 1) {
            const bg = parseRgba(getComputedStyle(cur).backgroundColor);
            if (bg[3] > 0.001) chain.push(bg);
            cur = cur.parentElement;
        }
        let col = [255, 255, 255, 1];
        for (let i = chain.length - 1; i >= 0; i--) col = blend(chain[i], col);
        return col;
    }
    function lum(rgb) {
        const c = rgb.slice(0, 3).map(v => {
            v /= 255;
            return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
        });
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
    }
    function ratio(a, b) {
        const l1 = lum(a), l2 = lum(b);
        return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    }

    const fails = [];
    const seen = new Set();
    const els = document.querySelectorAll('h1,h2,h3,h4,p,a,button,li,span,td,th,summary,b,strong,label');
    for (const el of els) {
        if (el.closest('#theia-cookie-banner, #theia-widget-box, #theia-widget-btn, .skip-link, [hidden], script, style, svg')) continue;
        const rect = el.getBoundingClientRect();
        if (rect.width < 2 || rect.height < 2) continue;
        const cs = getComputedStyle(el);
        if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) < 0.1) continue;
        let txt = '';
        for (const n of el.childNodes) { if (n.nodeType === 3) txt += n.textContent; }
        txt = txt.trim();
        if (txt.length < 1) continue;

        const fgRaw = parseRgba(cs.color);
        const bg = effectiveBg(el);
        const fg = fgRaw[3] < 1 ? blend(fgRaw, bg) : fgRaw;
        const r = ratio(fg, bg);
        const fs = parseFloat(cs.fontSize);
        const fw = parseInt(cs.fontWeight, 10) || 400;
        const minReq = (fs >= 24 || (fs >= 18.66 && fw >= 700)) ? 3.0 : 4.5;
        if (r < minReq) {
            const cls = (el.className || '').toString().slice(0, 35);
            const key = el.tagName + '.' + cls + ':' + Math.round(r * 10);
            if (!seen.has(key)) {
                seen.add(key);
                fails.push(`${el.tagName.toLowerCase()}.${cls} ratio=${r.toFixed(2)}<${minReq} fg=${cs.color} bg=rgb(${Math.round(bg[0])},${Math.round(bg[1])},${Math.round(bg[2])}) '${txt.slice(0, 32)}'`);
            }
        }
    }

    // Verificar nav y footer: fondo índigo de marca #483984 y contraste del logo original /logo-nav.png
    const logoWhite = [255, 255, 255, 1];
    const logoGold = [210, 177, 102, 1];
    for (const sel of ['nav.site-header', 'footer.site-footer']) {
        const container = document.querySelector(sel);
        if (!container) continue;
        const cbg = effectiveBg(container);
        const bgStr = `rgb(${Math.round(cbg[0])},${Math.round(cbg[1])},${Math.round(cbg[2])})`;
        if (Math.round(cbg[0]) !== 72 || Math.round(cbg[1]) !== 57 || Math.round(cbg[2]) !== 132) {
            fails.push(`${sel} bg=${bgStr} != rgb(72,57,132)`);
        }
        const img = container.querySelector('img[src*="/logo-nav.png"]');
        if (!img || !img.complete || img.naturalWidth === 0) {
            fails.push(`${sel} logo /logo-nav.png no cargado`);
        } else {
            const rw = ratio(logoWhite, cbg);
            const rg = ratio(logoGold, cbg);
            if (rw < 4.5 || rg < 4.5) {
                fails.push(`${sel} logo contraste insuficiente white=${rw.toFixed(2)} gold=${rg.toFixed(2)} bg=${bgStr}`);
            }
        }
    }
    return fails;
}"""


def audit_contrast_playwright() -> list[str]:
    """Evalúa contraste efectivo WCAG AA (4.5:1 normal / 3.0:1 grande) en 390 y 1280 px."""
    import asyncio
    import http.server
    import socketserver
    import threading
    from playwright.async_api import async_playwright

    render_pages = [p for p in ACTIVE_PAGE_NAMES if p != "_layouts/post.html"]

    class _Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(ROOT), **kw)
        def translate_path(self, path):
            res = super().translate_path(path)
            p = pathlib.Path(res)
            if not p.exists() and not res.endswith(".html") and pathlib.Path(res + ".html").exists():
                return res + ".html"
            return res
        def log_message(self, *a):
            pass

    async def _run() -> list[str]:
        errs: list[str] = []
        httpd = socketserver.TCPServer(("127.0.0.1", 0), _Handler)
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch()
                for w, h, tag in ((390, 844, "390"), (1280, 900, "1280")):
                    ctx = await browser.new_context(viewport={"width": w, "height": h})
                    await ctx.add_cookies([{"name": "theia_cookie_consent", "value": "rejected", "domain": "127.0.0.1", "path": "/"}])
                    page = await ctx.new_page()
                    for rel in render_pages:
                        await page.goto(f"http://127.0.0.1:{port}/{rel}", wait_until="domcontentloaded", timeout=15000)
                        await page.wait_for_timeout(80)
                        fails = await page.evaluate(_JS_EFFECTIVE_CONTRAST)
                        for f in fails:
                            errs.append(f"{rel} [{tag}px] contraste: {f}")
                    await ctx.close()
                await browser.close()
        finally:
            httpd.shutdown()
        return errs

    return asyncio.run(_run())


def audit_stubs() -> list[str]:
    errs: list[str] = []
    for fname, dest in STUB_DESTINATIONS.items():
        p = ROOT / fname
        if not p.is_file():
            errs.append(f"stub faltante: {fname}")
            continue
        html = p.read_text(encoding="utf-8")
        if "<nav" in html.lower() or "<footer" in html.lower():
            errs.append(f"{fname}: stub no debe incluir <nav> ni <footer>")
        if 'name="robots" content="noindex' not in html:
            errs.append(f"{fname}: stub sin meta noindex")
        if f'url={dest}"' not in html or f'href="https://theia.cl{dest}"' not in html:
            errs.append(f"{fname}: stub no redirige/canonicaliza a {dest}")
    return errs


def main() -> int:
    if not (ROOT / "logo-nav.png").is_file():
        print("ERROR: falta logo-nav.png en raíz del repo", file=sys.stderr)
        return 1
    if len(TARGET_PAGES) != 13:
        print(f"ERROR: se esperaban exactamente 13 páginas/layouts activos (12 + _layouts/post.html), encontradas {len(TARGET_PAGES)}", file=sys.stderr)
        return 1
    all_errors: list[str] = []
    for p in TARGET_PAGES:
        all_errors.extend(audit_page(p))
    all_errors.extend(audit_stubs())
    if "--contrast" in sys.argv:
        all_errors.extend(audit_contrast_playwright())
    if all_errors:
        print(f"AUDIT-UNIFICACION: FALLÓ ({len(all_errors)} hallazgos en {len(TARGET_PAGES)} páginas):")
        for e in all_errors:
            print("  -", e)
        return 1
    mode = "estático + contraste Playwright 390/1280" if "--contrast" in sys.argv else "estático"
    print(f"AUDIT-UNIFICACION: OK ({len(TARGET_PAGES)}/{len(TARGET_PAGES)} páginas unificadas [{mode}], 0 errores).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
