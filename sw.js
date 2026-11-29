/* Taj Donat: service worker. Аввал шабака, агар набошад — нусхаи нигоҳдошташуда (то файлҳои нав ҳамеша нав шаванд) */
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || !e.request.url.startsWith("http")) return;
  e.respondWith(
    fetch(e.request).then(r => {
      const c = r.clone();
      caches.open("td-v1").then(x => x.put(e.request, c)).catch(() => {});
      return r;
    }).catch(() => caches.match(e.request))
  );
});
