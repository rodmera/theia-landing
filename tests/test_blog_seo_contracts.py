"""Tests de regresión SEO del blog parametrizados desde sitemap.xml (C11)."""
import re
from pathlib import Path

import pytest

from sitemap_helper import blog_post_paths

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "_posts"
BLOG_POSTS = blog_post_paths()

# Posts con excerpt explícito validado (los demás sin excerpt en frontmatter quedan registrados como deuda xfail)
POSTS_WITH_EXPLICIT_EXCERPT = {
    "/blog/mito-no-code-para-pymes/",
    "/blog/automatizar-ventas-whatsapp-7-pasos/",
    "/blog/cuanto-cuesta-agente-ia-chile/",
    "/blog/compra-agil-mercado-publico-ia/",
    "/blog/codigo-buenas-practicas-ia-ccs-2026/",
    "/blog/guia-plataformas-crm-whatsapp-chile-2026/",
}


def _slug_to_post_file(path: str) -> Path:
    slug = path.strip("/").split("/")[-1]
    matches = sorted(POSTS_DIR.glob(f"*-{slug}.md"))
    assert matches, f"No se encontró _posts/*-{slug}.md para {path}"
    return matches[0]


def _parse_frontmatter(md_path: Path) -> tuple[dict[str, str], str]:
    raw = md_path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)", raw, re.S)
    assert m, f"Sin frontmatter YAML en {md_path.name}"
    fm: dict[str, str] = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^([a-zA-Z0-9_]+):\s*(.*)$", line)
        if kv:
            val = kv.group(2).strip()
            if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                val = val[1:-1]
            fm[kv.group(1)] = val.replace('\\"', '"')
    return fm, m.group(2)


@pytest.mark.parametrize("path", BLOG_POSTS)
def test_c11a_meta_description_sin_truncado_y_unica(path):
    """Todo post del sitemap debe tener excerpt <=160 sin '...' terminal, distinto de otros posts."""
    if path not in POSTS_WITH_EXPLICIT_EXCERPT:
        pytest.xfail(f"Deuda conocida: {path} aún no define excerpt explícito en frontmatter")
    fm, _ = _parse_frontmatter(_slug_to_post_file(path))
    excerpt = fm.get("excerpt", "").strip()
    assert excerpt, f"{path} debe definir excerpt en frontmatter"
    assert len(excerpt) <= 160, f"{path} excerpt={len(excerpt)} > 160 chars"
    assert not excerpt.endswith("...") and not excerpt.endswith("…"), f"{path} excerpt truncado: {excerpt}"

    # Único entre todos los posts con excerpt explícito
    others = []
    for other_path in BLOG_POSTS:
        if other_path == path or other_path not in POSTS_WITH_EXPLICIT_EXCERPT:
            continue
        ofm, _ = _parse_frontmatter(_slug_to_post_file(other_path))
        others.append(ofm.get("excerpt", "").strip())
    assert excerpt not in others, f"{path} comparte excerpt idéntico con otro post"


@pytest.mark.parametrize("path", BLOG_POSTS)
def test_c11b_post_en_blog_index(path):
    """Todo post del sitemap debe figurar como tarjeta en blog/index.html (y el nuevo además en JSON-LD)."""
    html = (ROOT / "blog/index.html").read_text(encoding="utf-8")
    assert f'href="{path}"' in html, f"Falta tarjeta href={path} en blog/index.html"
    if path == "/blog/compra-agil-mercado-publico-ia/":
        assert f"https://theia.cl{path}" in html, f"Falta URL JSON-LD https://theia.cl{path} en blog/index.html"


@pytest.mark.parametrize("path", BLOG_POSTS)
def test_c11c_post_indexable_con_canonical_propio(path):
    """Ningún post tiene noindex y el layout genera canonical propio único."""
    fm, body = _parse_frontmatter(_slug_to_post_file(path))
    assert "noindex" not in str(fm).lower() and "noindex" not in body.lower()
    layout = (ROOT / "_layouts/post.html").read_text(encoding="utf-8")
    canonicals = re.findall(r'<link\s+rel="canonical"[^>]+>', layout)
    assert len(canonicals) == 1, f"Se esperaba 1 canonical en _layouts/post.html, hay {len(canonicals)}"
    assert "page.url" in canonicals[0]


def test_c11d_mito_no_code_enlazado_en_cuerpo_desde_dos_posts():
    """/blog/mito-no-code-para-pymes/ debe estar enlazado contextualmente en el cuerpo de >=2 otros posts."""
    target = "/blog/mito-no-code-para-pymes/"
    linking_posts = []
    for path in BLOG_POSTS:
        if path == target:
            continue
        _, body = _parse_frontmatter(_slug_to_post_file(path))
        # Excluir sección final "Sigue leyendo" para asegurar enlace contextual en cuerpo
        main_body = body.split("### Sigue leyendo")[0]
        if target in main_body:
            linking_posts.append(path)
    assert len(linking_posts) >= 2, f"Solo {len(linking_posts)} posts enlazan en cuerpo a {target}: {linking_posts}"
    assert "/blog/self-service-vs-llave-en-mano-chatbot-pyme/" in linking_posts
    assert "/blog/agente-ia-vs-chatbot-tradicional/" in linking_posts
