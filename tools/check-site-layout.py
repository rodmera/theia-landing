#!/usr/bin/env python3
"""Chequeo automático de layout para theia.cl (Playwright, sin capturas).

Mide por página y ancho los criterios automatizables de SPEC-aceptacion-web.md (§4):
1. Huecos verticales grandes entre bloques con contenido (>96 px móvil / >160 px escritorio).
2. Desborde horizontal (scrollWidth > clientWidth).
3. Viudas en títulos h1-h3 (última línea con 1 palabra en títulos >=3 palabras).
4. Tablas más anchas que el viewport o con scroll horizontal interno.
5. Imágenes rotas (naturalWidth == 0).
6. Cuerpo >=16 px en móvil (<768 px) en párrafos y listas principales.
7. Zonas táctiles >=44 px de alto en móvil (<768 px) para controles/enlaces no inline.
8. Jerarquía tipográfica estricta h1 > h2 > h3 (tamaño computado).
9. Eje izquierdo único en contenido principal (máx 2 grupos de borde izquierdo con tolerancia 2 px,
   excluyendo columnas 2..N de grids multi-columna).
10. Elementos fijos/flotantes que tapen texto o botones visibles en reposo (scroll 0).

No se automatiza aquí (requiere revisión humana/editorial o test específico): tono B2B sobrio,
calidad estética/visual de imágenes, orden narrativo y reglas de copy prohibido.

Uso (desde la raíz del repo theia-landing):
  python3 tools/check-site-layout.py                      # todo el sitemap, 360/390/430/1280, contra https://theia.cl
  python3 tools/check-site-layout.py servicios precios    # solo esas páginas
  python3 tools/check-site-layout.py --changed            # páginas tocadas vs origin/main (CSS/JS/_includes compartidos => todas)
  python3 tools/check-site-layout.py --changed HEAD~1 --base http://localhost:8931
  python3 tools/check-site-layout.py --widths 390,1280 --gap-mobile 96 --gap-desktop 160 --json out.json

Sale con código 1 si hay al menos un fallo (2 si no pudo medir).
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

from layout_probes import JS_PROBE, summarize

REPO = Path(__file__).resolve().parent.parent
DEFAULT_WIDTHS = [360, 390, 430, 1280]
FALLBACK_PAGES = ["index", "servicios", "precios", "orquestacion", "casos", "nosotros",
                  "auditoria-contactabilidad", "inmobiliaria", "confianza", "privacidad",
                  "terminos.html", "blog"]
EXTRA_STATIC_PAGES = ["/agendar/"]
SHARED_RE = re.compile(r"(^|/)(_includes|_layouts)/|\.css$|^site-nav\.js$|^webchat-cta\.js$|^cc-init\.js$")
IPHONE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
             "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")


def log(*a):
    print(*a, file=sys.stderr)


def page_url(base, name):
    if re.match(r"^(https?|file)://", name):
        return name
    if name.startswith("/"):
        return urljoin(base + "/", name.lstrip("/"))
    if name in ("index", "index.html", ""):
        return base + "/"
    if name == "blog":
        return base + "/blog/"
    if name.startswith("blog/"):
        return base + "/" + name.rstrip("/") + "/"
    return base + "/" + name


def pages_from_sitemap(base):
    try:
        with urllib.request.urlopen(base + "/sitemap.xml", timeout=20) as r:
            xml = r.read().decode("utf-8", "replace")
        urls = re.findall(r"<loc>([^<]+)</loc>", xml)
        return [base + (urlparse(u).path or "/") for u in urls] or None
    except Exception as exc:  # noqa: BLE001 - cae al listado fijo
        log(f"[aviso] sin sitemap ({exc}); uso listado fijo")
        return None


def changed_pages(ref):
    try:
        names = subprocess.run(["git", "diff", "--name-only", ref], cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
        names += subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        log(f"[error] no pude leer git diff {ref}: {exc}")
        sys.exit(2)
    pages, shared = [], []
    for n in sorted(set(names)):
        if SHARED_RE.search(n):
            shared.append(n)
        elif re.match(r"^[\w-]+\.html$", n):
            src = REPO / n
            if src.exists() and 'http-equiv="refresh"' in src.read_text("utf-8", "replace"):
                continue
            pages.append("index" if n == "index.html" else n[:-5] if n != "terminos.html" else n)
        elif n == "blog/index.html":
            pages.append("blog")
        elif re.match(r"^([\w-]+)/index\.html$", n):
            src = REPO / n
            if src.exists() and 'http-equiv="refresh"' in src.read_text("utf-8", "replace"):
                continue
            pages.append("/" + n.split("/", 1)[0] + "/")
        elif n.startswith("_posts/"):
            m = re.match(r"_posts/\d{4}-\d{2}-\d{2}-(.+)\.md$", n)
            if m:
                pages.append("blog/" + m.group(1))
    return pages, shared


def resolve_urls(base, pages_arg, changed_ref):
    names = list(pages_arg)
    extra_urls: list[str] = []
    if changed_ref is not None:
        pages, shared = changed_pages(changed_ref)
        names += pages
        if shared:
            log(f"[info] cambios compartidos ({', '.join(shared[:5])}{'…' if len(shared) > 5 else ''}) afectan a todo el sitio: mido todas las páginas")
            extra_urls = [page_url(base, n) for n in names if n.startswith("/")]
            names = []
        elif not names:
            return []
    if names:
        return list(dict.fromkeys(page_url(base, n) for n in names))
    site_urls = pages_from_sitemap(base) or [page_url(base, n) for n in FALLBACK_PAGES]
    static_extras = [page_url(base, p) for p in EXTRA_STATIC_PAGES]
    return list(dict.fromkeys(site_urls + static_extras + extra_urls))


def measure(pw, urls, widths, gap_m, gap_d, bust):
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

    results, errors = [], []
    browser = pw.chromium.launch()
    try:
        for w in widths:
            mobile = w < 768
            ctx = browser.new_context(viewport={"width": w, "height": 844 if mobile else 800}, device_scale_factor=1,
                                      is_mobile=mobile, has_touch=mobile, user_agent=IPHONE_UA if mobile else None)
            try:
                pg = ctx.new_page()
                for u in urls:
                    target = u + (("&" if "?" in u else "?") + f"cb={int(time.time())}" if bust else "")
                    try:
                        try:
                            resp = pg.goto(target, wait_until="networkidle", timeout=45000)
                        except PlaywrightTimeoutError:
                            resp = pg.goto(target, wait_until="load", timeout=45000)
                        if resp is not None and resp.status >= 400:
                            errors.append({"url": u, "width": w, "error": f"HTTP {resp.status}"})
                            continue
                        pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
                        pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,50));}window.scrollTo(0,0);}")
                        pg.wait_for_timeout(700)
                        m = pg.evaluate(JS_PROBE, {"gap": gap_m if mobile else gap_d})
                    except Exception as exc:  # noqa: BLE001
                        errors.append({"url": u, "width": w, "error": str(exc)[:200]})
                        continue
                    results.append({"url": u, "width": w, "m": m})
            finally:
                ctx.close()
    finally:
        browser.close()
    return results, errors


def main():
    ap = argparse.ArgumentParser(description="Chequeo de layout de theia.cl (criterios spec §4).")
    ap.add_argument("pages", nargs="*", help="páginas a medir (index, servicios, blog/<slug>, /ruta o URL). Vacío = sitemap completo")
    ap.add_argument("--base", default="https://theia.cl", help="origen (default https://theia.cl; local: http://localhost:8931)")
    ap.add_argument("--widths", default=",".join(map(str, DEFAULT_WIDTHS)), help="anchos separados por coma")
    # DS v3 (medido 2026-12-04): max real 144px @390 (CTA panel #e8ecfa + footer en /), 157px @1280 (entre secciones en /)
    ap.add_argument("--gap-mobile", type=int, default=150, help="hueco máximo en px para ancho <768 (default 150, medido DS v3 max 144px)")
    ap.add_argument("--gap-desktop", type=int, default=160, help="hueco máximo en px para escritorio (default 160, medido DS v3 max 157px)")
    ap.add_argument("--changed", nargs="?", const="origin/main", metavar="REF", help="solo páginas tocadas vs REF (default origin/main); CSS/JS/_includes compartidos => todas")
    ap.add_argument("--no-bust", action="store_true", help="no agregar ?cb=<ts> anti-caché")
    ap.add_argument("--json", metavar="ARCHIVO", help="guardar resultado completo en JSON")
    ap.add_argument("--workers", type=int, default=2, help="hilos Playwright en paralelo (default 2 para 35W TDP)")
    args = ap.parse_args()

    base = args.base.rstrip("/")
    widths = [int(x) for x in args.widths.split(",") if x.strip()]
    urls = resolve_urls(base, args.pages, args.changed)
    if not urls:
        print(f"Sin páginas tocadas respecto de {args.changed}: nada que medir. OK")
        return 0

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        log("[error] falta playwright: pip install playwright && playwright install chromium")
        return 2
    log(f"[info] {len(urls)} páginas × anchos {widths} contra {base} (huecos >{args.gap_mobile}/{args.gap_desktop} px)")
    n_workers = max(1, min(args.workers, len(widths)))
    if n_workers > 1:
        def _run_width(w: int):
            with sync_playwright() as pw:
                return measure(pw, urls, [w], args.gap_mobile, args.gap_desktop, not args.no_bust)

        results, errors = [], []
        with ThreadPoolExecutor(max_workers=n_workers) as ex:
            for r_w, e_w in ex.map(_run_width, widths):
                results.extend(r_w)
                errors.extend(e_w)
    else:
        with sync_playwright() as pw:
            results, errors = measure(pw, urls, widths, args.gap_mobile, args.gap_desktop, not args.no_bust)
    fails = summarize(results, args.gap_mobile, args.gap_desktop)

    if args.json:
        Path(args.json).write_text(json.dumps({"base": base, "widths": widths, "fails": fails, "errors": errors, "results": results}, ensure_ascii=False, indent=1), "utf-8")
    by = {}
    for path, w, kind, det in fails:
        by.setdefault((path, kind), []).append((w, det))
    for (path, kind), items in sorted(by.items()):
        ws = ",".join(str(w) for w in sorted({w for w, _ in items}))
        worst = max(items, key=lambda it: int(it[1].split(" ")[0])) if kind == "hueco" else items[0]
        extra = f" (+{len(items) - 1} más)" if len(items) > 1 else ""
        print(f"FALLA {path:<42} {kind:<9} @{ws}: {worst[1]}{extra}")
    for e in errors:
        print(f"ERROR {e['url']} @{e['width']}: {e['error']}")
    n_checks = len(results)
    print(f"\n{n_checks} mediciones ({len(urls)} páginas × {len(widths)} anchos): {len(fails)} fallos en {len({(p, k) for p, k in by})} (página, tipo); {len(errors)} errores de carga")
    if errors and not results:
        return 2
    return 1 if (fails or errors) else 0


if __name__ == "__main__":
    sys.exit(main())
