// uRoot Family Atlas Service Worker — caches static App Shell only, never user family data.
const CACHE_PREFIX = 'uroot-family-atlas-';
const CACHE_VERSION = 'v2';
const CACHE_NAME = `${CACHE_PREFIX}${CACHE_VERSION}`;
const STATIC_DESTINATIONS = new Set(['document', 'script', 'style', 'image', 'font', 'manifest']);
const SHELL_EXTRAS = [
  'manifest.webmanifest',
  'favicon.svg',
  'icon-192.png',
  'icon-512.png',
  'apple-touch-icon.png',
];

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const base = new URL('./', self.location.href);
    const index = new URL('index.html', base);
    const cache = await caches.open(CACHE_NAME);
    const response = await fetch(index);
    if (!response.ok) throw new Error('Family Atlas app shell could not be cached.');
    const html = await response.clone().text();
    await cache.put(index, response.clone());
    await cache.put(base, response.clone());

    const assets = [...html.matchAll(/(?:src|href)="([^"]+\.(?:js|css))"/g)]
      .map((match) => new URL(match[1], base).href);
    const appAssets = [...assets, ...SHELL_EXTRAS.map((name) => new URL(name, base).href)];
    await cache.addAll(appAssets);
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(
      keys.filter((key) => key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME).map((key) => caches.delete(key)),
    );
    const clients = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    for (const client of clients) {
      client.postMessage({ type: 'SW_ACTIVATED', version: CACHE_VERSION });
    }
    await self.clients.claim();
  })());
});

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') self.skipWaiting();
  if (event.data && event.data.type === 'CLEAR_CACHE') {
    event.waitUntil((async () => {
      const keys = await caches.keys();
      await Promise.all(keys.filter((key) => key.startsWith(CACHE_PREFIX)).map((key) => caches.delete(key)));
      event.source?.postMessage({ type: 'CACHE_CLEARED' });
    })());
  }
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  const url = new URL(request.url);
  const scope = self.registration.scope;
  if (request.method !== 'GET' || url.origin !== self.location.origin || !url.href.startsWith(scope)) return;

  const isStaticAppResource =
    STATIC_DESTINATIONS.has(request.destination) ||
    url.pathname.endsWith('/manifest.webmanifest');
  if (!isStaticAppResource) return;

  event.respondWith((async () => {
    const cached = await caches.match(request);
    if (cached) return cached;
    try {
      const response = await fetch(request);
      if (response.ok && response.type === 'basic') {
        const cache = await caches.open(CACHE_NAME);
        await cache.put(request, response.clone());
      }
      return response;
    } catch {
      if (request.mode === 'navigate') {
        const base = new URL('./', self.location.href);
        return (await caches.match(new URL('index.html', base).href)) ?? Response.error();
      }
      return Response.error();
    }
  })());
});
