/* Offline copy for the published version. App files are refreshed from the network when it is there and read from the cache when it is not.
   Python files from the CDN never change for a given version, so they are read from the cache first. The build script replaces the version. */
const V = 'filtration-dev', PY = 'filtration-python-0.29.5', CDN = 'https://cdn.jsdelivr.net/pyodide/'; const FILES = [];
self.addEventListener('install', e => e.waitUntil(caches.open(V).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== V && x !== PY).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET') return;
  if (u.href.startsWith(CDN)) return e.respondWith(caches.open(PY).then(async c => { const hit = await c.match(e.request.url); if (hit) return hit; const r = await fetch(e.request.url, { mode: 'cors' }); if (r.ok) c.put(e.request.url, r.clone()); return r; }));
  if (u.origin !== location.origin || u.pathname.includes('/api/')) return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok) { const c = r.clone(); caches.open(V).then(x => x.put(e.request, c)); } return r; }).catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || (e.request.mode === 'navigate' ? caches.match('./index.html') : Response.error()))));
});
