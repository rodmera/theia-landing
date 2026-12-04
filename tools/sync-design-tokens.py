#!/usr/bin/env python3
"""Sincroniza la fuente única docs/design-system/tokens.json hacia:
1. Bloque /* ds:tokens:start */ ... /* ds:tokens:end */ en site-layout.css
2. docs/design-system/tokens.generated.md
3. Bloque <!-- ds:ref:start --> ... <!-- ds:ref:end --> en docs/design-system/referencia.html (si existe)

Idempotente. Con --check sale 0 si todo está sincronizado o 1 si hay drift.
"""
from __future__ import annotations

import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOKENS_PATH = ROOT / "docs/design-system/tokens.json"
SITE_LAYOUT_CSS = ROOT / "site-layout.css"
TOKENS_MD = ROOT / "docs/design-system/tokens.generated.md"
REFERENCIA_HTML = ROOT / "docs/design-system/referencia.html"

CSS_START = "/* ds:tokens:start */"
CSS_END = "/* ds:tokens:end */"
REF_START = "<!-- ds:ref:start -->"
REF_END = "<!-- ds:ref:end -->"

GROUPS_ORDER = ("color", "font", "type", "space", "radius", "size", "shadow", "breakpoints")


def load_tokens() -> dict:
    return json.loads(TOKENS_PATH.read_text(encoding="utf-8"))


def build_css_block(data: dict) -> str:
    lines = [CSS_START, ":root {"]
    for group in GROUPS_ORDER:
        entries = data.get(group, {})
        for _, spec in entries.items():
            css_var = spec.get("css")
            if css_var:
                lines.append(f"  {css_var}: {spec['value']};")
    lines.append("}")
    lines.append(CSS_END)
    return "\n".join(lines)


def build_tokens_md(data: dict) -> str:
    lines = [
        "<!-- Generado por tools/sync-design-tokens.py desde docs/design-system/tokens.json. NO editar a mano. -->",
        f"# Tokens Design System TheIA v{data['$version']} (`{data['$updated']}`)",
        "",
    ]
    for group in GROUPS_ORDER:
        entries = data.get(group, {})
        if not entries:
            continue
        lines.append(f"## {group}")
        lines.append("")
        lines.append("| Token | CSS | Valor | Uso |")
        lines.append("|---|---|---|---|")
        for name, spec in entries.items():
            css_col = f"`{spec['css']}`" if spec.get("css") else "—"
            val_col = f"`{spec['value']}`"
            lines.append(f"| `{group}.{name}` | {css_col} | {val_col} | {spec['usage']} |")
        lines.append("")
    return "\n".join(lines)


def build_ref_swatch_block(data: dict) -> str:
    parts = [REF_START, '<div class="ds-swatch-grid">']
    for name, spec in data.get("color", {}).items():
        val = html.escape(spec["value"])
        css_var = html.escape(spec.get("css") or "")
        usage = html.escape(spec["usage"])
        parts.append(
            f'  <div class="ds-swatch">'
            f'<div class="ds-swatch__chip" style="background:{val};"></div>'
            f'<div class="ds-swatch__meta"><strong>{html.escape(name)}</strong>'
            f'<code>{val}</code><code>{css_var}</code>'
            f'<span>{usage}</span></div></div>'
        )
    parts.append("</div>")
    parts.append('<table class="ds-token-table"><thead><tr><th>Token</th><th>CSS</th><th>Valor</th></tr></thead><tbody>')
    for group in ("type", "space", "radius", "size"):
        for name, spec in data.get(group, {}).items():
            css_var = html.escape(spec.get("css") or "—")
            parts.append(
                f"<tr><td>{html.escape(group)}.{html.escape(name)}</td>"
                f"<td><code>{css_var}</code></td>"
                f"<td><code>{html.escape(spec['value'])}</code></td></tr>"
            )
    parts.append("</tbody></table>")
    parts.append(REF_END)
    return "\n".join(parts)


def _replace_marker_block(text: str, start: str, end: str, replacement: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(text):
        raise ValueError(f"Marcadores {start} .. {end} no encontrados")
    return pattern.sub(lambda _: replacement, text, count=1)


def sync_all(check_only: bool = False) -> int:
    data = load_tokens()
    drift: list[str] = []

    # 1. site-layout.css
    css_orig = SITE_LAYOUT_CSS.read_text(encoding="utf-8")
    css_block = build_css_block(data)
    if CSS_START in css_orig and CSS_END in css_orig:
        css_new = _replace_marker_block(css_orig, CSS_START, CSS_END, css_block)
    else:
        # Reemplazar el primer :root { ... } por el bloque generado
        css_new = re.sub(r":root\s*\{.*?\}", lambda _: css_block, css_orig, count=1, flags=re.DOTALL)
    if css_new != css_orig:
        drift.append("site-layout.css")
        if not check_only:
            SITE_LAYOUT_CSS.write_text(css_new, encoding="utf-8")

    # 2. docs/design-system/tokens.generated.md
    md_new = build_tokens_md(data)
    md_orig = TOKENS_MD.read_text(encoding="utf-8") if TOKENS_MD.exists() else ""
    if md_new != md_orig:
        drift.append("docs/design-system/tokens.generated.md")
        if not check_only:
            TOKENS_MD.parent.mkdir(parents=True, exist_ok=True)
            TOKENS_MD.write_text(md_new, encoding="utf-8")

    # 3. docs/design-system/referencia.html (opcional si ya existe con marcadores)
    if REFERENCIA_HTML.exists():
        ref_orig = REFERENCIA_HTML.read_text(encoding="utf-8")
        if REF_START in ref_orig and REF_END in ref_orig:
            ref_new = _replace_marker_block(ref_orig, REF_START, REF_END, build_ref_swatch_block(data))
            if ref_new != ref_orig:
                drift.append("docs/design-system/referencia.html")
                if not check_only:
                    REFERENCIA_HTML.write_text(ref_new, encoding="utf-8")

    if check_only:
        if drift:
            print(f"sync-design-tokens: DRIFT en {drift}")
            return 1
        print("sync-design-tokens: OK (sincronizado con docs/design-system/tokens.json)")
        return 0

    print(f"sync-design-tokens: actualizados {len(drift)} archivo(s): {drift}")
    return 0


def main() -> int:
    return sync_all(check_only="--check" in sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
