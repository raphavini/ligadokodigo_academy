/* GA4 compartilhado: carrega apenas na hospedagem de produção do Academy. */
(function (window, document) {
  "use strict";

  if (window.location.protocol !== "https:" ||
      window.location.hostname !== "academy.ligadokodigo.com.br") return;
  if (window.__ligaDoKodigoGa4Initialized) return;
  window.__ligaDoKodigoGa4Initialized = true;

  const measurementId = "G-J98Q2GDFSX";
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  window.gtag("js", new Date());
  // O config envia o page_view padrão. Não enviar outro evento manualmente.
  window.gtag("config", measurementId, { send_page_view: true });

  const script = document.createElement("script");
  script.async = true;
  script.src = "https://www.googletagmanager.com/gtag/js?id=" + measurementId;
  document.head.appendChild(script);
})(window, document);
