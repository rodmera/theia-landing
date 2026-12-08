"""Sondas DOM y resumen de criterios de layout (§4 SPEC-aceptacion-web.md) para check-site-layout.py."""
from urllib.parse import urlparse

from pathlib import Path

JS_PROBE = (Path(__file__).resolve().with_name("layout_probe.js")).read_text(encoding="utf-8")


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
        for x in m.get("bodySmall", []):
            fails.append((path, w, "cuerpo", f"{x['el']} {x['size']} px < 16 px «{x['text']}»"))
        for x in m.get("tapSmall", []):
            fails.append((path, w, "tap", f"{x['el']} h={x['h']} px < 44 px «{x['text']}»"))
        for x in m.get("hierarchy", []):
            fails.append((path, w, "jerarquia", x))
        if len(m.get("leftGroups", [])) > 2:
            fails.append((path, w, "eje", f">2 ejes izquierdos: {m['leftGroups']}"))
        for x in m.get("centerAxisIssues", []):
            fails.append((path, w, "eje", x))
        for x in m.get("fixedOverlaps", []):
            fails.append((path, w, "tapado", f"{x['fixed']} tapa {x['target']} ({x['ix']}x{x['iy']} px)"))
        for x in m.get("centerIssues", []):
            fails.append((path, w, "centrado_movil", x))
        for x in m.get("footerIssues", []):
            fails.append((path, w, "footer_movil", x))
        for x in m.get("badgeIssues", []):
            fails.append((path, w, "badge_ancho", x))
    return fails
