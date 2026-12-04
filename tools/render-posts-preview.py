#!/usr/bin/env python3
"""Renderiza los posts de _posts/*.md con _layouts/post.html para previsualización/tests sin Jekyll."""
from __future__ import annotations

import datetime
import pathlib
import re
import sys

import markdown
import yaml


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
        html_body = markdown.markdown(post["body"], extensions=["tables", "fenced_code", "attr_list"])
        rendered = layout
        others = [q for q in reversed(posts) if q["url"] != post["url"]][:3]
        rendered = re.sub(r"\{%\s*assign related.*?%\}", "", rendered)

        def _render_related(match: re.Match) -> str:
            block = match.group(1)
            chunks = []
            for q in others:
                chunk = block.replace("{{ post.url }}", q["url"]).replace("{{ post.title }}", str(q.get("title", "")))
                chunk = re.sub(
                    r"\{%\s*if post\.category\s*%\}(.*?)\{%\s*endif\s*%\}",
                    lambda mm: mm.group(1).replace("{{ post.category }}", str(q.get("category", ""))) if q.get("category") else "",
                    chunk,
                    flags=re.S,
                )
                chunks.append(chunk)
            return "".join(chunks)

        rendered = re.sub(r"\{%\s*for post in related\s*%\}(.*?)\{%\s*endfor\s*%\}", _render_related, rendered, flags=re.S)
        rendered = rendered.replace("{% if related.size > 0 %}", "")
        rendered = re.sub(
            r"\{%\s*if page\.(\w+)\s*%\}(.*?)\{%\s*endif\s*%\}",
            lambda m: m.group(2) if post.get(m.group(1)) else "",
            rendered,
            flags=re.S,
        )
        rendered = rendered.replace("{% endif %}", "")
        rendered = rendered.replace("{{ content }}", html_body)
        rendered = re.sub(r"\{\{\s*page\.author\s*\|\s*default:\s*'Equipo TheIA'\s*\}\}", str(post.get("author", "Equipo TheIA")), rendered)
        rendered = re.sub(r'\{\{\s*page\.date\s*\|\s*date:\s*"%d %b %Y"\s*\}\}', post["date"].strftime("%d %b %Y"), rendered)
        rendered = re.sub(r"\{\{\s*page\.(\w+)[^}]*\}\}", lambda m: str(post.get(m.group(1), "")), rendered)
        rendered = re.sub(r"\{%.*?%\}", "", rendered)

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
