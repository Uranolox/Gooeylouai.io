// This used to be the Unity build's offline cache. It kept serving old copies of every page on
// the site, so now it only cleans up: it deletes everything it saved, removes itself, and reloads
// any open tabs so they get the live files.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) await caches.delete(k);
    await self.registration.unregister();
    for (const c of await self.clients.matchAll({ type: 'window' })) c.navigate(c.url);
  })());
});
