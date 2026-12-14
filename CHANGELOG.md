# Changelog - TheIA Landing Page

Todos los cambios notables en este proyecto serán documentados en este archivo.

## [Unreleased]

### Cambiado

- **Página `/agendar/` y conversión Ads (2026-12-14):** se crea `agendar/index.html` con Google Calendar embebido (`noindex,follow`) y se repuntean todos los CTAs de agendar del sitio y blog hacia `/agendar/` en la misma pestaña.
- **Tests más rápidos (2026-08-15):** la suite Playwright pasó de ~5+ min (podía colgarse) a ~47 s. Fixtures `mobile_page`/`desktop_page` ahora son session-scope (un contexto de navegador para toda la suite, no uno por test), los waits de navegación se redujeron a 150-200 ms y la suite corre en paralelo con `pytest-xdist -n 4` (local y en el CI `site-tests.yml`). Se agrega `pytest-xdist` a `tests/requirements.txt`.
- **Atribución del WebChat:** los CTAs que abren “Habla con TheIA” conservan su identificador de landing hasta el primer mensaje; el CRM y analítica pueden distinguir el origen sin reemplazar campañas previas.
- **CTAs diferenciados:** “Habla con TheIA” abre el WebChat y “Agenda una demo” coordina con el equipo.
- **Home enfocada en atención confiable:** hero, conversación demostrativa, problemas, funciones y CTA ahora priorizan responder con contexto, orientar, cotizar/agendar y derivar al equipo; vender más se presenta como consecuencia, no como promesa única.
- **Páginas internas alineadas:** `funciones.html` ahora organiza la ayuda en atención, continuidad y control del equipo; `casos.html` usa dogfooding y política de transparencia hasta contar con permisos escritos para publicar prueba social.
- **Precios más transparentes:** se eliminaron comparaciones y estadísticas no verificadas; la página explica la mensualidad, el alcance acordado y los cargos de terceros sin promesas absolutas.
- **Recorrido secundario coherente:** Plataforma, Servicios y Pulse priorizan control operativo y apoyo según alcance; navegación y CTAs se unifican en las páginas comerciales.
- **Prueba de producto propia:** se reemplazó la sección de casos y métricas no publicables de la home por dogfooding: el visitante puede probar TheIA conversando con el equipo.
- **Canales e integraciones honestas:** la home comunica WhatsApp Business, Instagram DM, WebChat, Google Calendar y Shopify según configuración; Messenger y conectores no disponibles no se presentan como estándar.
- **Recorrido principal más liviano:** calculadora, newsletter y popup de salida quedan fuera de la experiencia inicial de la home mientras se valida su uso como activos de campaña.

## [1.4.1] - 2026-07-25

### Añadido

- **Transparencia WhatsApp Business:** `precios.html`, FAQ, política de privacidad y pie de páginas aclaran que Meta opera el canal y puede aplicar cargos por mensajes entregados según país, categoría y reglas vigentes. Se agregó `terminos.html` para explicar el tratamiento comercial.

### Corregido

- **Ruta pública de términos:** enlaces internos, canonical y sitemap apuntan a `/terminos.html`, la ruta que GitHub Pages sirve efectivamente en `theia.cl` (HTTP 200).

## [1.4.0] - 2026-07-02

### Añadido

- **Atribución de Anuncios**: nueva feature card en `funciones.html` (CRM & Captación) — trackeo de qué campaña de Meta/Google Ads originó cada conversación y venta.
- **Transferencia a Agente Humano**: nueva feature card en `funciones.html` (Inteligencia de ventas) — handoff a humano sin perder el contexto.
- **TheIA Growth**: card "SEO & Google Analytics" en `servicios.html` evolucionada para cubrir explícitamente gestión de Google Ads (línea de servicios propia, primer cliente Bodeguero.cl).
- **FAQ nueva en precios.html**: "Vi una plataforma de IA más grande, ¿por qué elegir TheIA?" — posicionamiento de precio fijo/trato directo vs. plataformas corporativas.
- Bullet nuevo en la comparación de `index.html` sobre plataformas "enterprise" que escalan a precio USD.

## [1.3.0] - 2026-03-19

### Añadido

- **Bubble proactivo en webchat**: Tooltip animado que aparece a los 15s en desktop invitando al visitante a chatear. Máximo 3 apariciones por usuario (localStorage). No se muestra en mobile.

## [1.2.0] - 2026-03-17

### Añadido

- **Carousel de integraciones**: 12 logos de tecnologías (Python, Claude, FastAPI, PostgreSQL, etc.) con scroll infinito y pausa al hover.
- **Trust strip Google for Startups**: Mención "Participante del programa Google for Startups Cloud" con líneas divisorias estilo Kapso debajo del hero.
- **Screenshots en Dashboard**: Imágenes reales de inbox y dashboard con efecto zoom al hover.
- **Alianza PLAI**: Card en Servicios Extra con ícono, descripción y links a plai.cl e Instagram.
- **Blog Jekyll**: 3 artículos SEO con layout dedicado, links en nav y footer.
- **Pulse, QR Check-In, NPS, documentos y memoria cross-canal**: Nuevas features en landing.

### Cambiado

- **Tipografía premium**: Hero h1 aumentado a `clamp(2.6rem, 5vw, 4.2rem)`, títulos de sección a `clamp(2rem, 3.5vw, 3rem)`.
- **Spacing de secciones**: Padding aumentado de 5.5rem a 6.5rem.
- **CTA WhatsApp**: Actualizado a número WhatsApp Business TheIA.

### Corregido

- **Webchat widget**: Path corregido de absoluto a relativo para compatibilidad con file://.
- **Privacidad**: Padding-top consistente con nav de 100px.

## [1.1.0] - 2026-02-21

### Añadido

- **Botón "Scroll to Top"**: Añadida funcionalidad de scroll suave hacia arriba con efecto glassmorphism.
- **Sección Agent API**: Nueva tarjeta de característica destacando la integración con n8n y OpenClaw.
- **Sección Chat Aislado**: Nueva tarjeta para explicar el modo de pruebas de la base de conocimiento.
- **Iconografía Profesional**: Migración total de emojis a iconos SVG minimalistas (estilo Lucide) en todas las secciones (Hero, Problema, Funciones, Verticales, Agenda, Dashboard, Proceso).

### Cambiado

- **Identidad Visual "Premium"**:
  - Cambiado color de fondo de Púrpura a **Slate Oscuro** (`#0f172a`).
  - Actualizados acentos de Indigo estándar a **Flat Indigo** (`#4f46e5`).
  - Cambiado Dorado estándar a **Champagne Gold** (`#d4af37`).
- **Branding de Integraciones**: Implementados logos oficiales de **n8n** y **OpenClaw** con estilo unificado.
- **WhatsApp CTAs**: Reemplazados emojis `💬` por iconos oficiales de WhatsApp SVG en todos los botones de acción.
- **Refinamiento de Estilos**: Reducción de opacidad en el canvas de fondo y suavizado de sombras en tarjetas de cristal.

### Corregido

- **Navegación**: Corregidos los enlaces de los logos en el Header y Footer que apuntaban a `/` (causando errores locales) para que ahora funcionen como anclas `#` al inicio de la página.
