const CACHE = 'horae-v19';
const ASSETS = [
  './',
  './index.html',
  './manifest.json'
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)));
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', e => {
  e.respondWith(
    caches.match(e.request).then(cached => {
      return cached || fetch(e.request).then(res => {
        if (res.ok && e.request.url.startsWith(self.location.origin)) {
          const clone = res.clone();
          caches.open(CACHE).then(c => c.put(e.request, clone));
        }
        return res;
      }).catch(() => cached);
    })
  );
});

// ─── Push Event ───
// Fired by the OS when the Supabase Edge Function sends a web push message.
// This runs even when the app is completely closed. The `e.waitUntil` call
// keeps the service worker alive until the notification is shown.
self.addEventListener('push', e => {
  let payload = { title: 'Horae', body: 'Time to pray', data: {} };
  try {
    if (e.data) {
      const json = e.data.json();
      payload = {
        title: json.title || 'Horae',
        body: json.body || 'Time to pray',
        data: json.data || {}
      };
    }
  } catch (err) {
    // If payload isn't JSON, try plain text
    if (e.data) {
      payload.body = e.data.text() || 'Time to pray';
    }
  }

  const opts = {
    body: payload.body,
    icon: 'icon-192.png',
    badge: 'icon-192.png',
    tag: payload.data.tag || 'horae-push',
    requireInteraction: !!payload.data.requireInteraction,
    data: payload.data
  };

  e.waitUntil(self.registration.showNotification(payload.title, opts));
});

// Handle notification click — opens the URL embedded in the notification's data,
// or just focuses the app. This is what makes YouVersion deep-links work from
// the lock screen / background.
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const data = e.notification.data || {};
  const useModal = data.useModal;
  const url = data.openUrl;

  e.waitUntil((async () => {
    const allClients = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });

    if (useModal) {
      // Prayer with modal — post message to open the prayer modal
      for (const client of allClients) {
        if ('focus' in client) {
          await client.focus();
          client.postMessage({
            type: 'open-scripture-modal',
            ref: data.ref || null,
            hourTitle: data.hourTitle || 'Prayer',
            hourId: data.hourId || null
          });
          return;
        }
      }
      // No existing window — open the app with modal data in URL hash
      if (self.clients.openWindow) {
        const params = encodeURIComponent(JSON.stringify({
          ref: data.ref || null,
          hourTitle: data.hourTitle || 'Prayer',
          hourId: data.hourId || null
        }));
        await self.clients.openWindow('./#scripture=' + params);
      }
    } else if (url) {
      // Non-scripture prayer with a URL — navigate directly
      for (const client of allClients) {
        if ('focus' in client) {
          await client.focus();
          if ('navigate' in client) {
            try { await client.navigate(url); return; } catch {}
          }
          client.postMessage({ type: 'open-url', url });
          return;
        }
      }
      if (self.clients.openWindow) {
        await self.clients.openWindow(url);
      }
    } else {
      // No URL — just focus or open the app
      for (const client of allClients) {
        if ('focus' in client) { await client.focus(); return; }
      }
      if (self.clients.openWindow) await self.clients.openWindow('./');
    }
  })());
});
