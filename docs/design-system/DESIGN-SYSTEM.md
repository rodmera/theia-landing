# Design System TheIA v3 — `theia.cl` (Índigo & Dorado Minimalista)

- **Versión:** `3.1.0` · **Fecha:** `2026-12-07` · **Estado:** Canónico aprobado por Rodrigo (Home v2 + contenedor ancho 1200px + `.badge` único).
- **Fuente única de tokens:** [`tokens.json`](./tokens.json) → sincronizada hacia `site-layout.css`, [`tokens.generated.md`](./tokens.generated.md) y [`referencia.html`](./referencia.html) vía `python3 tools/sync-design-tokens.py`.

## 0. Alcance por superficie

| Superficie | Sistema vigente | Notas |
|---|---|---|
| `theia.cl` — todas las páginas activas (inicio, servicios, precios, orquestación, casos, nosotros, auditoría, inmobiliaria, confianza, privacidad, términos, `/blog/` y posts) | **v3 Índigo & Dorado Minimalista** (este doc) | Una sola columna centrada (`max-width: 720px`), paleta de marca (`#483984`, `#d2b166`, `#e8ecfa`), `Merriweather 700` + `Inter`. |
| `_includes` compartidos (`nav-minimal.html`, `footer-minimal.html`) | **v3 Índigo & Dorado Minimalista** | Menú y footer índigo (`#483984`) con `/logo-nav.png` sin recolorear (`52px` menú, `96px` footer). |
| Plantillas de cotización/firma, WebChat widget, RRSS (`theia_photo_post.py`), `theia-diagram` y panel admin | **En transición desde v1/v2** | Heredan tokens v3 progresivamente; no usar hex v2 (`#fbf9f5`, `#0f172a`) en nuevas piezas de `theia.cl`. |

## 1. Principios

1. **Minimalista tipo Google:** una sola columna centrada (`max-width: 720px`), sin secciones en 2 columnas, poco contenido por sección y aire generoso.
2. **Colores de marca reales:** índigo `#483984`, dorado `#d2b166` y azul claro `#e8ecfa` reemplazan el navy + crema de v2 Papel Editorial.
3. **B2B MiPyme sobrio:** lenguaje claro y directo para dueños y equipos comerciales en Chile; el contenido/copy no cambia durante la migración del DS.
4. **Un solo sistema:** todas las páginas heredan tokens, menú, footer, tipografía y patrones de tarjeta/botón.

## 2. Tokens (fuente: `tokens.json` / tabla completa: `tokens.generated.md`)

- **Colores (`color.*`):** `brand` (`#483984`), `brand-hover` (`#3c2f70`), `ink` (`#1f1b3a`), `muted` (`#55526b`, contraste ≥ 4.5:1 sobre `#ffffff` y `#f7f6fc`), `surface` (`#ffffff`), `surface-tonal` (`#f7f6fc`), `chip` (`#f1f0f8`), `badge-bg` (`#f1effa`, fondo del componente único `.badge`), `border` (`#e4e2f0`), `border-v2` (`#e6e3f3`), `border-secondary` (`#cfcbe6`), `rule-dark` (`rgba(255, 255, 255, 0.16)`), `blue-tint` (`#e8ecfa`), `gold` (`#d2b166`, **NUNCA como texto sobre blanco**; solo relleno/acento), `gold-hover` (`#dcc07b`), `gold-soft` (`#f8f0dc`), `gold-ink` (`#6b4e0c`), `on-gold` (`#26204f`, contraste ~6.4:1), `on-brand` (`#ffffff`), `on-brand-nav` (`#e4e1f5`), `on-brand-muted` (`#d6d2ee`), `on-brand-soft` (`rgba(255, 255, 255, 0.74)`, texto no clicable en footer), `on-brand-underline` (`rgba(255, 255, 255, 0.45)`, subrayado fino de links en footer), `focus-light` (`#483984`, contraste ≥ 8.9:1 sobre claro), `focus-dark` (`#d2b166`, contraste ≥ 5.8:1 solo sobre índigo), `eye-blue` (`#98a8d8`), `green` (`#15803d`), `green-bright` (`#25D366`, solo WhatsApp).
- **Tipografía (`font.*`, `type.*`):** `font.heading` (`Merriweather`, `weights-heading`: `700`), `font.body` (`Inter`, `weights-body`: `400, 500, 600, 700`, `display=swap`). Escala en `rem` (WCAG 1.4.4): `type.h1` (`clamp(2.125rem, 1.35rem + 3.2vw, 3.75rem)` = `34–60px`, lh `1.15`, ls `-0.01em`), `type.h2` (`clamp(1.625rem, 1.2rem + 1.8vw, 2.25rem)` = `26–36px`, lh `1.25`, ls `-0.005em`), `type.h3` (`1.125rem` = `18px`, lh `1.4`), `type.body` (`1rem` = `16px`, lh `1.6`), `type.lead` (`clamp(1.0625rem, 0.95rem + 0.4vw, 1.25rem)` = `17–20px`, lh `1.6`), `type.eyebrow` (`0.875rem` = `14px`, peso `600`, color `brand`), `type.badge` (`0.8125rem` = `13px`, peso `600`, uppercase, ls `0.06em`, componente `.badge`), `type.meta` (`0.875rem` = `14px`), `type.chip` (`0.9375rem` = `15px`, peso `500`), `type.price` (`clamp(2.25rem, 1.5rem + 2.5vw, 3rem)` = `36–48px`, Inter `600`).
- **Espaciado (`space.*`):** `container-wide` (`1200px`, grillas 2/3/4 columnas en desktop que colapsan a 1 columna centrada en `<=720px`), `layout-max` (`720px`, texto de lectura), `hero-text-max` (`900px`), `hero-lead-max` (`640px`), `nav-max` (`1160px`), `layout-gutter` (`24px`), `section-y` (`clamp(4rem, 9vw, 7rem)` = `64–112px`), `hero-top-m` (`8rem` = `128px`), `hero-top-d` (`9.25rem` = `148px`), `gap-card` (`20px`), `chat-reserve` (`54px`).
- **Radios (`radius.*`), tamaños (`size.*`), sombras (`shadow.*`) y breakpoints (`breakpoints.*`):** `radius.btn` (`999px`), `radius.card` (`28px`), `radius.card-v2` (`24px`), `radius.cta-panel` (`40px`), `radius.cta-v2` (`32px`), `radius.pill` (`999px`), `radius.circle` (`50%`); `size.btn-h` (`52px`), `size.btn-nav-h` (`44px`), `size.btn-cta-h` (`56px`), `size.nav-h` (`80px`), `size.logo-nav-h` (`52px`), `size.logo-footer-h` (`96px`), `size.tap` (`44px`), `size.chat` (`44px`); `shadow.none` (`none`), `shadow.chat-example` (`0 8px 32px rgba(72, 57, 132, 0.08)`), `shadow.card-v2` (`0 1px 2px rgba(31, 27, 58, 0.04), 0 12px 32px rgba(31, 27, 58, 0.06)`); `breakpoints.mobile` (`720px`).

## 3. Layout y ritmo

- **Una sola columna centrada:** sin grids de 2 columnas. Secciones con `padding: clamp(4rem, 9vw, 7rem) 24px`, encabezados centrados (`max-width: 640px`, H1 hasta `900px`) y tarjetas apiladas a ancho completo dentro de `max-width: 720px` con `gap: 20px`.
- **Alternancia de bandas:** `surface` (`#ffffff`) y `surface-tonal` (`#f7f6fc`); panel CTA final en `blue-tint` (`#e8ecfa`, `border-radius: 40px`).
- **Orden del inicio:** menú · hero (píldora Google for Startups, H1, lead, CTAs, ejemplo de chat) · Para quién · Cómo trabajamos · Precios (Pack Despegue + Suscripción apiladas, nota Meta) · FAQ acordeón · panel CTA (`blue-tint`) · footer.

## 4. Componentes

| Componente | Reglas clave v3 |
|---|---|
| **Menú (`nav`)** | Franja `brand` (`#483984`) a todo el ancho, alto `80px`, interior `max-width: 1160px`, logo `/logo-nav.png` a `52px` de alto **sin recolorear** (`14px` de aire arriba y abajo), links en `on-brand-nav` (`#e4e1f5`), CTA dorado (`#d2b166` / `on-gold` `#26204f`, `44px`, píldora). En `≤ 720px`: links colapsan y queda logo + CTA. |
| **Botones** | Píldora (`radius: 999px`), `Inter 600`. Altos: hero `52px`, menú `44px`, CTA final `56px`. Primario: fondo `brand` (`#483984`), texto `#ffffff`. Secundario: borde `#cfcbe6`, texto `brand`. En menú/oscuro: dorado `#d2b166` con `on-gold` `#26204f`. Un único CTA primario por vista: «Agenda una demo». |
| **Tarjetas** | `border-radius: 28px`, `border: 1px solid #e4e2f0`, fondo `#ffffff`, sin sombra, apiladas a `max-width: 720px`. Única sombra permitida: tarjeta del ejemplo de chat (`0 8px 32px rgba(72, 57, 132, 0.08)`). |
| **Chips** | Píldora (`999px`), `Inter 15px 500`, fondo `chip` (`#f1f0f8`), `gold-soft` (`#f8f0dc` + `gold-ink` `#6b4e0c`) o `blue-tint` (`#e8ecfa` + `brand` `#483984`). |
| **Precios** | Tarjetas apiladas (Pack Despegue + Suscripción con borde `2px solid #483984`), cifras en `Inter 600`, nota Meta al pie. |
| **FAQ** | Acordeón accesible (`details`/`summary` o botones reales con `aria-expanded`), hover `#f7f6fc`. |
| **Panel CTA final** | Fondo `blue-tint` (`#e8ecfa`), `border-radius: 40px`, botón primario `56px` píldora. |
| **Footer** | Fondo `brand` (`#483984`), todo centrado: logo `/logo-nav.png` a `96px`; tagline y copyright en `on-brand-soft` (`rgba(255,255,255,0.74)`) sin subrayado; todos los links (navegación, contacto y legales) en `on-brand` (`#ffffff`), peso `500`, subrayado fino siempre visible (`1px`, `offset 4px`, `on-brand-underline`), hover/focus en `gold` (`#d2b166`) y `focus-visible` `2px solid #d2b166` (`offset 3px`), `tap >= 44px`. |

## 5. Accesibilidad

- Contraste de texto ≥ `4.5:1` (≥ `3:1` solo en texto grande ≥ `24px`). El dorado `#d2b166` **nunca** se usa como texto sobre blanco ni como anillo de foco sobre superficies claras.
- Foco visible: `2px solid var(--ds-color-focus-light)` (`#483984`) sobre superficies claras; `2px solid var(--ds-color-focus-dark)` (`#d2b166`) dentro de menú y footer índigo.
- Botones reales, acordeón accesible, targets táctiles ≥ `44px`, tipografía escalable en `rem`, `prefers-reduced-motion`, `0` emojis en UI.

## 6. Voz y copy

- Español chileno con **tuteo**, B2B MiPyme sobrio, sin jerga startup ni AI slop (`tests/test_wording_quality.py`, `tools/audit-redundancia.py --strict-cross`).
- **Regla de migración v3:** NO cambiar textos/copy durante la aplicación del DS; Rodrigo ajustará contenido después.

## 7. Revisión visual (390 / 1280 / 1440)

1. Una sola columna centrada (`max-width: 720px`), `0` overflow horizontal en `390`, `1280` y `1440`.
2. Contraste ≥ `4.5:1` verificado en todos los estados y superficies.
3. Menú en `390px` colapsa links y deja logo + CTA dorado sin desborde.
4. Capturas full-page guardadas y revisadas en `/home/rodmera/Descargas/theia-capturas/`.

## 8. Do / Don't

| Do | Don't |
|---|---|
| Usar tokens `--ds-*` desde `tokens.json` sincronizados con `tools/sync-design-tokens.py`. | Mezclar paleta v2 (`#fbf9f5`, `#0f172a`, `#855e00`) o v1 en páginas v3. |
| Mantener una sola columna centrada (`max-width: 720px`) y tarjetas apiladas (`radius: 28px`). | Crear secciones de 2 columnas o tarjetas con sombra (salvo ejemplo de chat). |
| Usar botones píldora (`999px`) y un solo CTA primario («Agenda una demo») por vista. | Usar botones rectangulares (`8px`) o dorado `#d2b166` como texto/foco sobre blanco. |
| Usar `/logo-nav.png` sin recolorear sobre menú y footer `#483984`. | Aplicar filtros CSS al logo o recolorearlo. |
| Usar `Merriweather 700` en títulos e `Inter 400/500/600/700` en el resto (escala `rem`). | Cargar `Plus Jakarta Sans` o `Merriweather 900` en páginas v3. |

## 9. Mapa regla → test / auditor

- **Tokens y sincronización:** `tools/sync-design-tokens.py --check` · `tests/test_design_system_v3.py`
- **Unificación, contraste y copy:** `tools/audit-unificacion.py --contrast` · `tools/audit-redundancia.py --strict-cross` · `tests/test_wording_quality.py`
- **Layout y huella visual:** `tools/check-site-layout.py` · `tests/test_design_contract.py` · `tests/test_layout_v15_gaps.py` · `~/rev-uiux/ds/fingerprint.py`

## 10. Obsoleto / Deprecado y Changelog

### Comparativa v2 Papel Editorial (DEPRECADO) → v3 Índigo & Dorado

| Dimensión | v2 Papel Editorial (2026-12-04, DEPRECADO) | v3 Índigo & Dorado (2026-12-04, CANÓNICO) |
|---|---|---|
| Paleta | Papel `#fbf9f5` / `#f3efe6`, navy `#0f172a`, oro `#855e00` / `#d4af37` | Marca `#483984`, ink `#1f1b3a`, muted `#55526b`, blanco `#ffffff`, tonal `#f7f6fc`, azul `#e8ecfa`, dorado `#d2b166` |
| Tipografía | `Merriweather 700/900` + `Plus Jakarta Sans 400/500/700` (sin 600) | `Merriweather 700` + `Inter 400/500/600/700` (escala `rem`) |
| Layout | Eje izquierdo único `1016px` (`20/132px`), grids 2–3 cols, hero 2 cols | Una sola columna centrada (`max-width: 720px`), sin secciones en 2 cols |
| Ritmo | `24px` móvil / `40px` escritorio (`48/80px` entre bandas) | `clamp(4rem, 9vw, 7rem)` (`64–112px`) vertical, `24px` horizontal |
| Forma | Botón `8px` (`48px`), tarjeta `10px`, sin sombras | Botón píldora `999px` (`52/44/56px`), tarjeta `28px`, panel CTA `40px`, sombra solo en ejemplo de chat |
| Menú / Footer | Chrome `#0f172a`, logo `52px`, footer alineado a izquierda | Franja `#483984` (`1160px`, `80px` alto), logo `52px` menú (`14px` aire) / `96px` footer (sin recolorear), footer centrado |

### Changelog
- **`3.0.0` (2026-12-04):** Rediseño completo aprobado por Rodrigo. Paleta de marca índigo `#483984` + dorado `#d2b166` + azul claro `#e8ecfa`, columna única centrada `720px`, `Merriweather 700` + `Inter 400/500/600/700` en `rem`, botones píldora `999px`, tarjetas `28px`, panel CTA `40px`, foco accesible `#483984` sobre claro / `#d2b166` sobre índigo, menú/footer índigo con `/logo-nav.png` sin recolorear. Depreca v2 Papel Editorial y v1 Oscuro.
- **`2.0.0` (2026-12-04):** Sistema Papel Editorial (`#fbf9f5`, eje izquierdo único `1016px`, `Plus Jakarta Sans`). Deprecado por v3.0.0.
- **`1.0.0` (2026-08-12):** Sistema Oscuro (`#0f172a` + glassmorphism, Vault `202608121018`). Deprecado.

## 11. Proceso de cambio

1. Aprobación de **Rodrigo** → editar `docs/design-system/tokens.json` → `python3 tools/sync-design-tokens.py`.
2. Correr tests, auditores (`audit-unificacion.py --contrast`, `audit-redundancia.py --strict-cross`), `fingerprint.py` y Gate 2 adversarial antes de `main`.

## 12. Rutas canónicas del ecosistema

- **Repo:** `~/projects/theia-landing/docs/design-system/` (`DESIGN-SYSTEM.md`, `tokens.json`, `tokens.generated.md`, `referencia.html`), `tools/sync-design-tokens.py`.
- **Workspace:** `~/.openclaw/workspace/skills/theia-design-system/SKILL.md` · `~/.openclaw/workspace/memory/canonical-facts.md`.
