/* Keeps the site on the phone after the first visit: it opens at once, and without internet. Touches only its own store. */
const V = '%V%', STORE = 'manakir-1', FILES = [/*FILES*/], here = new URL('./', location).pathname;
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
