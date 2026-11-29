/* Kasir Readyku v1.0 - readyku.id */
(() => {
'use strict';
const $ = id => document.getElementById(id);
const rp = n => 'Rp' + Math.round(n).toLocaleString('id-ID');
const num = s => parseInt(String(s).replace(/[^\d]/g, ''), 10) || 0;
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const pad = (n, l = 2) => String(n).padStart(l, '0');
const today = () => { const d = new Date(); return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
const hhmm = () => { const d = new Date(); return pad(d.getHours()) + ':' + pad(d.getMinutes()); };
const tglID = s => { const p = s.split('-'); return p[2] + '/' + p[1] + '/' + p[0]; };
const KEY = 'kasirReadyku';
const DEMO_MENU = [
  { k: 'AYG', c: 'Makanan', n: 'Ayam geprek', h: 18000, v: [{ l: 'Level pedas', o: [['0', 0], ['1', 0], ['2', 0], ['3', 0], ['5', 0]] }] },
  { k: 'NSG', c: 'Makanan', n: 'Nasi goreng', h: 17000, v: [{ l: 'Porsi', o: [['Biasa', 0], ['Spesial', 5000]] }] },
  { k: 'SOT', c: 'Makanan', n: 'Soto ayam', h: 16000, v: [] },
  { k: 'ETH', c: 'Minuman', n: 'Es teh', h: 5000, v: [{ l: 'Rasa', o: [['Manis', 0], ['Tawar', 0]] }] },
  { k: 'KSU', c: 'Minuman', n: 'Kopi susu', h: 12000, v: [{ l: 'Sajian', o: [['Panas', 0], ['Es', 2000]] }] },
  { k: 'KRP', c: 'Tambahan', n: 'Kerupuk', h: 2000, v: [] }];

let S = { conn: null, demo: false, dev: null, cfg: null, q: [], trx: [], shift: null, lastOk: 0, lastErr: '', lastCfg: 0, role: 'kasir', ownerHash: null };
try { const x = JSON.parse(localStorage.getItem(KEY)); if (x && typeof x === 'object') S = Object.assign(S, x); } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
let ownerHash = null, nRole = 'kasir', dRange = 'hari', dBusy = false, lastDash = null;
let cart = [], cat = null, otype = 'Makan di sini', method = 'TUNAI', draft = null, view = 'kasir', installEv = null, busy = false;

async function sha(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return Array.from(new Uint8Array(b)).map(x => x.toString(16).padStart(2, '0')).join('');
}
const keyOf = () => (S.demo ? 'demo' : S.conn.k);
async function pinOk(pin, hash) { return !!pin && (await sha(keyOf() + ':' + String(pin).trim())) === hash; }
async function demoCfg() {
  return { toko: 'Warung Contoh', mode: 'sendiri', wa: '', po: await sha('demo:1234'), menu: DEMO_MENU,
    kasir: [{ n: 'Dina', p: await sha('demo:1111') }, { n: 'Rudi', p: await sha('demo:2222') }], ver: 'contoh' };
}

/* ---------------- sambungan ke Google Sheet ---------------- */
function parseLink(str) {
  const m = String(str).match(/#s=([A-Za-z0-9_-]+)/);
  if (!m) return null;
  try {
    const b = m[1].replace(/-/g, '+').replace(/_/g, '/');
    const o = JSON.parse(decodeURIComponent(escape(atob(b + '==='.slice((b.length + 3) % 4)))));
    const okHost = /^https:\/\/script\.google\.com\//.test(o.u) || /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?\//.test(o.u);
    return okHost && o.k ? { u: o.u, k: String(o.k) } : null;
  } catch (e) { return null; }
}
async function call(opts) {
  const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 25000);
  try {
    const url = opts ? S.conn.u : S.conn.u + (S.conn.u.includes('?') ? '&' : '?') + 'k=' + encodeURIComponent(S.conn.k) + '&_=' + Date.now();
    const r = await fetch(url, Object.assign({ signal: ctl.signal, redirect: 'follow', cache: 'no-store' }, opts || {}));
    const j = await r.json();
    if (!j.ok) throw new Error(j.err || 'gagal');
    return j;
  } finally { clearTimeout(t); }
}
function applyCfg(c) {
  S.lastCfg = Date.now();
  if (!S.cfg || S.cfg.ver !== c.ver) { const modeChanged = S.cfg && S.cfg.mode !== c.mode; S.cfg = c; renderMenu(); renderTop(); if (modeChanged) { S.trx.forEach(t => { if (!t.settled) t.settled = 'ganti-mode'; }); S.shift = null; route(); } }
}
async function sync(force) {
  if (!S.conn || S.demo || busy) return;
  busy = true; renderTop();
  let again = false;
  try {
    if (S.q.length) {
      const batch = S.q.slice(0, 40);
      const j = await call({ method: 'POST', body: JSON.stringify({ k: S.conn.k, ev: batch, wantCfg: force || Date.now() - S.lastCfg > 60000 }) });
      const done = new Set(j.acked || []);
      S.q = S.q.filter(ev => !done.has(ev.eid));
      S.trx.forEach(t => { if (done.has(t.id)) t.sync = true; });
      if (j.cfg) applyCfg(j.cfg);
      again = S.q.length > 0 && done.size > 0;
    } else if (force || Date.now() - S.lastCfg > 60000) {
      applyCfg((await call()).cfg);
    }
    S.lastOk = Date.now(); S.lastErr = '';
  } catch (e) {
    S.lastErr = e && e.message === 'kunci' ? 'Link kasir tidak berlaku. Minta link baru ke owner.' : (navigator.onLine === false ? 'Offline' : 'Belum tersambung');
  } finally {
    busy = false; save(); renderTop();
    if (view === 'riwayat') renderHist();
    if (view === 'perangkat') renderDev();
    if (again) setTimeout(sync, 300);
  }
}
function queue(ev) { if (!S.demo) S.q.push(ev); save(); setTimeout(sync, 50); }

/* ---------------- alur layar ---------------- */
const isOwner = () => S.role === 'owner' && !!S.ownerHash;
const canPantau = () => !S.demo && !!(isOwner() || ownerHash);
function show(v) {
  if (v === 'kasir' && S.cfg && S.cfg.mode === 'karyawan' && !S.shift) { renderLogin(); v = 'login'; }
  if (v === 'pantau' && !canPantau()) v = 'kasir';
  view = v;
  document.querySelectorAll('.view').forEach(x => x.classList.toggle('on', x.id === 'v-' + v));
  document.querySelectorAll('#tabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.v === v));
  if (v === 'riwayat') renderHist();
  if (v === 'tutup') renderSum();
  if (v === 'perangkat') renderDev();
  if (v === 'pantau') { if (lastDash) renderDash(lastDash); loadDash(); }
}
function route() {
  const main = !!(S.dev && S.cfg && (S.conn || S.demo));
  $('tabs').hidden = !main || (S.cfg.mode === 'karyawan' && !S.shift && !isOwner());
  $('tabPantau').hidden = !main || !canPantau();
  renderTop();
  if (!S.conn && !S.demo) return show('welcome');
  if (!S.dev) return show('name');
  if (!S.cfg) return show('name');
  if (S.cfg.mode === 'karyawan' && !S.shift && !isOwner()) { renderLogin(); return show('login'); }
  $('tabTutup').textContent = S.cfg.mode === 'karyawan' ? 'Tutup shift' : 'Tutup kasir';
  $('tutupH').textContent = $('tabTutup').textContent;
  $('demoBanner').hidden = !S.demo;
  renderMenu(); renderCart();
  const views = ['kasir', 'riwayat', 'tutup', 'perangkat'].concat(canPantau() ? ['pantau'] : []);
  show(views.includes(view) ? view : (isOwner() ? 'pantau' : 'kasir'));
}
function renderTop() {
  $('toko').textContent = S.cfg ? S.cfg.toko : 'Belum tersambung';
  const who = $('who'), sy = $('sync');
  who.hidden = !S.cfg; who.textContent = S.shift ? 'Kasir: ' + S.shift.kasir : isOwner() ? 'Owner · ' + (S.dev ? S.dev.name : '') : (S.cfg && S.cfg.mode === 'karyawan' ? 'Belum masuk' : (S.dev ? S.dev.name : ''));
  sy.hidden = !S.cfg;
  if (S.demo) { sy.className = 'chip'; sy.textContent = 'Mode contoh'; return; }
  const n = S.q.length;
  sy.className = 'chip' + (S.lastErr && S.lastErr !== 'Offline' && S.lastErr !== 'Belum tersambung' ? ' err' : n ? ' wait' : '');
  sy.textContent = busy ? 'Mengirim…' : n ? n + ' menunggu kirim' + (S.lastErr ? ' · ' + S.lastErr.toLowerCase() : '') : (S.lastErr || 'Tersinkron');
}

/* ---------------- kasir ---------------- */
const menu = () => (S.cfg ? S.cfg.menu : []);
const item = k => menu().find(m => m.k === k);
function renderMenu() {
  const cs = [...new Set(menu().map(m => m.c))];
  if (!cs.includes(cat)) cat = cs[0];
  $('cats').innerHTML = cs.map(c => `<button data-cat="${esc(c)}" aria-pressed="${c === cat}">${esc(c)}</button>`).join('');
  $('grid').innerHTML = menu().filter(m => m.c === cat).map(m => `<button class="p" data-k="${esc(m.k)}"><b>${esc(m.n)}</b><small>${m.v.length ? esc(m.v.map(v => v.l).join(', ')) : '&nbsp;'}</small><span>${rp(m.h)}</span></button>`).join('') || '<p class="empty">Menu kosong. Owner mengisi menu di Google Sheet.</p>';
}
function addLine(line) {
  const same = cart.find(c => c.k === line.k && c.lbl.join() === line.lbl.join() && c.note === line.note);
  same ? (same.q += line.q) : cart.push(line);
  renderCart();
}
function tapItem(k) {
  const m = item(k); if (!m) return;
  if (!m.v.length) return addLine({ k: m.k, n: m.n, h: m.h, add: 0, lbl: [], note: '', q: 1 });
  draft = { k, sel: m.v.map(() => 0), q: 1 };
  $('optDlg').innerHTML = `<h2>${esc(m.n)}</h2>` + m.v.map((v, i) => `<p class="note">${esc(v.l)}</p><div class="opts">${v.o.map((o, j) => `<button data-vi="${i}" data-oj="${j}" aria-pressed="${j === 0}">${esc(o[0])}${o[1] ? ' +' + (o[1] / 1000) + 'rb' : ''}</button>`).join('')}</div>`).join('') +
    `<p class="note">Catatan</p><input id="optNote" placeholder="mis. tanpa es, sambal dipisah" style="margin:6px 0 12px"><div class="q" style="justify-content:center;margin-bottom:12px"><button data-oq="-1" aria-label="Kurangi">−</button><b id="optQ" style="min-width:30px;text-align:center">1</b><button data-oq="1" aria-label="Tambah">+</button></div><button class="primary" id="optAdd">Tambah ke pesanan</button><button class="wide" id="optX">Batal</button>`;
  $('optOv').classList.add('on');
}
function addDraft() {
  const m = item(draft.k), sel = m.v.map((v, i) => v.o[draft.sel[i]]);
  addLine({ k: m.k, n: m.n, h: m.h, add: sel.reduce((a, o) => a + o[1], 0), lbl: m.v.map((v, i) => (/pedas/i.test(v.l) ? 'Lv ' : '') + sel[i][0]), note: $('optNote').value.trim(), q: draft.q });
  $('optOv').classList.remove('on');
}
function editNote(i) {
  const c = cart[i];
  $('optDlg').innerHTML = `<h2>${esc(c.n)}</h2><p class="note">Catatan</p><input id="noteIn" value="${esc(c.note)}" style="margin:6px 0 12px"><button class="primary" id="noteOk" data-ni="${i}">Simpan catatan</button><button class="wide" id="optX">Batal</button>`;
  $('optOv').classList.add('on'); $('noteIn').focus();
}
const lineTot = c => (c.h + c.add) * c.q, total = () => cart.reduce((a, c) => a + lineTot(c), 0);
function renderCart() {
  $('cart').innerHTML = cart.length ? cart.map((c, i) => `<div class="row"><div class="n" data-note="${i}" role="button" tabindex="0">${esc(c.n)}<small>${esc([...c.lbl, c.note].filter(Boolean).join(' · ') || 'Ketuk untuk catatan')} · ${rp(c.h + c.add)}</small></div><div class="q"><button data-ci="${i}" data-cd="-1" aria-label="Kurangi">−</button><b>${c.q}</b><button data-ci="${i}" data-cd="1" aria-label="Tambah">+</button></div></div>`).join('') : '<p class="empty">Tap menu untuk menambah</p>';
  const t = total();
  $('tot').textContent = rp(t); $('barT').textContent = rp(t); $('barN').textContent = cart.reduce((a, c) => a + c.q, 0) + ' item';
  const qs = [t, ...[20000, 50000, 100000].filter(v => v > t)].slice(0, 4);
  $('quick').innerHTML = t ? qs.map((v, i) => `<button data-cash="${v}">${i ? rp(v) : 'Uang pas'}</button>`).join('') : '';
  updPay();
}
function updPay() {
  const t = total(), c = num($('cash').value), cm = method === 'TUNAI';
  $('cashBox').hidden = !cm; $('nonCash').hidden = cm;
  $('chg').textContent = rp(Math.max(0, c - t));
  $('payWarn').textContent = cm && t && c && c < t ? 'Uang kurang ' + rp(t - c) : '';
  $('save').disabled = !t || (cm && c < t);
}
function struk(t) {
  const W = 32, line = '-'.repeat(W), lr = (a, b) => a + ' '.repeat(Math.max(1, W - a.length - b.length)) + b, f = n => n.toLocaleString('id-ID');
  const L = [S.cfg.toko, tglID(t.tgl) + ' ' + t.jam + '  ' + t.id, t.kasir + ' · ' + t.ot + (t.cust ? ' · ' + t.cust : ''), line];
  t.items.forEach(c => { L.push(c.n + (c.lbl.length ? ' (' + c.lbl.join(', ') + ')' : '')); if (c.note) L.push('  * ' + c.note); L.push(lr('  ' + c.q + ' x ' + f(c.h + c.add), f(lineTot(c)))); });
  L.push(line, lr('TOTAL', f(t.total)), lr(t.m, f(t.bayar)));
  if (t.m === 'TUNAI') L.push(lr('Kembali', f(t.bayar - t.total)));
  L.push('', 'Terima kasih');
  return L.join('\n');
}
function saveOrder() {
  const tot = total(); if (!tot) return;
  if (method === 'TUNAI' && num($('cash').value) < tot) return;
  S.dev.seq++;
  const t = { id: S.dev.code + '-' + pad(S.dev.seq, 4), tgl: today(), jam: hhmm(), dev: S.dev.name, kasir: S.shift ? S.shift.kasir : 'Owner', ot: otype, cust: $('cust').value.trim(),
    m: method, total: tot, bayar: method === 'TUNAI' ? num($('cash').value) : tot, items: cart.map(c => ({ k: c.k, n: c.n, h: c.h, add: c.add, lbl: c.lbl, note: c.note, q: c.q })), st: 'OK' };
  S.trx.push(Object.assign({ sync: false, shiftId: S.shift ? S.shift.id : null }, t));
  pruneTrx();
  queue({ kind: 'trx', eid: t.id, t });
  cart = []; $('cash').value = ''; $('cust').value = ''; renderCart(); renderTop();
  const s = struk(t);
  $('rcpt').textContent = s;
  $('waStruk').href = 'https://wa.me/?text=' + encodeURIComponent(s);
  $('rcOv').classList.add('on'); $('newTrx').focus();
}

/* ---------------- riwayat ---------------- */
// Pesanan yang belum "ditutup" (seperti EDC sebelum settlement). Setelah tutup, daftar kembali kosong.
const open_ = () => S.cfg.mode === 'karyawan'
  ? (S.shift ? S.trx.filter(t => !t.settled && t.shiftId === S.shift.id) : [])
  : S.trx.filter(t => !t.settled);
function renderHist() {
  const T = open_().slice().reverse(), closedToday = S.trx.filter(t => t.settled && t.tgl === today()).length;
  $('hist').innerHTML = (T.length ? `<table><thead><tr><th>No</th><th>Jam</th><th>Bayar</th><th class="r">Total</th><th>Kirim</th><th>Status</th></tr></thead><tbody>${T.map(t => `<tr class="${t.st === 'BATAL' ? 'batal' : ''}"><td>${esc(t.id)}</td><td>${t.tgl === today() ? '' : tglID(t.tgl) + ' '}${t.jam}</td><td>${t.m}</td><td class="r">${rp(t.total)}</td><td>${S.demo ? '<span class="tag o">Contoh</span>' : t.sync ? '<span class="tag g">Terkirim</span>' : '<span class="tag o">Menunggu</span>'}</td><td>${t.st === 'BATAL' ? '<span class="tag r">BATAL</span>' : `<button data-x="${esc(t.id)}">Batalkan</button><span data-pinw="${esc(t.id)}" hidden><input inputmode="numeric" type="password" placeholder="PIN owner" aria-label="PIN owner" style="width:120px;margin:4px 0"><button data-y="${esc(t.id)}">OK</button></span>`}</td></tr>`).join('')}</tbody></table>` : '<p class="empty">Belum ada pesanan sejak tutup terakhir.</p>')
    + (closedToday ? `<p class="note" style="margin-top:8px">${closedToday} pesanan hari ini sudah ditutup dan tersimpan di Google Sheet.</p>` : '');
}
async function voidTrx(id, pin, inp) {
  if (!(await pinOk(pin, S.cfg.po))) { inp.value = ''; inp.placeholder = 'PIN salah'; return; }
  const t = S.trx.find(x => x.id === id); if (!t || t.st === 'BATAL' || t.settled) return;
  t.st = 'BATAL'; queue({ kind: 'void', eid: 'void:' + id, id }); renderHist(); renderTop();
}

/* ---------------- tutup shift / rekap (settlement) ---------------- */
function calc() {
  const ok = open_().filter(t => t.st === 'OK'), by = m => ok.filter(t => t.m === m).reduce((a, t) => a + t.total, 0);
  const modal = S.cfg.mode === 'karyawan' ? (S.shift ? S.shift.modal : 0) : num(($('modalIn') || {}).value);
  return { ok, tunai: by('TUNAI'), qris: by('QRIS'), tf: by('TRANSFER'), modal };
}
function renderSum() {
  const k = S.cfg.mode === 'karyawan';
  if (!k && !$('modalIn')) document.querySelector('label[for=laci]').insertAdjacentHTML('beforebegin', '<label for="modalIn" class="note" style="display:block">Modal awal laci</label><input id="modalIn" inputmode="numeric" value="0" style="margin-bottom:8px">');
  const c = calc();
  $('sum').innerHTML = [k ? ['Modal awal laci', c.modal] : null, ['Tunai', c.tunai], ['QRIS', c.qris], ['Transfer', c.tf], ['Seharusnya di laci', c.modal + c.tunai]].filter(Boolean)
    .map(([a, b]) => `<div class="kv"><span>${a}</span><b>${rp(b)}</b></div>`).join('') + `<p class="note">${c.ok.length} pesanan sejak tutup terakhir${k && S.shift ? ' · kasir ' + esc(S.shift.kasir) + ' sejak ' + S.shift.buka : ''}</p>`;
  $('close').disabled = k && !S.shift;
}
function closeShift() {
  const raw = $('laci').value.trim();
  if (!raw) { $('laciWarn').textContent = 'Hitung dan isi dulu uang di laci.'; return; }
  const c = calc(), laci = num(raw), sel = laci - (c.modal + c.tunai), k = S.cfg.mode === 'karyawan';
  const first = c.ok.length ? c.ok[0] : null;
  const s = { id: S.dev.code + '-S' + Date.now().toString(36), dev: S.dev.name, kasir: k ? S.shift.kasir : 'Owner', buka: k ? S.shift.buka : (first ? tglID(first.tgl) + ' ' + first.jam : tglID(today())),
    tutup: tglID(today()) + ' ' + hhmm(), modal: c.modal, tunai: c.tunai, qris: c.qris, tf: c.tf, laci, n: c.ok.length };
  open_().forEach(t => { t.settled = s.id; });           // settlement: semua pesanan terbuka (termasuk batal) ditutup
  queue({ kind: 'shift', eid: s.id, s });
  const wait = S.q.filter(ev => ev.kind === 'trx').length;
  const txt = `${S.cfg.toko}\n${k ? 'Tutup shift ' + s.kasir : 'Tutup kasir'} · ${s.tutup}\nPesanan: ${s.n}\nOmzet: ${rp(c.tunai + c.qris + c.tf)}\nTunai ${rp(c.tunai)} · QRIS ${rp(c.qris)} · Transfer ${rp(c.tf)}\nUang di laci: ${rp(laci)} (selisih ${sel > 0 ? '+' : sel < 0 ? '−' : ''}${rp(Math.abs(sel))})` + (wait ? `\nBelum terkirim ke Sheet: ${wait} pesanan` : '');
  const wa = S.cfg.wa ? `https://wa.me/${S.cfg.wa}?text=${encodeURIComponent(txt)}` : `https://wa.me/?text=${encodeURIComponent(txt)}`;
  $('rekapOut').innerHTML = `<div class="receipt" id="rkTxt"></div><a class="btn" target="_blank" rel="noopener" href="${wa}">Kirim ringkasan ke WA owner</a><p class="note">${S.demo ? 'Mode contoh: rekap tidak dikirim ke mana pun.' : 'Rincian setiap pesanan sudah tercatat di Google Sheet (sheet Transaksi, Item, Shift).'}</p>`;
  $('rkTxt').textContent = txt; $('laciWarn').textContent = ''; $('laci').value = '';
  if ($('modalIn')) $('modalIn').value = '0';
  if (k) { S.shift = null; $('tabs').hidden = true; renderTop(); $('rekapOut').insertAdjacentHTML('beforeend', '<button class="primary" id="toLogin">Selesai, ke layar masuk</button>'); }
  pruneTrx(); save(); renderSum();
}
// Simpan di perangkat hanya yang masih perlu: belum terkirim, belum ditutup, atau ditutup hari ini.
function pruneTrx() { S.trx = S.trx.filter(t => !t.sync || !t.settled || t.tgl === today()); }

/* ---------------- pantau (dashboard owner) ---------------- */
function rangeDates() {
  const t = new Date(), f = d => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()), h = n => new Date(t.getFullYear(), t.getMonth(), t.getDate() + n);
  if (dRange === 'kemarin') return [f(h(-1)), f(h(-1))];
  if (dRange === '7') return [f(h(-6)), f(t)];
  if (dRange === 'bulan') return [f(new Date(t.getFullYear(), t.getMonth(), 1)), f(t)];
  return [f(t), f(t)];
}
async function loadDash() {
  if (dBusy || view !== 'pantau' || !S.conn) return;
  dBusy = true;
  const [a, b] = rangeDates(), ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 25000);
  try {
    const url = S.conn.u + (S.conn.u.includes('?') ? '&' : '?') + 'k=' + encodeURIComponent(S.conn.k) + '&a=dash&p=' + encodeURIComponent(ownerHash || S.ownerHash) + '&from=' + a + '&to=' + b + '&_=' + Date.now();
    const j = await (await fetch(url, { signal: ctl.signal, cache: 'no-store' })).json();
    if (!j.ok) throw new Error(j.err || 'gagal');
    lastDash = j.d; renderDash(j.d);
    $('pUpd').textContent = 'Diperbarui ' + j.d.diperbarui + ' · otomatis tiap 20 detik';
  } catch (e) {
    $('pUpd').textContent = e && e.message === 'pin' ? 'PIN owner di Sheet sudah diganti. Buka lagi lewat tab Perangkat.' : 'Belum tersambung. Menampilkan data terakhir.';
  } finally { clearTimeout(tm); dBusy = false; }
}
function renderDash(d) {
  const mx = a => Math.max(1, ...a), K = (l, v, c) => `<div class="kpi${c ? ' ' + c : ''}"><span>${l}</span><b>${v}</b></div>`;
  const bars = (rows, lab, val, fmt) => rows.length ? rows.map(r => `<div class="brow"><span>${esc(lab(r))}</span><div class="btrack"><i style="width:${Math.round(val(r) / mx(rows.map(val)) * 100)}%"></i></div><b>${fmt(r)}</b></div>`).join('') : '<p class="empty">Belum ada data.</p>';
  const cols = (vals, labs) => `<div class="cols">${vals.map((v, i) => `<div title="${esc(labs[i])}: ${rp(v)}"><i style="height:${Math.round(v / mx(vals) * 100)}%"></i><small>${esc(labs[i])}</small></div>`).join('')}</div>`;
  const tbl = (head, rows) => rows.length ? `<div class="scroll"><table><thead><tr>${head.map(x => `<th${/Omzet|Total|Selisih|Pesanan/.test(x) ? ' class="r"' : ''}>${x}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>` : '<p class="empty">Belum ada data.</p>';
  const met = [['Tunai', d.metode.TUNAI], ['QRIS', d.metode.QRIS], ['Transfer', d.metode.TRANSFER]];
  const jamIdx = d.jam.map((v, i) => i).filter(i => i >= 6 || d.jam[i] > 0);
  $('pBody').innerHTML = `<div class="kpis">${K('Omzet', rp(d.omzet), 'main')}${K('Pesanan', d.n)}${K('Rata-rata per pesanan', rp(d.n ? d.omzet / d.n : 0))}${K('Dibatalkan', d.batal)}${K(d.to === rangeDates()[1] && dRange !== 'kemarin' ? 'Omzet bulan ini' : 'Omzet bulan itu s.d. ' + d.to.slice(8) + '/' + d.to.slice(5, 7), rp(d.bulanIni))}</div>
  <div class="pgrid">
    <div class="card"><h2>Cara bayar</h2>${bars(met, r => r[0], r => r[1], r => rp(r[1]))}</div>
    <div class="card"><h2>Menu terlaris</h2>${bars(d.top, r => r.nama, r => r.qty, r => r.qty + ' · ' + rp(r.omzet))}</div>
    <div class="card"><h2>Omzet 14 hari terakhir</h2>${cols(d.tren.map(t => t.omzet), d.tren.map(t => t.tgl.slice(8)))}</div>
    <div class="card"><h2>Jam ramai</h2>${cols(jamIdx.map(i => d.jam[i]), jamIdx.map(i => String(i)))}</div>
    <div class="card"><h2>Per kasir</h2>${tbl(['Kasir', 'Pesanan', 'Omzet'], d.kasir.map(k => `<tr><td>${esc(k.nama)}</td><td class="r">${k.n}</td><td class="r">${rp(k.omzet)}</td></tr>`))}</div>
    <div class="card"><h2>Per perangkat</h2>${tbl(['Perangkat', 'Pesanan', 'Terakhir masuk'], d.perangkat.map(k => `<tr><td>${esc(k.nama)}</td><td class="r">${k.n}</td><td>${esc(k.last.slice(8, 10) + '/' + k.last.slice(5, 7) + k.last.slice(10))}</td></tr>`))}</div>
    <div class="card"><h2>Tutup shift / kasir</h2><p class="note" style="margin:-4px 0 8px">${d.shiftN || 0} kali tutup · total selisih kas <b class="${d.selisih ? 'neg' : ''}">${d.selisih > 0 ? '+' : d.selisih < 0 ? '−' : ''}${rp(Math.abs(d.selisih || 0))}</b>${d.shiftN > 20 ? ' · 20 terakhir ditampilkan' : ''}</p>${tbl(['Kasir', 'Tutup', 'Pesanan', 'Omzet', 'Selisih'], d.shift.map(s => `<tr><td>${esc(s.kasir)}<small class="note" style="display:block">${esc(s.dev)}</small></td><td>${esc(s.tutup)}</td><td class="r">${s.n}</td><td class="r">${rp(s.omzet)}</td><td class="r ${s.selisih ? 'neg' : ''}">${s.selisih > 0 ? '+' : s.selisih < 0 ? '−' : ''}${rp(Math.abs(s.selisih))}</td></tr>`))}</div>
    <div class="card"><h2>Pesanan terakhir</h2>${tbl(['Jam', 'Kasir', 'Bayar', 'Total'], d.terakhir.map(t => `<tr class="${t.st === 'BATAL' ? 'batal' : ''}"><td>${d.from === d.to ? '' : esc(t.tgl.slice(8) + '/' + t.tgl.slice(5, 7)) + ' '}${esc(t.jam)}</td><td>${esc(t.kasir)}</td><td>${esc(t.m)}</td><td class="r">${rp(t.total)}${t.st === 'BATAL' ? ' <span class="tag r">BATAL</span>' : ''}</td></tr>`))}</div>
  </div>`;
}

/* ---------------- login, perangkat ---------------- */
function renderLogin() { $('lgName').innerHTML = (S.cfg.kasir || []).map((k, i) => `<option value="${i}">${esc(k.n)}</option>`).join(''); }
async function login() {
  const k = (S.cfg.kasir || [])[+$('lgName').value];
  if (!k || !(await pinOk($('lgPin').value, k.p))) { $('lgWarn').textContent = 'PIN salah'; $('lgPin').value = ''; return; }
  S.shift = { id: Date.now().toString(36), kasir: k.n, modal: num($('lgModal').value), buka: tglID(today()) + ' ' + hhmm() };
  $('lgPin').value = ''; $('lgWarn').textContent = ''; save(); view = 'kasir'; $('rekapOut').innerHTML = '<p class="empty">Muncul setelah ditutup.</p>'; route();
}
function renderDev() {
  const rows = [['Toko', S.cfg.toko], ['Perangkat', S.dev.name + ' (' + S.dev.code + ')'], ['Mode', S.cfg.mode === 'karyawan' ? 'Karyawan' : 'Sendiri'],
    ['Menunggu dikirim', S.demo ? '-' : S.q.length], ['Terakhir tersambung', S.lastOk ? new Date(S.lastOk).toLocaleString('id-ID') : 'Belum pernah'], ['Menu', menu().length + ' item']];
  $('devInfo').innerHTML = rows.map(([a, b]) => `<div class="kv"><span>${a}</span><b>${esc(b)}</b></div>`).join('') + (S.lastErr ? `<p class="warn">${esc(S.lastErr)}</p>` : '');
  $('syncNow').hidden = S.demo;
  $('installBtn').hidden = !installEv;
}
let unlinkArmed = false;
async function ownerAct(act) {
  if (!(await pinOk($('ownPin').value, S.cfg.po))) { $('ownMsg').textContent = 'PIN owner salah'; return; }
  if (act === 'pantau') { ownerHash = await sha(keyOf() + ':' + String($('ownPin').value).trim()); $('ownPin').value = ''; $('ownMsg').textContent = ''; route(); show('pantau'); return; }
  if (act === 'rename') {
    $('optDlg').innerHTML = `<h2>Nama perangkat</h2><input id="renIn" value="${esc(S.dev.name)}" style="margin:6px 0 12px"><button class="primary" id="renOk">Simpan</button><button class="wide" id="optX">Batal</button>`;
    $('optOv').classList.add('on'); return;
  }
  if (S.q.length && !unlinkArmed) { unlinkArmed = true; $('ownMsg').textContent = 'Masih ada ' + S.q.length + ' data belum terkirim dan akan hilang. Ketuk sekali lagi untuk tetap memutuskan.'; return; }
  try { localStorage.removeItem(KEY); } catch (e) {}
  location.replace(location.pathname);
}

/* ---------------- kejadian ---------------- */
document.addEventListener('click', e => {
  const n = e.target.closest('[data-note]'); if (n) return editNote(+n.dataset.note);
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
  if (d.v) show(d.v);
  else if (d.cat !== undefined) { cat = d.cat; renderMenu(); }
  else if (d.k !== undefined) tapItem(d.k);
  else if (d.vi !== undefined) { draft.sel[+d.vi] = +d.oj; b.parentNode.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); }
  else if (d.oq) { draft.q = Math.max(1, draft.q + +d.oq); $('optQ').textContent = draft.q; }
  else if (b.id === 'optAdd') addDraft();
  else if (b.id === 'optX') $('optOv').classList.remove('on');
  else if (b.id === 'noteOk') { cart[+d.ni].note = $('noteIn').value.trim(); $('optOv').classList.remove('on'); renderCart(); }
  else if (b.id === 'renOk') { const v = $('renIn').value.trim(); if (v) { S.dev.name = v; save(); } $('optOv').classList.remove('on'); renderDev(); renderTop(); }
  else if (d.ci !== undefined) { const c = cart[+d.ci]; c.q += +d.cd; if (c.q < 1) cart.splice(+d.ci, 1); renderCart(); }
  else if (d.cash) { $('cash').value = (+d.cash).toLocaleString('id-ID'); updPay(); }
  else if (d.m) { method = d.m; document.querySelectorAll('#pay button').forEach(x => x.setAttribute('aria-pressed', x === b)); updPay(); }
  else if (d.o) { otype = d.o; document.querySelectorAll('#otype button').forEach(x => x.setAttribute('aria-pressed', x === b)); }
  else if (d.x) { b.hidden = true; const w = document.querySelector(`[data-pinw="${CSS.escape(d.x)}"]`); w.hidden = false; w.querySelector('input').focus(); }
  else if (d.y) { const w = document.querySelector(`[data-pinw="${CSS.escape(d.y)}"]`), inp = w.querySelector('input'); voidTrx(d.y, inp.value, inp); }
  else if (b.id === 'toLogin') { view = 'kasir'; route(); }
  else if (d.role) { nRole = d.role; document.querySelectorAll('#roleSeg button').forEach(x => x.setAttribute('aria-pressed', x === b)); $('nPin').hidden = nRole !== 'owner'; $('nName').value = nRole === 'owner' && $('nName').value === 'Kasir 1' ? 'HP Owner' : $('nName').value; }
  else if (d.rg) { dRange = d.rg; document.querySelectorAll('#rangeSeg button').forEach(x => x.setAttribute('aria-pressed', x === b)); $('pUpd').textContent = 'Memuat…'; loadDash(); }
});
document.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.dataset && e.target.dataset.note !== undefined) { e.preventDefault(); editNote(+e.target.dataset.note); } });
$('cash').addEventListener('input', updPay);
document.addEventListener('input', e => { if (e.target.id === 'modalIn') renderSum(); });
$('save').addEventListener('click', saveOrder);
$('toCart').addEventListener('click', () => $('cartCard').scrollIntoView({ behavior: 'smooth' }));
$('newTrx').addEventListener('click', () => $('rcOv').classList.remove('on'));
$('printBtn').addEventListener('click', () => window.print());
$('close').addEventListener('click', closeShift);
$('lgGo').addEventListener('click', login);
$('lgPin').addEventListener('keydown', e => { if (e.key === 'Enter') login(); });
$('sync').addEventListener('click', () => sync(true));
$('syncNow').addEventListener('click', async () => { $('syncMsg').textContent = ''; await sync(true); $('syncMsg').textContent = S.lastErr || 'Berhasil tersambung.'; });
$('renameBtn').addEventListener('click', () => ownerAct('rename'));
$('pantauBtn').addEventListener('click', () => ownerAct('pantau'));
$('unlinkBtn').addEventListener('click', () => ownerAct('unlink'));
$('wGo').addEventListener('click', () => {
  const c = parseLink($('wLink').value);
  if (!c) { $('wWarn').textContent = 'Link tidak dikenali. Salin ulang dari menu Readyku > Siapkan Kasir di Google Sheet.'; return; }
  S.conn = c; S.demo = false; S.cfg = null; save(); route();
});
$('wDemo').addEventListener('click', async () => { S.demo = true; S.conn = null; S.cfg = await demoCfg(); S.dev = { name: 'Perangkat contoh', code: 'DEMO', seq: 0 }; save(); route(); });
$('nGo').addEventListener('click', async () => {
  const name = $('nName').value.trim() || 'Kasir 1';
  if (!S.dev) { const A = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'; S.dev = { name, code: Array.from(crypto.getRandomValues(new Uint8Array(3)), x => A[x % A.length]).join(''), seq: 0 }; }
  else S.dev.name = name;
  $('nGo').disabled = true; $('nWarn').textContent = 'Mengambil menu dari Google Sheet…';
  try {
    const j = await call();
    if (nRole === 'owner') {
      const pin = String($('nPin').value).trim();
      if ((await sha(S.conn.k + ':' + pin)) !== j.cfg.po) { $('nWarn').textContent = 'PIN owner salah.'; return; }
      S.role = 'owner'; S.ownerHash = await sha(S.conn.k + ':' + pin); view = 'pantau';
    } else { S.role = 'kasir'; S.ownerHash = null; }
    S.cfg = j.cfg; S.lastCfg = S.lastOk = Date.now(); S.lastErr = ''; save(); $('nWarn').textContent = ''; route();
  }
  catch (e) { $('nWarn').textContent = e && e.message === 'kunci' ? 'Link tidak berlaku. Minta link baru ke owner.' : 'Gagal tersambung. Pastikan ada internet, lalu coba lagi.'; }
  finally { $('nGo').disabled = false; }
});
window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); installEv = e; if (view === 'perangkat') renderDev(); });
$('installBtn').addEventListener('click', async () => { if (!installEv) return; installEv.prompt(); await installEv.userChoice; installEv = null; renderDev(); });
window.addEventListener('online', () => sync());
document.addEventListener('visibilitychange', () => { if (!document.hidden) sync(); });

/* ---------------- mulai ---------------- */
function handleHash() {
  const fromHash = parseLink(location.hash);
  if (!fromHash) return false;
  const same = S.conn && S.conn.u === fromHash.u && S.conn.k === fromHash.k;
  if (!same) {
    // Pindah ke toko lain: data toko lama tidak boleh ikut terkirim ke toko baru.
    if (S.q.length) alertLater();
    Object.assign(S, { conn: fromHash, demo: false, cfg: null, shift: null, q: [], trx: [], dev: null, lastErr: '', lastCfg: 0, role: 'kasir', ownerHash: null });
  }
  history.replaceState(null, '', location.pathname); save();
  return true;
}
handleHash();
window.addEventListener('hashchange', () => { if (handleHash()) { view = 'kasir'; route(); } });
function alertLater() { setTimeout(() => { const w = $('nWarn'); if (w) w.textContent = 'Perangkat ini sebelumnya tersambung ke toko lain. Pesanan lama yang belum terkirim tidak dipindahkan.'; }, 0); }
if ('serviceWorker' in navigator && location.protocol !== 'file:') navigator.serviceWorker.register('sw.js').catch(() => {});
// Minta browser tidak menghapus data kasir saat memori HP penuh.
try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist(); } catch (e) {}
route();
setInterval(() => sync(), 15000);
setInterval(() => { if (view === 'pantau' && !document.hidden) loadDash(); }, 20000);
setTimeout(() => sync(), 500);
window.__kasir = { state: () => S, sync };
})();
