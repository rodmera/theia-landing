<!-- Generado por tools/sync-design-tokens.py desde docs/design-system/tokens.json. NO editar a mano. -->
# Tokens Design System TheIA v2.0.0 (`2026-12-04`)

## color

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `color.paper` | `--ds-color-paper` | `#fbf9f5` | Lienzo principal claro (papel cálido editorial) |
| `color.paper-alt` | `--ds-color-paper-alt` | `#f3efe6` | Banda alterna y fondo de tarjetas sobre lienzo papel |
| `color.paper-alt-2` | `--ds-color-paper-alt-2` | `#ebe4d7` | Superficie secundaria cálida (--bg3 en paper-theme) |
| `color.card` | `--ds-color-card` | `#ffffff` | Fondo de tarjetas elevadas sobre banda paper-alt (.lean-card) |
| `color.ink` | `--ds-color-ink` | `#0f172a` | Texto principal, botón primario y banda oscura opcional |
| `color.ink-sub` | `--ds-color-ink-sub` | `#334155` | Texto secundario y bajadas sobre papel |
| `color.ink-muted` | `--ds-color-ink-muted` | `#57534e` | Metadatos, leyendas y notas sobre papel |
| `color.gold-ink` | `--ds-color-gold-ink` | `#855e00` | Acento editorial sobre papel (enlaces subrayados, '+' FAQ, eyebrows; WCAG AA >= 5.09:1) |
| `color.rule` | `--ds-color-rule` | `#d6cfc2` | Filetes y divisores sutiles sobre papel |
| `color.card-border` | `--ds-color-card-border` | `rgba(15, 23, 42, 0.14)` | Borde 1px de tarjetas, FAQ y tablas apiladas sobre papel |
| `color.rule-dark` | `--ds-color-rule-dark` | `rgba(251, 249, 245, 0.18)` | Filetes y divisores sobre banda oscura o chrome |
| `color.dark-text` | `--ds-color-dark-text` | `#fbf9f5` | Texto principal sobre banda oscura (#precios) |
| `color.dark-muted` | `--ds-color-dark-muted` | `#94a3b8` | Texto atenuado sobre banda oscura |
| `color.chrome-bg` | `--ds-color-chrome-bg` | `#0f172a` | Fondo del chrome (navbar fija y footer) |
| `color.chrome-text` | `--ds-color-chrome-text` | `#f8fafc` | Texto y títulos en navbar y footer |
| `color.chrome-sub` | `--ds-color-chrome-sub` | `#cbd5e1` | Enlaces y texto secundario en navbar y footer |
| `color.chrome-gold` | `--ds-color-chrome-gold` | `#d4af37` | Acento dorado en chrome (CTA nav, foco visible, chat widget) |
| `color.chrome-gold-hover` | `--ds-color-chrome-gold-hover` | `#e5c158` | Hover de acento dorado en chrome |
| `color.green` | `--ds-color-green` | `#15803d` | Estado positivo / confirmación sobre papel |
| `color.green-bright` | `--ds-color-green-bright` | `#25D366` | Exclusivo para logo / mención oficial de WhatsApp |
| `color.btn-hover` | `--ds-color-btn-hover` | `#1e293b` | Hover del botón primario (.btn / .btn-ink / .btn-gold) |

## font

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `font.heading` | `--ds-font-heading` | `"Merriweather", Georgia, serif` | Titulares H1, H2 (900) y H3 (700) |
| `font.body` | `--ds-font-body` | `"Plus Jakarta Sans", system-ui, -apple-system, sans-serif` | Cuerpo, botones, enlaces, eyebrows y UI (pesos 400, 500, 700) |
| `font.weights-heading` | — | `700, 900` | Pesos válidos cargados para Merriweather (display=swap) |
| `font.weights-body` | — | `400, 500, 700` | Pesos válidos cargados para Plus Jakarta Sans (display=swap; prohibido 600) |

## type

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `type.h1` | `--type-h1` | `clamp(1.875rem, 1.2rem + 2.6vw, 3rem)` | H1 principal: 30px móvil (390) / 48px escritorio (1280), Merriweather 900, lh 1.15, ls -0.02em, max 22ch |
| `type.h2` | `--type-h2` | `clamp(1.5rem, 1.1rem + 1.6vw, 2.125rem)` | H2 / .section-title: 24px móvil / 34px escritorio, Merriweather 900, lh 1.22, ls -0.015em |
| `type.h3` | `--type-h3` | `clamp(1.0625rem, 1rem + 0.3vw, 1.2rem)` | H3 / subtítulo de tarjeta: 17.17px móvil / 19.2px escritorio, Merriweather 700, lh 1.32 |
| `type.body` | `--ds-type-body` | `1rem` | Cuerpo de texto mínimo: 16px, lh 1.6, max-width 45ch |
| `type.lead-m` | `--ds-type-lead-m` | `1.0625rem` | Bajada de hero móvil: 17px, lh 1.55 |
| `type.lead-d` | `--ds-type-lead-d` | `1.125rem` | Bajada de hero escritorio (>=768px): 18px, max-width 34em |
| `type.meta` | `--ds-type-meta` | `0.875rem` | Metadatos, leyendas de precio y notas: mínimo 14px |
| `type.eyebrow` | `--ds-type-eyebrow` | `0.75rem` | Eyebrows y badges en mayúsculas: 12px, ls 0.08em |

## space

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `space.layout-max` | `--layout-max` | `1016px` | Ancho interior útil del contenedor (eje izquierdo 132px a 1280px) |
| `space.layout-gutter` | `--layout-gutter` | `20px` | Margen lateral mínimo en móvil (eje izquierdo 20px en 360/390/430) |
| `space.rhythm-m` | `--rhythm-m` | `48px` | Ritmo vertical entre secciones en móvil (24px pb + 24px pt) |
| `space.rhythm-d` | `--rhythm-d` | `80px` | Ritmo vertical entre secciones en escritorio (40px pb + 40px pt) |
| `space.sec-m` | `--space-sec-m` | `calc(var(--rhythm-m) / 2)` | Padding vertical por banda en móvil (24px) |
| `space.sec-d` | `--space-sec-d` | `calc(var(--rhythm-d) / 2)` | Padding vertical por banda en escritorio (40px) |
| `space.hero-top-m` | `--space-hero-top-m` | `112px` | Despeje superior del hero bajo nav fija en móvil |
| `space.hero-top-d` | `--space-hero-top-d` | `136px` | Despeje superior del hero bajo nav fija en escritorio |
| `space.gap-card-m` | `--ds-space-gap-card-m` | `16px` | Separación entre tarjetas en grids móviles |
| `space.gap-card-d` | `--ds-space-gap-card-d` | `24px` | Separación entre tarjetas en grids escritorio (>=768px) |
| `space.chat-reserve` | `--ds-space-chat-reserve` | `54px` | Padding derecho reservado en móvil para evitar solape del chat flotante |

## radius

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `radius.btn` | `--btn-radius` | `8px` | Radio de botón primario, CTA del nav y botones de cookies |
| `radius.card` | `--ds-radius-card` | `10px` | Radio de tarjetas planas y tablas apiladas (pendiente decisión de unificación futura a 8/12px) |
| `radius.pill` | `--ds-radius-pill` | `100px` | Pills de filtro en blog y badges redondeados |
| `radius.circle` | `--ds-radius-circle` | `50%` | Botón circular flotante de WebChat |

## size

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `size.btn-h` | `--btn-h` | `48px` | Alto fijo del botón primario (.btn / .btn-ink / .btn-gold) |
| `size.tap` | `--ds-size-tap` | `44px` | Alto mínimo táctil (WCAG / accessibility-review) para enlaces, footer, cookies y skip-link |
| `size.chat` | `--ds-size-chat` | `44px` | Tamaño del botón flotante de WebChat (44x44px en data-minimal-widget=1) |

## shadow

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `shadow.none` | `--ds-shadow-none` | `none` | El sistema editorial papel NO usa sombras en tarjetas ni botones (solo webchat flotante conserva sombra sutil) |

## breakpoints

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `breakpoints.grid` | — | `768px` | Paso de 1 columna móvil a grids de 2/3 columnas y ritmo escritorio |
| `breakpoints.nav` | — | `961px` | Paso de menú hamburguesa móvil a navbar horizontal escritorio |
| `breakpoints.hero-desktop` | — | `1024px` | Hero de inicio en 2 columnas con ejemplo ilustrativo a la derecha |
