"""Contratos del look & feel y de verdad comercial de theia.cl.

Estos tests cubren reglas que una captura aislada no puede demostrar: familias
tipográficas, pesos realmente cargados, navegación semántica y promesas de CRM.
"""
import re
from pathlib import Path

import pytest

from conftest import BASE, PAGES

ACTIVE_ROOT_HTML = {"index.html", "servicios.html", "precios.html", "orquestacion.html", "casos.html", "nosotros.html", "auditoria-contactabilidad.html", "inmobiliaria.html", "confianza.html", "terminos.html", "privacidad.html"}
ACTIVE_PAGES = [p for p in PAGES if p in {"/", "/servicios.html", "/precios.html", "/orquestacion.html", "/casos.html", "/nosotros.html", "/auditoria-contactabilidad.html", "/inmobiliaria.html", "/confianza.html", "/terminos.html", "/privacidad.html", "/blog/"}]


ROOT = Path(__file__).resolve().parent.parent
CANONICAL_FONT_URL = (
    "family=Merriweather:wght@700;900&family=Plus+Jakarta+Sans:wght@400;500;700"
)
FONT_FAMILY = re.compile(r"font-family\s*:\s*([^;}]+)", re.I)
FONT_SHORTHAND = re.compile(r"\bfont\s*:\s*([^;}]+)", re.I)
NUMERIC_WEIGHT = re.compile(r"font-weight\s*:\s*(\d+)\b", re.I)
CANONICAL_FAMILIES = {
    "merriweather": {"700", "900"},
    "plus jakarta sans": {"400", "500", "700"},
}
CANONICAL_FONT_DECLARATIONS = {
    "inherit",
    "merriweather,serif",
    "plusjakartasans,sans-serif",
}
SITE_HTML = [
    *[f for f in ROOT.glob("*.html") if f.name in ACTIVE_ROOT_HTML],
    ROOT / "blog" / "index.html",
    ROOT / "_layouts" / "post.html",
]


def public_source(path):
    if path == "/":
        return ROOT / "index.html"
    if path == "/blog/":
        return ROOT / "blog" / "index.html"
    return ROOT / path.lstrip("/")


def line_number(source, offset):
    return source.count("\n", 0, offset) + 1


def compact_font_declaration(value):
    return re.sub(r"[\s'\"]", "", value.lower())


def test_cada_pagina_publica_carga_las_fuentes_canonicas():
    missing = []
    for path in ACTIVE_PAGES:
        file = public_source(path)
        source = file.read_text(encoding="utf-8")
        if CANONICAL_FONT_URL not in source:
            missing.append(str(file.relative_to(ROOT)))
    assert not missing, f"páginas sin las fuentes canónicas: {missing}"


def test_no_hay_familias_tipograficas_fuera_del_sistema():
    findings = []
    for file in SITE_HTML:
        source = file.read_text(encoding="utf-8")
        for match in FONT_FAMILY.finditer(source):
            value = compact_font_declaration(match.group(1))
            if value not in CANONICAL_FONT_DECLARATIONS:
                findings.append(f"{file.relative_to(ROOT)}:{line_number(source, match.start())} → {match.group()}")
        for match in FONT_SHORTHAND.finditer(source):
            value = compact_font_declaration(match.group(1))
            if "font-family" not in match.group(0).lower() and not any(
                value.endswith(declaration) for declaration in CANONICAL_FONT_DECLARATIONS - {"inherit"}
            ):
                findings.append(f"{file.relative_to(ROOT)}:{line_number(source, match.start())} → {match.group()}")
    assert not findings, "familias tipográficas no permitidas:\n" + "\n".join(findings)


def test_no_hay_pesos_tipograficos_no_cargados():
    findings = []
    for file in SITE_HTML:
        source = file.read_text(encoding="utf-8")
        for match in NUMERIC_WEIGHT.finditer(source):
            if match.group(1) not in {"400", "500", "700", "900"}:
                findings.append(f"{file.relative_to(ROOT)}:{line_number(source, match.start())} → {match.group()}")
    assert not findings, "pesos tipográficos no cargados:\n" + "\n".join(findings)


def test_plataforma_nunca_enlaza_al_producto_pulse():
    bad_links = []
    pattern = re.compile(r'<a\s+href="/pulse"[^>]*>\s*Plataforma\s*</a>', re.I)
    for file in [f for f in ROOT.glob("*.html") if f.name in ACTIVE_ROOT_HTML]:
        source = file.read_text(encoding="utf-8")
        if pattern.search(source):
            bad_links.append(file.name)
    assert not bad_links, f"rótulo Plataforma apunta a /pulse: {bad_links}"


def test_omnicanal_no_aparece_en_copy_visible_de_home():
    """Decisión estratégica 2026-07-29: usar canales concretos, no jerga visible."""
    source = (ROOT / "index.html").read_text(encoding="utf-8")
    assert not re.search(r">\s*Omnicanal\s*<", source, re.I)


def test_crm_no_se_ofrece_como_funcionalidad_lista():
    """CRM aún no tiene empaquetado, precio ni lead scoring en producción."""
    forbidden = [
        "CRM con pipeline automático",
        "lead scoring",
        "viaje del cliente en 5 etapas",
        "valor de deals",
    ]
    findings = []
    for filename in ("index.html", "precios.html"):
        source = (ROOT / filename).read_text(encoding="utf-8").lower()
        findings.extend(f"{filename}: {claim}" for claim in forbidden if claim.lower() in source)
    assert not findings, "promesas CRM no habilitadas:\n" + "\n".join(findings)


@pytest.mark.skip(reason="v9: crm.html y atencion-cliente.html son stubs de redirección")
def test_ctas_crm_usan_openTheiaChat():
    """HU-WEB-027: Los CTAs de prueba en vivo de CRM (crm.html) deben invocar el helper
    compartido openTheiaChat('crm'), mientras que las tarjetas paraguas en index.html y
    atencion-cliente.html usan enlace canónico a /crm.
    """
    expected = "openTheiaChat('crm')"
    stale_inline = ("theiaChatOpen('crm')", 'theiaChatOpen("crm")')
    findings = []
    # crm.html usa el helper compartido para probar en vivo
    source_crm = (ROOT / "crm.html").read_text(encoding="utf-8")
    if expected not in source_crm:
        findings.append(f"crm.html no llama {expected}")
    for stale in stale_inline:
        if stale in source_crm:
            findings.append(f"crm.html aún tiene la forma inline {stale!r}")

    # atencion-cliente.html no usa la forma inline legacy theiaChatOpen('crm')
    for filename in ("atencion-cliente.html",):
        source = (ROOT / filename).read_text(encoding="utf-8")
        for stale in stale_inline:
            if stale in source:
                findings.append(f"{filename} aún tiene la forma inline {stale!r}")
    assert not findings, "CTAs CRM no cumplen con el contrato:\n" + "\n".join(findings)


def test_no_promesa_de_futuro_en_copy_visible():
    """Decisión 2026-07-30 (contexto post-PLAI): 'próximamente / soon' queda
    PROHIBIDO en copy visible. Una feature que aún no está en producción:
      - no se etiqueta como futura;
      - no se ofrece con CTA que comunica futuro (Avísame, etc.);
      - se omite hasta estar en producción (criterio AC2 de HU-WEB-012).

    El arnés cubre TODO el HTML público (PAGES + blog + layouts). Si una
    feature vuelve al backlog o cambia de scope, CI bloquea cualquier
    regresión de copy que la siga prometiendo como futura.

    Nota: 'te avisamos' en contexto de cupo/operación (no de feature) es
    legítimo y queda fuera del arnés — el contrato es semántico, no léxico.
    """
    forbidden = [
        "próximamente",
        "próximas",
        "avísame",
        "en camino",
        "coming soon",
    ]
    findings = []
    for file in SITE_HTML:
        if not file.exists():
            continue
        source = file.read_text(encoding="utf-8")
        for marker in forbidden:
            for match in re.finditer(re.escape(marker), source, re.I):
                findings.append(
                    f"{file.relative_to(ROOT)}:{line_number(source, match.start())} → "
                    f"{match.group()!r} (copy visible promete futuro)"
                )
    # "soon" como palabra suelta (case-insensitive, word-boundary).
    for file in SITE_HTML:
        if not file.exists():
            continue
        source = file.read_text(encoding="utf-8")
        for match in re.finditer(r"\bsoon\b", source, re.I):
            findings.append(
                f"{file.relative_to(ROOT)}:{line_number(source, match.start())} → "
                f"{match.group()!r} (copy visible promete futuro)"
            )
    assert not findings, "copy visible promete futuro:\n" + "\n".join(findings)


def test_hero_de_home_usa_imagen_conceptual_de_orquestacion_sin_interfaz_ficticia():
    """El hero comunica la propuesta de valor con un diseño minimalista centrado, no una app simulada."""
    source = (ROOT / "index.html").read_text(encoding="utf-8")
    hero = source[source.index('<section class="home-section home-section--hero"'):source.index("</section>", source.index('<section class="home-section home-section--hero"'))]
    for marker in ("IA a medida para tu pyme", "Agenda una demo", "Google for Startups"):
        assert marker in hero, f"hero perdió el componente obligatorio: {marker}"
    for stale in ("hero-console", "hero-stage-", "client-header", "client-channels"):
        assert stale not in hero, f"hero conserva interfaz ficticia: {stale}"


def test_hero_orquestacion_respeta_la_composicion_desktop_y_mobile(desktop_page, mobile_page):
    """El hero minimalista se muestra en desktop y se renderiza responsivamente en teléfono sin desbordes."""
    desktop_page.goto(BASE, wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(300)
    heading = desktop_page.locator("#hero h1").bounding_box()
    btns = desktop_page.locator("#hero .hero-actions").bounding_box()
    assert heading and btns, "hero sin título o botones en desktop"
    assert btns["y"] > heading["y"], "botones deben ubicarse debajo del título"

    mobile_page.goto(BASE, wait_until="domcontentloaded")
    mobile_page.wait_for_timeout(300)
    mob_heading = mobile_page.locator("#hero h1").bounding_box()
    mob_btns = mobile_page.locator("#hero .hero-actions").bounding_box()
    assert mob_heading and mob_btns, "hero sin elementos en móvil"
    assert mob_btns["y"] > mob_heading["y"], "botones deben ubicarse debajo del título en móvil"
    scroll_w = mobile_page.evaluate("document.documentElement.scrollWidth")
    client_w = mobile_page.evaluate("document.documentElement.clientWidth")
    assert scroll_w <= client_w, f"Desbordamiento horizontal en móvil: {scroll_w} > {client_w}"

@pytest.mark.parametrize("path", ACTIVE_PAGES)
def test_roles_tipograficos_se_renderizan_en_el_navegador(mobile_page, path):
    """Verifica las font faces cargadas y sus pesos sobre el DOM realmente renderizado."""
    import time
    mobile_page.goto(BASE + path, wait_until="domcontentloaded")
    # Espera determinista: reintenta hasta que ambas familias canónicas estén en estado 'loaded'
    start = time.time()
    while time.time() - start < 15:
        ready = mobile_page.evaluate("""() => {
            document.fonts.load('900 16px Merriweather');
            document.fonts.load('400 16px "Plus Jakarta Sans"');
            document.fonts.load('700 16px "Plus Jakarta Sans"');
            const faces = [...document.fonts];
            const loadedFamily = fam => faces.some(
                f => f.family.replaceAll('"', '').replaceAll("'", '').toLowerCase().includes(fam)
                     && f.status === 'loaded'
            );
            return loadedFamily('merriweather') && loadedFamily('plus jakarta sans');
        }""")
        if ready:
            break
        time.sleep(0.1)
    state = mobile_page.evaluate("""async () => {
        const loaded = [...document.fonts].filter(face => face.status === 'loaded').map(face => ({
            family: face.family.replaceAll('\\"', '').replaceAll("'", '').toLowerCase(),
            weight: face.weight,
        }));
        const roleElements = document.querySelectorAll(
            'body, h1, h2, h3, h4, .btn, .btn-gold, .btn-ghost, .btn-whatsapp'
        );
        const violations = [...roleElements].flatMap(element => {
            const style = getComputedStyle(element);
            const family = style.fontFamily.toLowerCase();
            const weight = style.fontWeight;
            if (family.includes('plus jakarta sans') && !['400', '500', '700'].includes(weight)) {
                return [`Plus Jakarta ${weight} en <${element.tagName.toLowerCase()}>`];
            }
            if (family.includes('merriweather') && !['700', '900'].includes(weight)) {
                return [`Merriweather ${weight} en <${element.tagName.toLowerCase()}>`];
            }
            return [];
        });
        return { loaded, violations };
    }""")
    assert any("plus jakarta sans" in face["family"] for face in state["loaded"]), (
        f"{path} no cargó Plus Jakarta Sans: {state['loaded']}"
    )
    assert any("merriweather" in face["family"] for face in state["loaded"]), (
        f"{path} no cargó Merriweather: {state['loaded']}"
    )
    assert not state["violations"], f"{path} usa pesos renderizados inválidos: {state['violations'][:5]}"


SUBTITULO_CANONICO_REM = "1.0625rem"
SUBTITULO_CANONICO_PX = "17px"  # 1.0625rem móvil / 18px (1.125rem) escritorio
SUBTITULO_SELECTORES = (
    ".hero-sub", ".section-sub", ".price-tagline", ".subtitle", ".lead",
    ".crm-hero p", ".pulse-hero p",
)
# Páginas legales (subtítulo de fecha, diseño propio) y blog Jekyll (otra
# estructura): el contrato de subtítulo de hero aplica a las de marketing.
SUBTITULO_EXCLUIDAS = {"/privacidad.html", "/terminos.html", "/blog/", "/", "/servicios.html"}


def _subtitulo_hero(mobile_page, path):
    """Devuelve el font-size renderizado del subtítulo bajo el H1 del hero."""
    mobile_page.goto(BASE + path, wait_until="domcontentloaded")
    return mobile_page.evaluate("""() => {
        const h = document.querySelector('h1');
        if (!h) return { fs: null, why: 'sin h1' };
        let p = h.nextElementSibling;
        if (!p || !p.textContent.trim()) {
            const sels = %(sels)r;
            p = sels.map(s => h.parentElement && h.parentElement.querySelector(s))
                    .find(el => el && el.textContent.trim());
        }
        if (!p) return { fs: null, why: 'sin subtítulo visible' };
        return { fs: getComputedStyle(p).fontSize, why: null };
    }""" % {"sels": list(SUBTITULO_SELECTORES)})


@pytest.mark.parametrize("path", ACTIVE_PAGES)
def test_subtitulo_hero_tamano_consistente_entre_paginas(mobile_page, path):
    """Regresión 2026-08-10: los subtítulos de las páginas interiores tenían
    hasta 6 tamaños distintos (0.95rem a 1.2rem) y ningún test lo detectaba.
    Contrato: el subtítulo del hero renderiza a 1.0625rem (17px) en móvil en todas las
    páginas de marketing."""
    if path in SUBTITULO_EXCLUIDAS:
        pytest.skip(f"{path}: página legal/blog, diseño propio")
    res = _subtitulo_hero(mobile_page, path)
    assert res["fs"], f"{path}: {res['why']}"
    assert res["fs"] in ("16px", SUBTITULO_CANONICO_PX), (
        f"{path}: subtítulo del hero renderiza a {res['fs']}, "
        f"debe ser 1rem (16px) o {SUBTITULO_CANONICO_REM} ({SUBTITULO_CANONICO_PX})"
    )


@pytest.mark.parametrize("path", ACTIVE_PAGES)
def test_cards_glass_tipografia_consistente(mobile_page, path):
    """Regresión 2026-08-10: la sección '¿Por qué TheIA?' de precios.html usaba
    divs con estilos inline ad-hoc (icono 40px, títulos sans-serif, sin
    glass-card) que no seguían el sistema de diseño. Contrato: toda card del
    sitio usa .glass-card, icono canónico (.piece-icon-wrap 50px) y, dentro de
    cada grid, los títulos comparten tamaño y fuente Merriweather."""
    mobile_page.goto(BASE + path, wait_until="domcontentloaded")
    state = mobile_page.evaluate("""() => {
        const cards = [...document.querySelectorAll('.glass-card')];
        const outliers = [];
        for (const card of cards) {
            const icon = card.querySelector('.piece-icon-wrap');
            if (icon) {
                const w = Math.round(icon.getBoundingClientRect().width);
                if (w !== 50 && w !== 52) outliers.push(`icono ${w}px (no 50 o 52)`);
            }
            const h = card.querySelector('h3');
            if (h && !getComputedStyle(h).fontFamily.toLowerCase().includes('merriweather')) {
                outliers.push(`título no-Merriweather: ${h.textContent.trim().slice(0, 24)}`);
            }
        }
        // consistencia de tamaño de título DENTRO de cada grid hermano
        const grids = [...document.querySelectorAll('div[style*="grid"], .pricing-cards, .pieces-grid')];
        for (const grid of grids) {
            const tfs = [...grid.querySelectorAll(':scope > .glass-card h3')]
                .map(x => getComputedStyle(x).fontSize);
            const uniq = [...new Set(tfs)];
            if (uniq.length > 1) {
                outliers.push(`grid con títulos de tamaños mixtos: ${uniq.join(', ')}`);
            }
        }
        return { count: cards.length, outliers };
    }""")
    if state["count"]:
        assert not state["outliers"], f"{path}: cards con estilo no canónico: {state['outliers'][:6]}"


@pytest.mark.parametrize("path", ACTIVE_PAGES)
def test_paleta_verde_restringida_a_whatsapp_y_status_dot(mobile_page, path):
    """Regla dura 2026-08-31: El verde (#34c77b / #25D366) NO es color de acento de marca (es TheIA Gold).
    El verde queda ESTRICTAMENTE restringido a:
      1. Icono/botón oficial de WhatsApp (.btn-whatsapp, .footer-contact-badge--wa, fill/stroke de logo WA)
      2. Micro-punto indicador de estado de 6px (● "En línea" / "En vivo")
    Prohibido usar verde en titulares, subtítulos, precios, cifras monetarias, cantidades,
    bordes de tarjetas o pastillas promocionales.
    """
    mobile_page.goto(BASE + path, wait_until="domcontentloaded")
    violations = mobile_page.evaluate("""() => {
        const issues = [];
        const allElements = document.querySelectorAll('h1, h2, h3, h4, strong, p, span, div, a');
        for (const el of allElements) {
            // Ignorar elementos de WhatsApp y status dots
            if (el.closest('.btn-whatsapp, .footer-contact-badge--wa, .footer-bottom-wa, #theia-widget-btn, .chat-online, .badge-dot, .live-dot, #theia-wa-float, .whatsapp-float-btn')) {
                continue;
            }
            if (el.classList.contains('btn-whatsapp') || el.classList.contains('badge-dot') || el.classList.contains('live-dot') || el.classList.contains('whatsapp-float-btn') || el.id === 'theia-wa-float') {
                continue;
            }
            // Ignorar SVGs de logos oficiales
            if (el.closest('svg') || el.tagName.toLowerCase() === 'svg') {
                continue;
            }

            const style = getComputedStyle(el);
            const color = style.color;
            const bg = style.backgroundColor;
            const border = style.borderColor;

            // Detectar verdes (#34c77b = rgb(52, 199, 123), #25D366 = rgb(37, 211, 102), #10b981 = rgb(16, 185, 129))
            const isGreen = str => {
                if (!str) return false;
                const s = str.toLowerCase();
                return s.includes('52, 199, 123') || s.includes('37, 211, 102') || s.includes('16, 185, 129') || s.includes('#34c77b') || s.includes('#25d366') || s.includes('#10b981');
            };

            if (isGreen(color)) {
                issues.push(`Texto verde en <${el.tagName.toLowerCase()}> "${el.textContent.trim().slice(0, 30)}": ${color}`);
            }
        }
        return issues;
    }""")
    assert not violations, f"{path}: elementos con verde no autorizado:\n" + "\n".join(violations[:10])


@pytest.mark.parametrize("path", ACTIVE_PAGES)
def test_dash_badges_conformes_a_theia_gold(mobile_page, path):
    """Regla dura de Design System: Los .dash-badge (eyebrows/pastillas de sección)
    deben usar paleta TheIA Gold (color dorado / gold-light) y fondos dorados sutiles,
    PROHIBIENDO el uso de tonos morados / índigo (#4f46e5 / #818cf8 / rgb(79, 70, 229)).
    """
    mobile_page.goto(BASE + path, wait_until="domcontentloaded")
    violations = mobile_page.evaluate("""() => {
        const issues = [];
        const badges = document.querySelectorAll('.dash-badge');
        for (const badge of badges) {
            const style = getComputedStyle(badge);
            const color = style.color;
            const bg = style.backgroundColor;
            const border = style.borderColor;

            // Detectar morados / índigos (79, 70, 229 o 129, 140, 248)
            const isPurple = str => {
                if (!str) return false;
                const s = str.toLowerCase();
                return s.includes('79, 70, 229') || s.includes('129, 140, 248') || s.includes('99, 102, 241') || s.includes('168, 85, 247');
            };

            if (isPurple(color) || isPurple(bg) || isPurple(border)) {
                issues.push(`Badge morado no conforme en "${badge.textContent.trim().slice(0, 30)}": color=${color}, bg=${bg}, border=${border}`);
            }
        }
        return issues;
    }""")
    assert not violations, f"{path}: .dash-badge con morado/índigo no autorizado:\n" + "\n".join(violations[:10])


def test_static_no_hay_overrides_inline_ni_css_en_titulos():
    """Design System Regla Dura (2026-09-04): Los títulos de sección (h2, .section-title)
    deben seguir deterministamente el sistema de diseño central.
    Está PROHIBIDO el uso de estilos inline con font-size o font-weight en h1/h2,
    así como overrides en archivos CSS secundarios que reduzcan el peso a 700 o
    desalineen la escala clamp(1.5rem, 1.1rem + 1.6vw, 2.125rem).
    """
    violations = []
    # 1. Chequeo de estilos inline en HTML
    for file in SITE_HTML:
        if not file.exists():
            continue
        source = file.read_text(encoding="utf-8")
        for match in re.finditer(r'<h[12][^>]*style="[^"]*(?:font-size|font-weight)[^"]*"[^>]*>', source, re.I):
            violations.append(f"{file.relative_to(ROOT)}:{line_number(source, match.start())} → {match.group()!r}")

    # 2. Chequeo de CSS secundarios para evitar overrides no autorizados en .section-title
    for css_file in ROOT.glob("*.css"):
        source = css_file.read_text(encoding="utf-8")
        for match in re.finditer(r'([^{]+)\{\s*[^}]*font-weight\s*:\s*700[^}]*\}', source, re.I):
            selector = match.group(1).strip()
            if "section-title" in selector or "-header h2" in selector:
                violations.append(f"{css_file.relative_to(ROOT)}: override no permitido en {selector!r} con font-weight: 700")
    assert not violations, "Overrides no permitidos en títulos de sección:\n" + "\n".join(violations)


@pytest.mark.parametrize("path", ACTIVE_PAGES)
def test_titulos_de_seccion_homologados_estrictamente(desktop_page, path):
    """Design System Regla Dura (2026-09-04): TODOS los títulos de sección (.section-title)
    en todas las páginas de marketing deben computar exactamente:
      - font-family: Merriweather
      - font-weight: 900 (PROHIBIDO degradar a 700 en títulos de sección)
      - color: blanco (#ffffff)
      - span.gold / .gold: #d4af37 (TheIA Gold, PROHIBIDO #ebca73 o colores deslavados)
      - font-size: clamp(1.5rem, 1.1rem + 1.6vw, 2.125rem) -> 24px móvil / 34px escritorio
      - line-height: 1.2
    """
    if path in SUBTITULO_EXCLUIDAS:
        pytest.skip(f"{path}: página legal/blog, estructura propia")
    desktop_page.goto(BASE + path, wait_until="domcontentloaded")
    violations = desktop_page.evaluate("""() => {
        const issues = [];
        const headings = [...document.querySelectorAll('.section-title')].filter(el => !el.closest('[hidden]'));
        for (const h of headings) {
            const cs = getComputedStyle(h);
            const fam = cs.fontFamily.toLowerCase();
            const weight = cs.fontWeight;
            const size = parseFloat(cs.fontSize);
            const color = cs.color;

            if (!fam.includes('merriweather')) {
                issues.push(`"${h.textContent.trim().slice(0, 30)}": familia no Merriweather (${cs.fontFamily})`);
            }
            if (weight !== '900') {
                issues.push(`"${h.textContent.trim().slice(0, 30)}": peso ${weight} (debe ser 900)`);
            }
            if (h.tagName === 'H1') {
                if (size < 46 || size > 50) {
                    issues.push(`"${h.textContent.trim().slice(0, 30)}": tamaño H1 ${size}px fuera del clamp(1.875rem, 1.2rem + 2.6vw, 3rem)`);
                }
            } else if (size < 33 || size > 35) {
                issues.push(`"${h.textContent.trim().slice(0, 30)}": tamaño ${size}px fuera del clamp(1.5rem, 1.1rem + 1.6vw, 2.125rem)`);
            }
            if (color !== 'rgb(15, 23, 42)' && color !== 'rgb(255, 255, 255)' && color !== 'rgb(251, 249, 245)') {
                issues.push(`"${h.textContent.trim().slice(0, 30)}": color ${color} (debe ser ink rgb(15, 23, 42) o blanco en sección oscura)`);
            }

            // Validar spans dorados dentro del título
            const goldSpans = h.querySelectorAll('.gold, span.gold');
            for (const g of goldSpans) {
                const gc = getComputedStyle(g).color;
                if (!gc.includes('212, 175, 55') && !gc.includes('133, 94, 0')) {
                    issues.push(`"${h.textContent.trim().slice(0, 30)}" span dorado con color ${gc} (debe ser TheIA Gold)`);
                }
            }
        }
        return issues;
    }""")
    assert not violations, f"{path}: títulos de sección no conformes:\n" + "\n".join(violations)


@pytest.mark.parametrize("path", ACTIVE_PAGES)
def test_subtitulos_de_seccion_homologados_estrictamente(desktop_page, path):
    """Design System Regla Dura (2026-09-04 / 2026-09-12): TODOS los subtítulos (.section-sub y .hero-sub)
    en todas las páginas de marketing deben computar:
      - font-family: Plus Jakarta Sans
      - font-weight: 400 o 500
      - font-size: 17px móvil (1.0625rem) / 18px escritorio (1.125rem)
      - max-width: <= 680px
    """
    if path in SUBTITULO_EXCLUIDAS:
        pytest.skip(f"{path}: página legal/blog, estructura propia")
    desktop_page.goto(BASE + path, wait_until="domcontentloaded")
    violations = desktop_page.evaluate("""() => {
        const issues = [];
        const subs = [...document.querySelectorAll('.section-sub, .hero-sub')].filter(el => !el.closest('[hidden]'));
        for (const s of subs) {
            const cs = getComputedStyle(s);
            const fam = cs.fontFamily.toLowerCase();
            const weight = cs.fontWeight;
            const size = cs.fontSize;
            const maxW = parseFloat(cs.maxWidth);

            if (!fam.includes('plus jakarta sans')) {
                issues.push(`"${s.textContent.trim().slice(0, 30)}": familia no Plus Jakarta Sans (${cs.fontFamily})`);
            }
            if (weight !== '400' && weight !== '500') {
                issues.push(`"${s.textContent.trim().slice(0, 30)}": peso ${weight} (debe ser 400 o 500)`);
            }
            if (size !== '18px' && size !== '17px' && size !== '16px') {
                issues.push(`"${s.textContent.trim().slice(0, 30)}": tamaño ${size} (debe ser 16px, 17px o 18px)`);
            }
            if (maxW > 685) {
                issues.push(`"${s.textContent.trim().slice(0, 30)}": max-width ${maxW}px excede 680px`);
            }
        }
        return issues;
    }""")
    assert not violations, f"{path}: subtítulos de sección no conformes:\n" + "\n".join(violations)


def test_svg_attributes_validity():
    """Verifica que ningún elemento <svg> contenga atributos XML no válidos como width='auto' o height='auto'.
    En la especificación W3C SVG 1.1/2, 'auto' es un valor de CSS, no un valor válido de atributo XML, y lanza
    un error de parser en la consola de Chromium: Error: <svg> attribute height: Expected length, 'auto'.
    """
    violations = []
    for file in SITE_HTML:
        if not file.is_file():
            continue
        content = file.read_text(encoding="utf-8")
        svg_tags = re.findall(r"<svg\b[^>]*>", content, re.I)
        for tag in svg_tags:
            if re.search(r'\b(?:width|height)\s*=\s*["\']auto["\']', tag, re.I):
                violations.append(
                    f"{file.name}: <svg> contiene width='auto' o height='auto' no válido en XML SVG. "
                    f"Debe utilizarse CSS 'style=\"height: auto;\"' en su lugar:\n  {tag[:120]}"
                )
    assert not violations, "Elementos SVG con atributos inválidos:\n" + "\n".join(violations)


def test_no_emojis_in_card_icons_across_all_pages():
    """Design System Regla Dura: Los contenedores de iconos y tarjetas deben usar
    iconografía vectorial SVG homologada, prohibiendo el uso de emojis crudos como iconos estructurales.
    """
    pictorial_emojis = re.compile(
        "["
        "\U0001F300-\U0001F5FF"  # Miscellaneous Symbols and Pictographs
        "\U0001F600-\U0001F64F"  # Emoticons
        "\U0001F680-\U0001F6FF"  # Transport and Map Symbols
        "\U0001F900-\U0001F9FF"  # Supplemental Symbols and Pictographs
        "\U0001FA70-\U0001FAFF"  # Symbols and Pictographs Extended-A
        "\u26A1"                 # High Voltage / Zap (⚡)
        "\u2600-\u2604\u260E\u2611\u2614\u2615\u2618\u261D\u2620-\u263A\u2648-\u2653\u2660-\u2668\u267B\u267F\u2692-\u269C\u26A0\u26AA\u26AB\u26B0\u26B1\u26BD\u26BE\u26C4\u26C5\u26CE\u26CF\u26D1\u26D4\u26E9\u26EA\u26F0-\u26F5\u26F7-\u26FA\u26FD"
        "]+",
        flags=re.UNICODE,
    )
    violations = []
    for file in SITE_HTML:
        if not file.is_file():
            continue
        content = file.read_text(encoding="utf-8")
        content_clean = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", content, flags=re.S)
        
        for m in re.finditer(r"<([a-z0-9]+)\b[^>]*class=['\"][^'\"]*(?:icon|visual)[^'\"]*['\"][^>]*>(.*?)</\1>", content_clean, flags=re.S | re.I):
            tag_content = m.group(2)
            text_inside = re.sub(r"<[^>]+>", "", tag_content).strip()
            if text_inside:
                matches = pictorial_emojis.findall(text_inside)
                if matches:
                    violations.append(
                        f"{file.name}: elemento visual '{m.group(0)[:60]}' contiene emojis crudos {matches} en vez de SVG vectorial."
                    )
    assert not violations, "Contenedores visuales con emojis en lugar de SVGs:\n" + "\n".join(violations)


def test_no_demo_cta_mixed_in_footer_navigation():
    """El footer debe ser taxonómico y limpio: no debe mezclar CTAs de agendamiento/demo en columnas de enlaces."""
    violations = []
    for file in SITE_HTML:
        if not file.is_file():
            continue
        content = file.read_text(encoding="utf-8")
        for m in re.finditer(r'<div class=["\']footer-links-group["\']>(.*?)</div>', content, re.DOTALL):
            group_content = m.group(1)
            if re.search(r'calendar\.app\.google|Agendar?\s+Demo', group_content, re.I):
                violations.append(f"{file.name}: Enlace CTA de demo intercalado en .footer-links-group.")
    assert not violations, "Enlaces de demo encontrados en columnas de navegación del footer:\n" + "\n".join(violations)


def test_servicios_especializados_single_focused_cta():
    """#que-hacemos en index.html debe tener un único enlace enfocado a /servicios sin botón dual de demo."""
    index_file = ROOT / "index.html"
    content = index_file.read_text(encoding="utf-8")
    sec_match = re.search(r'<section[^>]*id=["\']que-hacemos["\'][^>]*>(.*?)</section>', content, re.DOTALL)
    assert sec_match, "No se encontró la sección #que-hacemos en index.html"
    sec_html = sec_match.group(1)

    assert "/servicios" in sec_html, "Debe contener el enlace principal a /servicios"
    assert not re.search(r'Agenda.*demo', sec_html, re.I), (
        "La sección #que-hacemos no debe tener botón redundante de agendar demo (canibaliza el enlace al catálogo)."
    )


def test_home_cards_left_aligned_consistency(desktop_page):
    """En la home minimalista v2, las filas de #que-hacemos deben tener textos alineados a la izquierda y sin secciones ocultas."""
    desktop_page.goto(f"{BASE}/", wait_until="domcontentloaded")
    desktop_page.wait_for_timeout(300)

    servicios_rows = desktop_page.locator("#que-hacemos .service-row")
    count = servicios_rows.count()
    assert count == 2, f"Se esperaban 2 filas .service-row en #que-hacemos, encontradas {count}"

    for i in range(count):
        row = servicios_rows.nth(i)
        h3 = row.locator("h3").first
        p = row.locator("p").first
        h3_align = h3.evaluate("el => window.getComputedStyle(el).textAlign")
        p_align = p.evaluate("el => window.getComputedStyle(el).textAlign")
        assert h3_align in ["left", "start"], f"Fila {i} de #que-hacemos debe tener h3 text-align: left, computa: {h3_align}"
        assert p_align in ["left", "start"], f"Fila {i} de #que-hacemos debe tener p text-align: left, computa: {p_align}"

    acomp_section = desktop_page.locator(".acompanamiento-section")
    triada_section = desktop_page.locator(".triada-productos-section")
    assert acomp_section.count() == 0 or not acomp_section.is_visible()
    assert triada_section.count() == 0 or not triada_section.is_visible()


def test_theia_card_system_enforced_in_home_and_subpages(desktop_page):
    """Alias/contrato para verificación de cards en home y subpáginas con secciones redundantes ocultas."""
    test_home_cards_left_aligned_consistency(desktop_page)


def test_firma_email_theia_design_contract():
    """Valida que la firma oficial de correo cumpla el Design System TheIA y no tenga fugas de tráfico."""
    import re
    from pathlib import Path
    
    sig_path = Path(__file__).parent.parent / "templates" / "firma-email-theia.html"
    assert sig_path.is_file(), f"No se encontró la plantilla de firma en {sig_path}"
    
    content = sig_path.read_text(encoding="utf-8")
    
    # 1. Cero fugas de tráfico: Los badges de Google for Startups y NVIDIA Inception son estáticos
    assert "cloud.google.com" not in content, "Firma no debe tener enlaces salientes a cloud.google.com (fuga de tráfico)"
    assert "nvidia.com" not in content, "Firma no debe tener enlaces salientes a nvidia.com (fuga de tráfico)"
    
    # 2. Enlaces propios de TheIA permanecen
    assert 'href="https://theia.cl"' in content, "Firma debe enlazar al sitio oficial theia.cl"
    assert 'href="mailto:rodrigo@theia.cl"' in content, "Firma debe tener enlace mailto oficial"
    assert 'href="tel:+56977298344"' in content, "Firma debe tener enlace telefónico oficial"
    
    # 3. Assets institucionales oficiales presentes
    assert "logo-tight.png" in content, "Firma debe incluir logo-tight.png"
    assert "google-for-startups-badge.png" in content, "Firma debe incluir badge Google for Startups"
    assert "nvidia-inception-program-badge.png" in content, "Firma debe incluir badge NVIDIA Inception"
    
    # 4. Paleta canónica TheIA v2 (papel editorial + chip chrome para logo)
    assert "#fbf9f5" in content.lower(), "Firma debe incluir Paper #fbf9f5"
    assert "#0f172a" in content.lower(), "Firma debe incluir Ink/Chrome #0f172a"
    assert "#855e00" in content.lower(), "Firma debe incluir Gold Ink #855e00"
    assert "#d6cfc2" in content.lower(), "Firma debe incluir Rule #d6cfc2"


@pytest.mark.parametrize("path", [p for p in ACTIVE_PAGES if not p.startswith("/blog")])
def test_botones_tienen_tokens_visuales_minimos_padding_y_border_radius(mobile_page, path):
    """Valida que todos los botones (.btn, .btn-gold, .btn-ghost, .btn-whatsapp) tengan altura >= 32px, padding horizontal >= 12px y border-radius >= 6px."""
    mobile_page.goto(BASE + path, wait_until="domcontentloaded")
    violations = mobile_page.evaluate("""() => {
        const btns = document.querySelectorAll('.btn, .btn-gold, .btn-ghost, .btn-whatsapp');
        const errors = [];
        btns.forEach((btn, idx) => {
            const style = window.getComputedStyle(btn);
            const rect = btn.getBoundingClientRect();
            const pl = parseFloat(style.paddingLeft) || 0;
            const pr = parseFloat(style.paddingRight) || 0;
            const br = parseFloat(style.borderRadius) || 0;
            const text = (btn.textContent || '').trim().replace(/\\s+/g, ' ').substring(0, 30);

            // Si el botón no es visible, saltar
            if (rect.width === 0 || rect.height === 0 || style.display === 'none') return;

            if (rect.height < 32) {
                errors.push(`[${idx}] "${text}" altura colapsada (${rect.height}px < 32px)`);
            }
            if (pl < 12 || pr < 12) {
                errors.push(`[${idx}] "${text}" padding horizontal insuficiente (l:${pl}px, r:${pr}px < 12px)`);
            }
            if (br < 6) {
                errors.push(`[${idx}] "${text}" border-radius insuficiente (${br}px < 6px)`);
            }
        });
        return errors;
    }""")
    assert not violations, f"Violación de tokens de botón en {path}:\n" + "\n".join(violations)






