#!/usr/bin/env python3
"""Genera og-image.png (1200x630) desde docs/design-system/tokens.json con el H1 y bajada vigentes de index.html."""
from __future__ import annotations

import json
import pathlib
import tempfile
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOKENS = json.loads((ROOT / "docs/design-system/tokens.json").read_text(encoding="utf-8"))
OUT = ROOT / "og-image.png"


def main() -> int:
    c = {k: v["value"] for k, v in TOKENS["color"].items()}
    logo_uri = (ROOT / "logo-nav.png").resolve().as_uri()
    html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Merriweather:wght@700;900&family=Plus+Jakarta+Sans:wght@400;500;700&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1200px;height:630px;overflow:hidden;background:{c['paper']};color:{c['ink']};font-family:'Plus Jakarta Sans',sans-serif}}
.shell{{display:flex;flex-direction:column;width:1200px;height:630px}}
.chrome{{background:{c['chrome-bg']};padding:22px 64px;display:flex;align-items:center;justify-content:space-between}}
.chrome img{{height:52px;width:auto;display:block}}
.chrome span{{font-size:18px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:{c['chrome-sub']}}}
.body{{flex:1;padding:52px 64px 44px;display:flex;flex-direction:column;justify-content:space-between}}
h1{{font-family:'Merriweather',Georgia,serif;font-weight:900;font-size:66px;line-height:1.12;letter-spacing:-0.02em;color:{c['ink']};max-width:960px}}
p{{font-size:27px;line-height:1.45;color:{c['ink-sub']};max-width:920px;margin-top:20px}}
.foot{{padding-top:20px;border-top:1px solid {c['rule']};display:flex;justify-content:space-between;align-items:center;font-size:20px}}
.foot strong{{color:{c['gold-ink']}}}
.foot span{{color:{c['ink-muted']}}}
</style></head><body>
<div class="shell">
  <header class="chrome"><img src="{logo_uri}" alt="TheIA"><span>theia.cl</span></header>
  <main class="body">
    <div>
      <h1>IA a medida para tu pyme</h1>
      <p>Configuramos un asistente con tus precios, horarios y reglas en WhatsApp, Instagram y web. Las excepciones pasan a una persona.</p>
    </div>
    <div class="foot"><strong>theia.cl</strong><span>Atención con IA para negocios en Chile</span></div>
  </main>
</div>
</body></html>"""

    with tempfile.NamedTemporaryFile(suffix=".html", mode="w", encoding="utf-8") as tmp:
        tmp.write(html)
        tmp.flush()
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1200, "height": 630})
            pg.goto(pathlib.Path(tmp.name).as_uri(), wait_until="networkidle")
            pg.evaluate("() => document.fonts.ready")
            pg.wait_for_timeout(200)
            pg.screenshot(path=str(OUT))
            b.close()
    print(f"Generated {OUT} ({OUT.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
