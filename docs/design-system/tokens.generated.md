<!-- Generado por tools/sync-design-tokens.py desde docs/design-system/tokens.json. NO editar a mano. -->
# Tokens Design System TheIA v3.1.0 (`2026-12-07`)

## color

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `color.brand` | `--ds-color-brand` | `#483984` | Índigo de marca: botones primarios, acentos, eyebrows, fondo del menú y footer |
| `color.brand-hover` | `--ds-color-brand-hover` | `#3c2f70` | Hover de botones primarios sobre fondo claro |
| `color.ink` | `--ds-color-ink` | `#1f1b3a` | Títulos y texto fuerte sobre superficies claras |
| `color.muted` | `--ds-color-muted` | `#55526b` | Texto secundario y descripciones (contraste >= 4.5:1 sobre #ffffff y #f7f6fc) |
| `color.surface` | `--ds-color-surface` | `#ffffff` | Lienzo principal blanco y fondo de tarjetas |
| `color.surface-tonal` | `--ds-color-surface-tonal` | `#f7f6fc` | Bandas alternas de sección y hover suave de FAQ |
| `color.chip` | `--ds-color-chip` | `#f1f0f8` | Fondo de chips/etiquetas y burbuja de cliente en ejemplo de chat |
| `color.badge-bg` | `--ds-color-badge-bg` | `#f1effa` | Fondo único del componente .badge (pill con texto brand 13px 600 uppercase y punto dorado) |
| `color.border` | `--ds-color-border` | `#e4e2f0` | Borde 1px de tarjetas, divisores internos y ejemplo de chat |
| `color.border-v2` | `--ds-color-border-v2` | `#e6e3f3` | Borde 1px de tarjetas y divisores en layout ancho Home v2 |
| `color.border-secondary` | `--ds-color-border-secondary` | `#cfcbe6` | Borde 1px de botones secundarios sobre fondo claro |
| `color.rule-dark` | `--ds-color-rule-dark` | `rgba(255, 255, 255, 0.16)` | Divisores sutiles sobre menú y footer índigo |
| `color.blue-tint` | `--ds-color-blue-tint` | `#e8ecfa` | Chips azules, badge de canal y fondo del panel CTA final |
| `color.gold` | `--ds-color-gold` | `#d2b166` | Acento dorado de marca: CTA del menú/oscuro, avatar y punto de píldora (NUNCA texto sobre blanco) |
| `color.gold-hover` | `--ds-color-gold-hover` | `#dcc07b` | Hover del botón CTA dorado sobre fondo índigo |
| `color.gold-soft` | `--ds-color-gold-soft` | `#f8f0dc` | Fondo de chips dorados (ej. Google for Startups, Pack Despegue) |
| `color.gold-ink` | `--ds-color-gold-ink` | `#6b4e0c` | Texto e íconos sobre fondo gold-soft (contraste WCAG AA) |
| `color.on-gold` | `--ds-color-on-gold` | `#26204f` | Texto sobre botón dorado (contraste ~6.4:1) |
| `color.on-brand` | `--ds-color-on-brand` | `#ffffff` | Texto principal sobre fondo brand (botones primarios, burbuja TheIA, footer) |
| `color.on-brand-nav` | `--ds-color-on-brand-nav` | `#e4e1f5` | Links del menú sobre fondo brand |
| `color.on-brand-muted` | `--ds-color-on-brand-muted` | `#d6d2ee` | Texto secundario en superficies brand |
| `color.on-brand-soft` | `--ds-color-on-brand-soft` | `rgba(255, 255, 255, 0.74)` | Texto no clicable en footer índigo (tagline y copyright, contraste >= 6.0:1, sin subrayado) |
| `color.on-brand-underline` | `--ds-color-on-brand-underline` | `rgba(255, 255, 255, 0.45)` | Subrayado fino 1px visible en reposo para links del footer índigo |
| `color.focus-light` | `--ds-color-focus-light` | `#483984` | Anillo de foco visible sobre superficies claras (contraste >= 8.9:1 sobre blanco, WCAG 1.4.11) |
| `color.focus-dark` | `--ds-color-focus-dark` | `#d2b166` | Anillo de foco visible sobre menú y footer índigo (contraste >= 5.8:1, WCAG 1.4.11) |
| `color.eye-blue` | `--ds-color-eye-blue` | `#98a8d8` | Detalle decorativo (ojos del avatar en el ejemplo de chat) |
| `color.green` | `--ds-color-green` | `#15803d` | Estado positivo / confirmación sobre fondo claro |
| `color.green-bright` | `--ds-color-green-bright` | `#25D366` | Exclusivo para marca oficial de WhatsApp |

## font

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `font.heading` | `--ds-font-heading` | `"Merriweather", Georgia, serif` | Titulares H1, H2 y H3 (peso 700) |
| `font.body` | `--ds-font-body` | `"Inter", system-ui, -apple-system, sans-serif` | Cuerpo, bajadas, botones, chips, eyebrows, precios y UI (pesos 400, 500, 600, 700) |
| `font.weights-heading` | — | `700` | Peso cargado para Merriweather (display=swap) |
| `font.weights-body` | — | `400, 500, 600, 700` | Pesos cargados para Inter (display=swap) |

## type

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `type.h1` | `--type-h1` | `clamp(2.125rem, 1.35rem + 3.2vw, 3.75rem)` | H1 principal: 34px móvil a 60px escritorio en rem (WCAG 1.4.4), Merriweather 700, lh 1.15, ls -0.01em |
| `type.h2` | `--type-h2` | `clamp(1.625rem, 1.2rem + 1.8vw, 2.25rem)` | H2 de sección: 26px móvil a 36px escritorio en rem (WCAG 1.4.4), Merriweather 700, lh 1.25, ls -0.005em |
| `type.h3` | `--type-h3` | `1.125rem` | H3 de tarjeta y paso: 18px en rem, Merriweather 700, lh 1.4 |
| `type.body` | `--ds-type-body` | `1rem` | Cuerpo de texto: Inter 400, 16px en rem, lh 1.6 |
| `type.lead` | `--ds-type-lead` | `clamp(1.0625rem, 0.95rem + 0.4vw, 1.25rem)` | Bajada de hero: Inter 400, 17–20px en rem, lh 1.6, max-width 640px |
| `type.eyebrow` | `--ds-type-eyebrow` | `0.875rem` | Eyebrow legacy de sección: Inter 14px en rem, peso 600, color brand |
| `type.badge` | `--ds-type-badge` | `0.8125rem` | Componente único .badge: Inter 13px en rem, peso 600, uppercase, letter-spacing 0.06em |
| `type.meta` | `--ds-type-meta` | `0.875rem` | Metadatos, leyendas y notas legales: mínimo 14px en rem |
| `type.chip` | `--ds-type-chip` | `0.9375rem` | Texto de chips píldora: Inter 15px en rem, peso 500 |
| `type.price` | `--ds-type-price` | `clamp(2.25rem, 1.5rem + 2.5vw, 3rem)` | Cifras de precio en tarjetas: 36–48px en rem, Inter 600, lh 1, ls -0.02em |

## space

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `space.container-wide` | `--ds-space-container-wide` | `1200px` | Contenedor ancho en desktop para grillas 2/3/4 columnas que colapsan a 1 columna centrada en <=720px |
| `space.layout-max` | `--layout-max` | `720px` | Ancho máximo de lectura para texto corrido, encabezados de sección y páginas de columna única |
| `space.hero-text-max` | `--ds-space-hero-text-max` | `900px` | Ancho máximo del titular H1 en el hero |
| `space.hero-lead-max` | `--ds-space-hero-lead-max` | `640px` | Ancho máximo de la bajada y encabezados centrados de sección |
| `space.nav-max` | `--ds-space-nav-max` | `1160px` | Ancho máximo interior de la barra de navegación |
| `space.layout-gutter` | `--layout-gutter` | `24px` | Padding horizontal de contenedor en móvil y escritorio |
| `space.section-y` | `--ds-space-section-y` | `clamp(4rem, 9vw, 7rem)` | Padding vertical generoso de cada sección (64px–112px) |
| `space.hero-top-m` | `--space-hero-top-m` | `8rem` | Despeje superior del hero bajo nav fija de 80px en móvil (128px, >=47px aire bajo nav) |
| `space.hero-top-d` | `--space-hero-top-d` | `9.25rem` | Despeje superior del hero bajo nav fija de 80px en escritorio (148px, >=67px aire bajo nav) |
| `space.gap-card` | `--ds-space-gap-card` | `20px` | Separación vertical entre tarjetas apiladas |
| `space.chat-reserve` | `--ds-space-chat-reserve` | `54px` | Reserva para evitar solape del chat flotante en móvil |

## radius

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `radius.btn` | `--btn-radius` | `999px` | Botones píldora (primario, secundario, CTA menú y CTA final) |
| `radius.card` | `--ds-radius-card` | `28px` | Tarjetas apiladas, ejemplo de chat y bloques de contenido |
| `radius.card-v2` | `--ds-radius-card-v2` | `24px` | Tarjetas en grillas del layout ancho Home v2 |
| `radius.cta-panel` | `--ds-radius-cta-panel` | `40px` | Panel CTA final en fondo blue-tint |
| `radius.cta-v2` | `--ds-radius-cta-v2` | `32px` | Panel CTA final en gradiente índigo Home v2 |
| `radius.pill` | `--ds-radius-pill` | `999px` | Chips, badges y enlaces del menú |
| `radius.circle` | `--ds-radius-circle` | `50%` | Avatares, pasos numerados y botón flotante de WebChat |

## size

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `size.btn-h` | `--btn-h` | `52px` | Alto de botones del hero (primario y secundario) |
| `size.btn-nav-h` | `--ds-size-btn-nav-h` | `44px` | Alto del botón CTA dorado en la barra de navegación |
| `size.btn-cta-h` | `--ds-size-btn-cta-h` | `56px` | Alto del botón primario en el panel CTA final |
| `size.nav-h` | `--ds-size-nav-h` | `80px` | Alto de la franja de navegación índigo (logo 52px + 14px de aire arriba y abajo) |
| `size.logo-nav-h` | `--ds-size-logo-nav-h` | `52px` | Alto del logo /logo-nav.png en el menú (sin recolorear, >=14px aire vertical) |
| `size.logo-footer-h` | `--ds-size-logo-footer-h` | `96px` | Alto del logo /logo-nav.png centrado en el footer |
| `size.tap` | `--ds-size-tap` | `44px` | Alto mínimo táctil accesible (WCAG) |
| `size.chat` | `--ds-size-chat` | `44px` | Tamaño del botón flotante de WebChat |

## shadow

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `shadow.none` | `--ds-shadow-none` | `none` | Tarjetas y botones sin sombra por defecto |
| `shadow.chat-example` | `--ds-shadow-chat-example` | `0 8px 32px rgba(72, 57, 132, 0.08)` | Sombra suave en tarjeta de ejemplo de chat |
| `shadow.card-v2` | `--ds-shadow-card-v2` | `0 1px 2px rgba(31, 27, 58, 0.04), 0 12px 32px rgba(31, 27, 58, 0.06)` | Elevación sutil de tarjetas en el layout ancho Home v2 |

## breakpoints

| Token | CSS | Valor | Uso |
|---|---|---|---|
| `breakpoints.mobile` | — | `720px` | Colapso de links del menú (queda logo + CTA dorado), CTAs del hero apilados y padding compacto del panel CTA |
