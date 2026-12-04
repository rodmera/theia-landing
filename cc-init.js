/**
 * Cookie Consent Banner — TheIA.cl
 * Bloquea GA4 y Meta Pixel hasta que el usuario acepte.
 * Cumplimiento Ley 21.719 (Art. 12: consentimiento libre, informado, específico e inequívoco).
 */
(function () {
  "use strict";

  var COOKIE_NAME = "theia_cookie_consent";
  var GA_ID = "G-37L5WMXF83";
  var META_ID = "2143491406057008";

  function getConsent() {
    var match = document.cookie.match(new RegExp("(?:^|; )" + COOKIE_NAME + "=([^;]*)"));
    return match ? decodeURIComponent(match[1]) : null;
  }

  function setConsent(value) {
    var expires = new Date(Date.now() + 365 * 864e5).toUTCString();
    document.cookie = COOKIE_NAME + "=" + value + "; expires=" + expires + "; path=/; SameSite=Lax; Secure";
  }

  function loadGA4() {
    if (document.getElementById("theia-ga4")) return;
    var s = document.createElement("script");
    s.id = "theia-ga4";
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    gtag("js", new Date());
    gtag("config", GA_ID);
  }

  function loadMetaPixel() {
    if (window.fbq) return;
    !function (f, b, e, v, n, t, s) {
      if (f.fbq) return; n = f.fbq = function () {
        n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments);
      };
      if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = "2.0";
      n.queue = []; t = b.createElement(e); t.async = !0;
      t.src = v; s = b.getElementsByTagName(e)[0];
      s.parentNode.insertBefore(t, s);
    }(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");
    fbq("init", META_ID);
    fbq("track", "PageView");
  }

  function enableTracking() {
    loadGA4();
    loadMetaPixel();
  }

  function hideBanner() {
    var el = document.getElementById("theia-cookie-banner");
    if (el) el.remove();
  }

  function showBanner() {
    var banner = document.createElement("div");
    banner.id = "theia-cookie-banner";
    banner.innerHTML =
      '<div style="max-width:1016px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:0.35rem;flex-wrap:nowrap;">' +
        '<p style="flex:1;min-width:0;margin:0;font-size:0.875rem;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">Usamos cookies. ' +
          '<a href="/privacidad" style="color:#ebca73;text-decoration:underline;display:inline-flex;align-items:center;min-height:44px;">Privacidad</a></p>' +
        '<div style="display:flex;gap:0.35rem;flex-shrink:0;">' +
          '<button id="theia-cc-reject" style="background:transparent;color:rgba(255,255,255,0.88);border:1px solid rgba(255,255,255,0.32);padding:0 10px;min-height:44px;border-radius:8px;font-size:14px;font-weight:500;cursor:pointer;font-family:inherit;">Rechazar</button>' +
          '<button id="theia-cc-accept" style="background:#d4af37;color:#0f172a;border:none;padding:0 10px;min-height:44px;border-radius:8px;font-size:14px;font-weight:700;cursor:pointer;font-family:inherit;">Aceptar</button>' +
        '</div>' +
      '</div>';

    banner.style.cssText =
      "position:fixed;bottom:0;left:0;right:0;z-index:10000;" +
      "background:#0f172a;" +
      "border-top:1px solid rgba(255,255,255,0.16);" +
      "padding:0.4rem 0.75rem;font-family:'Plus Jakarta Sans',system-ui,sans-serif;color:#ffffff;";

    document.body.appendChild(banner);

    // Empujar elementos fijos y reservar espacio inferior para que el banner no tape contenido
    var bh = banner.offsetHeight;
    document.body.style.paddingBottom = bh + "px";
    function pushElements() {
      var stickyWa = document.querySelector(".sticky-wa");
      var chatBtn = document.getElementById("theia-widget-btn");
      var chatBox = document.getElementById("theia-widget-box");
      var tooltip = document.getElementById("theia-widget-tooltip");
      var waFloat = document.getElementById("theia-wa-float");

      var shift = "translateY(-" + (bh + 8) + "px)";
      if (stickyWa) stickyWa.style.setProperty("transform", shift, "important");
      if (chatBtn) chatBtn.style.setProperty("transform", shift, "important");
      if (chatBox) chatBox.style.setProperty("transform", shift, "important");
      if (tooltip) tooltip.style.setProperty("transform", shift, "important");
      if (waFloat) waFloat.style.setProperty("transform", shift, "important");
      return !!chatBtn;
    }
    // Widget externo puede cargar después — reintentar
    if (!pushElements()) {
      var _retries = 0;
      var _iv = setInterval(function () {
        if (pushElements() || ++_retries > 20) clearInterval(_iv);
      }, 250);
    }

    function restorePositions() {
      document.body.style.removeProperty("padding-bottom");
      var stickyWa = document.querySelector(".sticky-wa");
      var chatBtn = document.getElementById("theia-widget-btn");
      var chatBox = document.getElementById("theia-widget-box");
      var tooltip = document.getElementById("theia-widget-tooltip");
      var waFloat = document.getElementById("theia-wa-float");
      if (stickyWa) stickyWa.style.removeProperty("transform");
      if (chatBtn) chatBtn.style.removeProperty("transform");
      if (chatBox) chatBox.style.removeProperty("transform");
      if (tooltip) tooltip.style.removeProperty("transform");
      if (waFloat) waFloat.style.removeProperty("transform");
    }

    document.getElementById("theia-cc-accept").addEventListener("click", function () {
      setConsent("accepted");
      enableTracking();
      hideBanner();
      restorePositions();
    });

    document.getElementById("theia-cc-reject").addEventListener("click", function () {
      setConsent("rejected");
      hideBanner();
      restorePositions();
    });
  }

  // Lógica principal
  var consent = getConsent();
  if (consent === "accepted") {
    enableTracking();
  } else if (consent !== "rejected") {
    // Sin decisión previa — mostrar banner
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", showBanner);
    } else {
      showBanner();
    }
  }
  // Si rejected: no hacer nada (no cargar tracking, no mostrar banner)
})();

/**
 * Tracking de conversiones — llamar desde onclick en los CTAs del sitio.
 * No-op silencioso si el usuario rechazó cookies (gtag no cargado).
 */
function theiaTrackCTA(ctaType, ctaLocation) {
  if (typeof gtag === "function") {
    gtag("event", "cta_click", { cta_type: ctaType, cta_location: ctaLocation });
  }
}
