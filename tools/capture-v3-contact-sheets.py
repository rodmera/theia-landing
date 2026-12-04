#!/usr/bin/env python3
"""Captura viewport superior y footer de las 34 páginas (33 raíz + blog/index.html)
a 390x844 y 1280x900 esperando `document.fonts.ready` y carga real de logos,
y construye 4 hojas de contacto en screenshots/v3/.
"""
from __future__ import annotations

import asyncio
import http.server
import pathlib
import socketserver
import subprocess
import sys
import threading
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots/v3"

PAGES = [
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
]


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def translate_path(self, path):
        resolved = super().translate_path(path)
        p = pathlib.Path(resolved)
        if not p.exists() and not resolved.endswith(".html"):
            alt = pathlib.Path(resolved + ".html")
            if alt.exists():
                return str(alt)
        return resolved

    def log_message(self, format, *args):  # noqa: A002
        pass


def _start_server() -> tuple[socketserver.TCPServer, int]:
    httpd = socketserver.TCPServer(("127.0.0.1", 0), _QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def _make_contact_sheet(items: list[tuple[str, pathlib.Path]], dest: pathlib.Path, cols: int, thumb_w: int, thumb_h: int) -> None:
    from PIL import Image, ImageDraw
    label_h = 26
    pad = 10
    rows = (len(items) + cols - 1) // cols
    sheet_w = cols * (thumb_w + pad) + pad
    sheet_h = rows * (thumb_h + label_h + pad) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (235, 230, 220))
    draw = ImageDraw.Draw(sheet)

    for idx, (label, img_path) in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * (thumb_w + pad)
        y = pad + r * (thumb_h + label_h + pad)
        draw.rectangle([x, y, x + thumb_w, y + label_h], fill=(15, 23, 42))
        draw.text((x + 6, y + 6), label[:34], fill=(251, 249, 245))
        with Image.open(img_path) as im:
            im_resized = im.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            sheet.paste(im_resized, (x, y + label_h))
    sheet.save(dest, optimize=True)


async def capture_all() -> list[dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    for sub in ("390", "1280"):
        (OUT / sub).mkdir(exist_ok=True)

    httpd, port = _start_server()
    base = f"http://127.0.0.1:{port}"
    issues: list[dict] = []

    top_390: list[tuple[str, pathlib.Path]] = []
    foot_390: list[tuple[str, pathlib.Path]] = []
    top_1280: list[tuple[str, pathlib.Path]] = []
    foot_1280: list[tuple[str, pathlib.Path]] = []

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            for w, h, tag, top_list, foot_list in (
                (390, 844, "390", top_390, foot_390),
                (1280, 900, "1280", top_1280, foot_1280),
            ):
                ctx = await browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
                page = await ctx.new_page()
                # Fijar cookie consent para que no tape capturas de contenido/footer
                await ctx.add_cookies([{
                    "name": "theia_cookie_consent",
                    "value": "rejected",
                    "domain": "127.0.0.1",
                    "path": "/",
                }])
                for rel in PAGES:
                    slug = rel.replace("/", "_").replace(".html", "")
                    console_errs: list[str] = []
                    page.on("pageerror", lambda e: console_errs.append(str(e)))
                    await page.goto(f"{base}/{rel}", wait_until="domcontentloaded", timeout=20000)
                    await page.evaluate("() => document.fonts.ready")
                    await page.wait_for_timeout(200)

                    # Verificar logos cargados, overflow y fondo papel
                    diag = await page.evaluate("""() => {
                        const sw = document.documentElement.scrollWidth;
                        const iw = window.innerWidth;
                        const bg = getComputedStyle(document.body).backgroundColor;
                        const navLogo = document.querySelector('nav img');
                        const footLogo = document.querySelector('footer img');
                        const navOk = !!(navLogo && navLogo.complete && navLogo.naturalWidth > 0 && navLogo.getAttribute('src').includes('logo-nav.png'));
                        const footOk = !!(footLogo && footLogo.complete && footLogo.naturalWidth > 0 && footLogo.getAttribute('src').includes('logo-nav.png'));
                        return { overflow: sw - iw, bg, navOk, footOk };
                    }""")
                    if diag["overflow"] > 1 or not diag["navOk"] or not diag["footOk"] or diag["bg"] != "rgb(251, 249, 245)":
                        issues.append({"page": rel, "vp": tag, **diag})

                    p_top = OUT / tag / f"{slug}-top.png"
                    await page.evaluate("() => window.scrollTo({ top: 0, behavior: 'instant' })")
                    await page.wait_for_timeout(80)
                    await page.screenshot(path=str(p_top), full_page=False)
                    top_list.append((rel, p_top))

                    p_foot = OUT / tag / f"{slug}-footer.png"
                    await page.evaluate("() => window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' })")
                    await page.wait_for_timeout(120)
                    await page.screenshot(path=str(p_foot), full_page=False)
                    foot_list.append((rel, p_foot))
                await ctx.close()
            await browser.close()
    finally:
        httpd.shutdown()

    return issues


def build_sheets_only() -> None:
    top_390 = [(rel, OUT / "390" / f"{rel.replace('/', '_').replace('.html', '')}-top.png") for rel in PAGES]
    foot_390 = [(rel, OUT / "390" / f"{rel.replace('/', '_').replace('.html', '')}-footer.png") for rel in PAGES]
    top_1280 = [(rel, OUT / "1280" / f"{rel.replace('/', '_').replace('.html', '')}-top.png") for rel in PAGES]
    foot_1280 = [(rel, OUT / "1280" / f"{rel.replace('/', '_').replace('.html', '')}-footer.png") for rel in PAGES]
    _make_contact_sheet(top_390, OUT / "contact-sheet-390-top.png", cols=6, thumb_w=240, thumb_h=520)
    _make_contact_sheet(foot_390, OUT / "contact-sheet-390-footer.png", cols=6, thumb_w=240, thumb_h=520)
    _make_contact_sheet(top_1280, OUT / "contact-sheet-1280-top.png", cols=5, thumb_w=420, thumb_h=295)
    _make_contact_sheet(foot_1280, OUT / "contact-sheet-1280-footer.png", cols=5, thumb_w=420, thumb_h=295)


if __name__ == "__main__":
    if "--sheets-only" in sys.argv:
        build_sheets_only()
        print("Hojas de contacto generadas OK.")
        sys.exit(0)
    found = asyncio.run(capture_all())
    subprocess.run(["python3", str(pathlib.Path(__file__).resolve()), "--sheets-only"], check=True)
    print(f"Capturadas {len(PAGES)} páginas x 2 viewports x 2 zonas (top/footer) + 4 hojas de contacto.")
    print(f"Issues detectados: {len(found)}")
    for it in found:
        print("  ISSUE:", it)
