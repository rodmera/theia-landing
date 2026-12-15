"""Valida que cada bloque <script type="application/ld+json"> del sitio construido sea JSON válido."""
import importlib.util
import json
from pathlib import Path
import re
import shutil

from bs4 import BeautifulSoup
import pytest

ROOT = Path(__file__).resolve().parent.parent


def _load_renderer():
    spec = importlib.util.spec_from_file_location("render_posts_preview", ROOT / "tools/render-posts-preview.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _is_ld_json_type(val: object) -> bool:
    if not isinstance(val, str):
        return False
    return val.split(";", 1)[0].strip().lower() == "application/ld+json"


def _validate_ld_json_in_html(html_path: Path, rel_label: str) -> tuple[list[str], list[object]]:
    soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "html.parser")
    errors: list[str] = []
    parsed_items: list[object] = []
    for idx, script in enumerate(soup.find_all("script", attrs={"type": _is_ld_json_type}), start=1):
        raw = (script.string or script.get_text() or "").strip()
        if not raw:
            errors.append(f"{rel_label} [ld+json #{idx}]: bloque vacío")
            continue
        if "{{" in raw or "{%" in raw:
            errors.append(f"{rel_label} [ld+json #{idx}]: contiene Liquid sin resolver")
            continue
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"{rel_label} [ld+json #{idx}]: JSON inválido ({exc})")
            continue
        if not isinstance(parsed, (dict, list)):
            errors.append(f"{rel_label} [ld+json #{idx}]: raíz inesperada {type(parsed).__name__}")
            continue
        parsed_items.append(parsed)
    return errors, parsed_items


def test_post_layout_uses_jsonify_without_manual_quotes():
    """_layouts/post.html debe usar | jsonify sin comillas manuales en todos los campos interpolados."""
    layout_html = (ROOT / "_layouts/post.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(layout_html, "html.parser")
    ld_scripts = soup.find_all("script", attrs={"type": _is_ld_json_type})
    assert len(ld_scripts) == 1
    raw_ld = ld_scripts[0].string or ""
    exprs = re.findall(r"\{\{(.*?)\}\}", raw_ld, re.S)
    assert exprs, "Se esperaban expresiones Liquid en el JSON-LD de _layouts/post.html"
    for expr in exprs:
        assert re.search(r"\|\s*jsonify\b", expr), f"Falta | jsonify en JSON-LD: {{{{{expr}}}}}"
        assert "| escape" not in expr, f"No usar | escape en JSON-LD: {{{{{expr}}}}}"
    # Reemplazar {{ ... }} por un literal JSON válido debe producir JSON válido (prueba ausencia de comillas manuales).
    json.loads(re.sub(r"\{\{.*?\}\}", '"stub"', raw_ld, flags=re.S))


def test_validator_rejects_malformed_ld_json(tmp_path):
    """El validador debe detectar comillas rotas, type en mayúsculas/charset, vacío, Liquid y raíz primitiva."""
    cases = [
        ("broken.html", '<script type="APPLICATION/LD+JSON; charset=utf-8">{"headline": "El mito del "No-Code""}</script>'),
        ("empty.html", '<script type="application/ld+json">   </script>'),
        ("liquid_var.html", '<script type="application/ld+json">{"headline": "{{ page.title }}"}</script>'),
        ("liquid_tag.html", '<script type="application/ld+json">{"headline": "{% if x %}a{% endif %}"}</script>'),
        ("primitive.html", '<script type="application/ld+json">123</script>'),
    ]
    for name, tag in cases:
        p = tmp_path / name
        p.write_text(f"<html><head>{tag}</head></html>", encoding="utf-8")
        errs, items = _validate_ld_json_in_html(p, name)
        assert errs and not items, f"Debió rechazar {name}: errs={errs}, items={items}"


def test_built_site_all_ld_json_valid(tmp_path):
    """Construye el sitio (HTML estáticos + posts renderizados) y valida cada <script type='application/ld+json'>."""
    mod = _load_renderer()

    # Prueba sintética: comillas, backslash, salto real (\n), </script>, HTML en excerpt >160, image false y relativa.
    tricky_repo = tmp_path / "tricky_repo"
    (tricky_repo / "_layouts").mkdir(parents=True)
    (tricky_repo / "_posts").mkdir(parents=True)
    shutil.copy2(ROOT / "_layouts/post.html", tricky_repo / "_layouts/post.html")
    long_excerpt = "<p>Intro " + ("x" * 170) + "</p>"
    (tricky_repo / "_posts/2026-12-15-test-comillas.md").write_text(
        f'---\ntitle: "Guía \\"No-Code\\" </script> \\\\ PYMEs"\nexcerpt: "{long_excerpt}"\nauthor: "Equipo \\"TheIA\\""\nimage: false\n---\nContenido.\n',
        encoding="utf-8",
    )
    (tricky_repo / "_posts/2026-12-16-test-rel-img.md").write_text(
        '---\ntitle: "Post imagen\\nrelativa"\nexcerpt: "Resumen corto"\nimage: /assets/og.png\n---\nContenido.\n',
        encoding="utf-8",
    )
    tricky_out = tmp_path / "tricky_out"
    mod.render_posts(tricky_repo, tricky_out)

    errs_1, items_1 = _validate_ld_json_in_html(
        tricky_out / "blog/test-comillas/index.html", "blog/test-comillas/index.html"
    )
    assert not errs_1 and len(items_1) == 1, errs_1
    ld1 = items_1[0]
    assert ld1["headline"] == 'Guía "No-Code" </script> \\ PYMEs'
    assert ld1["description"].startswith("Intro ") and len(ld1["description"]) == 160 and ld1["description"].endswith("...")
    assert ld1["author"]["name"] == 'Equipo "TheIA"'
    assert ld1["image"] == "https://theia.cl/og-image.png"
    assert ld1["mainEntityOfPage"] == "https://theia.cl/blog/test-comillas/"

    errs_2, items_2 = _validate_ld_json_in_html(
        tricky_out / "blog/test-rel-img/index.html", "blog/test-rel-img/index.html"
    )
    assert not errs_2 and len(items_2) == 1, errs_2
    assert items_2[0]["headline"] == "Post imagen\nrelativa"
    assert items_2[0]["image"] == "https://theia.cl/assets/og.png"

    with pytest.raises(ValueError, match="Filtro Liquid no soportado"):
        mod._eval_liquid_expr("page.title | filtro_inventado", {"title": "hola"})

    # Construcción real del sitio y validación de todas las páginas y todos los posts.
    site_dir = tmp_path / "site"
    shutil.copytree(
        ROOT,
        site_dir,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(
            ".git", "screenshots", "tests", ".venv", ".venv-test", "__pycache__", "_site", "docs", "tools", "_layouts", "_includes"
        ),
    )
    slugs = mod.render_posts(ROOT, site_dir)
    assert len(slugs) >= 9, f"Se esperaban >= 9 posts renderizados, hay {len(slugs)}"

    for slug in slugs:
        post_html = site_dir / "blog" / slug / "index.html"
        p_errs, p_items = _validate_ld_json_in_html(post_html, f"blog/{slug}/index.html")
        assert not p_errs and p_items, f"Post blog/{slug}/index.html sin JSON-LD válido: {p_errs}"

    html_files = sorted(site_dir.rglob("*.html"))
    assert html_files, "No se encontraron archivos HTML construidos"

    all_errors: list[str] = []
    checked_scripts = 0
    for html_path in html_files:
        errors, items = _validate_ld_json_in_html(html_path, html_path.relative_to(site_dir).as_posix())
        checked_scripts += len(items)
        all_errors.extend(errors)

    assert checked_scripts > len(slugs), "Deben validarse JSON-LD de páginas estáticas y de todos los posts"
    assert not all_errors, "Errores en JSON-LD del sitio construido:\n- " + "\n- ".join(all_errors)
