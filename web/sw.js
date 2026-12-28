// Jednoduchý service worker: data vždy ze sítě, při výpadku poslední uložená verze.
// 6.540 (Petr 28. 12.: „zrychlení nepozoruju“): samotná stránka se otevře hned z paměti telefonu a na pozadí se stáhne nová;
// aplikace pak sama pozná novější verzi (checkWebVer) a načte ji.
const C = "chata-v1";  // 4.26: síť bez mezipaměti prohlížeče
self.addEventListener("install", e => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  let key = e.request.url.split(/[?#]/)[0];
  if (key.endsWith("/index.html")) key = key.slice(0, -10);          // „/“ a „/index.html“ je tatáž stránka
  const page = key === self.registration.scope;
  const save = async r => { if (r.ok) { const copy = r.clone(); const c = await caches.open(C); await c.put(key, copy); } return r; };
  const net = () => (e.request.mode === "navigate" ? fetch(e.request.url, {cache:"no-cache", credentials:"same-origin"}) : fetch(e.request, {cache:"no-cache"}));
  if (page && e.request.mode === "navigate") {
    e.respondWith(caches.match(key).then(m => {
      const n = net().then(save);
      if (m) { e.waitUntil(n.catch(() => {})); return m; }
      return n;
    }));
    return;
  }
  // kontrola verze stránky: uložit dřív, než aplikace odpověď dostane – aby se po ní načetla už nová
  if (page) { e.respondWith(net().then(save).catch(() => caches.match(key))); return; }
  // vždy ověřit u serveru (ne starou kopii z mezipaměti prohlížeče)
  e.respondWith(net().then(r => { if (r.ok) { const copy = r.clone(); caches.open(C).then(c => c.put(key, copy)); } return r; }).catch(() => caches.match(key)));
});
