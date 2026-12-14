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
- **Chequeo de layout:** `python3 tools/check-site-layout.py [--changed]` — huecos, desborde, viudas, tablas, imágenes rotas; spec en `SPEC-aceptacion-web.md`.

Optimización 2026-08-15: fixtures `mobile_page`/`desktop_page` son session-scope (un
contexto para toda la suite, no uno por test), waits de navegación reducidos
(150-200ms) y la suite corre en paralelo con `pytest-xdist -n 4` (igual que el CI).
Las esperas de 600ms en `test_design_contract.py`/`test_crm_page_content.py` son
intencionales (verifican animaciones) y NO deben reducirse.

Cubre: smoke de las 10 páginas, overflow horizontal móvil, errores JS, CTAs críticos
(incluido el número BLOQUEADO), links internos, regla de registro (jerga prohibida),
consistencia comercial ($250.000, demo 30 min) y sticky WhatsApp.

### Estándar Canónico de Tarjetas / Cards (Design System v3 — 2026-12-04)

**PROHIBIDO** inventar estilos inline arbitrarios o mezclar layouts de 2 columnas en `theia.cl`.
1. **Un solo lenguaje de tarjeta:** en todas las páginas de `theia.cl` las tarjetas van apiladas en una sola columna centrada (`max-width: 720px`), fondo blanco `#ffffff`, borde `1px solid var(--ds-color-border)` (`#e4e2f0`), radio `28px`, sin sombra (salvo la tarjeta del ejemplo de chat del hero con `0 8px 32px rgba(72, 57, 132, 0.08)`). Ver `docs/design-system/DESIGN-SYSTEM.md`.
2. **Cero Canibalización de CTAs:** un solo botón primario píldora (`radius 999px`, `#483984` / `#ffffff`, «Agenda una demo») por vista; botones secundarios en borde `#cfcbe6` y texto `#483984`.
3. **Taxonomía Limpia en Footer:** `_includes/footer-minimal.html` es la única fuente de verdad (sincronizado con `tools/sync-layout.py`), en índigo `#483984` centrado con filas horizontales con wrap y `/logo-nav.png` a `96px`. Prohibido definir `.footer-bottom` en `<style>` inline por página.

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

## Design System v3 — `theia.cl` (Índigo & Dorado Minimalista, canónico desde 2026-12-04)

- **Documento canónico:** `docs/design-system/DESIGN-SYSTEM.md`
- **Fuente única de tokens:** `docs/design-system/tokens.json` → sincronizada hacia `site-layout.css`, `docs/design-system/tokens.generated.md` y `docs/design-system/referencia.html` con `python3 tools/sync-design-tokens.py` (`--check` en CI).
- **Look & feel vigente (`theia.cl` todas las páginas + blog + plantillas):** lienzo `#ffffff` (`--ds-color-surface`), banda alterna `#f7f6fc` (`--ds-color-surface-tonal`), índigo de marca `#483984` (`--ds-color-brand`) en botones primarios, menú y footer, dorado `#d2b166` (`--ds-color-gold`, nunca como texto sobre blanco) en CTA menú/avatar/chips, azul claro `#e8ecfa` (`--ds-color-blue-tint`) en panel CTA final (`radius 40px`), una sola columna centrada (`max-width: 720px`, sin secciones en 2 columnas), `Merriweather 700` en títulos + `Inter 400/500/600/700` en el resto (`rem`, `display=swap`), botones píldora (`999px`, `52px` hero / `44px` nav / `56px` CTA final), tarjetas apiladas (`radius 28px`, borde `1px solid #e4e2f0`, sin sombra salvo ejemplo de chat), foco accesible `#483984` sobre claro y `#d2b166` sobre índigo.
- **Validez XML de SVG y Cero Emojis:** prohibido `width="auto"` / `height="auto"` en `<svg>` y prohibido usar emojis en UI/copy. Ejecutar `audit_frontend_ux.py`, `tools/audit-unificacion.py --contrast`, `tools/audit-redundancia.py --strict-cross`, `tools/check-site-layout.py` y `pytest tests/ -q -n 2`.
- **Historial:** v1 Oscuro (2026-08-12) y v2 Papel Editorial (2026-12-04) quedan deprecados por v3.0.0.

## Responsive

- `≤960px`: colapsa grids a 1 columna, adapta y renderiza responsivamente el apoyo visual del hero debajo de los CTAs
- `≤600px`: nav simplificado, pain grid a 1 columna, footer apilado

## CTAs

- **Agenda una demo:** `/agendar/` en la misma pestaña (página dedicada con el calendario de Google Calendar embebido para una demo de 30 minutos; el enlace directo del calendario solo vive en el botón de respaldo «Abrir el calendario» de `/agendar/`). La conversión de Google Ads se mide como visita a `/agendar/`.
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
- **Toda HU que toque front debe cumplir el Design System v3** (`docs/design-system/DESIGN-SYSTEM.md` y `docs/design-system/tokens.json`): tipografías (`Merriweather 700` + `Inter`), paleta de marca índigo/dorado, columna única centrada `720px` y rutas de assets. El gate incluye `tests/test_design_system_v3.py` y `tests/test_design_contract.py`.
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
