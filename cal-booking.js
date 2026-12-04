/* Cal.com element-click embed. The visible anchor remains a direct-link fallback. */
(function (C, A, L) {
  const queue = (api, args) => api.q.push(args);
  const doc = C.document;
  C.Cal = C.Cal || function () {
    const cal = C.Cal;
    const args = arguments;
    if (!cal.loaded) {
      cal.ns = {};
      cal.q = cal.q || [];
      const script = doc.createElement("script");
      script.src = A;
      script.async = true;
      doc.head.appendChild(script);
      cal.loaded = true;
    }
    if (args[0] === L) {
      const api = function () { queue(api, arguments); };
      const namespace = args[1];
      api.q = api.q || [];
      cal.ns[namespace] = cal.ns[namespace] || api;
      queue(cal.ns[namespace], args);
      queue(cal, ["initNamespace", namespace]);
      return;
    }
    queue(cal, args);
  };
})(window, "https://app.cal.com/embed/embed.js", "init");

Cal("init", "john-cota-inquiry-screening", { origin: "https://app.cal.com" });
Cal.config = Cal.config || {};
Cal.config.forwardQueryParams = true;
Cal.ns["john-cota-inquiry-screening"]("ui", {
  hideEventTypeDetails: false,
  layout: "month_view"
});
