// Ore e Deus Responderá — recebedor das notificações no dispositivo.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));

self.addEventListener("push", (event) => {
  let dados = {};
  try { dados = event.data ? event.data.json() : {}; } catch (e) { /* texto puro */ }
  const titulo = dados.title || "Ore e Deus Responderá";
  self.registration.showNotification(titulo, {
    body: dados.body || "",
    icon: dados.icon || "/favicon-pt.png",
    badge: dados.badge || "/favicon-pt.png",
    tag: dados.tag || "geral",
    data: dados.data || { url: "/" },
  });
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const alvo = (event.notification.data && event.notification.data.url) || "/";
  const url = new URL(alvo, self.location.origin);
  event.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((lista) => {
      for (const client of lista) {
        if (new URL(client.url, self.location.origin).pathname === url.pathname && "focus" in client) {
          return client.focus();
        }
      }
      if (self.clients.openWindow) return self.clients.openWindow(url.href);
    })
  );
});
