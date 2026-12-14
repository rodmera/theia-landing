#!/usr/bin/env python3
"""Sincroniza navbar, footer, capa CSS unificada y atributos v3 en las 35 páginas de theia.cl.

Una sola fuente de verdad:
- _includes/nav-minimal.html
- _includes/footer-minimal.html
- tokens-minimal.css, site-nav.css, site-footer.css, paper-theme.css

Idempotente: volver a ejecutarlo no produce diff.
"""
from __future__ import annotations

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAV_HTML = (ROOT / "_includes/nav-minimal.html").read_text(encoding="utf-8").strip()
FOOTER_HTML = (ROOT / "_includes/footer-minimal.html").read_text(encoding="utf-8").strip()

ACTIVE_PAGE_NAMES = [
    "index.html",
    "servicios.html",
    "precios.html",
    "orquestacion.html",
    "casos.html",
    "nosotros.html",
    "auditoria-contactabilidad.html",
    "inmobiliaria.html",
    "confianza.html",
    "terminos.html",
    "privacidad.html",
    "agendar/index.html",
    "blog/index.html",
    "_layouts/post.html",
]
TARGET_PAGES = [ROOT / p for p in ACTIVE_PAGE_NAMES if (ROOT / p).exists()]

SHARED_LINKS = [
    '<link rel="stylesheet" href="/tokens-minimal.css" />',
    '<link rel="stylesheet" href="/site-nav.css" />',
    '<link rel="stylesheet" href="/site-footer.css" />',
]
PAPER_LINK = '<link rel="stylesheet" href="/paper-theme.css" />'
LAYOUT_LINK = '<link rel="stylesheet" href="/site-layout.css" />'
SHELL_V2_LINK = '<link rel="stylesheet" href="/site-shell-v2.css" />'
HOME_V2_LINKS = [
    '<link rel="stylesheet" href="/home-minimal.css" />',
    '<link rel="stylesheet" href="/home-v2-sections.css" />',
    '<link rel="stylesheet" href="/home-v2-footer.css" />',
]

PAGE_V2_LINK = '<link rel="stylesheet" href="/pages-v2.css" />'
PAGE_V2_NAMES = {
    "servicios.html",
    "precios.html",
    "nosotros.html",
    "confianza.html",
    "auditoria-contactabilidad.html",
    "orquestacion.html",
    "casos.html",
    "inmobiliaria.html",
    "agendar/index.html",
}

SHARED_LINK_RX = re.compile(
    r'[ \t]*<link\b[^>]*href="/?(?:tokens-minimal|site-nav|site-footer|paper-nav|paper-theme|site-layout|site-shell-v2|pages-v2)\.css"[^>]*/?>[ \t]*\r?\n?',
    re.IGNORECASE,
)
HOME_V2_LINK_RX = re.compile(
    r'[ \t]*<link\b[^>]*href="/?(?:home-minimal|home-v2-sections|home-v2-footer)\.css"[^>]*/?>[ \t]*\r?\n?',
    re.IGNORECASE,
)


def _nav_for_page(page: pathlib.Path) -> str:
    rel = page.relative_to(ROOT).as_posix()
    nav = NAV_HTML
    route_map = {
        "servicios.html": "/servicios",
        "precios.html": "/precios",
        "nosotros.html": "/nosotros",
        "blog/index.html": "/blog/",
    }
    active = route_map.get(rel)
    if active:
        nav = nav.replace(
            f'href="{active}" class="site-nav__link"',
            f'href="{active}" class="site-nav__link" aria-current="page"',
            1,
        )
    return nav


def _sync_head(html: str, page: pathlib.Path) -> str:
    m_head = re.search(r"(<head\b[^>]*>)(.*?)(</head>)", html, re.DOTALL | re.IGNORECASE)
    if not m_head:
        return html
    head_open, head_inner, head_close = m_head.group(1), m_head.group(2), m_head.group(3)
    # Limpiar links duplicados de hojas compartidas y re-inyectarlas en orden canónico
    cleaned = SHARED_LINK_RX.sub("", head_inner)
    is_home = page.name == "index.html" and page.parent == ROOT
    if is_home:
        cleaned = HOME_V2_LINK_RX.sub("", cleaned)
    if "cc-init.js" not in cleaned:
        cleaned = '  <script src="/cc-init.js"></script>\n' + cleaned.lstrip("\n")
    # Insertar tokens-minimal, site-nav y site-footer antes del primer <style> o antes de </head>
    base_block = "  " + "\n  ".join(SHARED_LINKS) + "\n"
    m_style = re.search(r"[ \t]*<style\b", cleaned, re.IGNORECASE)
    if m_style:
        before = cleaned[:m_style.start()].rstrip() + "\n"
        cleaned = before + base_block + cleaned[m_style.start():]
    else:
        cleaned = cleaned.rstrip() + "\n" + base_block
    # paper-theme.css, site-layout.css y site-shell-v2.css al final de <head> (home-v2/pages-v2 CSS al final)
    tail = [PAPER_LINK, LAYOUT_LINK, SHELL_V2_LINK]
    if is_home:
        tail.extend(HOME_V2_LINKS)
    elif page.relative_to(ROOT).as_posix() in PAGE_V2_NAMES:
        tail.append(PAGE_V2_LINK)
    cleaned = cleaned.rstrip() + "\n  " + "\n  ".join(tail) + "\n"
    return html[:m_head.start()] + head_open + cleaned + head_close + html[m_head.end():]


def _sync_body_tag(html: str) -> str:
    def _repl(m: re.Match) -> str:
        attrs = m.group(1) or ""
        if "theme-paper" not in attrs:
            if re.search(r'class="([^"]*)"', attrs):
                attrs = re.sub(r'class="([^"]*)"', r'class="\1 theme-paper"', attrs, count=1)
            else:
                attrs = attrs + ' class="theme-paper"'
        if 'data-no-wa-float=' not in attrs:
            attrs += ' data-no-wa-float="1"'
        if 'data-minimal-widget=' not in attrs:
            attrs += ' data-minimal-widget="1"'
        return f"<body{attrs}>"
    return re.sub(r"<body([^>]*)>", _repl, html, count=1, flags=re.IGNORECASE)


def _sync_nav(html: str, page: pathlib.Path) -> str:
    nav_block = _nav_for_page(page)
    skip_tag = '<a href="#main-content" class="skip-link">Saltar al contenido</a>'
    # Eliminar todos los skip-link existentes para dejar exactamente uno antes de <nav>
    html = re.sub(
        r'\s*<a\b[^>]*class="[^"]*\bskip-link\b[^"]*"[^>]*>.*?</a>',
        "",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    # Reemplazar el primer <nav ...>...</nav> del encabezado si existe
    m_nav = re.search(r"<nav\b[^>]*>.*?</nav>", html, re.DOTALL | re.IGNORECASE)
    if m_nav and m_nav.start() < (html.lower().find("<main") if "<main" in html.lower() else len(html)):
        before = html[:m_nav.start()].rstrip()
        return before + "\n  " + skip_tag + "\n\n  " + nav_block + html[m_nav.end():]
    m_body = re.search(r"<body[^>]*>", html, re.IGNORECASE)
    if m_body:
        return html[:m_body.end()] + "\n  " + skip_tag + "\n\n  " + nav_block + "\n" + html[m_body.end():]
    return html


def _sync_footer(html: str) -> str:
    m_foot = re.search(r"<footer\b[^>]*>.*?</footer>", html, re.DOTALL | re.IGNORECASE)
    if m_foot:
        return html[:m_foot.start()] + FOOTER_HTML + html[m_foot.end():]
    # Inyectar antes de los scripts finales o de </body>
    m_main_end = re.search(r"</main>", html, re.IGNORECASE)
    if m_main_end:
        return html[:m_main_end.end()] + "\n\n" + FOOTER_HTML + html[m_main_end.end():]
    m_body_end = re.search(r"</body>", html, re.IGNORECASE)
    if m_body_end:
        return html[:m_body_end.start()] + "\n" + FOOTER_HTML + "\n" + html[m_body_end.start():]
    return html


def _cleanup_legacy_widgets_and_scripts(html: str) -> str:
    # Eliminar botón flotante WhatsApp inline (en v3 se usa 1 solo widget flotante: WebChat)
    html = re.sub(
        r'\s*<a\b[^>]*id=["\']theia-wa-float["\'][^>]*>.*?</a>',
        "",
        html,
        flags=re.DOTALL | re.IGNORECASE,
    )
    # Asegurar site-nav.js presente antes de </body>
    if "site-nav.js" not in html:
        html = re.sub(r"</body>", '  <script src="/site-nav.js"></script>\n</body>', html, count=1, flags=re.IGNORECASE)
    # Quitar emojis crudos en data-welcome del WebChat
    html = re.sub(r'data-welcome="[^"]*👋[^"]*"', 'data-welcome="Hola, ¿en qué te ayudamos hoy?"', html)
    # Reemplazar logo.png blanco en body (fuera de JSON-LD/meta/link) si aparece en marcas sobre papel
    return html


def _fix_hardcoded_white_text_in_style(html: str) -> str:
    """Limpia en `<style>` inline:
    1) `color: #ffffff` / `#fff` sobre fondo claro -> `var(--text)`
    2) `radial-gradient(...)` y glows índigo (`79, 70, 229`, `#4f46e5`, `#6366f1`) -> fondo plano.
    """
    def _clean_style(m: re.Match) -> str:
        s_open, css, s_close = m.group(1), m.group(2), m.group(3)
        out_lines = []
        for line in css.splitlines():
            low = line.lower()
            if "radial-gradient" in low or re.search(r"79\s*,\s*70\s*,\s*229|4f46e5|6366f1", low):
                if re.search(r"background(?:-image)?\s*:", low):
                    line = re.sub(
                        r"background(?:-image)?\s*:[^;]+;",
                        "background: var(--paper);",
                        line,
                        flags=re.IGNORECASE,
                    )
                else:
                    line = re.sub(r"rgba\(\s*79\s*,\s*70\s*,\s*229[^)]*\)", "rgba(15, 23, 42, 0.08)", line, flags=re.I)
                    line = re.sub(r"#(?:4f46e5|6366f1)", "#0f172a", line, flags=re.I)
            if re.search(r"\bcolor\s*:\s*(?:#fff\b|#ffffff\b|white\b)", low):
                if not any(bg in low for bg in ("background", "#0f172a", "#0a66c2", "#15803d", "#25d366", "green")):
                    line = re.sub(
                        r"\bcolor\s*:\s*(?:#fff\b|#ffffff\b|white\b)(\s*!important)?",
                        "color: var(--text)",
                        line,
                        flags=re.IGNORECASE,
                    )
            out_lines.append(line)
        return s_open + "\n".join(out_lines) + s_close
    return re.sub(r"(<style\b[^>]*>)(.*?)(</style>)", _clean_style, html, flags=re.DOTALL | re.IGNORECASE)


def _normalize_hero_primary_cta(html: str, page: pathlib.Path) -> str:
    """En facil.html, el CTA principal del hero no debe usar btn-whatsapp (verde)."""
    if page.name == "facil.html":
        def _fix_hero(m: re.Match) -> str:
            block = m.group(0)
            return re.sub(r'\bbtn-whatsapp\b', 'btn-gold', block, count=1)
        html = re.sub(
            r'<(?:section|header)\b[^>]*class="[^"]*hero[^"]*"[^>]*>.*?</(?:section|header)>',
            _fix_hero,
            html,
            count=1,
            flags=re.DOTALL | re.IGNORECASE,
        )
    return html


def sync_all() -> list[str]:
    updated = []
    for page in TARGET_PAGES:
        orig = page.read_text(encoding="utf-8")
        html = _sync_head(orig, page)
        html = _sync_body_tag(html)
        html = _sync_nav(html, page)
        html = _sync_footer(html)
        html = _cleanup_legacy_widgets_and_scripts(html)
        html = _fix_hardcoded_white_text_in_style(html)
        html = _normalize_hero_primary_cta(html, page)
        if html != orig:
            page.write_text(html, encoding="utf-8")
            updated.append(page.relative_to(ROOT).as_posix())
    return updated


if __name__ == "__main__":
    changed = sync_all()
    print(f"sync-layout: {len(TARGET_PAGES)} páginas revisadas, {len(changed)} actualizadas.")
    for c in changed:
        print("  -", c)
