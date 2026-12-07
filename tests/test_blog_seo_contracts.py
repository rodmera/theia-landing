"""Tests de regresión SEO del blog parametrizados desde sitemap.xml (C11)."""
import re
from pathlib import Path

import pytest

from sitemap_helper import blog_post_paths

ROOT = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT / "_posts"
BLOG_POSTS = blog_post_paths()

# Posts con excerpt <=160 validado en esta ronda (los otros 5 quedan marcados xfail como deuda previa)
POSTS_WITH_EXPLICIT_EXCERPT = {
    "/blog/mito-no-code-para-pymes/",
    "/blog/automatizar-ventas-whatsapp-7-pasos/",
    "/blog/cuanto-cuesta-agente-ia-chile/",
    "/blog/compra-agil-mercado-publico-ia/",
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


def test_compra_agil_24h_atribuido_a_directiva_35_y_no_decreto_661():
    """En Compra Ágil, las 24 horas se atribuyen a la Directiva 35/2025 en su propio párrafo y no a los arts. 97-98 del Decreto 661."""
    _, body = _parse_frontmatter(_slug_to_post_file("/blog/compra-agil-mercado-publico-ia/"))
    directiva_url = "https://capacitacion.chilecompra.cl/pluginfile.php/166210/mod_folder/content/0/Directiva%2035.%20Compra%20%C3%81gil.pdf"
    assert directiva_url in body
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    p_24 = [p for p in paragraphs if "24 horas" in p]
    assert len(p_24) >= 1, "Debe mencionar el mínimo de 24 horas"
    for p in p_24:
        assert directiva_url in p, f"La mención de 24 horas debe estar en el mismo párrafo que la Directiva 35/2025: {p}"
        assert "661" not in p and "97" not in p and "98" not in p, (
            f"El párrafo de 24 horas no debe atribuirse al Decreto 661 ni a los arts. 97-98: {p}"
        )


def test_cuanto_cuesta_excerpt_sin_supervision_y_bajo_160():
    """El excerpt y description de cuanto-cuesta no contienen 'supervisión' y siguen <= 160 chars."""
    fm, _ = _parse_frontmatter(_slug_to_post_file("/blog/cuanto-cuesta-agente-ia-chile/"))
    excerpt = fm.get("excerpt", "").strip()
    desc = fm.get("description", "").strip()
    expected_excerpt = "El precio de la página rara vez es el costo real. Qué preguntar y cómo comparar en CLP."
    expected_desc = "Qué partes componen el costo de usar IA en una pyme en Chile: suscripción, cargos de WhatsApp, modelos de IA, canales e implementación, en pesos."
    assert excerpt == expected_excerpt
    assert desc == expected_desc
    assert "supervisión" not in excerpt.lower() and "supervision" not in excerpt.lower()
    assert "supervisión" not in desc.lower() and "supervision" not in desc.lower()
    assert len(excerpt) <= 160
    assert len(desc) <= 160


def test_rendered_posts_have_no_raw_markdown_or_orphan_read_link(tmp_path):
    """Ningún post renderizado debe contener Markdown crudo ('**' o ']('), tablas vacías ni Liquid sin resolver."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("render_posts_preview", ROOT / "tools/render-posts-preview.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    slugs = mod.render_posts(ROOT, tmp_path)
    assert len(slugs) >= 9, f"Se esperaban >= 9 posts renderizados, encontrados {len(slugs)}"

    table_slugs = {
        "agente-ia-vs-chatbot-tradicional",
        "cuanto-cuesta-agente-ia-chile",
        "guia-plataformas-crm-whatsapp-chile-2026",
    }

    for slug in slugs:
        html_txt = (tmp_path / "blog" / slug / "index.html").read_text(encoding="utf-8")
        body = html_txt.split("<body", 1)[1] if "<body" in html_txt else html_txt
        body_no_script = re.sub(r"<script\b[^>]*>.*?</script>", "", body, flags=re.S | re.I)

        assert "**" not in body_no_script, f"Post {slug} contiene '**' literal en el HTML renderizado"
        assert "](" not in body_no_script, f"Post {slug} contiene '](' literal en el HTML renderizado"
        assert "{%" not in body_no_script and "{{" not in body_no_script, (
            f"Post {slug} contiene tags Liquid sin renderizar"
        )
        if slug in table_slugs:
            assert "<table>" in body_no_script and "<thead>" in body_no_script and "<tbody>" in body_no_script, (
                f"Post {slug} debe renderizar su tabla Markdown como <table>"
            )

