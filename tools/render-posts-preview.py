#!/usr/bin/env python3
"""Renderiza los posts de _posts/*.md con _layouts/post.html para previsualización/tests sin Jekyll."""
from __future__ import annotations

import datetime
import html as html_lib
import json
import pathlib
import re
import sys

import yaml

SITE_URL = "https://theia.cl"


def _split_liquid_pipes(expr: str) -> list[str]:
    parts: list[str] = []
    cur: list[str] = []
    quote: str | None = None
    for ch in expr:
        if quote:
            cur.append(ch)
            if ch == quote:
                quote = None
        elif ch in ("'", '"'):
            quote = ch
            cur.append(ch)
        elif ch == "|":
            parts.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur).strip())
    return parts


def _unquote(token: str) -> str:
    s = token.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ("'", '"'):
        return s[1:-1]
    return s


def _eval_liquid_expr(expr: str, post: dict) -> str:
    """Evalúa expresiones {{ page.<campo> | filtro1 | ... }} usadas en _layouts/post.html."""
    parts = _split_liquid_pipes(expr)
    m_field = re.match(r"^page\.(\w+)$", parts[0])
    if not m_field:
        raise ValueError(f"Expresión Liquid no soportada: {expr!r}")
    val = post.get(m_field.group(1), "")
    is_json = False
    for flt in parts[1:]:
        if flt == "jsonify":
            val = json.dumps("" if val is None else str(val), ensure_ascii=False)
            is_json = True
        elif flt == "strip_html":
            val = re.sub(r"<[^>]+>", "", "" if val is None or val is False else str(val))
        elif flt == "date_to_xmlschema":
            if isinstance(val, datetime.datetime):
                val = val.isoformat() if val.tzinfo else f"{val.isoformat()}-03:00"
            elif isinstance(val, datetime.date):
                val = f"{val.isoformat()}T00:00:00-03:00"
            else:
                val = "" if val is None or val is False else str(val)
        elif flt == "absolute_url":
            s = "" if val is None or val is False else str(val)
            if s and not s.startswith(("http://", "https://")):
                val = SITE_URL + (s if s.startswith("/") else "/" + s)
        elif flt.startswith("default:"):
            default_val = _unquote(flt.split(":", 1)[1])
            if val is None or val is False or val == "":
                val = default_val
        elif flt.startswith("truncate:"):
            raw_args = flt.split(":", 1)[1].split(",", 1)
            limit = int(raw_args[0].strip())
            ellipsis = _unquote(raw_args[1]) if len(raw_args) > 1 else "..."
            s = "" if val is None or val is False else str(val)
            if len(s) > limit:
                cut = max(0, limit - len(ellipsis))
                val = (s[:cut] + ellipsis)[:limit] if limit < len(ellipsis) else s[:cut] + ellipsis
            else:
                val = s
        elif flt.startswith("date:"):
            fmt = _unquote(flt.split(":", 1)[1])
            if isinstance(val, (datetime.date, datetime.datetime)):
                val = val.strftime(fmt)
        elif flt.startswith("replace:"):
            raw_args = flt.split(":", 1)[1].split(",", 1)
            old_s, new_s = _unquote(raw_args[0]), _unquote(raw_args[1])
            val = str("" if val is None else val).replace(old_s, new_s)
        else:
            raise ValueError(f"Filtro Liquid no soportado en render-posts-preview: {flt!r}")
    if is_json:
        return str(val)
    return html_lib.escape("" if val is None or val is False else str(val))


def _render_inline(text: str) -> str:
    """Convierte sintaxis Markdown inline (código, imágenes, enlaces, negrita, cursiva) a HTML."""
    code_tokens: list[str] = []

    def _stash_code(m: re.Match) -> str:
        code_tokens.append(f"<code>{html_lib.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    text = re.sub(r"`([^`]+)`", _stash_code, text)
    text = html_lib.escape(text, quote=False)

    # Imágenes ![alt](url)
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)\s]+)\)",
        lambda m: f'<img src="{m.group(2)}" alt="{m.group(1)}" loading="lazy" />',
        text,
    )
    # Enlaces [label](url)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        text,
    )
    # Negrita **texto** y cursiva *texto*
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", text)

    for idx, token in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{idx}\x00", token)
    return text


def _is_table_sep(line: str) -> bool:
    s = line.strip()
    if "|" not in s:
        return False
    cells = [c.strip() for c in s.strip("|").split("|")]
    return bool(cells) and all(re.match(r"^:?-{2,}:?$", c) for c in cells)


def _split_table_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def markdown_to_html(md_text: str) -> str:
    """Convierte Markdown GFM de los posts (encabezados, listas, tablas, código, citas, inline) a HTML."""
    lines = md_text.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Bloque de código cercado ```
        if stripped.startswith("```"):
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            out.append(f"<pre><code>{html_lib.escape(chr(10).join(code_lines))}</code></pre>")
            continue

        # Regla horizontal ---
        if re.match(r"^[-*_]{3,}$", stripped):
            out.append("<hr />")
            i += 1
            continue

        # Encabezados # .. ####
        m_head = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_head:
            lvl = len(m_head.group(1))
            out.append(f"<h{lvl}>{_render_inline(m_head.group(2).strip())}</h{lvl}>")
            i += 1
            continue

        # Tabla GFM
        if "|" in stripped and i + 1 < n and _is_table_sep(lines[i + 1]):
            headers = _split_table_row(stripped)
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append(_split_table_row(lines[i]))
                i += 1
            th_html = "".join(f"<th>{_render_inline(h)}</th>" for h in headers)
            tr_html = "".join(
                "<tr>" + "".join(f"<td>{_render_inline(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(f"<table><thead><tr>{th_html}</tr></thead><tbody>{tr_html}</tbody></table>")
            continue

        # Cita >
        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote><p>{_render_inline(' '.join(quote_lines))}</p></blockquote>")
            continue

        # Lista no ordenada - / *
        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            li_html = "".join(f"<li>{_render_inline(it)}</li>" for it in items)
            out.append(f"<ul>{li_html}</ul>")
            continue

        # Lista ordenada 1.
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            li_html = "".join(f"<li>{_render_inline(it)}</li>" for it in items)
            out.append(f"<ol>{li_html}</ol>")
            continue

        # Párrafo normal (acumula líneas contiguas de texto plano)
        para_lines: list[str] = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("#")
                or nxt.startswith("```")
                or nxt.startswith(">")
                or re.match(r"^[-*_]{3,}$", nxt)
                or re.match(r"^[-*]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
                or ("|" in nxt and i + 1 < n and _is_table_sep(lines[i + 1]))
            ):
                break
            para_lines.append(nxt)
            i += 1
        out.append(f"<p>{_render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out)


def render_posts(repo: pathlib.Path, out: pathlib.Path) -> list[str]:
    """Renderiza todos los _posts/*.md en out/blog/<slug>/index.html y retorna la lista de slugs."""
    layout = (repo / "_layouts/post.html").read_text(encoding="utf-8")
    posts = []
    for path in sorted((repo / "_posts").glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)", raw, re.S)
        if not m:
            continue
        fm = yaml.safe_load(m.group(1)) or {}
        body = m.group(2)
        base = path.stem
        date_str, slug = base[:10], base[11:]
        fm["date"] = datetime.date.fromisoformat(date_str)
        fm["url"] = f"/blog/{slug}/"
        fm["slug"] = slug
        fm["body"] = body
        posts.append(fm)

    slugs: list[str] = []
    for post in posts:
        html_body = markdown_to_html(post["body"])
        rendered = layout
        others = [q for q in reversed(posts) if q["url"] != post["url"]][:3]
        rendered = re.sub(r"\{%\s*assign related.*?%\}", "", rendered)

        # Renderizar bloque "En resumen" si existe page.summary
        summary_items = post.get("summary") or []
        if summary_items:
            lis = "\n".join(f"          <li>{_render_inline(str(it))}</li>" for it in summary_items)
            sum_html = (
                '<aside class="post-summary" aria-label="En resumen">\n'
                '        <div class="post-summary__title">En resumen</div>\n'
                '        <ul class="post-summary__list">\n'
                f"{lis}\n"
                '        </ul>\n'
                '      </aside>'
            )
        else:
            sum_html = ""
        rendered = re.sub(
            r"\{%\s*if page\.summary.*?\{%\s*endfor\s*%\}.*?\{%\s*endif\s*%\}",
            sum_html,
            rendered,
            flags=re.S,
        )

        # Renderizar bloque "Sigue leyendo"
        def _render_related(match: re.Match) -> str:
            block = match.group(1)
            chunks = []
            for q in others:
                chunk = block.replace("{{ post.url }}", q["url"]).replace(
                    "{{ post.title }}", html_lib.escape(str(q.get("title", "")))
                )
                chunk = re.sub(
                    r"\{%\s*if post\.category\s*%\}(.*?)\{%\s*endif\s*%\}",
                    lambda mm: mm.group(1).replace(
                        "{{ post.category }}", html_lib.escape(str(q.get("category", "")))
                    )
                    if q.get("category")
                    else "",
                    chunk,
                    flags=re.S,
                )
                chunks.append(chunk)
            return "".join(chunks)

        rendered = re.sub(
            r"\{%\s*for post in related\s*%\}(.*?)\{%\s*endfor\s*%\}",
            _render_related,
            rendered,
            flags=re.S,
        )
        rendered = rendered.replace("{% if related.size > 0 %}", "")

        # Otros bloques condicionales de page.<campo>
        rendered = re.sub(
            r"\{%\s*if page\.(\w+)\s*%\}(.*?)\{%\s*endif\s*%\}",
            lambda m: m.group(2) if post.get(m.group(1)) else "",
            rendered,
            flags=re.S,
        )
        rendered = rendered.replace("{% endif %}", "")
        rendered = rendered.replace("{{ content }}", html_body)
        rendered = re.sub(
            r"\{\{\s*(page\.[^}]+?)\s*\}\}",
            lambda m: _eval_liquid_expr(m.group(1), post),
            rendered,
        )
        rendered = re.sub(r"\{%.*?%\}", "", rendered, flags=re.S)

        dest = out / "blog" / post["slug"]
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(rendered, encoding="utf-8")
        slugs.append(post["slug"])
    return slugs


def main() -> int:
    repo = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent
    out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path("/tmp/theia-posts-preview")
    slugs = render_posts(repo, out)
    print(f"Rendered {len(slugs)} posts into {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
