# Design System TheIA v2 — `theia.cl` (Papel Editorial)

- **Versión:** `2.0.0` · **Fecha:** `2026-12-04` · **Estado:** Canónico para `theia.cl` (landing + blog).
- **Fuente única de tokens:** [`tokens.json`](./tokens.json) → sincronizada hacia `site-layout.css`, [`tokens.generated.md`](./tokens.generated.md) y [`referencia.html`](./referencia.html) vía `python3 tools/sync-design-tokens.py`.
- **Artefacto externo `claude.ai` («TheIA»):** no verificado, **no es fuente de verdad**.

## 0. Alcance por superficie

| Superficie | Sistema vigente | Notas |
|---|---|---|
| `theia.cl` (11 páginas + `/blog/` + 8 posts) | **v2 Papel Editorial** (este doc) | Papel `#fbf9f5`, eje izquierdo único, sin sombras ni glassmorphism. |
| WebChat `theia.cl` y plantillas RRSS (`theia_photo_post.py`, theme/layout papel) | **v2 Papel Editorial** (publicado en `main`) | Migrados a `tokens.json`; `overlay-dark`/`dark` conservados como legado. |
| `theia-diagram` (loops), panel admin, firma, cotizaciones (`render_propuesta`), `render_comparison` (`dark` legado) | **v1 Oscuro** (Vault `202608121018`) | Siguen en v1 hasta decisión de Rodrigo (§10). |

## 1. Principios

1. **Menos es más:** minimalista, sin orbs, gradientes decorativos ni glassmorphism.
2. **Mobile-first:** validado en `360 / 390 / 430 px` y `1280 px`.
3. **B2B MiPyme sobrio:** lenguaje operativo para dueños y equipos comerciales en Chile; nunca parecer retail B2C ni teatro de IA.
4. **Un solo sistema:** contenedor único, eje izquierdo único, escala estricta `h1 > h2 > h3` y un solo botón primario.

## 2. Tokens (fuente: `tokens.json` / tabla completa: `tokens.generated.md`)

- **Colores (`color.*`):** `paper` (`#fbf9f5`), `paper-alt` (`#f3efe6`), `paper-alt-2` (`#ebe4d7`), `card` (`#ffffff`), `ink` (`#0f172a`), `ink-sub` (`#334155`), `ink-muted` (`#57534e`), `gold-ink` (`#855e00`, WCAG AA ≥ 5,09:1), `rule` (`#d6cfc2`), `card-border` (`rgba(15, 23, 42, 0.14)`), `rule-dark` (`rgba(251, 249, 245, 0.18)`), `dark-text` (`#fbf9f5`), `dark-muted` (`#94a3b8`), `chrome-bg` (`#0f172a`), `chrome-text` (`#f8fafc`), `chrome-sub` (`#cbd5e1`), `chrome-gold` (`#d4af37`), `chrome-gold-hover` (`#e5c158`), `green` (`#15803d`), `green-bright` (`#25D366`, solo WhatsApp), `btn-hover` (`#1e293b`).
- **Tipografía (`font.*`, `type.*`):** `font.heading` (`Merriweather`, `weights-heading`: `700, 900`), `font.body` (`Plus Jakarta Sans`, `weights-body`: `400, 500, 700`; prohibido `600`, siempre `display=swap`). Escala `h1 > h2 > h3`: `type.h1` (`clamp(1.875rem, 1.2rem + 2.6vw, 3rem)` = `30/48 px`), `type.h2` (`clamp(1.5rem, 1.1rem + 1.6vw, 2.125rem)` = `24/34 px`), `type.h3` (`clamp(1.0625rem, 1rem + 0.3vw, 1.2rem)` = `17.17/19.2 px`), `type.body` (`1rem` = `16 px`, `lh 1.6`, `45ch`), `type.lead-m` (`1.0625rem` = `17 px`), `type.lead-d` (`1.125rem` = `18 px`), `type.meta` (`0.875rem` = `14 px`), `type.eyebrow` (`0.75rem` = `12 px`).
- **Espaciado (`space.*`):** `layout-max` (`1016px`), `layout-gutter` (`20px`), `rhythm-m` (`48px` → `sec-m` `24px`), `rhythm-d` (`80px` → `sec-d` `40px`), `hero-top-m` (`112px`), `hero-top-d` (`136px`), `gap-card-m` (`16px`), `gap-card-d` (`24px`), `chat-reserve` (`54px`).
- **Radios (`radius.*`), tamaños (`size.*`), sombras (`shadow.*`) y breakpoints (`breakpoints.*`):** `radius.btn` (`8px`), `radius.card` (`10px`), `radius.pill` (`100px`), `radius.circle` (`50%`); `size.btn-h` (`48px`), `size.tap` (`44px`), `size.chat` (`44px`); `shadow.none` (`none`); `breakpoints.grid` (`768px`), `breakpoints.nav` (`961px`), `breakpoints.hero-desktop` (`1024px`).

## 3. Layout y ritmo

- **Contenedor único:** `1016 px` interior + `20 px` gutter → eje izquierdo `x = 20 px` (móvil) / `132 px` (escritorio `1280`). Todo alineado a la izquierda. Legales/blog: columna `66ch`, párrafos `45ch` (≤ 78 cpl).
- **Ritmo vertical:** `24 px` arriba/abajo por banda móvil (`48 px` entre bandas) y `40 px` escritorio (`80 px`). Hero identificado **solo por clase explícita** (nunca `:first-of-type`). Móvil reserva `padding-right: 54px` para el chat flotante.

## 4. Componentes

| Componente | Clases / HTML base | Reglas clave |
|---|---|---|
| **Hero inicio** | `.home-section--hero` + `.hero-grid` + `<aside id="como-funciona" class="hero-aside">` | 2 cols desde `1024px`: `h1` ≤ 6w + `.home-lead` + `.btn.btn-ink` + Google for Startups; ejemplo ilustrativo (`.example-dialogue`, 3 `.dialogue-turn`) a la derecha. |
| **Hero interior** | `.hero` / `.srv-hero` / `.orq-hero` / `.trust-hero` / `.pricing` / `.about-hero` | `.dash-badge` + `h1` + `.lead` + `.hero-actions` (máx. 1 `.btn` + 1 enlace). |
| **Botón primario** | `.btn`, `.btn-ink`, `.btn-gold` | `48px` alto, `16px/700`, radio `8px`, `#0f172a` sobre `#fbf9f5`, hover `#1e293b`, sin sombra. Único CTA primario: «Agenda una demo». |
| **Enlace editorial** | `.link-editorial--paper` | `16px/700`, `#855e00`, subrayado, `min-height: 44px` suelto; dentro de `<p>` hereda `display: inline; line-height: inherit; min-height: 0`. |
| **Tarjetas** | `.theia-card`, `.card`, `.lean-card`, `.price-card`, `.alcance-card`, `.trust-pillar-card` | Plana `1px` `rgba(15,23,42,.14)`, radio `10px`, padding `16px 24px`, `#f3efe6` (`.lean-card` `#ffffff`), sin sombra ni icono. |
| **Banda CTA final** | `.cta-final` + `.abono-box` | Mismo padding que secciones (`24/40px`), `h2` ancho completo (≤ 2 líneas en 390), `gap: 12px`, CTA único. |
| **FAQ** | `details.faq-item` + `<summary>` | Filetes `1px`, `summary` `48px`, `+`/`−` en `#855e00`, sin marcador nativo. |
| **Nav** | `_includes/nav-minimal.html` + `site-nav.css` | Fija en chrome `#0f172a`, logo `/logo-nav.png`, 3 links + CTA «Agenda una demo» en `#d4af37`, hamburguesa `< 961px`. |
| **Footer** | `_includes/footer-minimal.html` + `site-footer.css` | Chrome `#0f172a`; móvil marca apilada en columna (`x=20`) + `.footer-bottom` en `x=20`; escritorio filete `132..1148`, `©` izq / legales der. Sincronizado con `tools/sync-layout.py`. |
| **Legales** | `privacidad.html`, `terminos.html` | Eje único `20/132px` para `h1`, badge, `.updated`, `.notice` y `h2` (`mt 28/48px`); sin centrado inline. |
| **Blog y posts** | `blog/index.html`, `_layouts/post.html` | Sin placeholders vacíos ni cajas anidadas (lista explícita en `paper-theme.css`), imágenes en `/assets/blog/`, tablas apiladas en móvil con `data-label`, `<pre><code>` sin desborde. |
| **Chat flotante** | `#theia-widget-btn` (`data-minimal-widget="1"`) | `44×44` fixed, `0` solapes en reposo, auto-hide al bajar scroll móvil; `data-no-wa-float="1"` (sin WA flotante). |
| **Badge / Eyebrow** | `.dash-badge`, `.eyebrow-label` | `12px` mayúsculas, `ls 0.08em`, alineado a la izquierda. |

## 5. Accesibilidad

- Contraste WCAG AA verificado (mín. `5,09:1` en `#855e00`).
- Tap targets ≥ `44 px` (footer, nav, cookies 1 fila `44px/14px`, `summary`, `.back-link`, `.skip-link`); cuerpo ≥ `16 px`; foco `2px solid #d4af37`; `prefers-reduced-motion`; `0` emojis en UI.

## 6. Voz y copy

- Español chileno con **tuteo** (sin voseo ni «usted»), B2B MiPyme sobrio.
- Prohibido: tono retail B2C, «B2B»/«determinista»/«multi-agente»/«orquestación» en copy público, plazos («72 h» / «72 horas»), llamadas de voz IA, LinkedIn visible, RUT o nombres personales en `/nosotros`. WhatsApp oficial en pie: `+1 (206) 385-8350`.
- Anti-slop y anti-pleonasmo vigentes (`tests/test_wording_quality.py`, `tools/audit-redundancia.py --strict-cross`).

## 7. Reglas de revisión visual (360 / 390 / 430 / 1280)

1. Huecos vacíos ≤ `96 px` móvil / ≤ `160 px` escritorio (entre bandas `48–72` / `80–112`).
2. Eje izquierdo único (`20/132 px`), `0` overflow horizontal, escala `h1 > h2 > h3`, cuerpo ≥ `16 px`, medida ≤ `78 cpl`.
3. `0` viudas en `h1–h3`, `p`, `li`, `summary` (`tools/nbsp-ultima-palabra.py --check`).
4. `0` solapes del chat en reposo; tap ≥ `44 px`; imágenes `200 OK` fuera de `exclude:` de `_config.yml`.
5. Capturas full-page antes/después revisadas una por una + test de regresión por defecto.

## 8. Do / Don't

| Do | Don't |
|---|---|
| Usar tokens `--ds-*` desde `tokens.json` en `site-layout.css`. | Repetir hex/px literales o `<style>` inline por página. |
| Alinear títulos, bajadas, tarjetas, badges y pie a la izquierda. | Centrar `h2`, `.section-sub`, `.dash-badge` o tarjetas. |
| Usar 1 `.btn` primario («Agenda una demo») por pantalla. | Competir con 2 botones primarios o botones fantasma. |
| Poner Pack Despegue y links legales como `.link-editorial--paper`. | Convertir el Pack Despegue en botón secundario. |
| Identificar heroes por clase explícita. | Usar `main > section:first-of-type`. |
| Usar lista explícita de clases de tarjeta en `paper-theme.css`. | Usar `[class*="-card"]` (crea cajas anidadas en `/blog/`). |
| Apilar tablas con `data-label` en móvil. | Cortar columnas en móvil sin scroll visible. |
| Publicar imágenes en `/assets/blog/`. | Usar `screenshots/` (excluida en `_config.yml`). |
| Cargar Google Fonts con `display=swap` (`400,500,700,900`). | Usar `display=optional` o peso `600`. |
| Dejar `<a>` dentro de `<p>` con `display: inline; line-height: inherit`. | Aplicar `inline-flex; min-height: 44px` a enlaces dentro de `<p>`. |
| Verificar cambios con `fingerprint.py` y `pytest tests/ -q -n 2`. | Cerrar cambios visuales sin capturas ni tests en verde. |

## 9. Mapa regla → test / auditor

- **Tokens y literales:** `tools/sync-design-tokens.py --check` · `tests/test_design_system_v2.py`
- **Unificación, contraste y copy:** `tools/audit-unificacion.py --contrast` · `tools/audit-redundancia.py --strict-cross` · `tests/test_wording_quality.py` · `.agents/skills/frontend-ux-review/scripts/audit_frontend_ux.py`
- **Layout, ritmo, huecos, viudas, chat, posts:** `tests/test_layout_consistency.py` · `tests/test_design_contract.py` · `tests/test_layout_v13.py` · `tests/test_layout_v14.py` · `tests/test_layout_v15_gaps.py` · `tests/test_layout_v15_r3.py`
- **Huella visual:** `~/rev-uiux/ds/fingerprint.py`

## 10. Obsoleto / Deprecado (2026-12-04) y Decisiones abiertas

| Sección | v1 viejo (Vault `202608121018` / AGENTS viejo) | v2 hoy (`theia.cl`) | Estado |
|---|---|---|---|
| Modo | Oscuro `#0f172a` + glassmorphism | Papel `#fbf9f5` + chrome `#0f172a` | CONTRADICE |
| Oro / Verde | `#d4af37` en títulos/botones; `#34c77b` | `#855e00` en papel, `#d4af37` solo chrome; `#15803d`/`#25D366` | CONTRADICE |
| H1/H2/H3 y `.section-sub` | H2 `clamp(2rem,3.5vw,3rem)` centrado; sin H1/H3 | `30/48`, `24/34`, `17.17/19.2`, izquierda | CONTRADICE |
| Botones y CTAs | `.btn-gold` gradiente + dobles CTAs | `.btn` navy `48/8px` único + enlace editorial | CONTRADICE |
| Tarjetas y radios | `.glass-card`, icono `52px`, `8/12/18/24/100` | Plana `1px`, sin icono, `8px`/`10px` | CONTRADICE |
| Hero y widgets | Sin diálogo; chat `52px` + WA flotante | Diálogo ilustrativo 2ª col; chat `44px`, sin WA flotante | CONTRADICE |

### Decisiones abiertas (pendientes de Rodrigo)
1. ¿Migrar posts RRSS, `theia-diagram`, cotizaciones y webchat a la identidad papel v2, o mantener v1 oscura?
2. Radio de tarjeta `10px` (`radius.card`) fuera de la escala `8/12/18/24/100`: ¿unificar a `8px` o `12px` en un cambio futuro?
3. Retirar tokens legacy re-mapeados en `paper-theme.css` (`--gold-light: #0f172a`, `--indigo: #0f172a`) en una limpieza posterior.

## 11. Proceso de cambio

1. Aprobación de **Rodrigo** → editar `docs/design-system/tokens.json` → `python3 tools/sync-design-tokens.py`.
2. Correr `pytest tests/ -q -n 2`, ambos auditores, `fingerprint.py` y Gate 2 adversarial antes de `main`.

## 12. Rutas canónicas del ecosistema

- **Repo:** `~/projects/theia-landing/docs/design-system/` (`DESIGN-SYSTEM.md`, `tokens.json`, `tokens.generated.md`, `referencia.html`), `tools/sync-design-tokens.py`, `tests/test_design_system_v2.py`.
- **Workspace:** `~/.openclaw/workspace/skills/theia-design-system/SKILL.md` · `~/.openclaw/workspace/memory/canonical-facts.md`.
- **Vault:** `~/Vaults/Digital-Brain/04-Procesos/Plantillas/202612041200 - Design System TheIA v2 — theia.cl (papel editorial).md`.
