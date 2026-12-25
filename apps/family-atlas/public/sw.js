const CACHE_PREFIX = 'uroot-family-atlas-';
const CACHE_NAME = `${CACHE_PREFIX}v1`;
const STATIC_DESTINATIONS = new Set(['document', 'script', 'style', 'image', 'font', 'manifest']);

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
    const appAssets = [
      ...assets,
      new URL('manifest.webmanifest', base).href,
      new URL('favicon.svg', base).href,
    ];
    await cache.addAll(appAssets);
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((key) => key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME).map((key) => caches.delete(key)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  const url = new URL(request.url);
  const scope = self.registration.scope;
  if (request.method !== 'GET' || url.origin !== self.location.origin || !url.href.startsWith(scope)) return;

  const isStaticAppResource = STATIC_DESTINATIONS.has(request.destination) || url.pathname.endsWith('/manifest.webmanifest');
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
