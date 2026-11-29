# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Proyecto

Landing page estática para **TheIA** — atención de clientes confiable con IA para WhatsApp, Instagram DM y web, orientada a PYMEs chilenas. Vender más es una consecuencia de atender bien, no la única promesa. Desplegada en GitHub Pages en `theia.cl`.

## Arquitectura

Sitio multi-página con HTML/CSS/JS puro. Jekyll solo para el blog (`_posts/`, `_layouts/`). No hay framework, bundler ni dependencias npm.

**Páginas:**
- `index.html` — landing principal (secciones: nav, hero, problema, comparacion, features, verticales, proceso, caso, pricing, cta-final, footer)
- `funciones.html`, `precios.html`, `servicios.html`, `plataforma.html` — páginas internas
- `calculadora.html` — calculadora de ROI
- `pulse.html` — producto Pulse (copiloto del dueño)
- `privacidad.html` — política de privacidad
- `terminos.html` — términos de servicio y tratamiento de cargos de canales de terceros
- `blog/` — posts Jekyll (`_posts/`)
- `webchat-widget.js` — widget de chat web embebido, se conecta al backend TheIA vía API

**Estructura de index.html:**
- `<style>` — todos los estilos en línea, usando CSS custom properties para el sistema de diseño
- `<body>` — secciones semánticas
- `<script>` — canvas animado de red neuronal + IntersectionObserver para animaciones de scroll

## Desarrollo local

Abrir directamente en el navegador:
```bash
open index.html
```

O servir con cualquier servidor estático para evitar restricciones de CORS:
```bash
python3 -m http.server 8080
# luego visitar http://localhost:8080
```

**Tests (desde 2026-07-18; optimizado 2026-08-15):** suite Playwright mobile-first en
`tests/` (viewport default = iPhone 390×844). Corre local antes de push y en GitHub
Actions en cada push (workflow `site-tests.yml`, screenshots móviles como artifacts).

```bash
# setup una vez
python3 -m venv .venv-test && .venv-test/bin/pip install -r tests/requirements.txt
.venv-test/bin/python -m playwright install chromium
# correr (paralelo: -n 2 controlado para 35W TDP, ~50s; antes >5 min)
.venv-test/bin/python -m pytest tests/ -q -n 2
# serial (diagnóstico, ~2.5 min)
.venv-test/bin/python -m pytest tests/ -q
```

Optimización 2026-08-15: fixtures `mobile_page`/`desktop_page` son session-scope (un
contexto para toda la suite, no uno por test), waits de navegación reducidos
(150-200ms) y la suite corre en paralelo con `pytest-xdist -n 4` (igual que el CI).
Las esperas de 600ms en `test_design_contract.py`/`test_crm_page_content.py` son
intencionales (verifican animaciones) y NO deben reducirse.

Cubre: smoke de las 10 páginas, overflow horizontal móvil, errores JS, CTAs críticos
(incluido el número BLOQUEADO), links internos, regla de registro (jerga prohibida),
consistencia comercial ($250.000, demo 30 min) y sticky WhatsApp.

### Estándar Canónico de Tarjetas / Cards (Regla Dura, 2026-08-19; actualizada 2026-09-05)

**PROHIBIDO** inventar estilos inline arbitrarios o mezclar alineaciones discordantes dentro de una misma página.
1. **Alineación en Homepage (`index.html`):** Para mantener un ritmo visual predecible y escaneable (patrón en F de NN/g), TODAS las tarjetas de contenido en la home (`.specialist-card`, `.determinista-card`, `.conecta-card`, y `.theia-card` en `#servicios-especializados` y `.acompanamiento-section`) deben tener su apoyo visual, título y descripción rigurosamente alineados a la izquierda (`text-align: left`). Prohibido centrar párrafos largos o iconos en la landing home.
2. **Tarjetas de Catálogo Editorial en Subpáginas:** Las tarjetas editoriales en subpáginas (`precios.html`, `servicios.html`, etc.) gobernadas por `site-cards.css` mantienen su estructura canónica:
   - Badge `.piece-icon-wrap` de `52px × 52px`, `border-radius: 12px`, fondo `rgba(212, 175, 55, 0.08)`, borde `1px solid rgba(212, 175, 55, 0.28)` e icono en `var(--gold)` (hover: borde `var(--glass-border-gold)`). En móvil (≤768px) el icono va centrado en todas las tarjetas, también en la home (Design System 2026-10-26).
   - Título `h3` (`Merriweather`, 1.15rem, margin-bottom: 0.65rem) y descripción `p` (`Plus Jakarta Sans`, 0.9rem, line-height: 1.65, color `var(--text-sub)`).
3. **Cero Canibalización de CTAs en Secciones Teaser:** En secciones de catálogo o resumen (como `#servicios-especializados`), está prohibido agregar botones duales de agendamiento que compitan con el enlace de destino principal o saturen la vista frente al header sticky y el CTA final.
4. **Taxonomía Limpia en Footer:** Las columnas de `.footer-links-group` pertenecen exclusivamente a enlaces de páginas internas de navegación. Queda estrictamente prohibido intercalar enlaces de agendamiento (Google Calendar, botones con flecha o estilos destacados) en las listas de navegación del footer.

### Estándar de QA de Interacción Frontend (Regla Dura, 2026-08-19)

- **Prohibido validar menús/dropdowns flotantes con `.hover()` instantáneo:** Playwright teletransporta el puntero en 0ms y enmascara gaps físicos entre el trigger y el popover.
- **Simulación continua obligatoria:** Todo menú desplegable o popover debe validarse simulando el trayecto del mouse con `page.mouse.move()` en pasos interpolados desde el botón hasta la tarjeta interior, verificando que no ocurra `mouseleave` prematuro.
- **Doble gatillo mandatorio (Hover + Click Pinning):** Los dropdowns deben soportar apertura por hover con puente continuo sin gaps (padding/margin estructural) Y persistencia con clic (estado pinned) para accesibilidad y usabilidad táctil.

### El único QA que vale es el que simula el dolor del cliente real (Regla Dura, 2026-09-07 — Lección Rondanelli)

- **Prohibido conformarse con aserciones sintácticas aisladas:** Que una suite de tests o linter pase en verde no significa que el producto esté listo. Las aserciones mecánicas aisladas casi nos cuestan una cuenta comercial cuando el cliente real sufre fricciones, objeciones o inconsistencias visuales no cubiertas por tests unitarios.
- **Simulación holística de recorrido:** Todo QA, testing o verificación previa a dar por terminado un cambio debe simular el dolor, las objeciones comerciales y el flujo de navegación del cliente real de punta a punta (legibilidad, jerarquía, contrastes, escaneabilidad, copy honesto sin tecnicismos ni clichés, y ausencia de fricciones). Si el cliente real sufre o se frustra, el desarrollo está ROTO.

## Despliegue

GitHub Pages publica automáticamente desde la rama `main`. El archivo `CNAME` contiene `theia.cl` para el dominio personalizado. No se requiere ningún paso adicional — hacer push a `main` es suficiente para desplegar.

Después del workflow, comprobar que `https://theia.cl/terminos.html` responda HTTP 200. GitHub Pages sirve el mismo archivo `terminos.html` con HTTP 200 tanto en `/terminos` como en `/terminos.html`, por lo que un 301 de origen no es viable en GitHub Pages (`_redirects` no se aplica). Para evitar duplicidad de canónica en Google Search Console, todos los enlaces internos/footer, el `rel="canonical"` de `terminos.html` y `sitemap.xml` deben usar siempre **`/terminos.html`** (nunca `/terminos`).

## Transparencia de precios de canal

- La mensualidad de TheIA cubre el servicio indicado en la propuesta; WhatsApp Business es un canal de terceros operado por Meta.
- Nunca prometer que el canal es ilimitado, gratuito, con tarifa Meta fija o “sin cobro por conversación extra”. Meta puede aplicar cargos por mensajes entregados según país, categoría y sus reglas vigentes.
- La página `precios.html` debe explicar esta separación en lenguaje simple y enlazar a `/terminos.html`. Los términos y la propuesta comercial definen el tratamiento concreto de esos cargos.
- Al cambiar copy comercial, mantener la prueba `test_precios_explica_cargos_de_whatsapp_business` y actualizarla si cambia el contrato visible.

## Sistema de diseño

Variables CSS definidas en `:root` que controlan toda la paleta:

| Variable | Uso |
|---|---|
| `--bg`, `--bg2`, `--bg3` | Fondos oscuros (azul índigo profundo) |
| `--gold`, `--gold-light`, `--gold-glow` | Color de acento dorado |
| `--indigo`, `--indigo-light` | Color secundario |
| `--text`, `--text-sub`, `--text-muted` | Jerarquía tipográfica |
| `--glass`, `--glass-border`, `--glass-border-gold` | Efecto glassmorphism |

**Design System oficial (desde 2026-08-12):** documento canónico consolidado del ecosistema en `~/Vaults/Digital-Brain/04-Procesos/Plantillas/202608121018 - Design System TheIA — documento oficial consolidado del ecosistema.md` — cubre landing, blog, webchat, posts y panel admin. Especificación detallada del landing (fuente de verdad local): `~/Vaults/Digital-Brain/04-Procesos/Plantillas/Plantilla_LookFeel_theia-landing.md`.

**Tipografías (fuente de verdad en `~/Vaults/Digital-Brain/04-Procesos/Plantillas/Plantilla_LookFeel_theia-landing.md`):**

- **Merriweather** (headings) — pesos disponibles: **700, 900**
- **Plus Jakarta Sans** (cuerpo) — pesos disponibles: **400, 500, 700**

**⛔ REGLA DURA — Tipografías:**
- NO cargar otras familias de Google Fonts (no Inter, no Roboto, no Montserrat, no Poppins, etc.).
- NO usar pesos que no estén en la lista (Merriweather 800, Plus Jakarta 600 — el navegador hace fallback y se rompe la consistencia visual).
- Pesos canónicos: **Merriweather 900** para H1/H2 principales; **700** para H3/sub-headings. **Plus Jakarta 700** para botones/UI importante; **500** para cuerpo destacado; **400** para texto normal.

**⛔ REGLA DURA — Homologación Estricta de Títulos de Sección (H2) y Subtítulos (2026-09-04):**
- TODOS los títulos de sección (`h2`, `.section-title`, `.cta-final h2`) de TODAS las páginas deben compartir exactamente los mismos tokens:
  - Familia y Peso: `Merriweather 900` exclusivamente (`font-weight: 900; font-family: 'Merriweather', serif;`). PROHIBIDO degradar a 700 en H2 de sección.
  - Tamaño fluido canónico: `font-size: clamp(2rem, 3.5vw, 3rem); line-height: 1.2; letter-spacing: -0.02em; margin-bottom: 0.75rem; text-align: center; color: var(--text, #ffffff);`.
  - Spans dorados (`span.gold`, `.gold`): `color: var(--gold);` (`#d4af37`, TheIA Gold). PROHIBIDO usar `#ebca73` o `--gold-light` en títulos de sección.
  - Subtítulos (`.section-sub`): `font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.05rem; line-height: 1.65; color: var(--text-sub); max-width: 680px; margin: 0 auto 3rem; text-align: center;`.
- PROHIBIDO introducir overrides en archivos CSS secundarios (como `home-product-ui.css`, `.specialists-header h2`, `.setup-header h2`, etc.) o usar estilos inline `style="..."` que alteren el font-size o font-weight de los títulos.

**⛔ REGLA DURA — Validez XML de SVG y Consola Limpia de Navegador (2026-09-04):**
- PROHIBIDO utilizar `width="auto"` o `height="auto"` como atributos XML dentro de etiquetas `<svg>`. En la especificación XML de SVG solo se admiten longitudes numéricas o porcentajes. El valor `"auto"` dispara un error de parser en Chromium (`Error: <svg> attribute height: Expected length, "auto"`). Usar siempre CSS `style="height: auto;"` en su lugar.
- Toda prueba Playwright (`tests/conftest.py`) intercepta automáticamente `page.on("console")` de tipo error; cualquier advertencia o fallo interno del navegador en Chromium rompe la suite de tests.
- Ejecutar obligatoriamente el skill de auditoría `python3 .agents/skills/frontend-ux-review/scripts/audit_frontend_ux.py` antes de commitear. El skill está disponible de forma universal en el repositorio (`.agents/` y `.claude/`) y en los 5 agentes del ecosistema.

**⛔ REGLA DURA — Cero Emojis como Iconos Estructurales o de Tarjetas (2026-09-04):**
- PROHIBIDO utilizar emojis crudos (⚡, 🛡️, 🔌, 📊, 🌙, 🗓️, etc.) como iconos en tarjetas, contenedores visuales (`.conecta-card-icon`, `.pulse-feat-icon`, `piece-icon-wrap`, `*-icon`) o cabeceras de componentes.
- Todos los iconos estructurales de tarjetas deben ser vectores SVG homologados (Lucide / Feather / Design System) en color TheIA Gold (`stroke="currentColor"` con contenedor en `color: var(--gold, #d4af37)`), con `stroke-width="2"` y trazo limpio. Los emojis son dependientes de plataforma, no escalan con tokens de diseño y degradan la calidad visual.
- El auditor automático `audit_frontend_ux.py` y la suite de tests (`test_design_contract.py::test_no_emojis_in_card_icons_across_all_pages`) bloquean mecánicamente cualquier emoji dentro de contenedores visuales.

**⛔ REGLA DURA — Iconos de canales:**
- NO usar emojis genéricos (💬, 📷, 🌐) para representar canales oficiales en paneles visuales.
- SÍ usar SVGs inline con los logos oficiales y colores de marca: WhatsApp `#25D366`, Instagram `#E1306C`, Web `#6366F1`.

**⛔ REGLA DURA — Vistas:**
- El panel del hero y similares NO debe mostrar **sesiones de chat simuladas** (burbujas user/bot estilo chatbot). Eso refuerza la idea de TheIA como "solo un chatbot" y contradice el discurso paraguas.
- Patrón vigente (HU-WEB-036): **imagen conceptual única de orquestación**: un encargo cruza un núcleo de coordinación hacia especialistas y vuelve resuelto. Es una metáfora editorial, no una interfaz, producto ni promesa de funcionalidades.

**⛔ REGLA DURA — Widgets Flotantes y Patrón de Esquinas Opuestas (Opposite Corners Pattern):**
- **Patrón Canónico de Esquinas Opuestas:** La atención en vivo se distribuye de forma simétrica y no invasiva entre los dos canales oficiales de TheIA:
  - **Esquina inferior derecha:** Asistente WebChat propio de TheIA (`#theia-widget-btn`), círculo homologado de `52px × 52px` (mínimo touch 44px WCAG), fondo gradiente dorado de marca, ícono SVG vectorial AI Spark de `28px × 28px` y tooltip flotante *"Chatea con TheIA"* con chispa SVG (sin emoji) y halo dorado `box-shadow: 0 4px 20px rgba(212, 175, 55, 0.45)`.
  - **Esquina inferior izquierda:** Botón flotante oficial de WhatsApp (`#theia-wa-float`, `.whatsapp-float-btn`), círculo homologado de `52px × 52px` (mínimo touch 44px WCAG), fondo verde oficial `#25D366`, ícono vectorial SVG oficial en blanco `#ffffff` de `28px × 28px`, `box-shadow: 0 4px 14px rgba(37, 211, 102, 0.35)`.
- **Posicionamiento simétrico y z-index:**
  - Desktop (`min-width: 769px`): WebChat en `bottom: 24px; right: 24px;` y WhatsApp en `bottom: 24px; left: 24px; z-index: 990;`.
  - Mobile (`max-width: 768px`): WebChat en `bottom: 20px; right: 16px;` y WhatsApp en `bottom: 20px; left: 16px; z-index: 990;`.
  - Queda derogada la restricción anterior que forzaba un único widget en desktop. Ambos widgets conviven en esquinas opuestas con más de 150px de separación horizontal incluso en pantallas angostas (320px).
  - Integración obligatoria con `cc-init.js`: cuando el banner de cookies está activo, ambos botones flotantes se elevan armónicamente para no tapar el aviso legal ni quedar ocultos.
- **Atributos y accesibilidad de WhatsApp:**
  - `aria-label="Hablar con TheIA por WhatsApp"`
  - `target="_blank"` y `rel="noopener noreferrer"`
  - Enlace oficial canónico: `https://wa.me/12063858350?text=Hola%20TheIA%2C%20quiero%20consultar%20por%20atenci%C3%B3n%20con%20IA`
  - Tracking de evento CTA: `theiaTrackCTA('whatsapp-float', 'floating-btn')`.
- El frame desplegado (`#theia-widget-box`) usa header azul índigo `#0f172a` con borde dorado `#d4af37` e ícono SVG.
- Las respuestas rápidas (`.theia-quick-replies button`) usan fondo oscuro `#0f172a` con texto blanco `#ffffff` de alto contraste. PROHIBIDO usar texto dorado claro sobre fondo blanco (bajo contraste ilegible).

**Componentes reutilizables:** `.glass-card`, `.btn-gold`, `.btn-ghost`, `.btn-whatsapp`, `.section-title`, `.section-sub`, `.reveal` (animación de entrada al scroll).

**⛔ REGLA DURA — Design System formal (2026-10-26):** el design system oficial vive como artefacto «TheIA» en claude.ai (tokens, componentes, voz y refinamientos). Decisiones vigentes:
- `.btn-whatsapp`: fondo `#25D366` con texto e icono `#0f172a` (contraste 9:1). PROHIBIDO texto blanco sobre el verde (2:1).
- Radios: solo `8px`, `12px`, `18px`, `24px` y `100px` (pill), más `50%` para círculos. PROHIBIDO 6, 10, 14, 16, 20, 999px.
- Colores: solo los tokens de `:root` (`--indigo-soft: #818cf8` y `--rose: #e0667e` incluidos). PROHIBIDO hex sueltos como `#94a3b8`, `#cbd5e1`, `#141c2e`, `#10b981`; usar `var(--text-muted)`, `var(--text-sub)`, `var(--bg2)`, `var(--green)`.
- Cero emojis también en CTA y tooltips («Probar conversación en vivo», sin ✨).
- `og-image.png` usa el H1 vigente en Merriweather. `Icono_Transp.png` no es un recurso oficial.

## Responsive

- `≤960px`: colapsa grids a 1 columna, adapta y renderiza responsivamente el apoyo visual del hero debajo de los CTAs
- `≤600px`: nav simplificado, pain grid a 1 columna, footer apilado

## CTAs

- **Agenda una demo:** `https://calendar.app.google/ZDjEtqCXTJVxzi7bA` (30 minutos; CTA secundario cuando el visitante necesita revisar su caso)
- **Habla con TheIA:** el CTA principal de la home abre `theiaChatOpen()` y demuestra el producto en el WebChat propio.
- **Atribución del CTA:** siempre llamar al helper compartido `openTheiaChat('<source-estable>')`. El widget valida y envía esa fuente al backend; este guarda el primer origen del contacto sin sobrescribir una campaña existente. Usar identificadores breves en minúsculas y guiones (ejemplo: `atencion-whatsapp`), nunca copy visible ni PII.
- **WhatsApp:** `https://wa.me/12063858350` (número US +1 206 385-8350, botón secundario en hero + sticky mobile). **⛔ DECISIÓN CERRADA (2026-07-18): este número NO se cambia** — es la línea Kapso actual y no hay presupuesto para línea chilena. PROHIBIDO proponer el cambio de número en reviews, HUs o auditorías.
- **Email de contacto:** `hola@theia.cl`

## Cookies y compliance (Ley 21.719)

- **Banner de consentimiento:** `cc-init.js` (nombre genérico para evitar ad blockers). Bloquea GA4 y Meta Pixel hasta que el usuario acepte. Preferencia en cookie `theia_cookie_consent` (1 año). Empuja webchat widget y sticky WA en mobile mientras el banner está visible.
- **GA4 y Meta Pixel NO están en los HTML.** Se cargan dinámicamente desde `cc-init.js` solo con consentimiento.
- **Política de privacidad:** `privacidad.html` — 13 secciones, cumple Ley 21.719. Indexable (sin noindex).
- **Demo:** 30 minutos (no 15).

## Registro y tono del copy (regla dura, Rodrigo 2026-07-18)

La audiencia es **la persona de a pie detrás del mesón**: emprendedor, mini empresario, la dueña
de la clínica o del almacén. TODO el copy del sitio se escribe en SU lenguaje:

- ✅ Palabras de su día a día: clientes, plata, mensualidad, atender, "que no te dejen botado",
  caja, pedidos, horas, ahorro.
- ⛔ PROHIBIDO jerga startup/tech: "unicornio", "Serie A", "levantar capital", "escalar",
  "expansión a X país", "plataforma" (en el hero), "stack", "SaaS", "onboarding", anglicismos
  innecesarios. Si la gente de a pie no lo usa en una conversación normal, no va.
- Evitar ataques, comparaciones de precio no contrastadas y referencias a inversionistas. El
  diferencial se explica con atención confiable, foco PYME, implementación entendible, soporte
  cercano y transparencia de costos.
- Español chileno, tuteo, directo. Frases cortas. Cero superlativos vacíos.

**⛔ REGLA DURA — Wording, Calidad Editorial y Anti-Redundancia (2026-09-04):**
El copy visible de marketing en todas las páginas debe superar los contratos de calidad editorial basados en las mejores prácticas de UX Writing (NN/g, Torrey Podmajersky, Sarah Richards):
1. **Cero Pleonasmos y Tautologías:** Prohibido "completamente gratis", "totalmente automático", "reintentar de nuevo", "lapso de tiempo", "resumen breve", "resultado final", "planes a futuro", "solución integral completa", "bucle circular", "innovación novedosa".
2. **Cero Meta-Lenguaje Obvio de Interfaz:** Prohibido "haz clic aquí", "presiona el botón para", "a continuación te mostramos", "en esta sección puedes ver". Los botones y enlaces deben emplear verbos de acción directos ("Probar demo", "Ver catálogo", "Escribir por WhatsApp").
3. **Tuteo Chileno Estándar Consistente:** Prohibido alternar con ustedeo ("su negocio", "sus clientes", "su empresa", "usted", "comuníquese") o voseo ("tenés", "hacés", "podés"). Todo el copy de producto habla de "tú" ("tu negocio", "atiende", "conversa", "prueba").
4. **Cero Fluff y Buzzwords Vacías:** Prohibido "de última generación", "de vanguardia", "de clase mundial", "revolucionario", "sin precedentes", "disruptivo", "paradigma", "holístico", "sinergia", "customer-centric", "seamless", "game-changer".
5. **Cero AI Slop y Clichés Sintéticos de LLMs:** Prohibido fórmulas vacías como "al siguiente nivel", "desbloquear/desatar tu potencial", "empoderar", "imagina un mundo donde", "en el mundo de hoy", "el futuro es hoy", "es importante destacar", "vale la pena señalar", "diseñado meticulosamente", "la solución definitiva", "un tapiz de", "un faro de", "potencia al máximo", "transformación digital". Todo copy debe aterrizar en hechos, números y procesos operativos reales.
6. **Anti-Echoing en Párrafos:** Prohibido repetir la misma palabra clave sustantiva o verbal 3 o más veces dentro de un mismo párrafo `<p>` o bloque `<li>` sin justificación estilística.
7. **Cohesión Título ↔ Subtítulo:** El subtítulo (`.section-sub`) no debe ser un eco tautológico que repita mecánicamente las mismas palabras del título H2; debe aportar contexto explicativo, valor o justificación operativa.
8. **Integridad de Naming Canónico:** "TheIA" estricto (prohibido "Theia", "TheIa", "THEIA" fuera de razón social), "WhatsApp" estricto (prohibido "Whatsapp", "whatsap"), "Instagram", "Google Gemini", "Google Calendar", "Ley 21.719".
9. **Enforcement Mecánico:** Suite determinista `tests/test_wording_quality.py` y skill `frontend-ux-review` (`audit_frontend_ux.py`). Todo fallo bloquea el CI.

## Backlog (desde 2026-07-18)

Las HUs del sitio viven en el **mismo backlog del vault que TheIA producto** (notas `HU-WEB-*` en
`00-Inbox/UniqueNotes/`), con **épica `web`** y campo **`repo: theia-landing`** en el frontmatter.
Consultar: `python3 ~/projects/r2sport-whatsapp-bot/scripts/backlog.py --epica web`.
- Los agentes que trabajen ACÁ solo toman HUs con `repo: theia-landing`. Las demás son del producto
  (r2sport-whatsapp-bot, otros gates) — no tomarlas desde este repo.
- **Toda HU que toque front debe cumplir el Design System oficial** (`04-Procesos/Plantillas/202608121018 - Design System TheIA — documento oficial consolidado del ecosistema`): tipografías, paleta, iconos SVG, imagen conceptual de orquestación y rutas de assets. El gate incluye `tests/test_design_contract.py`.
- Cerrar una HU: mismo protocolo del vault (`estado: implementado` + `commit:` SOLO tras el deploy
  verificado en theia.cl).

### 🔒 Al pasar a prod, el vault se actualiza en la MISMA sesión (obligatorio)

El vault es la fuente de verdad del estado **real y priorizado** de TheIA. Si el frontmatter miente,
Rodrigo decide sobre datos falsos. En la nota de la HU, apenas theia.cl sirva el cambio:

1. `estado: implementado` + `commit: <hash>`.
2. **El hash se obtiene con `git rev-parse --short HEAD` (o `git log`) y se verifica con
   `git show --stat <hash>` ANTES de escribirlo.** Prohibido escribirlo de memoria o inventarlo.
3. **Si no lo sabes, `commit: ""`.** Vacío es honesto; inventado es falsificar la trazabilidad.
4. **Prohibidos los placeholders** (`docus`, `d0XX_algo`, "pendiente"): es un hash real o está vacío.
5. Reemplazar el tag de estado (`- backlog` → `- implementado`) y el `topic`.
6. Aclaraciones SOLO en `observaciones:`, nunca dentro de `estado:`.
7. Cerrar corriendo `python3 ~/.openclaw/workspace/tools/theia-hu-health/check.py` → **13/13 verde**.

**Antes de cambiar cualquier `estado`:** leer la nota **completa** (la sección
`## Decisión de portafolio` va al FINAL del cuerpo) y correr `git grep <HU-ID>`. Si el ID ya está
citado en el código, la HU está implementada y **no puede volver** a un estado activo.

> Por qué es regla y no sugerencia: la auditoría del 2026-07-27 encontró **51 HU con `commit:` que
> mentía** — 29 hashes de 40 caracteres que no existen en ningún repo del disco (uno repetido en 6
> notas) y 22 literales tipo `docus`. Los checks 12 y 13 del validador ahora bloquean ambas cosas.

## Gate de este repo (no hay pytest — el gate es otro)

Antes de commitear a `main` (main = deploy directo a theia.cl vía Pages):
1. **Auditoría Frontend & UX:** `python3 .agents/skills/frontend-ux-review/scripts/audit_frontend_ux.py` — debe salir 100% verde (0 errores, 0 warnings).
2. **Correr la suite:** `.venv-test/bin/python -m pytest tests/ -q` — verde obligatorio (incluye validación de consola limpia sin errores Chromium).
3. Servir local (`python3 -m http.server 8080`) y revisar la página tocada + home en desktop y móvil.
4. Verificar TODOS los links/CTAs tocados (no romper el link de agendar demo ni el WhatsApp).
5. **Consistencia comercial:** precios/planes/claims deben coincidir con el brochure y el system
   prompt del bot (incidente EXP-010: el bot y el material deben decir LO MISMO). Si tocas precios,
   revisa las tres fuentes.
6. Tras el push, verificar theia.cl + el run de `site-tests.yml` en Actions en vivo (Pages tarda ~1-2 min) — el deploy ES el push, no hay
   staging.

## Autoría en Git

PROHIBIDO incluir "Claude", "Claude Code", "Anthropic", o cualquier referencia a IA como autor o co-autor en commits y PRs. No usar `Co-Authored-By` con Claude. Los commits son de Rodrigo.

## 🔒 Prevención de colisiones entre agentes

Tres agentes de coding pueden editar este repo (Claude, Pi, Codex). Para evitar pisarse:
- **Siempre usar el lock antes de empezar a trabajar:**
  ```python
  from lock_agent import repo_lock, LockHeld
  with repo_lock("REPO_PATH") as info:
      # trabajar aquí
  ```
- Si ves `LockHeld`, otro agente ya está trabajando: aborta o coordiná con él.
