/* Keeps the site on the phone after the first visit: it opens at once, and without internet. Touches only its own store. */
const V = '92fa28db', STORE = 'manakir-1', FILES = ["./", "nails.js?v=92fa28db", "designs.js?v=92fa28db", "words.js?v=92fa28db", "suits.js?v=92fa28db", "rooms.js?v=92fa28db", "gl.js?v=92fa28db", "plate.js?v=92fa28db", "lift.js?v=92fa28db", "demo.js?v=92fa28db", "net.js?v=92fa28db", "netrun.js?v=92fa28db", "hands.js?v=92fa28db", "hand.js?v=92fa28db", "live.js?v=92fa28db", "app.js?v=92fa28db", "hand.jpg?v=92fa28db", "manifest.webmanifest?v=92fa28db", "light/salon.jpg?v=92fa28db", "light/sky.jpg?v=92fa28db", "light/studio.jpg?v=92fa28db", "light/window.jpg?v=92fa28db", "fonts/alexandria-ar.woff2", "fonts/alexandria-la.woff2", "fonts/ruqaa-ar.woff2", "fonts/ruqaa-la.woff2", "icon-192.png"], here = new URL('./', location).pathname;
addEventListener('install', e => e.waitUntil(caches.open(STORE).then(s => Promise.all(FILES.map(f => s.match(f).then(r => r || s.add(f)).catch(() => { })))).then(() => skipWaiting())));
addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('manakir-') && k != STORE) await caches.delete(k);
  const s = await caches.open(STORE); for (const q of await s.keys()) { const v = new URL(q.url).searchParams.get('v'); if (v && v != V) await s.delete(q) }
  await clients.claim()
})()));
addEventListener('fetch', e => {
  const q = e.request, u = new URL(q.url); if (q.method != 'GET' || u.origin != location.origin || !u.pathname.startsWith(here)) return;
  const keep = (key, r) => { if (r.status == 200 && r.type == 'basic') { const c = r.clone(); e.waitUntil(caches.open(STORE).then(s => s.put(key, c)).catch(() => { })) } return r };
  /* the page itself always comes fresh when there is a connection */
  if (q.mode == 'navigate') return e.respondWith(fetch(q).then(r => u.pathname == here ? keep(here, r) : r).catch(async () => (await caches.open(STORE).then(s => s.match(here))) || Response.error()));
  e.respondWith(caches.open(STORE).then(s => s.match(q)).catch(() => { }).then(r => r || fetch(q).then(r => keep(q, r))))
});
