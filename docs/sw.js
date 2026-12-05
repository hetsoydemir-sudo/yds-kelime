/* Çevrimdışı önbellek. SURUM her yayında değişir; kullanıcı verisi (localStorage) buraya hiç girmez. */
const SURUM = 'yds-1a896e977f';
const DOSYALAR = ['./', 'index.html', 'style.css', 'app.js', 'data.json', 'manifest.webmanifest', 'ikon-180.png', 'ikon-192.png', 'ikon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(SURUM).then(c => c.addAll(DOSYALAR.map(u => new Request(u, { cache: 'reload' })))));
});
self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== SURUM) await caches.delete(k);
    await self.clients.claim();
  })());
});
self.addEventListener('message', e => { if (e.data === 'gec') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(SURUM);
    const hit = await c.match(r, { ignoreSearch: true }) || (r.mode === 'navigate' ? await c.match('index.html') : null);
    if (hit) return hit;
    try { return await fetch(r); } catch { return (await c.match('index.html')) || Response.error(); }
  })());
});
