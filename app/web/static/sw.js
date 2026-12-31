/* VAI PWA Service Worker — static shell cache + Web Push (RFC 8291) notifications */
const CACHE = 'vai-shell-v78';
const FACE_CACHE = 'vai-face-v1';
const FACE_CDN_PREFIX = 'https://cdn.jsdelivr.net/npm/@vladmandic/face-api@1/';
const STATIC_ASSETS = [
  '/static/app.css?v=b7ae6674',
  '/static/app.js?v=3f047e9a',
  '/static/vai-icon.svg',
  '/static/vai-icon-180.png',
  '/static/vai-icon-192.png',
  '/static/vai-icon-512.png',
  '/static/jsQR.js',
  '/manifest.json',
  '/student-manifest.json',
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE).then(cache => cache.addAll(STATIC_ASSETS).catch(() => {})).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE && k !== FACE_CACHE).map(k => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET') return;
  const isFaceAsset =
    (url.origin === self.location.origin && url.pathname.startsWith('/static/face/')) ||
    event.request.url.startsWith(FACE_CDN_PREFIX);
  if (isFaceAsset) {
    event.respondWith(
      caches.open(FACE_CACHE).then(cache =>
        cache.match(event.request, { ignoreSearch: false }).then(cached => {
          if (cached) return cached;
          return fetch(event.request).then(resp => {
            if (resp && resp.ok && (resp.type === 'basic' || resp.type === 'cors')) {
              cache.put(event.request, resp.clone()).catch(() => {});
            }
            return resp;
          }).catch(() => Response.error());
        })
      )
    );
    return;
  }
  if (url.origin !== self.location.origin || url.pathname.startsWith('/api/')) return;
  if (url.pathname.startsWith('/static/') || url.pathname === '/manifest.json' || url.pathname === '/student-manifest.json') {
    event.respondWith(
      caches.open(CACHE).then(cache =>
        cache.match(event.request).then(cached => {
          const network = fetch(event.request).then(resp => {
            if (resp && resp.ok) cache.put(event.request, resp.clone());
            return resp;
          }).catch(() => cached || Response.error());
          return cached || network;
        })
      )
    );
  }
});

self.addEventListener('push', event => {
  let data = {};
  try {
    data = event.data ? event.data.json() : {};
  } catch (_) {
    data = { body: event.data ? event.data.text() : '' };
  }
  const title = data.title || 'VAI — إشعار جديد';
  const body = data.body || 'لديك إشعار جديد في بوابة الطالب.';
  const url = data.url || '/student#notifications';
  const urgent = data.priority === 'urgent';
  const opts = {
    body,
    icon: '/static/vai-icon-192.png',
    badge: '/static/vai-icon-192.png',
    dir: 'rtl',
    lang: 'ar',
    tag: data.tag || 'vai-notification',
    renotify: true,
    requireInteraction: urgent,
    vibrate: urgent ? [220, 90, 220, 90, 220] : [160, 80, 160],
    data: { url, id: data.id || null },
  };
  event.waitUntil(
    Promise.all([
      self.registration.showNotification(title, opts),
      self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(clients => {
        for (const c of clients) {
          try { c.postMessage({ type: 'vai:push', payload: data }); } catch (_) {}
        }
      }),
    ])
  );
});

self.addEventListener('notificationclick', event => {
  event.notification.close();
  const targetUrl = (event.notification.data && event.notification.data.url) || '/student#notifications';
  event.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(clients => {
      for (const client of clients) {
        const isTargetStudent = targetUrl.startsWith('/student');
        const cPath = new URL(client.url).pathname;
        const clientMatches = isTargetStudent ? cPath.startsWith('/student') : !cPath.startsWith('/student');
        if (client.url.startsWith(self.location.origin) && clientMatches && 'focus' in client) {
          try { client.postMessage({ type: 'vai:open-notifications', url: targetUrl }); } catch (_) {}
          return client.focus();
        }
      }
      if (self.clients.openWindow) return self.clients.openWindow(targetUrl);
    })
  );
});
