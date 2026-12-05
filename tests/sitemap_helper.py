"""Helper para parametrizar tests de layout desde sitemap.xml (excluyendo stubs noindex)."""
from pathlib import Path
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent


def _is_noindex_stub(path_str: str) -> bool:
    if path_str == "/":
        f = ROOT / "index.html"
    elif path_str.endswith("/"):
        f = ROOT / path_str.strip("/") / "index.html"
    else:
        cand = ROOT / path_str.lstrip("/")
        f = cand if cand.exists() else ROOT / (path_str.lstrip("/") + ".html")
    if not f.is_file():
        return False
    head = f.read_text("utf-8", "replace")[:2048].lower()
    return 'name="robots" content="noindex' in head or 'http-equiv="refresh"' in head


def sitemap_paths(*, include_blog_posts: bool = False) -> list[str]:
    """Retorna rutas locales desde sitemap.xml, excluyendo stubs noindex."""
    tree = ET.parse(ROOT / "sitemap.xml")
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    out: list[str] = []
    for el in tree.findall(".//sm:loc", ns):
        p = urlparse((el.text or "").strip()).path or "/"
        if not include_blog_posts and p.startswith("/blog/") and p != "/blog/":
            continue
        if _is_noindex_stub(p):
            continue
        out.append(p)
    return out


def blog_post_paths() -> list[str]:
    return [p for p in sitemap_paths(include_blog_posts=True) if p.startswith("/blog/") and p != "/blog/"]
