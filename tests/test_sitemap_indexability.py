"""Verifica que ninguna URL de sitemap.xml ni la home tenga noindex o sea una redirección."""
from pathlib import Path
import re
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup
import yaml

from sitemap_helper import sitemap_paths

ROOT = Path(__file__).resolve().parent.parent
SITEMAP_URI = "http://www.sitemaps.org/schemas/sitemap/0.9"
CANONICAL_ORIGIN = ("https", "theia.cl")
ROBOTS_META_NAMES = {"robots", "googlebot", "googlebot-news"}
NOINDEX_RE = re.compile(r"\b(?:noindex|none)\b", re.I)
JS_REDIRECT_RE = re.compile(
    r"\b(?:(?:window|document)\??\.)?location\??\.(?:replace|assign)\s*\("
    r"|\b(?:(?:window|document)\??\.)?location(?:\??\.(?:href|pathname))?\s*=(?!=)"
)
JS_REGEX_PREFIX_KEYWORDS = {"return", "throw", "case", "in", "of", "typeof", "void", "delete", "new", "else"}
FRONTMATTER_RE = re.compile(r"^---[ \t]*\r?\n(?:(.*?)\r?\n)?---[ \t]*(?:\r?\n|$)(.*)", re.S)
LIQUID_POSITIVE_GUARD_RE = re.compile(
    r"\{%-?\s*if\s+page\.(?:noindex|redirect_to)\s*-?%\}(?:(?!\{%-?\s*(?:else|elsif)\b).)*?\{%-?\s*endif\s*-?%\}",
    re.S | re.I,
)
INCLUDE_RE = re.compile(r"\{%-?\s*include\s+[\"']?([^\s\"'%}]+)[\"']?")


def _strip_js_comments(code: str) -> str:
    """Elimina comentarios JS preservando strings y distinguiendo división de literales regex."""
    out: list[str] = []
    i, n = 0, len(code)
    allow_regex = True
    while i < n:
        ch = code[i]
        nxt = code[i + 1] if i + 1 < n else ""
        if ch in ("'", '"', "`"):
            start = i
            i += 1
            while i < n:
                if code[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if code[i] == ch:
                    i += 1
                    break
                i += 1
            out.append(code[start:i])
            allow_regex = False
        elif ch == "/" and nxt == "/":
            i += 2
            while i < n and code[i] != "\n":
                i += 1
        elif ch == "/" and nxt == "*":
            i += 2
            end = code.find("*/", i)
            i = n if end == -1 else end + 2
        elif ch == "/" and allow_regex:
            start = i
            i += 1
            in_class = False
            while i < n and code[i] not in ("\r", "\n"):
                if code[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if code[i] == "[":
                    in_class = True
                elif code[i] == "]":
                    in_class = False
                elif code[i] == "/" and not in_class:
                    i += 1
                    break
                i += 1
            out.append(code[start:i])
            allow_regex = False
        elif ch.isalpha() or ch in ("_", "$"):
            start = i
            i += 1
            while i < n and (code[i].isalnum() or code[i] in ("_", "$")):
                i += 1
            word = code[start:i]
            out.append(word)
            allow_regex = word in JS_REGEX_PREFIX_KEYWORDS
        elif ch.isdigit():
            start = i
            i += 1
            while i < n and (code[i].isalnum() or code[i] in (".", "_")):
                i += 1
            out.append(code[start:i])
            allow_regex = False
        else:
            out.append(ch)
            if not ch.isspace():
                allow_regex = ch not in (")", "]")
            i += 1
    return "".join(out)


def _has_dot_segments(path: str) -> bool:
    return any(seg in {".", ".."} for seg in path.split("/"))


def _raw_sitemap_paths(sitemap_xml: str) -> list[str]:
    tree = ET.fromstring(sitemap_xml)
    urlset_tag = f"{{{SITEMAP_URI}}}urlset"
    url_tag = f"{{{SITEMAP_URI}}}url"
    loc_tag = f"{{{SITEMAP_URI}}}loc"
    if tree.tag != urlset_tag:
        raise ValueError(f"Raíz XML inesperada en sitemap.xml: {tree.tag!r}")

    paths: list[str] = []
    seen: set[str] = set()
    for url_el in tree:
        if url_el.tag != url_tag:
            raise ValueError(f"Elemento hijo inesperado en sitemap.xml: {url_el.tag!r}")
        locs = [el for el in url_el if el.tag == loc_tag]
        if len(locs) != 1:
            raise ValueError(f"Cada <url> en sitemap.xml debe tener exactamente un <loc>, hay {len(locs)}")
        raw_url = (locs[0].text or "").strip()
        if not raw_url:
            raise ValueError("sitemap.xml contiene un <loc> vacío")
        if "?" in raw_url or "#" in raw_url or ";" in raw_url:
            raise ValueError(f"URL con query, params o fragmento en sitemap.xml: {raw_url!r}")
        parsed = urlparse(raw_url)
        if (parsed.scheme, parsed.netloc) != CANONICAL_ORIGIN or parsed.params:
            raise ValueError(f"URL fuera de origen canónico en sitemap.xml: {raw_url!r}")
        path = parsed.path or "/"
        if "//" in path or _has_dot_segments(path):
            raise ValueError(f"URL con ruta no canónica en sitemap.xml: {raw_url!r}")
        if path in seen:
            raise ValueError(f"URL duplicada en sitemap.xml: {raw_url!r}")
        seen.add(path)
        paths.append(path)
    if not paths:
        raise ValueError("sitemap.xml no contiene entradas <loc>")
    return paths


def _is_contained(candidate: Path, base_resolved: Path) -> bool:
    try:
        resolved = candidate.resolve()
    except OSError:
        return False
    return resolved.is_relative_to(base_resolved) and resolved.is_file()


def _resolve_target(root: Path, path_str: str) -> Path | None:
    if "//" in path_str or _has_dot_segments(path_str):
        return None
    root_resolved = root.resolve()
    if path_str == "/":
        candidate = root / "index.html"
        return candidate if _is_contained(candidate, root_resolved) else None
    if path_str == "/blog/":
        candidate = root / "blog/index.html"
        return candidate if _is_contained(candidate, root_resolved) else None
    if path_str.startswith("/blog/"):
        if not path_str.endswith("/"):
            return None
        parts = path_str.strip("/").split("/")
        if len(parts) != 2 or parts[0] != "blog" or not parts[1]:
            return None
        posts_dir = root / "_posts"
        if not posts_dir.is_dir():
            return None
        post_re = re.compile(rf"\d{{4}}-\d{{2}}-\d{{2}}-{re.escape(parts[1])}\.md")
        matches = sorted(p for p in posts_dir.iterdir() if post_re.fullmatch(p.name))
        if len(matches) != 1:
            return None
        return matches[0] if _is_contained(matches[0], root_resolved) else None

    rel = path_str.lstrip("/")
    candidates = [root / rel / "index.html"] if path_str.endswith("/") else [root / rel, root / f"{rel}.html"]
    for candidate in candidates:
        if _is_contained(candidate, root_resolved):
            return candidate
    return None


def _find_html_issues(html: str, *, is_layout: bool = False) -> list[str]:
    issues: list[str] = []
    cleaned = LIQUID_POSITIVE_GUARD_RE.sub("", html) if is_layout else html
    soup = BeautifulSoup(cleaned, "html.parser")
    for meta in soup.find_all("meta"):
        name = (meta.get("name") or "").strip().lower()
        content = (meta.get("content") or "").strip()
        if name in ROBOTS_META_NAMES and NOINDEX_RE.search(content):
            issues.append(f"meta {name} contiene noindex/none ({content!r})")
        http_equiv = (meta.get("http-equiv") or "").strip().lower()
        if http_equiv == "refresh":
            issues.append(f"meta http-equiv=refresh ({content!r})")
        elif http_equiv == "x-robots-tag" and NOINDEX_RE.search(content):
            issues.append(f"meta http-equiv=x-robots-tag contiene noindex/none ({content!r})")

    for script in soup.find_all("script"):
        if script.get("src"):
            continue
        code = _strip_js_comments(script.string or script.get_text() or "")
        if JS_REDIRECT_RE.search(code):
            issues.append("redirección JS vía location")
            break
    return issues


def _is_truthy_noindex(value: object) -> bool:
    # Semántica Liquid/Jekyll: solo nil (None) y false booleano son falsy.
    return value is not None and value is not False


def _flatten_strings(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [s for item in value for s in _flatten_strings(item)]
    if isinstance(value, dict):
        return [s for item in value.values() for s in _flatten_strings(item)]
    return []


def _inspect_document(
    text: str, *, require_frontmatter: bool = False, is_layout: bool = False
) -> tuple[list[str], str | None, list[str]]:
    issues: list[str] = []
    layout_name: str | None = None
    body = text.lstrip("\ufeff")
    match = FRONTMATTER_RE.match(body)
    if match:
        raw_fm = match.group(1) or ""
        try:
            fm = yaml.safe_load(raw_fm) or {}
        except yaml.YAMLError as exc:
            return [f"frontmatter YAML inválido: {exc}"], None, []
        if not isinstance(fm, dict):
            return ["frontmatter YAML no es un diccionario"], None, []
        robots = fm.get("robots")
        if any(NOINDEX_RE.search(v) for v in _flatten_strings(robots)):
            issues.append(f"frontmatter robots contiene noindex/none ({robots!r})")
        if _is_truthy_noindex(fm.get("noindex")):
            issues.append(f"frontmatter noindex activo ({fm['noindex']!r})")
        if fm.get("redirect_to"):
            issues.append(f"frontmatter redirect_to ({fm['redirect_to']!r})")
        if fm.get("published") is False:
            issues.append("frontmatter published=false")
        if fm.get("sitemap") is False:
            issues.append("frontmatter sitemap=false")
        if isinstance(fm.get("layout"), str) and fm["layout"].strip():
            layout_name = fm["layout"].strip()
        body = match.group(2)
    elif require_frontmatter:
        return ["post sin frontmatter YAML válido"], None, []

    issues.extend(_find_html_issues(body, is_layout=is_layout))
    includes = INCLUDE_RE.findall(body)
    return issues, layout_name, includes


def _assert_detectors_catch_regressions() -> None:
    """Autoverificación negativa: los detectores deben fallar ante noindex, redirecciones y rutas rotas."""
    long_noindex = "<html><head>" + (" " * 3000) + '<meta content="noindex, follow" name="ROBOTS"></head></html>'
    assert _find_html_issues(long_noindex)
    assert _find_html_issues('<meta name="robots" content="none">')
    assert _find_html_issues('<meta http-equiv="X-Robots-Tag" content="noindex">')
    assert _find_html_issues('<meta http-equiv="REFRESH" content="0; url=/servicios">')
    assert _find_html_issues('<script>const u = "https://theia.cl/servicios"; window.location.replace(u);</script>')
    assert _find_html_issues('<script>const p = s.replace(/\\//g, ""); window.location.replace("/" + p);</script>')
    assert _find_html_issues('<script>const x = 10 / 2; const s = "a/b//"; window.location.replace("/servicios");</script>')
    assert _find_html_issues('<script>const x = 10 / 2; const s = "a/b/*"; window.location.replace("/servicios"); const t = "*/";</script>')
    assert _find_html_issues('<script>document.location.href = "/servicios";</script>')
    assert _find_html_issues('<script>location.pathname = "/servicios";</script>')
    assert _find_html_issues('<script>window.location?.replace("/servicios");</script>')
    assert not _find_html_issues('<script>const r = a / b; // window.location.replace("/x")\nif (location.href === "/servicios") {}</script>')

    assert _inspect_document("\ufeff--- \n# ---\nnoindex: 1\nrobots:\n  googlebot: none\nredirect_to: /servicios\npublished: false\nsitemap: false\n--- \nHola\n")[0]
    for truthy_yaml in ('"false"', '"no"', '"0"', '""', "0", "[]", "[true]"):
        assert _inspect_document(f"---\nnoindex: {truthy_yaml}\n---\n<p>x</p>")[0], f"Liquid trata {truthy_yaml} como truthy"
    assert not _inspect_document("---\n---\n<p>ok</p>")[0]
    assert not _inspect_document("---\nnoindex: false # comentario\nredirect_to: # vacio\n---\nHola\n", require_frontmatter=True)[0]
    assert _inspect_document("---\n- solo-lista\n---\nHola\n")[0]
    assert _inspect_document("---\n: [\n---\nHola\n")[0]
    assert _inspect_document("sin frontmatter", require_frontmatter=True)[0]

    assert not _find_html_issues('{% if page.noindex %}<meta name="robots" content="noindex">{% endif %}', is_layout=True)
    assert _find_html_issues('{% if page.noindex %}a{% else %}<meta name="robots" content="noindex">{% endif %}', is_layout=True)
    issues_inc, _, incs = _inspect_document("{% include head-extra.html %}<meta name='robots' content='noindex'>", is_layout=True)
    assert issues_inc and incs == ["head-extra.html"]

    assert not _is_contained(ROOT / "_layouts" / "../index.html", (ROOT / "_layouts").resolve())
    assert not _is_contained(ROOT / "_includes" / "../precios.html", (ROOT / "_includes").resolve())
    for bad_path in (
        "/blog", "/blog/mito-no-code-para-pymes", "/blog/extra/mito-no-code-para-pymes/",
        "/blog/para-pymes/", "//precios.html", "/foo/../precios.html", "/./precios.html", "/../README.md",
    ):
        assert _resolve_target(ROOT, bad_path) is None, f"Debió rechazar ruta inválida: {bad_path}"
    for bad_xml in (
        "<not-xml",
        "<root></root>",
        f'<urlset xmlns="{SITEMAP_URI}"></urlset>',
        f'<urlset xmlns="{SITEMAP_URI}"><url><loc>  </loc></url></urlset>',
        f'<urlset xmlns="{SITEMAP_URI}"><url><loc xmlns="">https://theia.cl/</loc></url></urlset>',
        f'<urlset xmlns="{SITEMAP_URI}"><url><loc>http://localhost/</loc></url></urlset>',
        f'<urlset xmlns="{SITEMAP_URI}"><url><loc>https://theia.cl/precios.html?</loc></url></urlset>',
        f'<urlset xmlns="{SITEMAP_URI}"><url><loc>https://theia.cl/precios.html;foo=bar</loc></url></urlset>',
        f'<urlset xmlns="{SITEMAP_URI}"><url><loc>https://theia.cl/foo/../precios.html</loc></url></urlset>',
        f'<urlset xmlns="{SITEMAP_URI}"><url><loc>https://theia.cl//precios</loc></url></urlset>',
        f'<urlset xmlns="{SITEMAP_URI}"><url><loc>https://theia.cl/</loc></url><url><loc>https://theia.cl/</loc></url></urlset>',
    ):
        try:
            _raw_sitemap_paths(bad_xml)
        except (ValueError, ET.ParseError):
            pass
        else:
            raise AssertionError(f"Debió rechazar sitemap inválido: {bad_xml}")


def test_sitemap_urls_and_home_are_indexable_and_not_redirects():
    """Ninguna URL de sitemap.xml ni la home puede tener noindex ni redirigir."""
    _assert_detectors_catch_regressions()

    raw_paths = _raw_sitemap_paths((ROOT / "sitemap.xml").read_text(encoding="utf-8-sig"))
    assert "/" in raw_paths, "sitemap.xml debe incluir la home (/)"

    # Evita que sitemap_helper.py omita en silencio alguna URL declarada en sitemap.xml
    filtered_paths = sitemap_paths(include_blog_posts=True)
    omitted = [p for p in raw_paths if p not in filtered_paths]
    assert not omitted, f"sitemap_helper.py omitió URLs de sitemap.xml: {omitted}"

    violations: list[str] = []
    layouts_to_check: set[str] = set()
    includes_to_check: set[str] = set()
    for path_str in dict.fromkeys(["/", *raw_paths]):
        target = _resolve_target(ROOT, path_str)
        if target is None:
            violations.append(f"{path_str}: archivo destino no encontrado en disco")
            continue
        text = target.read_text(encoding="utf-8-sig")
        issues, layout_name, includes = _inspect_document(text, require_frontmatter=(target.suffix == ".md"))
        if layout_name:
            layouts_to_check.add(layout_name)
        includes_to_check.update(includes)
        for issue in issues:
            violations.append(f"{path_str} ({target.relative_to(ROOT)}): {issue}")

    layouts_root = (ROOT / "_layouts").resolve()
    visited_layouts: set[str] = set()
    while layouts_to_check - visited_layouts:
        layout_name = sorted(layouts_to_check - visited_layouts)[0]
        visited_layouts.add(layout_name)
        layout_path = ROOT / "_layouts" / f"{layout_name}.html"
        if not _is_contained(layout_path, layouts_root):
            violations.append(f"_layouts/{layout_name}.html: layout no encontrado o fuera de _layouts")
            continue
        issues, parent_layout, includes = _inspect_document(
            layout_path.read_text(encoding="utf-8-sig"), is_layout=True
        )
        if parent_layout:
            layouts_to_check.add(parent_layout)
        includes_to_check.update(includes)
        for issue in issues:
            violations.append(f"_layouts/{layout_name}.html: {issue}")

    includes_root = (ROOT / "_includes").resolve()
    visited_includes: set[str] = set()
    while includes_to_check - visited_includes:
        inc_name = sorted(includes_to_check - visited_includes)[0]
        visited_includes.add(inc_name)
        inc_path = ROOT / "_includes" / inc_name
        if not _is_contained(inc_path, includes_root):
            violations.append(f"_includes/{inc_name}: include no encontrado o fuera de _includes")
            continue
        issues, _, nested = _inspect_document(inc_path.read_text(encoding="utf-8-sig"), is_layout=True)
        includes_to_check.update(nested)
        for issue in issues:
            violations.append(f"_includes/{inc_name}: {issue}")

    assert not violations, "URLs públicas con noindex o redirección:\n- " + "\n- ".join(violations)
