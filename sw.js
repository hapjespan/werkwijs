// Werkwijs: ontvangt de dagelijkse melding en opent de link bij een tik. Slaat niets op en onderschept geen verkeer.
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener('push', function (e) {
  var d = {};
  try { d = e.data.json(); } catch (x) {}
  e.waitUntil(self.registration.showNotification(d.title || 'Werkwijs', {
    body: d.body || 'De nieuwe post staat online.', icon: '/icon-192.png', badge: '/icon-192.png', tag: d.tag || 'werkwijs', data: { url: d.url || '/' }
  }));
});
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  e.waitUntil(self.clients.openWindow((e.notification.data && e.notification.data.url) || '/'));
});
