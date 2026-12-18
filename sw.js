/* Min Kriger — service worker mínimo (18-12-2026), para o jogo poder ser instalado como aplicação (PWA / Play Store).
   Não guarda nada em cache: tudo vem sempre da rede, por isso as atualizações chegam logo. */
self.addEventListener("install", function () { self.skipWaiting(); });
self.addEventListener("activate", function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener("fetch", function () {});
