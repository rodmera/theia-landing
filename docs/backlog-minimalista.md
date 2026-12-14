# Backlog de Desarrollo — Rediseño Minimalista de `theia.cl`

**Rama de trabajo:** `gbot/landing-minimalista` (no tocar `main`; sin force-push; sin despliegue a producción hasta aprobación del release candidate).  
**Insumos base:** landing actual (`index.html`, `servicios.html`, `site-nav.css`, `site-nav.js`, `site-footer.css`, `pricing.md`, `AGENTS.md`), suite Playwright en `tests/` e informe de referentes (`~/.openclaw/workspace/projects/theia-landing-referentes/informe.md`).  
**Objetivo de Versión 1 (v1):** pasar de un sitio denso centrado en "agentes de ventas por WhatsApp" y megamenús por industria a una landing **minimalista, editorial, anti-slop y mobile-first (360/390 px)** centrada en servicios de IA para **empresas y particulares** (configuración, integración y rendimiento del gasto), con el **Pack Despegue ($50.000 + IVA, 100% abonable)** y la **suscripción desde $250.000 + IVA/mes con CRM incluido** visibles y claros, más limpieza de navegación, footer y `/servicios.html`.

---

## 1. Decisión de Sistema Visual Anti-Slop

El rediseño abandona el look genérico de "landing SaaS oscura con glassmorphism, brillo índigo y tarjetas idénticas con ícono" y adopta una **estética editorial sobria** inspirada en los patrones de jerarquía y aire de *Dust*, *Lindy*, *Tooliva* y *Flowful*, manteniendo la identidad cromática base y tipográfica de TheIA para preservar continuidad con las subpáginas existentes.

### 1.1 Paleta sobria editorial (pocas decisiones de color)

Superficie **oscura editorial mate** (conservando la familia cromática canónica de `:root` para no fracturar el sitio entre v1 y v2, pero eliminando el azul-morado genérico y el vidrio traslúcido):

| Token | Valor | Rol estricto |
|---|---|---|
| `--bg` | `#0f172a` | Lienzo principal mate, sin ruido ni gradientes radiales morados/azules |
| `--bg2` | `#162033` (o `#1e293b` en superficies secundarias) | Superficie de contraste plano (1 tono arriba), sin `backdrop-filter` |
| `--hairline` | `rgba(255, 255, 255, 0.12)` | Divisores estructurales `1px` entre bloques y filas |
| `--text` | `#ffffff` | Títulos y datos principales (contraste > 15:1) |
| `--text-sub` | `rgba(255, 255, 255, 0.78)` | Cuerpo legible (subido desde `0.70` para mejor lectura móvil) |
| `--text-muted` | `rgba(255, 255, 255, 0.57)` | Metadatos, notas de IVA/Meta y pie (contraste ≥ 4.5:1) |
| `--gold` | `#d4af37` | Único acento de marca: botón CTA primario, acento editorial puntual y estado activo |
| `--gold-light` | `#ebca73` | Hover de CTA y enlaces de énfasis sobre fondo oscuro |
| `--green` | `#25D366` | Exclusivo para botón flotante / marca WhatsApp (con texto `#0f172a` en `.btn-whatsapp`, contraste 9:1) |

- **Prohibido en v1:** `--indigo`, `--indigo-light`, `--indigo-soft`, gradientes radiales morados/azules (`radial-gradient(... rgba(79,70,229,...))`), `backdrop-filter: blur(...)` en tarjetas de contenido, sombras difusas repetidas en cada caja, `body::before` con patrón de ruido y hex sueltos fuera de `:root`.
- **Radios permitidos (contrato vigente):** solo `8px`, `12px`, `18px`, `24px`, `100px` y `50%`. En v1 editorial se privilegian `8px` y `12px` más líneas divisorias limpias de `1px`.

### 1.2 Tipografía y jerarquía

Se mantienen estrictamente las familias y pesos canónicos cargados en el sitio (validados por `tests/test_design_contract.py`):

- **Merriweather:** `700` (subtítulos H3, citas, cifras destacadas) y `900` (H1 y H2).
- **Plus Jakarta Sans:** `400` (cuerpo), `500` (subtítulos y navegación), `700` (botones, etiquetas, precios).
- **Restricciones de escala y lectura:**
  - `H1`: 5–10 palabras, `max-width: 18ch` a `22ch`, `clamp(2rem, 4.2vw, 3.35rem)`, `line-height: 1.12`, alineado a la izquierda.
  - `H2`: `Merriweather 900`, `clamp(1.65rem, 3vw, 2.35rem)`, `line-height: 1.18`, alineación izquierda editorial (sin centrar títulos largos).
  - Cuerpo: mínimo `1rem` (`16px`) en móvil y `1.05rem` en desktop, `line-height: 1.65`, medida máxima `62ch`.

### 1.3 Composición editorial y anti-slop

- **Asimetría deliberada:** cada bloque tiene una estructura propia acorde a su función; se prohíben secciones simétricas intercambiables.
  - Bloque 1 (Hero): alineado a la izquierda, sin badge/pastilla superior con punto pulsante, sin video pesado ni animación de canvas, 1 solo botón CTA primario + 1 enlace de texto secundario + línea de precio del Pack Despegue.
  - Bloque 2 (Empresas vs. Particulares): división editorial de 2 columnas con divisor vertical `1px` y lista concreta de tareas, sin cajas infladas ni íconos decorativos.
  - Bloque 3 (3 servicios: Configuramos, Integramos, Hacemos rendir el gasto): **lista editorial numerada (`01`, `02`, `03`) con filas horizontales separadas por `1px`**, prohibiendo explícitamente la grilla repetida de 3 tarjetas con ícono cuadrado y título idénticas.
  - Bloque 4 (Cómo funciona): secuencia lineal en 4 pasos numerados con plazos honestos.
  - Bloque 5 (Precios): 2 piezas asimétricas (puerta de entrada Pack Despegue `$50.000 + IVA` + operación mensual `desde $250.000 + IVA/mes`), sin tercera columna inventada.
  - Bloque 6 (Prueba y control humano): bloque editorial con afirmación concreta de verificación sobre datos reales + principio "la IA prepara, la persona decide", sin rubros protagonizando.
  - Bloque 7 (FAQ corto): acordeón nativo `<details>/<summary>` de 5 preguntas (sin JS pesado).
  - Bloque 8 (Cierre): titular breve + el mismo CTA primario del hero, una sola vez más.
- **Lista negra anti-slop (aplicación estricta):**
  - Cero gradientes morados/azules genéricos.
  - Cero glassmorphism repetido en tarjetas.
  - Cero hero centrado con badge/pastilla y 3 botones compitiendo.
  - Cero grillas de 3 tarjetas con ícono y título idénticas.
  - Cero bentos idénticos ni sombras suaves en todos los elementos.
  - Cero emojis en todo el HTML visible (incluyendo `data-welcome` del widget y cabeceras; reemplazar `¡Hola! 👋` por `Hola, ¿en qué te ayudamos hoy?`).
  - Cero popup de salida (`#exit-overlay` eliminado del DOM, CSS y JS).
  - Cero franja de logos de modelos (OpenAI, Anthropic, Gemini, DeepSeek, Llama, LangChain, Langfuse, MCP, Ollama fuera de la home).
  - Cero copy genérico LLM ("potencia tu negocio", "al siguiente nivel", "transformación digital", "solución definitiva").

### 1.4 Reglas Mobile-First (360 px y 390 px primero)

- **Diseño base en CSS sin media queries para `360px–390px`**, escalando con `min-width: 768px` (tablet) y `min-width: 1024px` (desktop).
- **Above-the-fold a 360×640 y 390×844:** logo compacto (`height: 44px` en móvil, `56px` en desktop), navbar compacto (`≤ 72px` de alto en móvil), H1 breve, bajada de 2 líneas, **CTA primario completo y visible sin scroll** y línea del Pack Despegue en el primer pliegue.
- **Áreas táctiles:** todo enlace/botón interactivo `min-height: 44px` y `min-width: 44px`.
- **Rendimiento:** sin `<video>` ni assets pesados en el hero; retirar de `index.html` las ~3.500 líneas de CSS inline legacy muerto (`.chat-msgs`, `.orbit-section`, `.pain-grid`, `.comparacion`, `.supervisa`, `.pulse-spotlight`, `.exit-popup`) y el JS muerto (calculadora ROI inline, waitlist/newsletter y exit-intent).
- **Widgets flotantes:** mantener el patrón de esquinas opuestas (`#theia-wa-float` abajo-izquierda y `#theia-widget-btn` abajo-derecha, `52×52px`, integrados con `cc-init.js`) y quitar `data-auto-open="30000"` si compite con la lectura móvil inicial (mantener `data-prechat="true"` para cumplir `test_prechat_contract.py`).

---

## 2. Qué se Corta vs. Qué se Conserva vs. Qué se Reescribe

### 2.1 Qué se CORTA (en v1)

| Elemento actual | Ubicación | Motivo del corte |
|---|---|---|
| Megamenús desplegables `Soluciones` (8 tarjetas) y `Recursos` (10 tarjetas) + sección móvil `Industrias & Casos` en el nav | `index.html`, `servicios.html`, `site-nav.css`, `site-nav.js` | Saturan la navegación y anclan el sitio en rubros y módulos internos. |
| Popup de salida `#exit-overlay` (DOM, CSS, JS y emoji `👋`) | `index.html` (líneas 3135–3210, 4755–4765, 4850–4910) | Patrón intrusivo; ya estaba con `ENABLE_EXIT_INTENT = false`, pero dejaba peso muerto y emoji en DOM. |
| Franja de logos de modelos y librerías (`OpenAI`, `Anthropic`, `Gemini`, `DeepSeek`, `Llama`, `LangChain`, `Langfuse`, `MCP`, `Ollama`) | `index.html` (`#servicios-especializados .conecta-logos-wrap`) | Jerga de pila técnica que no ayuda a empresas ni particulares. |
| Badge de NVIDIA Inception en el primer pliegue del hero | `index.html` (`.hero-trust-strip`) | Compite con el CTA y agrega un bloque legal de 3 líneas en el pliegue inicial. Se conserva en `/nosotros.html`. |
| Bloque "Háblale a TheIA" con reproductor de audio mock y 3 tarjetas de rubros (`Talleres Mecánicos`, `Servicios & Consultoría`, `Comercio & Talleres`) | `index.html` (`#facil`) | Refuerza rubros específicos y sugiere producto de voz. |
| Bloque de 6 tarjetas de agentes especialistas + diagrama animado pesado "El Cerebro de tu Negocio" | `index.html` (`#agentes-especialistas`, `#arquitectura`) | Sobrecarga la home con narrativa de "ecosistema de agentes de WhatsApp". |
| Tarjeta **"Atención por Voz & Procesamiento de Notas de Audio"** y referencia "Voz" en Eje 3 | `servicios.html` | Restricción de negocio: no se ofrecen llamadas ni conversaciones de voz con IA. |
| Bloque técnico **"Graph Engineering vs. Loops"** (`Los bucles dan vueltas. Los grafos avanzan`) y jerga (`Revisión Adversarial`, `Vigilancia Efímera`, `Conectores Zero-Prompt`, `Document AI`, `Orquestación Multi-Agente`) | `servicios.html` | Jerga técnica pesada fuera del camino comercial (la arquitectura técnica ya tiene su página `/orquestacion`). |
| Promesa sin evidencia `"reducir tu factura entre un 30% y un 50%"` | `servicios.html` (`#consultoria`) | Contradice la decisión de no sostener porcentajes sin casos medidos (ya eliminada en `precios.html`). |
| Menciones y enlace a **LinkedIn** en el footer y `sameAs` | `index.html`, `servicios.html` (y propagación a páginas en v2) | Restricción de negocio: no mencionar LinkedIn. |
| CSS inline muerto (~3.500 líneas) y JS inline muerto (calculadora ROI, newsletter/waitlist) | `index.html` | Bloat heredado que encarece mantenimiento y peso de carga. |

### 2.2 Qué se CONSERVA (invariantes de negocio, SEO y operación)

| Elemento | Detalle / Contrato que NO se rompe |
|---|---|
| **Precios oficiales** | **Pack Despegue:** `$50.000 CLP + IVA`, pago único, `100% abonable` a la suscripción, auditoría de 1 canal en vivo + 1 análisis de Compra Ágil de Mercado Público en 72 h hábiles (`/auditoria-contactabilidad`). **Suscripción mensual:** `desde $250.000 CLP + IVA/mes`, `CRM incluido`, `$0 por usuario adicional`, sin permanencia. Consistente con `pricing.md`, `precios.html`, `auditoria-contactabilidad.html` y JSON-LD (`"price": "250000"`). |
| **Transparencia canal Meta** | Aclaración simple de que WhatsApp Business es un canal de terceros operado por Meta (puede cobrar por mensajes entregados) con enlace a `/terminos.html`. |
| **CTAs y canales bloqueados** | WhatsApp `https://wa.me/12063858350` (número US bloqueado por decisión cerrada), agendamiento vía `/agendar/` en la misma pestaña (demo de **30 minutos** con calendario embebido; el link corto de Google Calendar solo vive como botón de respaldo en `/agendar/` y la conversión de Google Ads se mide como visita a `/agendar/`), email `hola@theia.cl`, helper `webchat-cta.js` + widget `admin.theia.cl/static/js/webchat-widget.js` con `data-prechat="true"`. |
| **SEO técnico y URLs vivas** | Todas las URLs actuales siguen respondiendo HTTP 200 (no se borran páginas de industria ni de producto). `rel="canonical"` intactos. `/terminos.html` con extensión `.html` en todos los enlaces internos, footer, canonical y `sitemap.xml` (`test_gsc_canonical_terminos.py`). Sin alias duplicados en `sitemap.xml`. |
| **Compliance y privacidad** | `cc-init.js` (consentimiento Ley 21.719 antes de cargar GA4/Meta Pixel), páginas legales genéricas sin región de hosting ni listas nominales de subprocesadores (`test_fase_b_contracts.py`), CSP permitiendo `admin.theia.cl`. |
| **Principio de control humano** | "La IA prepara y ordena; tú decides y apruebas" + integración a herramientas existentes sin obligar a cambiar de software. |
| **Sello único de respaldo** | Google for Startups (sutil en el hero o pie de hero; NVIDIA queda en `/nosotros.html`). |

### 2.3 Qué se REESCRIBE (en v1)

| Superficie | Cambio exacto |
|---|---|
| **Navbar (`site-nav.css`, `site-nav.js`, markup en `index.html` y `servicios.html`)** | Navegación plana y minimalista sin megamenús: Logo + 3 enlaces directos (`Servicios` `/servicios`, `Precios` `/precios`, `Nosotros` `/nosotros`) + 1 CTA único (`Agenda una demo`). En móvil (`≤ 960px`): drawer simple con esos mismos 4 destinos + enlace directo al Pack Despegue (`/auditoria-contactabilidad`), sin árbol de industrias ni 20 links repetidos. |
| **Footer (`site-footer.css`, markup en `index.html` y `servicios.html`)** | Footer limpio de 3 columnas compactas (Marca + descripción corta; Navegación esencial: Servicios, Precios, Pack Despegue, Nosotros, Blog; Contacto: `hola@theia.cl`, WhatsApp `+1 (206) 385-8350`, Instagram `@theiacl_`, **sin LinkedIn**) + barra legal (`/privacidad`, `/terminos.html`, `/confianza`). |
| **Home (`index.html` + nueva hoja `home-minimal.css`)** | Reescritura completa a **8 bloques editoriales mobile-first**: (1) Hero corto, (2) Empresas y Particulares, (3) 3 servicios [Configuramos, Integramos, Hacemos rendir el gasto], (4) Cómo funciona en 4 pasos, (5) Precios con Pack Despegue + Suscripción, (6) Prueba y control humano, (7) FAQ corto de 5 preguntas, (8) Cierre con CTA único. Meta `<title>`, `description`, OG, Twitter y JSON-LD actualizados a configuración/integración/ahorro de IA para empresas y particulares (conservando `"price": "250000"`, `Módulo CRM` en el alcance y quitando LinkedIn de `sameAs`). |
| **Servicios (`servicios.html`)** | Reestructuración alineada a los 3 ejes claros de la home (**Configuramos**, **Integramos**, **Hacemos rendir el gasto**) + acompañamiento práctico para empresas y particulares. Se elimina por completo Voz IA, Graph Engineering vs. Loops, jerga de laboratorio y el claim no medido de "30% a 50%". |
| **Metadatos IA (`llms.txt`, `llms-full.txt`)** | Alinear el resumen superior y las entradas de Homepage y `/servicios` al nuevo posicionamiento (empresas y particulares: configuración, integración y control de gasto de IA), manteniendo precios exactos, `/terminos.html`, sin nombres de competidores ni menciones a voz IA. |

---

## 3. Épicas e Ítems Priorizados (Orden Exacto de Ejecución)

### Versión 1 (v1 — Alcance de esta iteración en `gbot/landing-minimalista`)

Orden estrictamente secuencial para avanzar con commits chicos, atómicos y siempre en verde.

#### Épica E1 — Base Visual Anti-Slop, Navegación Minimalista y Footer Limpio

| Orden | ID | Ítem | Archivos principales |
|---|---|---|---|
| 1 | **V1-01** | **Tokens editoriales y hoja base minimalista (`tokens-minimal.css`)**: definir `:root` sobrio mate (sin índigo ni glassmorphism), escala tipográfica mobile-first `360/390px`, botones canónicos (`.btn-gold`, `.btn-whatsapp`, enlace editorial `.link-editorial`), foco accesible y utilidades de layout asimétrico. | `tokens-minimal.css` (nuevo) |
| 2 | **V1-02** | **Navbar minimalista mobile-first**: simplificar `site-nav.css` y `site-nav.js` para barra plana sin dropdowns (`Servicios`, `Precios`, `Nosotros` + CTA único `Agenda una demo`), altura compacta (`≤ 72px` móvil, `≤ 84px` desktop), logo proporcionado (`44px` móvil / `56px` desktop) y drawer móvil limpio (5 enlaces + CTA, áreas táctiles `≥ 44px`). Mantener compatibilidad con páginas internas aún no migradas hasta v2 (o propagar el markup mínimo si los tests globales de nav lo exigen; ver §4). | `site-nav.css`, `site-nav.js`, `index.html`, `servicios.html` |
| 3 | **V1-03** | **Footer limpio sin LinkedIn**: actualizar `site-footer.css` y el footer en `index.html` y `servicios.html` a 3 columnas balanceadas (Marca, Enlaces clave, Contacto con email/WhatsApp/Instagram sin LinkedIn) + barra legal con `/privacidad`, `/terminos.html` y `/confianza`. | `site-footer.css`, `index.html`, `servicios.html` |

#### Épica E2 — Home Minimalista Mobile-First de 8 Bloques (`index.html`)

| Orden | ID | Ítem | Archivos principales |
|---|---|---|---|
| 4 | **V1-04** | **Limpieza de `index.html` + SEO/JSON-LD + Bloque 1 (Hero) y Bloque 2 (Empresas / Particulares)**: eliminar CSS/JS inline muerto, popup `#exit-overlay`, emoji del widget y franja de modelos. Implementar `<head>` limpio (title/meta/OG/JSON-LD con `"price": "250000"`, sin LinkedIn en `sameAs`), Hero corto alineado a la izquierda (H1 ≤ 10 palabras, bajada concreta, 1 CTA primario `Agenda una demo` + enlace secundario a `Pack Despegue $50.000 + IVA`, sello único Google for Startups) y Bloque 2 con dos caminos nítidos: **Empresas** y **Particulares / Independientes**. | `index.html`, `home-minimal.css` (nuevo) |
| 5 | **V1-05** | **Bloque 3 (3 Servicios) y Bloque 4 (Cómo funciona)**: construir la lista editorial numerada `01 Configuramos`, `02 Integramos`, `03 Hacemos rendir el gasto` (sin grilla de 3 tarjetas con ícono) con 1 ejemplo cotidiano cada una y enlace a `/servicios`; seguido del flujo lineal de 4 pasos (1. Diagnóstico, 2. Configuración e integración con tus datos reales, 3. Prueba con tu visto bueno, 4. Operación mensual o acompañamiento). | `index.html`, `home-minimal.css` |
| 6 | **V1-06** | **Bloque 5 (Precios), Bloque 6 (Prueba y control humano), Bloque 7 (FAQ 5 preguntas) y Bloque 8 (Cierre)**: presentar las 2 piezas de precio reales (**Pack Despegue $50.000 + IVA, 100% abonable, 72 h hábiles** y **Suscripción desde $250.000 + IVA/mes, Módulo CRM incluido, $0 por usuario adicional**, con nota de cargos WhatsApp Business y enlace a `/terminos.html`); bloque de verificación sobre datos reales + control humano (sin industrias); `<details>` nativo con las 5 preguntas clave (incluyendo "¿Sirve si soy independiente?"); y cierre con el mismo CTA primario. | `index.html`, `home-minimal.css` |

#### Épica E3 — Limpieza de `/servicios.html` y Metadatos IA

| Orden | ID | Ítem | Archivos principales |
|---|---|---|---|
| 7 | **V1-07** | **Reescritura limpia de `/servicios.html`**: aplicar el mismo sistema editorial minimalista y los 3 pilares (**Configuramos**, **Integramos**, **Hacemos rendir el gasto**) con sección explícita para empresas y particulares. Cortar "Atención por Voz", "Graph Engineering vs. Loops", jerga técnica pesada y el porcentaje "30% a 50%". Mantener enlace a `/orquestacion` solo como nota discreta para perfiles técnicos y enlace visible al Pack Despegue y `/precios`. | `servicios.html`, `tokens-minimal.css` |
| 8 | **V1-08** | **Sincronización de `llms.txt` y `llms-full.txt`**: actualizar la descripción principal, entrada de Homepage y `/servicios` al nuevo foco (empresas y particulares, configuración/integración/control de gasto), manteniendo precios, `/terminos.html`, sin voz IA ni nombres de competidores. | `llms.txt`, `llms-full.txt` |

#### Épica E4 — Alineación de Tests, Auditoría Anti-Slop y Evidencia v1

| Orden | ID | Ítem | Archivos principales |
|---|---|---|---|
| 9 | **V1-09** | **Alineación de contratos de tests en `tests/` y auditor UX**: actualizar los tests obsoletos acoplados al megamenú, al hero viejo, a la franja de modelos, a LinkedIn en footer y al catálogo de 10 cards de `/servicios.html`, agregando tests específicos de la v1 minimalista (CTA above-the-fold a 360px y 390px, 8 bloques, Empresas/Particulares, Pack Despegue visible, cero voz IA, cero LinkedIn, cero popup). Correr `pytest tests/ -q -n 2` y `audit_frontend_ux.py`. | `tests/` (ver mapa exacto en §4), `.agents/skills/frontend-ux-review/scripts/audit_frontend_ux.py` (si requiere ajuste de regla H2) |
| 10 | **V1-10** | **Capturas de evidencia v1 y verificación manual/Gate 2**: generar capturas completas de home en `screenshots/v1/` a `390px` y `1280px` (más verificación a `360px`), documentar comando local de vista previa (`python3 -m http.server 8080`) y validar con Gate 2 senior/Neon sin bloqueadores. | `screenshots/v1/` |

---

### Fases Posteriores (v2+ — Fuera de v1, tras feedback de GBot/Rodrigo)

#### Épica E5 (v2) — Propagación del Navbar y Footer Minimalistas al Resto del Sitio
- **V2-01:** Reemplazar el megamenú y el footer de 4 columnas con LinkedIn en las páginas internas restantes (`precios.html`, `auditoria-contactabilidad.html`, `nosotros.html`, `funciones.html`, `casos.html`, `criterios.html`, `calculadora.html`, `blog/index.html`, `_layouts/post.html` y páginas de producto/verticales), unificando el sitio completo y eliminando CSS/JS legacy de popovers.
- **V2-02:** Alinear `precios.html` y `auditoria-contactabilidad.html` al sistema visual editorial anti-slop (`tokens-minimal.css`), manteniendo intactos todos los textos legales y de cargos Meta.

#### Épica E6 (v3) — Consolidación de Páginas Secundarias y Redirecciones
- **V3-01:** Evaluar con Rodrigo qué páginas de industria (`/salud`, `/automotriz`, `/comercio`, `/inmobiliaria`, `/servicios-pyme`, `/salud-publica`, `/mercado-publico`) permanecen indexadas como landings SEO pasivas y cuáles consolidar (con redirección en `_redirects` / meta refresh compatible con GitHub Pages si se mueve alguna URL).
- **V3-02:** Evaluar incorporación de prueba social nominada (1–2 casos reales con métricas verificadas) en el Bloque 6 de la home y regenerar `og-image.png` con el nuevo H1 en Merriweather.

---

## 4. Criterios de Aceptación Verificables y Mapa de Tests

### 4.1 Criterios de aceptación por ítem (v1)

- **V1-01 (`tokens-minimal.css`):**
  - Solo carga/declara `Merriweather` (`700`, `900`) y `Plus Jakarta Sans` (`400`, `500`, `700`).
  - Cero `backdrop-filter`, cero gradientes morados/azules (`#4f46e5`, `#6366f1`, `#818cf8`), cero hex sueltos fuera de `:root`, solo radios permitidos (`8px`, `12px`, `18px`, `24px`, `100px`, `50%`).
- **V1-02 (Navbar minimalista):**
  - En desktop (`1280×800`), navbar en 1 sola fila (`height < 100px`), `.menu-toggle` oculto, 3 enlaces directos (`Servicios`, `Precios`, `Nosotros`) + 1 botón `.site-nav__demo` (`Agenda una demo`), cero popovers/megamenús en `index.html` y `servicios.html`.
  - En móvil (`360×640` y `390×844`), navbar `height ≤ 76px`, `.menu-toggle` `≥ 44×44px`, drawer abre/cierra con clic y tecla `Escape`, cero enlaces duplicados a `/nosotros`, cero scroll horizontal.
- **V1-03 (Footer limpio):**
  - En `index.html` y `servicios.html`: cero enlaces o texto `LinkedIn` / `linkedin.com`; contiene `hola@theia.cl`, `wa.me/12063858350`, `@theiacl_`, `/privacidad`, `/terminos.html` (con `.html`) y `/confianza`.
  - Sin overflow horizontal a `360px`, `390px` y `1280px`; sin colisión con `#theia-wa-float` ni `#theia-widget-btn`.
- **V1-04 (Hero + Empresas/Particulares + limpieza `index.html`):**
  - `index.html` sin `#exit-overlay`, sin franja de logos de modelos, sin `nvidia-inception-program-badge.png`, sin emojis en HTML visible ni en `data-welcome`.
  - A `360×640` y `390×844`: `<h1>` + bajada + CTA primario completo están dentro del viewport inicial (`bottom ≤ 640px` / `844px`, sin scroll) y con clearance `≥ 15px` bajo el navbar fijo.
  - Bloque 2 muestra explícitamente ambos caminos (**Empresas** y **Particulares / Independientes**) sin mencionar rubros específicos.
- **V1-05 (3 Servicios + Cómo funciona):**
  - Exactamente 3 servicios (**Configuramos**, **Integramos**, **Hacemos rendir el gasto**) en layout editorial numerado (no grilla de 3 tarjetas con ícono cuadrado).
  - Flujo de 4 pasos claro, con mención a datos reales y aprobación humana, sin jerga prohibida (`test_wording_quality.py` y `test_registro_sin_jerga` en verde).
- **V1-06 (Precios + Prueba/Control + FAQ + Cierre):**
  - Visibles en home: `$50.000` + IVA (`100% abonable`, `72 horas hábiles`, enlace a `/auditoria-contactabilidad`), `desde $250.000` + IVA/mes, `Módulo CRM` incluido, `$0 por usuario adicional`, nota de WhatsApp Business (Meta) con enlace a `/terminos.html`.
  - JSON-LD declara `"price": "250000"` y no incluye `"linkedin.com"` ni `FAQPage` invisible.
  - FAQ con 5 `<details>` funcionales por teclado/clic, incluyendo la pregunta para independientes/particulares.
  - Cierre con el mismo CTA primario (`Agenda una demo`, `/agendar/`, `30 minutos`, misma pestaña).
- **V1-07 (`/servicios.html`):**
  - Cero apariciones de `"Atención por Voz"`, `"Notas de Audio"`, `"Graph Engineering"`, `"Los bucles dan vueltas"`, `"Vigilancia Efímera"`, `"Conectores Zero-Prompt"`, `"Revisión Adversarial"`, `"30% y un 50%"` ni `"LinkedIn"`.
  - Estructura en 3 servicios (**Configuramos**, **Integramos**, **Hacemos rendir el gasto**) + cobertura para empresas y particulares + enlace al Pack Despegue y `/precios`.
  - Cero overflow a `360px` / `390px` / `1280px` y cero errores en consola Chromium.
- **V1-08 (`llms.txt` / `llms-full.txt`):**
  - Coherentes con el nuevo posicionamiento y precios oficiales (`$50.000` + IVA abonable, `desde $250.000` + IVA/mes), `/terminos.html` intacto, sin nombres de competidores ni menciones a voz IA.
- **V1-09 y V1-10 (Tests, Auditor y Capturas):**
  - `.venv-test/bin/python -m pytest tests/ -q -n 2` → **100% verde**.
  - `python3 .agents/skills/frontend-ux-review/scripts/audit_frontend_ux.py` → **0 errores, 0 warnings**.
  - Capturas completas generadas en `screenshots/v1/` (`home-390.png`, `home-1280.png`, más verificación `360px`).

---

### 4.2 Mapa exacto de tests existentes en `tests/`

#### A. Tests que DEBEN mantenerse verdes SIN relajar contratos (invariantes)

| Archivo en `tests/` | Qué protege |
|---|---|
| `tests/test_gsc_canonical_terminos.py` | `/terminos.html` con extensión `.html` en sitemap, canonical, OG, JSON-LD y todos los enlaces internos/footer. |
| `tests/test_fase_b_contracts.py` | Tarifa unificada (`$50.000` abonable, `desde $250.000`, `CRM incluido`, sin tiers contradictorios ni `30% y un 50%`) y legales genéricos sin región de hosting ni subprocesadores nominales. |
| `tests/test_fase_a_contracts.py` | Integridad estructural, `skip-link`, contraste `--text-muted`, sin tooling interno (`Herdr`, `Agent Harness`, `Hermes Agent`), sin alias en `sitemap.xml`, sin `FAQPage` JSON-LD invisible en `index.html`. |
| `tests/test_wording_quality.py` | Cero pleonasmos, fluff, AI slop, meta-lenguaje UI, ustedeo/voseo, echoing y naming canónico (`TheIA`, `WhatsApp`, `Google Calendar`, `Ley 21.719`). |
| `tests/test_prechat_contract.py` | `data-prechat="true"` activo en el WebChat de `index.html`. |
| `tests/test_navbar_layout_integrity.py` | Navbar en 1 fila en desktop (`height < 160px`), `.menu-toggle` oculto en desktop, visible en móvil, y clearance `≥ 15px` entre navbar fijo y primer elemento del hero en todas las páginas. |
| `tests/test_check_test_deps.py` | Dependencias declaradas en `tests/requirements.txt`. |
| `tests/test_site.py` *(bloque invariante)* | `test_smoke_mobile`, `test_no_horizontal_overflow_mobile`, `test_links_internos_resuelven`, `test_registro_sin_jerga`, `test_precio_consistente`, `test_json_ld_declara_la_mensualidad_vigente`, `test_crm_va_incluido_en_la_mensualidad`, `test_no_se_publica_material_comercial_descargable`, `test_precios_explica_cargos_de_whatsapp_business`, `test_demo_es_30_minutos`, `test_demo_link_limpio_nueva_pestaña`, `test_widget_en_todas_las_paginas`, `test_sticky_whatsapp_movil`, `test_sticky_whatsapp_desktop`, `test_sin_colision_entre_widgets_flotantes`, `test_whatsapp_floating_widget_opposite_corners`, `test_whatsapp_floating_widget_on_subpages`, `test_webchat_frame_branding_and_contrast`, `test_webchat_box_no_subpixel_corner_artifacts`, `test_todos_los_botones_tienen_estilos_y_color_canonico`, `test_seo_geo_sin_nombres_en_sitemap_y_llms`. |
| **Suites de páginas internas no modificadas en v1** | `tests/test_auditoria_contactabilidad_page.py`, `tests/test_salud_page.py`, `tests/test_salud_publica_page.py`, `tests/test_automotriz_page.py`, `tests/test_comercio_page.py`, `tests/test_servicios_pyme_page.py`, `tests/test_mercado_publico_page.py`, `tests/test_alternativa_crm_page.py`, `tests/test_migracion_page.py`, `tests/test_crm_page_content.py`, `tests/test_crm_feature_attribution.py`, `tests/test_casos_reencuadre_page.py`, `tests/test_orquestacion_landing.py`, `tests/test_trust_and_facil_landings.py`, `tests/test_blog_ccs_ia_post.py`, `tests/test_commercial_pages_redesign.py`, `tests/test_core_product_pages_redesign.py`, `tests/test_vertical_pages_redesign.py`, `tests/test_product_suite_cards.py`. |

#### B. Tests que DEBEN alinearse en v1 (hoy acoplan el diseño o copy legacy)

| Archivo en `tests/` | Aserciones legacy que colisionan con v1 | Cómo alinear en V1-09 |
|---|---|---|
| `tests/test_hq_01m5r9a0z6vr05ntncwan2sx2s.py` y `tests/test_hq_01m5rdfa0tswhn5perevqsswsg.py` | Exigen `("DeepSeek", "Meta Llama", "LangChain", "MCP", "Ollama")` y `"memoria compartida"` en `index.html`. (Además están duplicados.) | Mantener el guardrail negativo (cero tooling interno en `index.html`, `servicios.html`, `orquestacion.html`) y eliminar la exigencia de listar modelos en `index.html`. |
| `tests/test_home_decompression.py` | `test_home_hero_contains_trust_strip` exige `/nvidia-inception-program-badge.png` en `index.html`. | Validar que el hero minimalista incluya `Google for Startups` y que NVIDIA siga en `nosotros.html`. |
| `tests/test_home_growth_framing.py` | Exige copy viejo del hero (`"Atiende, cotiza y agenda a tus clientes"`, `"Probar Asistente en Vivo"`), badge NVIDIA 54px en home y sección `#agentes-especialistas` con 6 cards. | Reemplazar por contrato del hero minimalista (H1 breve, CTA único visible above-the-fold a 360/390px, Pack Despegue visible, Empresas/Particulares, 3 servicios). |
| `tests/test_home_partner_console.py` | Exige `agentes-especialistas`, `TheIA Core`, `Probar Asistente en Vivo`, `hero-inner` centrado `<= 920px` y trust strip Google+NVIDIA. | Conservar la prohibición de chats simulados/canvas y pruebas de overflow/JS; alinear las aserciones de estructura al hero editorial asimétrico v1. |
| `tests/test_solicitudes_asesor_contract.py` | `test_home_features_solicitudes_and_asesor_comercial_cards` exige las 2 tarjetas viejas en `index.html`. | Mantener intactos los tests de `cotizaciones-agendamiento.html` y `test_vertical_pages_remain_alive_and_internal_links_return_200`; actualizar el test de home al nuevo enlace/mención editorial. |
| `tests/test_site.py` *(casos puntuales)* | `test_ctas_criticos_index` exige texto `"Probar conversación en vivo"` visible en móvil; `test_home_empaqueta_operacion_comercial_sin_canales_no_vigentes` exige literales `"operación comercial"`, `"tus fuentes oficiales"`, `"catálogos reales"`; `test_badge_nvidia_inception_oficial` y `test_badge_nvidia_inception_en_hero_trust_strip` exigen el badge NVIDIA en `index.html`. | Mantener número WhatsApp bloqueado `+1 206`, Calendar 30 min y cero Messenger; mover la verificación de NVIDIA a `nosotros.html`; alinear los literales de CTA/copy de home a la propuesta v1. |
| `tests/test_design_contract.py` | `test_hero_de_home_usa_imagen_conceptual_de_orquestacion_sin_interfaz_ficticia` exige `"Atiende, cotiza y agenda a tus clientes"` y `"Probar Asistente en Vivo"`; `test_ctas_crm_usan_openTheiaChat` exige `href="/crm"` en `index.html`. | Mantener intactos los tests de fuentes/pesos, cero "próximamente", cero emojis en iconos y cero promesas CRM no listas; alinear el check del hero v1 y validar `href="/crm"` en `atencion-cliente.html` (o en footer/precios si no va en home). |
| `tests/test_site_nav_architecture.py`, `tests/test_navbar_redesign.py`, `tests/test_navbar_solutions_dropdown.py`, `tests/test_services_specialization.py`, `tests/test_pulse_visibility.py`, `tests/test_mobile_navigation_fixes.py` | Asumen megamenú de 2 dropdowns (`Soluciones`, `Recursos`), `Servicios Profesionales B2B`, `Pulse` dentro del `<nav>`, `>= 10` links en el drawer móvil y orden `Soluciones -> Precios -> Recursos -> Nosotros`. | Actualizar estos contratos para `index.html` y `servicios.html` en v1 (navbar minimalista plano de 3 enlaces + CTA, drawer compacto sin duplicar `/nosotros`, cero megamenú de industrias), dejando alcance parametrizado para páginas aún en v2 si corresponde. |
| `tests/test_footer_architecture.py` | Exige 4 columnas fijas (`Productos`, `Plataforma`, `Contacto`) y enlace a `LinkedIn` en 29 páginas. | Actualizar el contrato de footer para `index.html` y `servicios.html` en v1: 3 columnas limpias, **cero LinkedIn**, barra legal con `/privacidad`, `/terminos.html` y `/confianza`, y sin overflow desktop/móvil. |
| `tests/test_services_catalog.py` | Exige 10 tarjetas `.theia-card` centradas incluyendo `"Atención por Voz"`, `"Orquestación Multi-Agente"`, `"Vigilancia Efímera"`, `"Conectores Zero-Prompt"`, `"Document AI"`. | Reescribir para validar la nueva `/servicios.html`: 3 servicios (**Configuramos**, **Integramos**, **Hacemos rendir el gasto**), caminos Empresas/Particulares, **ausencia explícita de Voz IA y Graph Engineering**, sin overflow móvil. |
| `tests/test_card_visual_homologation.py`, `tests/test_site_cards_homologation.py`, `tests/test_design_system_homologation.py` | Validan cajas de ícono `52×52px` y `.theia-card` centradas en `index.html` y `servicios.html`. | Excluir `index.html` y `servicios.html` del patrón antiguo de tarjetas con badge `52×52px` centrado (manteniéndolo en las subpáginas que aún usan `site-cards.css` hasta v2). |
| `tests/test_audit_frontend_ux_integration.py` | Ejecuta `audit_frontend_ux.py`, que puede exigir `text-align: center` en H2 o reglas del design system anterior. | Ejecutar en V1-09 y, si falla solo por la transición de H2 centrado a H2 editorial izquierdo o retiro de glassmorphism, actualizar la regla correspondiente en `audit_frontend_ux.py` manteniendo intactas todas las validaciones de SVG XML, consola limpia, cero emojis, contraste y wording. |

---

## 5. Comandos de Verificación y Entrega v1

```bash
# 1. Vista previa local (verificar a 360px, 390px y 1280px)
cd ~/projects/theia-landing && python3 -m http.server 8080

# 2. Auditoría Frontend & UX (0 errores, 0 warnings)
python3 .agents/skills/frontend-ux-review/scripts/audit_frontend_ux.py

# 3. Suite completa Playwright mobile-first
.venv-test/bin/python -m pytest tests/ -q -n 2
```

**Checklist de cierre de v1 (antes de reportar a `inbox:grokbot-lead`):**
- [ ] Todos los commits en `gbot/landing-minimalista` (sin tocar `main`, sin autoría IA en commits).
- [ ] `pytest tests/ -q -n 2` y `audit_frontend_ux.py` 100% verdes.
- [ ] Capturas completas de la home guardadas en `~/projects/theia-landing/screenshots/v1/` a `390px` y `1280px`.
- [ ] Gate 2 senior/Neon aprobado sin bloqueadores.
- [ ] Detenerse tras v1 y reportar a `inbox:grokbot-lead` (sin avisar directo a Rodrigo).