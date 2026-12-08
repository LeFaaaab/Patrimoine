/* Service worker : permet d'installer l'app et de l'ouvrir hors connexion.
   Stratégie « réseau d'abord » (avec délai max) : en ligne tu as toujours la dernière version,
   hors ligne ou réseau lent, la dernière copie en cache est utilisée. */
const CACHE = 'patrimoine-v1';
const SHELL = ['./', 'index.html', 'manifest.json', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png', 'icons/favicon-32.png'];
const NETWORK_TIMEOUT_MS = 4000;

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

function networkFirst(request) {
  return new Promise((resolve) => {
    let settled = false;
    const fromCache = () => caches.match(request, { ignoreSearch: true });
    const timer = setTimeout(() => {
      fromCache().then((hit) => { if (hit && !settled) { settled = true; resolve(hit); } });
    }, NETWORK_TIMEOUT_MS);
    fetch(request)
      .then((resp) => {
        clearTimeout(timer);
        if (resp && resp.ok) {
          const copy = resp.clone();
          caches.open(CACHE).then((c) => c.put(request, copy));
        }
        if (!settled) { settled = true; resolve(resp); }
      })
      .catch(() => {
        clearTimeout(timer);
        fromCache().then((hit) => {
          if (settled) return;
          settled = true;
          resolve(hit || new Response('Hors connexion', { status: 503, statusText: 'Offline' }));
        });
      });
  });
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return; // CoinGecko etc. : on laisse passer
  if (req.mode === 'navigate') {
    event.respondWith(networkFirst(new Request('index.html')).then((r) => r));
    return;
  }
  event.respondWith(networkFirst(req));
});
