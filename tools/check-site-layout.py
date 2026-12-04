#!/usr/bin/env python3
"""Chequeo automático de layout para theia.cl (Playwright, sin capturas).

Mide por página y ancho: huecos verticales grandes entre bloques con contenido,
desborde horizontal, viudas en títulos, tablas más anchas que el viewport e
imágenes rotas. Sale con código 1 si hay al menos un fallo (2 si no pudo medir).

Uso (desde la raíz del repo theia-landing):
  python3 tools/check-site-layout.py                      # todo el sitemap, 360/390/430/1280, contra https://theia.cl
  python3 tools/check-site-layout.py servicios precios    # solo esas páginas
  python3 tools/check-site-layout.py --changed            # páginas tocadas vs origin/main (CSS/JS/_includes compartidos => todas)
  python3 tools/check-site-layout.py --changed HEAD~1 --base http://localhost:8931
  python3 tools/check-site-layout.py --widths 390,1280 --gap-mobile 96 --gap-desktop 160 --json out.json

Nombres de página: index, servicios, blog, blog/<slug>, una ruta (/precios) o una URL completa.
Umbrales por defecto (SPEC-aceptacion-web.md): hueco <=96 px (ancho <768) y <=160 px (escritorio).
"""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse

REPO = Path(__file__).resolve().parent.parent
DEFAULT_WIDTHS = [360, 390, 430, 1280]
FALLBACK_PAGES = ["index", "servicios", "precios", "orquestacion", "casos", "nosotros",
                  "auditoria-contactabilidad", "inmobiliaria", "confianza", "privacidad",
                  "terminos.html", "blog"]
SHARED_RE = re.compile(r"(^|/)(_includes|_layouts)/|\.css$|^site-nav\.js$|^webchat-cta\.js$|^cc-init\.js$")
IPHONE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 "
             "(KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1")

JS = r"""
(opts) => {
  const out = {};
  const vw = document.documentElement.clientWidth;
  const cs = e => getComputedStyle(e);
  const vis = e => { const r = e.getBoundingClientRect(), s = cs(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0.05; };
  const sel = e => { let s = e.tagName.toLowerCase(); if (e.id) s += '#' + e.id;
    if (e.className && typeof e.className === 'string') s += '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.'); return s; };
  const fixedAncestor = e => { for (let n = e; n && n !== document.body; n = n.parentElement) {
    const p = cs(n).position; if (p === 'fixed' || p === 'sticky') return true; } return false; };
  const sy = window.scrollY;

  // 1. huecos verticales entre bloques con contenido (texto o medios; sin elementos fijos)
  const boxes = [];
  const add = (e, r) => { if (r.height < 4) return;
    if (r.bottom + sy <= 0 || r.right <= 0 || r.left >= vw) return;  // fuera de pantalla (skip-link, ocultos con offset)
    boxes.push([r.top + sy, r.bottom + sy, e]); };
  const okEl = e => vis(e) && !fixedAncestor(e) && !e.closest('[aria-hidden="true"],[hidden],script,style,noscript');
  const tw0 = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let tn;
  while ((tn = tw0.nextNode())) {   // todo texto visible, esté en la etiqueta que esté
    if (!tn.textContent.trim()) continue; const pe = tn.parentElement; if (!pe || !okEl(pe)) continue;
    const rg = document.createRange(); rg.selectNodeContents(tn);
    for (const r of rg.getClientRects()) add(pe, r);
  }
  document.querySelectorAll('img,svg,video,canvas,picture,input,select,textarea').forEach(e => {
    if (okEl(e)) add(e, e.getBoundingClientRect()); });
  boxes.sort((a, b) => a[0] - b[0]);
  const gaps = []; let curEnd = null, curEl = null;
  for (const [t, b, e] of boxes) {
    if (curEnd !== null && t - curEnd > opts.gap) gaps.push({gap: Math.round(t - curEnd), at: Math.round(curEnd), after: sel(curEl), before: sel(e), text: (e.innerText || '').trim().slice(0, 40)});
    if (curEnd === null || b > curEnd) { curEnd = b; curEl = e; }
  }
  out.gaps = gaps;

  // 2. desborde horizontal
  out.scrollW = document.documentElement.scrollWidth; out.vw = vw;
  out.overflow = out.scrollW > vw + 1;
  const culprits = [];
  if (out.overflow) document.querySelectorAll('body *').forEach(e => {
    if (!vis(e) || fixedAncestor(e)) return; const r = e.getBoundingClientRect();
    if (r.right > vw + 1) { let clip = false; for (let n = e.parentElement; n && n !== document.body; n = n.parentElement) {
      const ox = cs(n).overflowX; if (ox === 'auto' || ox === 'scroll' || ox === 'hidden') { clip = true; break; } }
      if (!clip) culprits.push({el: sel(e), right: Math.round(r.right)}); } });
  out.overflowCulprits = culprits.slice(0, 6);

  // 3. viudas en títulos: última línea con 1 palabra en títulos de >=3 palabras
  const widows = [];
  document.querySelectorAll('h1,h2,h3').forEach(e => {
    if (!vis(e)) return; const words = e.innerText.trim().split(/\s+/); if (words.length < 3) return;
    const tw = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); const toks = []; let n;
    while ((n = tw.nextNode())) { let idx = 0; n.textContent.split(/(\s+)/).forEach(tok => {
      if (tok.trim()) { const rg = document.createRange(); rg.setStart(n, idx); rg.setEnd(n, idx + tok.length);
        const rr = rg.getBoundingClientRect(); if (rr.width > 0) toks.push({y: Math.round(rr.top), tok}); } idx += tok.length; }); }
    if (!toks.length) return; const ys = [...new Set(toks.map(t => t.y))]; if (ys.length < 2) return;
    const last = toks.filter(t => t.y === ys[ys.length - 1]);
    if (last.length === 1) widows.push({tag: e.tagName, text: e.innerText.trim().slice(0, 70), word: last[0].tok, lines: ys.length});
  });
  out.widows = widows;

  // 4. tablas más anchas que el viewport (o con scroll horizontal interno)
  const tables = [];
  document.querySelectorAll('table').forEach(t => {
    if (!vis(t) || fixedAncestor(t)) return; const r = t.getBoundingClientRect(); let box = null;
    for (let n = t.parentElement; n && n !== document.body; n = n.parentElement) { const ox = cs(n).overflowX;
      if ((ox === 'auto' || ox === 'scroll') && n.scrollWidth > n.clientWidth + 1) { box = n; break; } }
    if (r.width > vw + 1 || box) tables.push({el: sel(t), tableW: Math.round(Math.max(r.width, t.scrollWidth)), visibleW: Math.round(box ? box.clientWidth : vw), scrollsInside: !!box});
  });
  out.tables = tables;

  // 5. imágenes rotas (tras forzar carga)
  const broken = [];
  document.querySelectorAll('img').forEach(i => {
    const src = i.currentSrc || i.getAttribute('src') || ''; if (!src) return;
    if (i.complete && i.naturalWidth === 0) broken.push({src: src.slice(0, 120), alt: (i.alt || '').slice(0, 40)}); });
  out.brokenImgs = broken;
  return out;
}
"""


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
        host = urlparse(base).netloc
        out = []
        for u in urls:
            p = urlparse(u)
            out.append(base + (p.path or "/"))
        return out or None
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
                continue  # stub de redirección
            pages.append("index" if n == "index.html" else n[:-5] if n != "terminos.html" else n)
        elif n == "blog/index.html":
            pages.append("blog")
        elif n.startswith("_posts/"):
            m = re.match(r"_posts/\d{4}-\d{2}-\d{2}-(.+)\.md$", n)
            if m:
                pages.append("blog/" + m.group(1))
    return pages, shared


def measure(pw, base, urls, widths, gap_m, gap_d, bust):
    results, errors = [], []
    browser = pw.chromium.launch()
    try:
        for w in widths:
            mobile = w < 768
            ctx = browser.new_context(viewport={"width": w, "height": 844 if mobile else 800}, device_scale_factor=1,
                                      is_mobile=mobile, has_touch=mobile, user_agent=IPHONE_UA if mobile else None)
            pg = ctx.new_page()
            for u in urls:
                target = u + (("&" if "?" in u else "?") + f"cb={int(time.time())}" if bust else "")
                try:
                    try:
                        pg.goto(target, wait_until="networkidle", timeout=45000)
                    except Exception:  # noqa: BLE001
                        pg.goto(target, wait_until="load", timeout=45000)
                    pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
                    pg.evaluate("async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,50));}window.scrollTo(0,0);}")
                    pg.wait_for_timeout(700)
                    m = pg.evaluate(JS, {"gap": gap_m if mobile else gap_d})
                except Exception as exc:  # noqa: BLE001
                    errors.append({"url": u, "width": w, "error": str(exc)[:200]})
                    continue
                results.append({"url": u, "width": w, "m": m})
            ctx.close()
    finally:
        browser.close()
    return results, errors


def summarize(results, gap_m, gap_d):
    fails = []
    for r in results:
        m, u, w = r["m"], r["url"], r["width"]
        path = urlparse(u).path or "/"
        thr = gap_m if w < 768 else gap_d
        for g in m["gaps"]:
            fails.append((path, w, "hueco", f"{g['gap']} px > {thr} (y={g['at']}: {g['after']} → {g['before']} «{g['text']}»)"))
        if m["overflow"]:
            c = ", ".join(f"{x['el']}→{x['right']}" for x in m["overflowCulprits"]) or "sin culpable visible"
            fails.append((path, w, "desborde", f"scrollWidth {m['scrollW']} > {m['vw']} ({c})"))
        for x in m["widows"]:
            fails.append((path, w, "viuda", f"{x['tag']} «{x['text']}» última línea: «{x['word']}»"))
        for x in m["tables"]:
            fails.append((path, w, "tabla", f"{x['el']} {x['tableW']} px en {x['visibleW']} px visibles" + (" (scroll interno)" if x["scrollsInside"] else "")))
        for x in m["brokenImgs"]:
            fails.append((path, w, "img_rota", f"{x['src']} alt «{x['alt']}»"))
    return fails


def main():
    ap = argparse.ArgumentParser(description="Chequeo de layout de theia.cl (huecos, desborde, viudas, tablas, imágenes rotas).")
    ap.add_argument("pages", nargs="*", help="páginas a medir (index, servicios, blog/<slug>, /ruta o URL). Vacío = sitemap completo")
    ap.add_argument("--base", default="https://theia.cl", help="origen (default https://theia.cl; local: http://localhost:8931)")
    ap.add_argument("--widths", default=",".join(map(str, DEFAULT_WIDTHS)), help="anchos separados por coma")
    ap.add_argument("--gap-mobile", type=int, default=96, help="hueco máximo en px para ancho <768 (default 96)")
    ap.add_argument("--gap-desktop", type=int, default=160, help="hueco máximo en px para escritorio (default 160)")
    ap.add_argument("--changed", nargs="?", const="origin/main", metavar="REF", help="solo páginas tocadas vs REF (default origin/main); CSS/JS/_includes compartidos => todas")
    ap.add_argument("--no-bust", action="store_true", help="no agregar ?cb=<ts> anti-caché")
    ap.add_argument("--json", metavar="ARCHIVO", help="guardar resultado completo en JSON")
    args = ap.parse_args()

    base = args.base.rstrip("/")
    widths = [int(x) for x in args.widths.split(",") if x.strip()]
    names = list(args.pages)
    if args.changed is not None:
        pages, shared = changed_pages(args.changed)
        names += pages
        if shared:
            log(f"[info] cambios compartidos ({', '.join(shared[:5])}{'…' if len(shared) > 5 else ''}) afectan a todo el sitio: mido todas las páginas")
            names = []
        elif not names:
            print(f"Sin páginas tocadas respecto de {args.changed}: nada que medir. OK")
            return 0
    urls = [page_url(base, n) for n in names] if names else None
    if urls is None:
        urls = pages_from_sitemap(base) or [page_url(base, n) for n in FALLBACK_PAGES]
    urls = list(dict.fromkeys(urls))

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        log("[error] falta playwright: pip install playwright && playwright install chromium")
        return 2
    log(f"[info] {len(urls)} páginas × anchos {widths} contra {base} (huecos >{args.gap_mobile}/{args.gap_desktop} px)")
    with sync_playwright() as pw:
        results, errors = measure(pw, base, urls, widths, args.gap_mobile, args.gap_desktop, not args.no_bust)
    fails = summarize(results, args.gap_mobile, args.gap_desktop)

    if args.json:
        Path(args.json).write_text(json.dumps({"base": base, "widths": widths, "fails": fails, "errors": errors, "results": results}, ensure_ascii=False, indent=1), "utf-8")
    by = {}
    for path, w, kind, det in fails:
        by.setdefault((path, kind), []).append((w, det))
    for (path, kind), items in sorted(by.items()):
        ws = ",".join(str(w) for w in sorted({w for w, _ in items}))
        if kind == "hueco":
            worst = max(items, key=lambda it: int(it[1].split(" ")[0]))
        else:
            worst = items[0]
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
