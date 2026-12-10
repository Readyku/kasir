// Kasir Readyku: simpan tampilan aplikasi agar tetap bisa dibuka tanpa internet, dan terima notifikasi.
const CACHE = 'kasir-readyku-v13';
const FILES = ['./', './index.html', './app.js', './lib.js', './printer.js', './style.css', './qr.html', './vendor/qrcode.js', './owner.html', './owner.js', './pesan.html', './pesan.js',
  './manifest.webmanifest', './owner.webmanifest', './icon-192.png', './icon-512.png', './icon-maskable-512.png', './apple-touch-icon.png', './owner-192.png', './owner-512.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && k !== 'rk-push').map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.pathname.includes('/__push/')) return; // data toko tidak pernah disimpan di cache
  // Tampilan dibuka dari simpanan (cepat walau sinyal jelek), lalu diperbarui di belakang.
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(hit => {
    const net = fetch(e.request).then(r => { if (r.ok) { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); } return r; })
      .catch(() => hit || caches.match('./index.html'));
    return hit || net;
  }));
});

// Push tanpa isi: ambil notifikasi terbaru dari Google Sheet toko, lalu tampilkan.
async function ambil(kind) {
  const c = await caches.open('rk-push'), r = await c.match('./__push/' + kind);
  if (!r) return [];
  const d = await r.json(), q = new URLSearchParams(Object.assign({ a: 'notif', since: d.since || Date.now() - 600000, _: Date.now() }, d.q));
  const j = await (await fetch(d.u + '?' + q, { cache: 'no-store' })).json();
  const n = (j && j.ok && j.n) || [];
  if (n.length) { d.since = n[n.length - 1].w; await c.put('./__push/' + kind, new Response(JSON.stringify(d))); }
  return n.map(x => Object.assign({ kind }, x));
}
self.addEventListener('push', e => e.waitUntil((async () => {
  let list = [];
  for (const k of ['owner', 'kasir']) { try { list = list.concat(await ambil(k)); } catch (x) {} }
  const seen = new Set(); list = list.filter(x => { const id = x.w + x.t; if (seen.has(id)) return false; seen.add(id); return true; });
  if (!list.length) return self.registration.showNotification('Readyku', { body: 'Ada kabar baru dari toko. Ketuk untuk melihat.', icon: 'icon-192.png', badge: 'icon-192.png', tag: 'rk' });
  const show = list.length > 3 ? [{ t: list.length + ' notifikasi baru', i: list.slice(-3).map(x => x.t).join(' · '), kind: list[0].kind, j: 'ringkas' }] : list;
  for (const x of show) await self.registration.showNotification(x.t, { body: x.i, icon: x.kind === 'owner' ? 'owner-192.png' : 'icon-192.png', badge: 'icon-192.png', tag: 'rk-' + x.j + '-' + (x.w || ''), data: { kind: x.kind, j: x.j } });
})()));
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const d = e.notification.data || {}, page = d.kind === 'kasir' ? './index.html' : './owner.html';
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(ws => {
    const w = ws.find(c => c.url.includes(page.slice(2)) || (page === './index.html' && /\/kasir\/(index\.html)?(\?|#|$)/.test(c.url)));
    if (w) { w.postMessage({ rk: 'notif', j: d.j }); return w.focus(); }
    return self.clients.openWindow(page + (d.j === 'online' ? '#onl' : ''));
  }));
});
