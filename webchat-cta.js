/* CTA compartido WebChat TheIA (Design System v2 — solo comportamiento; estilos en site-layout.css §11) */
window.openTheiaChat = function openTheiaChat(source) {
  if (typeof window.theiaTrackCTA === "function") {
    window.theiaTrackCTA("widget-open", source);
  }
  if (typeof window.theiaChatOpen === "function") {
    window.theiaChatOpen(source);
    return;
  }
  window.open("https://wa.me/12063858350?text=Hola%2C%20quiero%20probar%20TheIA", "_blank");
};

(function () {
  "use strict";

  var CHAT_SVG =
    '<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' +
      '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>' +
      '<path d="M12 7l0.8 1.8 1.8 0.8-1.8 0.8-0.8 1.8-0.8-1.8-1.8-0.8 1.8-0.8z" fill="currentColor" stroke="none"></path>' +
    "</svg>";

  var HEADER_SVG =
    '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' +
      '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>' +
      '<path d="M12 7l0.6 1.4 1.4 0.6-1.4 0.6-0.6 1.4-0.6-1.4-1.4-0.6 1.4-0.6z" fill="currentColor" stroke="none"></path>' +
    "</svg> ";

  function enhanceWidgetButton() {
    var btn = document.getElementById("theia-widget-btn");
    if (!btn) return false;

    btn.innerHTML = CHAT_SVG;
    btn.setAttribute("title", "Chatea con TheIA en vivo");

    var headerSpan = document.querySelector("#theia-widget-header span");
    if (headerSpan && headerSpan.innerHTML.indexOf("💬") !== -1) {
      headerSpan.innerHTML = HEADER_SVG + headerSpan.innerHTML.replace("💬", "").trim();
    }
    cleanPrechatHeading();
    return true;
  }

  function cleanPrechatHeading() {
    var prechat = document.getElementById("theia-prechat");
    if (!prechat) return false;
    var p = prechat.querySelector("p");
    if (p && p.textContent && p.textContent.indexOf("👋") !== -1) {
      p.textContent = p.textContent.replace(/👋\s*/g, "").trim();
    }
    if (!prechat.dataset.theiaPrechatObserved && typeof MutationObserver !== "undefined") {
      prechat.dataset.theiaPrechatObserved = "1";
      new MutationObserver(function () {
        var el = prechat.querySelector("p");
        if (el && el.textContent && el.textContent.indexOf("👋") !== -1) {
          el.textContent = el.textContent.replace(/👋\s*/g, "").trim();
        }
      }).observe(prechat, { childList: true, subtree: true, characterData: true });
    }
    return true;
  }

  if (!enhanceWidgetButton()) {
    if (typeof MutationObserver !== "undefined" && document.body) {
      var obs = new MutationObserver(function () {
        if (enhanceWidgetButton()) obs.disconnect();
      });
      obs.observe(document.body, { childList: true, subtree: true });
    }
    var retries = 0;
    var iv = setInterval(function () {
      if (enhanceWidgetButton() || ++retries > 40) clearInterval(iv);
    }, 50);
  }

  // Ocultar chat flotante al bajar scroll en móvil y mostrarlo al subir o detenerse
  var lastY = window.scrollY || 0;
  var scrollTimer = null;
  window.addEventListener("scroll", function () {
    if (window.innerWidth >= 768) return;
    var btn = document.getElementById("theia-widget-btn");
    if (!btn) return;
    var y = window.scrollY || 0;
    if (y > lastY + 8 && y > 60) {
      btn.classList.add("theia-scroll-hidden");
    } else if (y < lastY - 4) {
      btn.classList.remove("theia-scroll-hidden");
    }
    lastY = y;
    clearTimeout(scrollTimer);
    scrollTimer = setTimeout(function () {
      btn.classList.remove("theia-scroll-hidden");
    }, 450);
  }, { passive: true });
})();
