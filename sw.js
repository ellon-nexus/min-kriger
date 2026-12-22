/* Min Kriger — service worker mínimo (18-12-2026), para o jogo poder ser instalado como aplicação (PWA / Play Store).
   Não guarda nada em cache: tudo vem sempre da rede, por isso as atualizações chegam logo. */
self.addEventListener("install", function () { self.skipWaiting(); });
self.addEventListener("activate", function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener("fetch", function () {});

/* 22-12-2026: avisos (Web Push). O servidor manda {pt:[título,texto],en:[...],lang,tag}. */
self.addEventListener("push", function (e) {
  var d = {}; try { d = e.data ? e.data.json() : {}; } catch (x) {}
  var t = (d.lang === "en" ? d.en : d.pt) || d.pt || ["Min Kriger", ""];
  e.waitUntil(self.registration.showNotification(t[0] || "Min Kriger", { body: t[1] || "", icon: "img/app/icon-192.png", badge: "img/app/icon-192.png", tag: d.tag || "mk", renotify: true, data: { url: "https://minkriger.com/" } }));
});
self.addEventListener("notificationclick", function (e) {
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then(function (cs) {
    for (var i = 0; i < cs.length; i++) { if (cs[i].url.indexOf("minkriger.com") >= 0 && "focus" in cs[i]) return cs[i].focus(); }
    return self.clients.openWindow("https://minkriger.com/");
  }));
});
