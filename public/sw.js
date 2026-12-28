const CACHE_VERSION = 'uqm-pale-door-v69';
const ENGINE_CACHE = `${CACHE_VERSION}-engine`;
const SHELL_CACHE = `${CACHE_VERSION}-shell`;

const SHELL_ASSETS = [
  '/',
  '/index.html',
  '/atlas.html',
  '/style.css',
  '/app.js',
  '/addons.json',
  '/atlas-data.json',
  '/story-reader-data.json',
  '/manifest.webmanifest',
  '/img/stillness-frontier-atlas.png',
  '/img/hero-pale-door.jpg',
  '/img/vanguard-damaged.jpg',
  '/img/lantern-station.jpg',
  '/img/laleel.jpg',
  '/img/arilou.jpg',
  '/img/krell.jpg',
  '/img/clench.jpg',
  '/img/orz.jpg',
  '/img/architect.jpg',
  '/img/veshari.jpg',
  '/img/korrak.jpg',
  '/img/mycelid.jpg',
  '/img/androsynth.jpg',
  '/img/penitent.jpg',
  '/img/stillness.jpg',
  '/img/echo-translator.jpg',
  '/img/static-cultist.jpg',
  '/img/relay-drone.jpg',
  '/img/taalo-korrath.jpg',
  '/img/precursor-vaelorr.jpg',
  '/img/race-hollowed.jpg',
  '/img/race-kesh.jpg',
  '/img/race-exiles.jpg',
  '/img/race-undertow.jpg',
  '/img/race-mirror-bridge.jpg',
  '/img/cutscene-intro.jpg',
  '/img/cutscene-intro-samatra.jpg',
  '/img/cutscene-intro-vanguard.jpg',
  '/img/cutscene-intro-realms.jpg',
  '/img/cutscene-underspace.jpg',
  '/img/cutscene-ending.jpg',
  '/img/cutscene-final.jpg',
  '/img/cutscene-deathmarch.jpg',
  '/img/cutscene-defeated.jpg',
  '/img/cutscene-suicide.jpg',
  '/img/cutscene-surrendered.jpg',
  '/img/ending-laleel.jpg',
  '/img/ending-krag.jpg',
  '/img/ending-static.jpg',
  '/img/ending-precursor.jpg',
];

const ENGINE_ASSETS = [
  '/wasm/UrQuanMasters.js',
  '/wasm/UrQuanMasters.wasm',
];

function withIsolationHeaders(response) {
  if (!response || !response.ok || response.type === 'opaque') {
    return response;
  }
  const headers = new Headers(response.headers);
  if (!headers.has('Cross-Origin-Opener-Policy')) {
    headers.set('Cross-Origin-Opener-Policy', 'same-origin');
  }
  if (!headers.has('Cross-Origin-Embedder-Policy')) {
    headers.set('Cross-Origin-Embedder-Policy', 'require-corp');
  }
  if (!headers.has('Cross-Origin-Resource-Policy')) {
    headers.set('Cross-Origin-Resource-Policy', 'same-origin');
  }
  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers,
  });
}

self.addEventListener('install', (event) => {
  event.waitUntil(
    (async () => {
      const shellCache = await caches.open(SHELL_CACHE);
      await shellCache.addAll(SHELL_ASSETS.map((u) => new Request(u, { cache: 'reload' })));

      const engineCache = await caches.open(ENGINE_CACHE);
      await engineCache.addAll(ENGINE_ASSETS.map((u) => new Request(u, { cache: 'reload' })));

      await self.skipWaiting();
    })()
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      const keys = await caches.keys();
      await Promise.all(
        keys
          .filter((k) => k !== ENGINE_CACHE && k !== SHELL_CACHE)
          .map((k) => caches.delete(k))
      );
      await self.clients.claim();
    })()
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // .uqm archives are persisted directly in IndexedDB by app.js; /watch embeds cross-origin video iframes and must not get COEP require-corp
  if (
    url.pathname.startsWith('/api/') ||
    url.pathname.startsWith('/assets/') ||
    url.pathname === '/watch' ||
    url.pathname === '/watch.html'
  ) {
    return;
  }

  // Paired WASM engine assets: network-first so fresh builds activate on first reload, with offline cache fallback
  if (ENGINE_ASSETS.includes(url.pathname)) {
    event.respondWith(
      (async () => {
        const cache = await caches.open(ENGINE_CACHE);
        try {
          const netResp = await fetch(new Request(req, { cache: 'no-cache' }));
          if (netResp && netResp.ok) {
            await cache.put(url.pathname, netResp.clone());
            return withIsolationHeaders(netResp);
          }
        } catch {
          // Offline fallback
        }
        const cached = await cache.match(url.pathname);
        if (cached) return withIsolationHeaders(cached);
        return new Response('Engine unavailable offline.', {
          status: 503,
          headers: { 'Content-Type': 'text/plain; charset=utf-8' },
        });
      })()
    );
    return;
  }

  // Navigation & App Shell: network-first online, seamless cache fallback offline
  if (req.mode === 'navigate' || SHELL_ASSETS.includes(url.pathname)) {
    event.respondWith(
      (async () => {
        const cache = await caches.open(SHELL_CACHE);
        const cacheKey =
          req.mode === 'navigate' && (url.pathname === '/' || url.pathname === '/index.html')
            ? '/index.html'
            : url.pathname;
        try {
          const netResp = await fetch(req);
          if (netResp && netResp.ok) {
            await cache.put(cacheKey, netResp.clone());
            return withIsolationHeaders(netResp);
          }
        } catch {
          // Offline fallback
        }
        const cached = await cache.match(cacheKey);
        if (cached) return withIsolationHeaders(cached);
        if (req.mode === 'navigate') {
          const fallback = await cache.match('/');
          if (fallback) return withIsolationHeaders(fallback);
        }
        return new Response('Offline and not cached yet.', {
          status: 503,
          headers: { 'Content-Type': 'text/plain; charset=utf-8' },
        });
      })()
    );
  }
});
