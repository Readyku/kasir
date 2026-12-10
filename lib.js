/* Readyku: bantuan bersama untuk Kasir, Owner, dan Pesan Online - readyku.id */
window.RK = (() => {
'use strict';
const LIC_PUB = 'BFnvN8yoSukg7n1yAkTb6B3GESs19hOsfSpxmS9YYeDaSInT4OybdHsWDAtFVsThYQeDgUsuznHMQwjt0Qtqktk';   // kunci publik ECDSA P-256 (raw, base64url) dari Sheet Lisensi Readyku
const rp = n => 'Rp' + Math.round(n || 0).toLocaleString('id-ID');
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const num = s => parseInt(String(s).replace(/[^\d]/g, ''), 10) || 0;
const pad = (n, l = 2) => String(n).padStart(l, '0');
const ymd = d => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
const today = () => ymd(new Date());
const hhmm = () => { const d = new Date(); return pad(d.getHours()) + ':' + pad(d.getMinutes()); };
const tglID = s => { const p = String(s).split('-'); return p[2] + '/' + p[1] + '/' + p[0]; };
const b64d = s => { const b = String(s).replace(/-/g, '+').replace(/_/g, '/'); return atob(b + '==='.slice((b.length + 3) % 4)); };
const okHost = u => /^https:\/\/script\.google\.com\//.test(u) || /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?\//.test(u);
// Link toko: APP#<f>=base64url(JSON). f = s (kasir), o (owner), p (pesan online).
function readLink(str, f) {
  const m = String(str).match(new RegExp('#' + f + '=([A-Za-z0-9_-]+)'));
  if (!m) return null;
  try { const o = JSON.parse(decodeURIComponent(escape(b64d(m[1])))); return okHost(o.u) ? o : null; } catch (e) { return null; }
}
async function req(url, opts, ms = 25000) {
  const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), ms);
  try {
    const r = await fetch(url, Object.assign({ signal: ctl.signal, redirect: 'follow', cache: 'no-store' }, opts || {}));
    const j = await r.json();
    if (!j.ok) { const e = new Error(j.err || 'gagal'); e.data = j; throw e; }
    return j;
  } finally { clearTimeout(t); }
}
const get = (u, params, ms) => req(u + (u.includes('?') ? '&' : '?') + new URLSearchParams(Object.assign({ _: Date.now() }, params)), null, ms);
const post = (u, body, ms) => req(u, { method: 'POST', body: JSON.stringify(body) }, ms);
async function sha(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return Array.from(new Uint8Array(b)).map(x => x.toString(16).padStart(2, '0')).join('');
}
const devCode = () => { const A = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; return Array.from(crypto.getRandomValues(new Uint8Array(3)), x => A[x % A.length]).join(''); };

/* ---- lisensi: kode = base64url(JSON{e,n,i,t}) + "." + tanda tangan ECDSA P-256 Readyku ---- */
let licCache = {};
async function checkLic(lic) {
  lic = lic || {};
  const k = (lic.e || '') + '|' + (lic.c || '');
  if (licCache[k]) return licCache[k];
  let r;
  try {
    if (!lic.c) r = { ok: false, msg: 'Kode lisensi belum diisi.' };
    else {
      const [p, s] = String(lic.c).split('.');
      const info = JSON.parse(decodeURIComponent(escape(b64d(p))));
      const key = await crypto.subtle.importKey('raw', Uint8Array.from(b64d(LIC_PUB), c => c.charCodeAt(0)), { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify']);
      const sig = Uint8Array.from(b64d(s), c => c.charCodeAt(0));
      const valid = await crypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, key, sig, new TextEncoder().encode(p));
      if (!valid) r = { ok: false, msg: 'Kode lisensi tidak sah.' };
      else if (String(info.e).toLowerCase() !== String(lic.e || '').toLowerCase()) r = { ok: false, msg: 'Kode lisensi ini untuk ' + info.e + ', sedangkan Google Sheet ini milik ' + (lic.e || 'akun lain') + '.' };
      else r = { ok: true, info };
    }
  } catch (e) { r = { ok: false, msg: 'Kode lisensi tidak dikenali.' }; }
  return (licCache[k] = r);
}

/* ---- notifikasi (web push) ---- */
const pushOk = () => 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
const isIOS = () => /iphone|ipad|ipod/i.test(navigator.userAgent);
const standalone = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
function u8(b64) { const s = b64d(b64); return Uint8Array.from(s, c => c.charCodeAt(0)); }
async function subscribe(vapidPub) {
  if (!pushOk()) return { err: isIOS() && !standalone() ? 'ios-pasang' : 'tidak-didukung' };
  const perm = await Notification.requestPermission();
  if (perm !== 'granted') return { err: 'ditolak' };
  const reg = await navigator.serviceWorker.ready;
  let sub = await reg.pushManager.getSubscription();
  if (sub && sub.options && sub.options.applicationServerKey) {
    const a = new Uint8Array(sub.options.applicationServerKey), b = u8(vapidPub);
    if (a.length !== b.length || a.some((x, i) => x !== b[i])) { await sub.unsubscribe(); sub = null; }
  }
  if (!sub) sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: u8(vapidPub) });
  return { sub: sub.toJSON() };
}
async function currentSub() { try { if (!pushOk()) return null; const reg = await navigator.serviceWorker.getRegistration(); const s = reg && await reg.pushManager.getSubscription(); return s ? s.toJSON() : null; } catch (e) { return null; } }
// Service worker tidak bisa membaca localStorage: simpan alamat pengambilan notifikasi di Cache Storage.
async function pushConn(kind, data) {
  try { const c = await caches.open('rk-push'); data ? await c.put('./__push/' + kind, new Response(JSON.stringify(data))) : await c.delete('./__push/' + kind); } catch (e) {}
}
const pushErr = e => ({ 'ios-pasang': 'Di iPhone, pasang dulu aplikasi ke Layar Utama (Bagikan > Tambah ke Layar Utama), buka dari ikon, lalu nyalakan notifikasi.',
  'tidak-didukung': 'Browser ini belum mendukung notifikasi. Pakai Chrome di Android atau Safari iOS 16.4+ dari Layar Utama.',
  'ditolak': 'Izin notifikasi ditolak. Buka pengaturan situs di browser, izinkan Notifikasi, lalu coba lagi.' }[e] || 'Gagal menyalakan notifikasi.');
// Versi baru aplikasi dari Readyku: service worker baru langsung aktif, lalu halaman dimuat ulang saat aman
// (aman() = tidak sedang mengisi pesanan/form). Kalau belum aman, muncul bilah kecil "Versi baru siap".
const sw = aman => {
  if (!('serviceWorker' in navigator) || location.protocol === 'file:') return;
  navigator.serviceWorker.register('sw.js').then(reg => { setInterval(() => { reg.update().catch(() => {}); }, 30 * 60 * 1000); }).catch(() => {});
  let punya = !!navigator.serviceWorker.controller, baru = false;
  const siap = () => !aman || aman(), coba = () => { if (baru && document.visibilityState === 'visible' && siap()) location.reload(); };
  const bilah = () => {
    if (document.getElementById('rkBaru')) return;
    const el = document.createElement('div'); el.id = 'rkBaru'; el.className = 'rkbaru'; el.setAttribute('role', 'status');
    el.innerHTML = '<span>Versi baru aplikasi siap.</span><button type="button">Muat ulang</button>';
    el.querySelector('button').onclick = () => location.reload(); document.body.appendChild(el);
  };
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (!punya) { punya = true; return; } baru = true; coba(); bilah(); });
  document.addEventListener('visibilitychange', coba); setInterval(coba, 60000);
};
return { rp, esc, num, pad, ymd, today, hhmm, tglID, readLink, get, post, sha, devCode, checkLic, pushOk, isIOS, standalone, subscribe, currentSub, pushConn, pushErr, sw };
})();
