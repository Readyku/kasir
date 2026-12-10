/* Kasir Readyku v1.5 - readyku.id */
(() => {
'use strict';
const $ = id => document.getElementById(id);
const { rp, esc, num, pad, today, hhmm, tglID } = RK;
const KEY = 'kasirReadyku';
const DEMO_MENU = [
  { k: 'AYG', c: 'Makanan', n: 'Ayam geprek', h: 18000, v: [{ l: 'Level pedas', o: [['0', 0], ['1', 0], ['2', 0], ['3', 0], ['5', 0]] }] },
  { k: 'NSG', c: 'Makanan', n: 'Nasi goreng', h: 17000, v: [{ l: 'Porsi', o: [['Biasa', 0], ['Spesial', 5000]] }] },
  { k: 'SOT', c: 'Makanan', n: 'Soto ayam', h: 16000, v: [] },
  { k: 'ETH', c: 'Minuman', n: 'Es teh', h: 5000, v: [{ l: 'Rasa', o: [['Manis', 0], ['Tawar', 0]] }] },
  { k: 'KSU', c: 'Minuman', n: 'Kopi susu', h: 12000, v: [{ l: 'Sajian', o: [['Panas', 0], ['Es', 2000]] }] },
  { k: 'KRP', c: 'Tambahan', n: 'Kerupuk', h: 2000, v: [] }];

let S = { conn: null, demo: false, dev: null, cfg: null, q: [], trx: [], kas: [], shift: null, lastOk: 0, lastErr: '', lastCfg: 0, lastBeat: 0, stok: {}, onl: 0, notifOn: false, pr: { w: 32, auto: false } };
try { const x = JSON.parse(localStorage.getItem(KEY)); if (x && typeof x === 'object') S = Object.assign(S, x); } catch (e) {}
delete S.role; delete S.ownerHash;
if (!Array.isArray(S.kas)) S.kas = [];
if (!S.pr) S.pr = { w: 32, auto: false };
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
let cart = [], cat = null, query = '', otype = 'Makan di sini', method = 'TUNAI', draft = null, view = 'kasir', installEv = null, busy = false, lic = null, onlBusy = false;
let disc = null;   // diskon pesanan: { tipe: 'rp'|'pct', v, ok: rupiah yang disetujui, tok: bukti PIN, by: nama penyetuju }

const keyOf = () => (S.demo ? 'demo' : S.conn.k);
async function pinOk(pin, hash) { return !!pin && (await RK.sha(keyOf() + ':' + String(pin).trim())) === hash; }
async function demoCfg() {
  return { toko: 'Warung Contoh', mode: 'sendiri', wa: '', menu: DEMO_MENU, kasir: [{ n: 'Dina', p: await RK.sha('demo:1111') }, { n: 'Rudi', p: await RK.sha('demo:2222') }], ver: 'contoh', stok: {}, onl: 0 };
}
const devInfo = () => ({ code: S.dev.code, name: S.dev.name });
const online = () => navigator.onLine !== false;

/* ---------------- sambungan ke Google Sheet ---------------- */
const parseLink = str => { const o = RK.readLink(str, 's'); return o && o.k ? { u: o.u, k: String(o.k) } : null; };
const call = () => RK.get(S.conn.u, { k: S.conn.k });
const api = body => RK.post(S.conn.u, Object.assign({ k: S.conn.k, dev: devInfo() }, body));
function applyCfg(c) {
  S.lastCfg = Date.now();
  if (c.stok) S.stok = c.stok;
  if (!S.cfg || S.cfg.ver !== c.ver) {
    const modeChanged = S.cfg && S.cfg.mode !== c.mode;
    S.cfg = c; renderMenu(); renderTop();
    if (modeChanged) { S.trx.forEach(t => { if (!t.settled) t.settled = 'ganti-mode'; }); S.shift = null; }
    checkLic(); route();
  }
}
async function checkLic() {
  if (S.demo || !S.cfg) { lic = { ok: true }; return; }
  lic = await RK.checkLic(S.cfg.lic);
  if (view === 'lic' || !lic.ok) route();
}
async function sync(force) {
  if (!S.conn || S.demo || busy) return;
  busy = true; renderTop();
  let again = false;
  try {
    const beat = S.shift || (S.cfg && S.cfg.onl) || Object.keys(S.stok || {}).length;
    if (S.q.length || (beat && (force || Date.now() - S.lastBeat > 30000))) {
      const batch = S.q.slice(0, 40), sh = S.shift;
      const j = await api({ ev: batch, wantCfg: force || Date.now() - S.lastCfg > 60000, sesi: sh ? sh.sesi : null,
        sesiInfo: sh && sh.offline ? { kasir: sh.kasir, lama: !!sh.lama } : null });
      S.lastBeat = Date.now();
      const done = new Set(j.acked || []);
      S.q = S.q.filter(ev => !done.has(ev.eid)); pend = null;
      S.trx.forEach(t => { if (done.has(t.id)) t.sync = true; });
      if (sh && sh.offline) { sh.offline = false; sh.lama = false; }
      if (j.stok) { S.stok = j.stok; pend = null; }
      if (j.onl !== undefined) setOnl(j.onl);
      if (j.cfg) applyCfg(j.cfg);
      if (j.kick) kicked(j.kick);
      again = S.q.length > 0 && done.size > 0;
    } else if (force || Date.now() - S.lastCfg > 60000) {
      applyCfg((await call()).cfg);
    }
    S.lastOk = Date.now(); S.lastErr = '';
  } catch (e) {
    S.lastErr = e && e.message === 'kunci' ? 'Link kasir tidak berlaku. Minta link baru ke owner.' : (online() ? 'Belum tersambung' : 'Offline');
  } finally {
    busy = false; save(); renderTop();
    if (view === 'kasir') renderMenu();
    if (view === 'riwayat') renderHist();
    if (view === 'perangkat') renderDev();
    if (again) setTimeout(sync, 300);
  }
}
function queue(ev) { if (!S.demo) S.q.push(ev); pend = null; save(); setTimeout(sync, 50); }

/* ---------------- alur layar ---------------- */
function show(v) {
  if (v === 'kasir' && S.cfg && S.cfg.mode === 'karyawan' && !S.shift) { renderLogin(); v = 'login'; }
  if (v === 'online' && !(S.cfg && S.cfg.onl)) v = 'kasir';
  view = v;
  document.querySelectorAll('.view').forEach(x => x.classList.toggle('on', x.id === 'v-' + v));
  document.querySelectorAll('#tabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.v === v));
  if (v === 'kasir') renderMenu();
  if (v === 'riwayat') { renderHist(); loadKasbon(); }
  if (v === 'tutup') renderSum();
  if (v === 'perangkat') { renderDev(); renderPrinter(); }
  if (v === 'online') loadOnl();
}
function route() {
  const main = !!(S.dev && S.cfg && (S.conn || S.demo));
  $('tabs').hidden = !main || (S.cfg.mode === 'karyawan' && !S.shift) || (lic && !lic.ok);
  $('tabOnl').hidden = !main || !S.cfg.onl;
  $('payKasbon').hidden = !main || !S.cfg.kasbon || S.demo;
  if (method === 'KASBON' && $('payKasbon').hidden) { method = 'TUNAI'; document.querySelectorAll('#pay button').forEach(x => x.setAttribute('aria-pressed', x.dataset.m === 'TUNAI')); }
  renderTop();
  if (!S.conn && !S.demo) return show('welcome');
  if (!S.dev || !S.cfg) return show('name');
  if (lic && !lic.ok) { $('licMsg').textContent = lic.msg; return show('lic'); }
  if (S.cfg.mode === 'karyawan' && !S.shift) { renderLogin(); return show('login'); }
  $('tabTutup').textContent = S.cfg.mode === 'karyawan' ? 'Tutup shift' : 'Tutup kasir';
  $('tutupH').textContent = $('tabTutup').textContent;
  $('demoBanner').hidden = !S.demo;
  renderMenu(); renderCart();
  show(['kasir', 'riwayat', 'tutup', 'perangkat', 'online'].includes(view) ? view : 'kasir');
}
function renderTop() {
  $('toko').textContent = S.cfg ? S.cfg.toko : 'Belum tersambung';
  const who = $('who'), sy = $('sync');
  who.textContent = S.shift ? 'Kasir: ' + S.shift.kasir : (S.cfg && S.cfg.mode === 'karyawan' ? 'Belum masuk' : (S.dev ? S.dev.name : ''));
  who.hidden = !S.cfg || !who.textContent;   // pil kosong (perangkat belum dinamai) tidak ditampilkan
  sy.hidden = !S.cfg;
  if (S.demo) { sy.className = 'chip'; sy.textContent = 'Mode contoh'; return; }
  const n = S.q.length;
  sy.className = 'chip' + (S.lastErr && S.lastErr !== 'Offline' && S.lastErr !== 'Belum tersambung' ? ' err' : n ? ' wait' : '');
  sy.textContent = busy ? 'Mengirim…' : n ? n + ' menunggu kirim' + (S.lastErr ? ' · ' + S.lastErr.toLowerCase() : '') : (S.lastErr || 'Tersinkron');
}
function setOnl(n) {
  S.onl = n; const b = $('onlBadge'); b.hidden = !n; b.textContent = n;
  if (view === 'online') loadOnl();
}

/* ---------------- kasir ---------------- */
const menu = () => (S.cfg ? S.cfg.menu : []);
const item = k => menu().find(m => m.k === k);
// Stok tersedia = stok di Sheet - pesanan di perangkat yang belum terkirim - isi keranjang.
let pend = null;   // jumlah per menu di antrean kirim, dihitung sekali per tampilan
function pending() {
  if (pend) return pend;
  pend = {};
  S.q.forEach(ev => { if (ev.kind === 'trx') ev.t.items.forEach(c => { if (S.stok[c.k] !== undefined) pend[c.k] = (pend[c.k] || 0) + c.q; }); });
  setTimeout(() => { pend = null; }, 0);
  return pend;
}
function avail(k) {
  if (!S.stok || S.stok[k] === undefined) return null;
  let n = S.stok[k] - (pending()[k] || 0);
  cart.forEach(c => { if (c.k === k) n -= c.q; });
  return n;
}
function renderMenu() {
  if (!S.cfg) return;
  const cs = [...new Set(menu().map(m => m.c))];
  if (!cs.includes(cat)) cat = cs[0];
  const q = query.trim().toLowerCase();
  $('cats').innerHTML = cs.map(c => `<button data-cat="${esc(c)}" aria-pressed="${!q && c === cat}">${esc(c)}</button>`).join('');
  const list = q ? menu().filter(m => (m.n + ' ' + m.c + ' ' + m.k + ' ' + (m.b || '')).toLowerCase().includes(q)) : menu().filter(m => m.c === cat);
  $('grid').innerHTML = list.map(m => {
    const a = avail(m.k), habis = a !== null && a <= 0;
    const stk = a === null ? '' : `<em class="stk">${habis ? 'Habis' : 'Sisa ' + a}</em>`;
    return `<button class="p${habis ? ' habis' : ''}" data-k="${esc(m.k)}" ${habis ? 'aria-disabled="true"' : ''}><b>${esc(m.n)}</b><small>${m.v.length ? esc(m.v.map(v => v.l).join(', ')) : (q ? esc(m.c) : '&nbsp;')}</small>${stk}<span>${rp(m.h)}</span></button>`;
  }).join('') || `<p class="empty">${q ? 'Tidak ada menu yang cocok dengan "' + esc(query) + '".' : 'Menu kosong. Owner menambah menu di aplikasi Owner, tab Atur.'}</p>`;
}
function addLine(line) {
  const same = cart.find(c => c.k === line.k && c.lbl.join() === line.lbl.join() && c.note === line.note);
  same ? (same.q += line.q) : cart.push(line);
  renderCart(); renderMenu();
}
function tapItem(k) {
  const m = item(k); if (!m) return;
  const a = avail(k);
  if (a !== null && a <= 0) { $('payWarn').textContent = m.n + ' habis.'; return; }
  if (!m.v.length) return addLine({ k: m.k, n: m.n, h: m.h, add: 0, lbl: [], note: '', q: 1 });
  draft = { k, sel: m.v.map(() => 0), q: 1, max: a };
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
const lineTot = c => (c.h + c.add) * c.q, subtotal = () => cart.reduce((a, c) => a + lineTot(c), 0);
const discRp = () => { const sub = subtotal(); if (!disc || !sub) return 0; return Math.min(sub, disc.tipe === 'pct' ? Math.round(sub * disc.v / 100) : disc.v); };
const total = () => subtotal() - discRp();
const karyawan = () => !!(S.cfg && S.cfg.mode === 'karyawan');
const batasDisc = () => Math.floor(subtotal() * ((S.cfg && S.cfg.dmax !== undefined ? S.cfg.dmax : 10)) / 100);
// Diskon di atas batas butuh persetujuan PIN; bila keranjang berubah dan diskon jadi lebih besar dari yang disetujui, minta ulang.
const discPerluIzin = () => karyawan() && !S.demo && discRp() > batasDisc() && !(disc && disc.tok && discRp() <= disc.ok);
function renderCart() {
  $('cart').innerHTML = cart.length ? cart.map((c, i) => `<div class="row"><div class="n" data-note="${i}" role="button" tabindex="0">${esc(c.n)}<small>${esc([...c.lbl, c.note].filter(Boolean).join(' · ') || 'Ketuk untuk catatan')} · ${rp(c.h + c.add)}</small></div><div class="q"><button data-ci="${i}" data-cd="-1" aria-label="Kurangi">−</button><b>${c.q}</b><button data-ci="${i}" data-cd="1" aria-label="Tambah">+</button></div></div>`).join('') : '<p class="empty">Tap menu untuk menambah</p>';
  const t = total();
  $('discRow').hidden = !cart.length;
  $('discTxt').textContent = discRp() ? '−' + rp(discRp()) + (disc.tipe === 'pct' ? ' (' + disc.v + '%)' : '') + (disc.by && disc.tok ? ' · disetujui ' + disc.by : '') : '';
  $('discBtn').textContent = disc ? 'Ubah diskon' : '+ Diskon';
  $('tot').textContent = rp(t); $('barT').textContent = rp(t); $('barN').textContent = cart.reduce((a, c) => a + c.q, 0) + ' item';
  const qs = [t, ...[20000, 50000, 100000].filter(v => v > t)].slice(0, 4);
  $('quick').innerHTML = t ? qs.map((v, i) => `<button data-cash="${v}">${i ? rp(v) : 'Uang pas'}</button>`).join('') : '';
  updPay();
}
function updPay() {
  const t = total(), c = num($('cash').value), cm = method === 'TUNAI', kb = method === 'KASBON';
  $('cashBox').hidden = !cm; $('nonCash').hidden = cm || kb; $('kbBox').hidden = !kb;
  $('cust').placeholder = kb ? 'Nama pelanggan (wajib untuk kasbon)' : 'Nama / no. meja (opsional)';
  $('chg').textContent = rp(Math.max(0, c - t));
  const perluIzin = discPerluIzin();
  $('payWarn').textContent = perluIzin ? 'Diskon melewati batas ' + (S.cfg.dmax || 10) + '%. Ketuk Ubah diskon untuk minta PIN owner/manager.'
    : kb && t && !$('cust').value.trim() ? 'Isi nama pelanggan untuk kasbon.' : cm && t && c && c < t ? 'Uang kurang ' + rp(t - c) : '';
  $('save').disabled = !cart.length || perluIzin || (cm && c < t) || (kb && !$('cust').value.trim());
}
function struk(t) {
  const W = S.pr && S.pr.w === 48 ? 48 : 32, line = '-'.repeat(W), f = n => n.toLocaleString('id-ID');
  const lr = (a, b) => { a = a.length + b.length + 1 > W ? a.slice(0, W - b.length - 1) : a; return a + ' '.repeat(Math.max(1, W - a.length - b.length)) + b; };
  const L = [S.cfg.toko, tglID(t.tgl) + ' ' + t.jam + '  ' + t.id, t.kasir + ' · ' + t.ot + (t.cust ? ' · ' + t.cust : ''), line];
  t.items.forEach(c => { L.push(c.n + (c.lbl.length ? ' (' + c.lbl.join(', ') + ')' : '')); if (c.note) L.push('  * ' + c.note); L.push(lr('  ' + c.q + ' x ' + f(c.h + c.add), f(lineTot(c)))); });
  L.push(line);
  if (t.disc) L.push(lr('Subtotal', f(t.sub)), lr('Diskon', '-' + f(t.disc)));
  L.push(lr('TOTAL', f(t.total)));
  if (t.m === 'KASBON') L.push(lr('KASBON', 'belum dibayar'));
  else L.push(lr(t.m, f(t.bayar)));
  if (t.m === 'TUNAI') L.push(lr('Kembali', f(t.bayar - t.total)));
  L.push('', 'Terima kasih');
  return L.join('\n');
}
function saveOrder() {
  if (!cart.length || discPerluIzin()) return;
  const tot = total(), kb = method === 'KASBON';
  if (method === 'TUNAI' && num($('cash').value) < tot) return;
  if (kb && !$('cust').value.trim()) return;
  S.dev.seq++;
  const t = { id: S.dev.code + '-' + pad(S.dev.seq, 4), tgl: today(), jam: hhmm(), dev: S.dev.name, kasir: S.shift ? S.shift.kasir : 'Owner', ot: otype, cust: $('cust').value.trim(),
    m: method, total: tot, bayar: method === 'TUNAI' ? num($('cash').value) : kb ? 0 : tot, items: cart.map(c => ({ k: c.k, n: c.n, h: c.h, add: c.add, lbl: c.lbl, note: c.note, q: c.q })), st: 'OK' };
  if (discRp()) Object.assign(t, { sub: subtotal(), disc: discRp(), discTok: disc.tok || null });
  if (kb && $('kbWa').value.trim()) t.wa = $('kbWa').value.trim();
  S.trx.push(Object.assign({ sync: false, shiftId: S.shift ? S.shift.id : null }, t));
  pruneTrx();
  queue({ kind: 'trx', eid: t.id, t });
  cart = []; disc = null; $('cash').value = ''; $('cust').value = ''; $('kbWa').value = '';
  if (kb) { method = 'TUNAI'; document.querySelectorAll('#pay button').forEach(x => x.setAttribute('aria-pressed', x.dataset.m === 'TUNAI')); }   // kasbon tidak terbawa ke pesanan berikutnya
  renderCart(); renderMenu(); renderTop();
  const s = struk(t);
  $('rcpt').textContent = s;
  $('waStruk').href = 'https://wa.me/' + (t.wa ? String(t.wa).replace(/\D/g, '').replace(/^0/, '62') : '') + '?text=' + encodeURIComponent(s);
  $('rcOv').classList.add('on'); $('newTrx').focus();
  if (S.pr.auto && RKPrinter.connected()) cetak(s);
}

/* ---------------- diskon ---------------- */
function discDlg() {
  const max = S.cfg.dmax !== undefined ? S.cfg.dmax : 10, d = disc || { tipe: 'pct', v: '' };
  $('optDlg').innerHTML = `<h2>Diskon pesanan</h2><p class="note">Subtotal ${rp(subtotal())}.${karyawan() && !S.demo ? ' Kasir boleh memberi sampai ' + max + '% (' + rp(batasDisc()) + '); lebih dari itu butuh PIN owner/manager.' : ''}</p>
    <div class="seg two" id="dsTipe" style="margin-top:8px"><button data-dt="pct" aria-pressed="${d.tipe === 'pct'}">Persen (%)</button><button data-dt="rp" aria-pressed="${d.tipe === 'rp'}">Rupiah</button></div>
    <input id="dsV" inputmode="numeric" value="${d.v ? (d.tipe === 'rp' ? d.v.toLocaleString('id-ID') : d.v) : ''}" placeholder="${d.tipe === 'pct' ? 'mis. 10' : 'mis. 5.000'}" aria-label="Besar diskon" style="margin:8px 0">
    <p class="note" id="dsInfo"></p>
    <input id="dsPin" inputmode="numeric" type="password" autocomplete="off" placeholder="PIN owner/manager" aria-label="PIN owner atau manager" hidden style="margin-top:6px">
    <p class="warn" id="dsMsg"></p>
    <button class="primary" id="dsOk">Terapkan diskon</button>${disc ? '<button class="wide" id="dsDel">Hapus diskon</button>' : ''}<button class="wide" id="optX">Batal</button>`;
  $('optOv').classList.add('on'); $('dsV').focus(); discInfo();
}
const dsTipe = () => (document.querySelector('#dsTipe [aria-pressed=true]') || {}).dataset.dt || 'pct';
function dsHitung() {
  const v = num($('dsV').value), sub = subtotal(), t = dsTipe();
  return { tipe: t, v: t === 'pct' ? Math.min(100, v) : Math.min(sub, v), rp: Math.min(sub, t === 'pct' ? Math.round(sub * Math.min(100, v) / 100) : v) };
}
function discInfo() {
  const h = dsHitung(), perlu = karyawan() && !S.demo && h.rp > batasDisc();
  $('dsInfo').textContent = h.rp ? 'Diskon ' + rp(h.rp) + ' · total jadi ' + rp(subtotal() - h.rp) : '';
  $('dsPin').hidden = !perlu;
}
async function discOk() {
  const h = dsHitung();
  if (!h.rp) { disc = null; $('optOv').classList.remove('on'); renderCart(); return; }
  let tok = null, by = '';
  if (karyawan() && !S.demo && h.rp > batasDisc()) {
    $('dsMsg').textContent = 'Memeriksa PIN…';
    try { const j = await api({ act: 'cek', pin: $('dsPin').value, untuk: 'diskon ' + rp(h.rp), izin: { jenis: 'diskon', rp: h.rp } }); tok = j.tok; by = j.n; }
    catch (e) { $('dsPin').value = ''; $('dsMsg').textContent = pinMsg(e); return; }
  }
  disc = { tipe: h.tipe, v: h.v, ok: h.rp, tok, by };
  $('optOv').classList.remove('on'); renderCart();
}

/* ---------------- riwayat ---------------- */
// Pesanan yang belum "ditutup" (seperti EDC sebelum settlement). Setelah tutup, daftar kembali kosong.
const open_ = () => S.cfg.mode === 'karyawan'
  ? (S.shift ? S.trx.filter(t => !t.settled && t.shiftId === S.shift.id) : [])
  : S.trx.filter(t => !t.settled);
/* ---------------- kasbon ---------------- */
let kbData = [];
async function loadKasbon() {
  const on = !!(S.cfg && S.cfg.kasbon) && !S.demo; $('kbCard').hidden = !on;
  if (!on) return;
  try { kbData = (await RK.get(S.conn.u, { k: S.conn.k, a: 'kasbon' })).d; renderKasbon(); }
  catch (e) { $('kbList').innerHTML = `<p class="empty">${online() ? 'Gagal memuat kasbon.' : 'Butuh internet untuk melihat kasbon.'}</p>`; }
}
function renderKasbon() {
  $('kbList').innerHTML = kbData.length ? kbData.map(k => `<div class="kbrow"><header><b>${esc(k.nama)}</b><b>${rp(k.sisa)}</b></header>
    <p class="note">${esc(k.id)} · ${esc(k.tgl)} · total ${rp(k.total)}${k.dibayar ? ' · sudah dibayar ' + rp(k.dibayar) : ''}</p>
    <div class="acts"><button data-kb="${esc(k.id)}">Terima bayar</button>${k.wa ? `<a class="ghost" target="_blank" rel="noopener" href="https://wa.me/${esc(k.wa)}?text=${encodeURIComponent('Halo ' + k.nama + ', kasbon di ' + S.cfg.toko + ' sebesar ' + rp(k.sisa) + ' (' + k.id + '). Terima kasih.')}">Ingatkan via WA</a>` : ''}</div>
    <div data-kbf="${esc(k.id)}" hidden><input inputmode="numeric" value="${k.sisa.toLocaleString('id-ID')}" aria-label="Jumlah dibayar" style="margin-top:6px">
      <div class="seg" style="margin-top:6px"><button aria-pressed="true" data-kbm="TUNAI">Tunai</button><button aria-pressed="false" data-kbm="QRIS">QRIS</button><button aria-pressed="false" data-kbm="TRANSFER">Transfer</button></div>
      <button class="primary" data-kby="${esc(k.id)}" style="margin-top:6px">Simpan pembayaran</button></div><p class="warn" data-kbmsg="${esc(k.id)}"></p></div>`).join('')
    : '<p class="empty">Tidak ada kasbon yang belum lunas.</p>';
}
async function bayarKasbon(id) {
  const f = document.querySelector(`[data-kbf="${CSS.escape(id)}"]`), m = document.querySelector(`[data-kbmsg="${CSS.escape(id)}"]`);
  const jumlah = num(f.querySelector('input').value), cara = (f.querySelector('[data-kbm][aria-pressed=true]') || {}).dataset.kbm || 'TUNAI';
  if (!jumlah) { m.textContent = 'Isi jumlah yang dibayar.'; return; }
  m.textContent = 'Menyimpan…';
  try {
    const j = await api({ act: 'lunas', id, rp: jumlah, m: cara, kasir: S.shift ? S.shift.kasir : 'Owner', sesi: S.shift ? S.shift.sesi : null });
    S.kas.push({ kind: 'lunas', id: S.dev.code + '-L' + Date.now().toString(36), ref: id, rp: jumlah, m: cara, jam: hhmm(), shiftId: S.shift ? S.shift.id : null, tgl: today() }); save();
    toast(j.st === 'Lunas' ? 'Kasbon lunas.' : 'Tersimpan. Sisa ' + rp(j.sisa) + '.');
    loadKasbon();
  } catch (e) { m.textContent = e.message === 'jumlah' ? 'Jumlah melebihi sisa kasbon (' + rp(e.data && e.data.sisa || 0) + ').' : e.message === 'sesi' ? 'Sesi kasir sudah tidak aktif. Masuk ulang.' : online() ? 'Gagal menyimpan. Coba lagi.' : 'Butuh internet untuk mencatat pembayaran kasbon.'; }
}
// Pesan di bawah tombol: merah untuk masalah, hijau untuk berhasil.
function say(id, t, good) { const el = $(id); el.textContent = t; el.classList.toggle('good', !!good); }
function toast(t) {
  let el = $('toast'); if (!el) { el = document.createElement('div'); el.id = 'toast'; el.className = 'toast'; el.setAttribute('role', 'status'); document.body.appendChild(el); }
  el.textContent = t; el.hidden = false; clearTimeout(toast.h); toast.h = setTimeout(() => { el.hidden = true; }, 2500);
}

/* ---------------- barcode ---------------- */
// Scanner USB/Bluetooth mengetik kode lalu Enter di kotak Cari; kamera memakai BarcodeDetector (Chrome Android).
function byBarcode(code) { code = String(code || '').trim(); if (!code) return null; return menu().find(m => m.b && m.b === code) || menu().find(m => m.k.toLowerCase() === code.toLowerCase()) || null; }
function scanHit(code, dariKamera) {
  const m = byBarcode(code);
  if (!m) { toast('Barcode ' + code + ' belum ada di Menu.'); return false; }
  if (m.v.length && dariKamera) stopScan();
  tapItem(m.k); bip();
  if (!m.v.length) toast('Ditambahkan: ' + m.n);
  return true;
}
function bip() { try { const a = new (window.AudioContext || window.webkitAudioContext)(), o = a.createOscillator(), g = a.createGain(); o.frequency.value = 1200; g.gain.value = 0.08; o.connect(g); g.connect(a.destination); o.start(); setTimeout(() => { o.stop(); a.close(); }, 90); } catch (e) {} }
let scanStream = null, scanTimer = null, lastCode = '', lastAt = 0;
async function startScan() {
  if (!('BarcodeDetector' in window) || !navigator.mediaDevices) {
    $('optDlg').innerHTML = `<h2>Scan barcode</h2><p class="note">Kamera scan belum didukung di browser ini. Pakai Chrome di HP/tablet Android, atau pakai scanner barcode USB/Bluetooth: arahkan ke kotak Cari, scan, lalu menu langsung masuk ke pesanan.</p><button class="primary" id="optX">Tutup</button>`;
    $('optOv').classList.add('on'); return;
  }
  $('optDlg').innerHTML = `<h2>Scan barcode</h2><video id="scanV" class="scanv" playsinline muted></video><p class="note" id="scanMsg">Arahkan kamera ke barcode. Bisa scan beberapa barang berturut-turut.</p><button class="primary" id="scanStop">Selesai</button>`;
  $('optOv').classList.add('on');
  try {
    scanStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' }, audio: false });
    const v = $('scanV'); v.srcObject = scanStream; await v.play();
    const det = new BarcodeDetector({ formats: ['ean_13', 'ean_8', 'upc_a', 'upc_e', 'code_128', 'code_39', 'qr_code'] });
    const loop = async () => {
      if (!scanStream) return;
      try {
        const r = await det.detect(v);
        if (r.length) { const c = r[0].rawValue, now = Date.now(); if (c !== lastCode || now - lastAt > 1500) { lastCode = c; lastAt = now; scanHit(c, true); } }
      } catch (e) {}
      scanTimer = setTimeout(loop, 250);
    };
    loop();
  } catch (e) { $('scanMsg').textContent = 'Kamera tidak bisa dibuka. Izinkan akses kamera untuk situs ini, lalu coba lagi.'; }
}
function stopScan() {
  clearTimeout(scanTimer); scanTimer = null;
  if (scanStream) { scanStream.getTracks().forEach(t => t.stop()); scanStream = null; }
  if ($('scanV')) $('optOv').classList.remove('on');
}

/* ---------------- printer ---------------- */
// Printer Bluetooth bila tersambung; kalau belum pernah disambungkan, pakai cetak biasa dari browser.
async function cetak(text) {
  if (RKPrinter.supported()) {
    try { await RKPrinter.print(text); toast('Struk dicetak.'); return; }
    catch (e) { if (e.message !== 'belum') { toast(RKPrinter.msg(e)); return; } }
  }
  window.print();
}
function renderPrinter() {
  const ok = RKPrinter.connected(), sup = RKPrinter.supported();
  $('prTxt').textContent = !sup ? 'Browser ini belum bisa memakai printer Bluetooth (iPhone/Safari belum mendukung). Pakai Chrome di Android, atau tombol Cetak biasa.'
    : ok ? 'Tersambung ke ' + (RKPrinter.name() || 'printer') + '.' : 'Printer thermal 58 mm / 80 mm. Nyalakan printer, lalu ketuk Sambungkan printer.';
  $('prGo').textContent = ok ? 'Ganti printer' : 'Sambungkan printer'; $('prGo').disabled = !sup;
  $('prTest').hidden = !ok;
  $('prAuto').setAttribute('aria-pressed', !!S.pr.auto); $('prAuto').textContent = S.pr.auto ? 'Ya' : 'Tidak';
  document.querySelectorAll('#prW button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.pw === (S.pr.w || 32)));
}
RKPrinter.onChange = () => { if (view === 'perangkat') renderPrinter(); };

function renderHist() {
  const T = open_().slice().reverse(), closedToday = S.trx.filter(t => t.settled && t.tgl === today()).length;
  $('hist').innerHTML = (T.length ? `<table><thead><tr><th>No</th><th>Jam</th><th>Bayar</th><th class="r">Total</th><th>Kirim</th><th>Status</th></tr></thead><tbody>${T.map(t => `<tr class="${t.st === 'BATAL' ? 'batal' : ''}"><td>${esc(t.id)}</td><td>${t.tgl === today() ? '' : tglID(t.tgl) + ' '}${t.jam}</td><td>${t.m}</td><td class="r">${rp(t.total)}</td><td>${S.demo ? '<span class="tag o">Contoh</span>' : t.sync ? '<span class="tag g">Terkirim</span>' : '<span class="tag o">Menunggu</span>'}</td><td>${t.st === 'BATAL' ? '<span class="tag r">BATAL</span>' : `<button data-x="${esc(t.id)}">Batalkan</button><span data-pinw="${esc(t.id)}" hidden><input inputmode="numeric" type="password" placeholder="PIN owner/manager" aria-label="PIN owner atau manager" style="width:150px;margin:4px 0"><button data-y="${esc(t.id)}">OK</button><small class="warn" data-pinm="${esc(t.id)}" style="display:block"></small></span>`}</td></tr>`).join('')}</tbody></table>` : '<p class="empty">Belum ada pesanan sejak tutup terakhir.</p>')
    + (closedToday ? `<p class="note" style="margin-top:8px">${closedToday} pesanan hari ini sudah ditutup dan tersimpan di Google Sheet.</p>` : '');
}
const pinMsg = e => e && e.message === 'terkunci' ? 'PIN dikunci 15 menit karena salah 5 kali.' : e && e.message === 'pin' ? 'PIN salah' + (e.data && e.data.sisa ? ' (sisa ' + e.data.sisa + ' kali)' : '') + '.' : online() ? 'Gagal tersambung. Coba lagi.' : 'Butuh internet untuk persetujuan.';
async function voidTrx(id, pin, inp) {
  const t = S.trx.find(x => x.id === id), msg = document.querySelector(`[data-pinm="${CSS.escape(id)}"]`);
  if (!t || t.st === 'BATAL' || t.settled) return;
  if (S.demo) { if (String(pin).trim() !== '1234') { inp.value = ''; msg.textContent = 'PIN salah (mode contoh: 1234).'; return; } }
  else {
    msg.textContent = 'Memeriksa PIN…';
    try {
      if (!t.sync) await sync(true);
      if (!t.sync) throw new Error('belum');
      const j = await api({ act: 'void', id, pin, kasir: S.shift ? S.shift.kasir : 'Owner' });
      t.oleh = j.oleh;
    } catch (e) { inp.value = ''; msg.textContent = e.message === 'belum' ? 'Pesanan belum terkirim ke Sheet. Coba lagi saat tersambung.' : pinMsg(e); return; }
  }
  t.st = 'BATAL'; save(); renderHist(); renderTop();
}

/* ---------------- tutup shift / rekap (settlement) ---------------- */
// Uang keluar & pelunasan kasbon yang belum ditutup, sama seperti pesanan.
const openKas = () => S.kas.filter(x => !x.settled && (!karyawan() || (S.shift && x.shiftId === S.shift.id)));
function calc() {
  const ok = open_().filter(t => t.st === 'OK'), by = m => ok.filter(t => t.m === m).reduce((a, t) => a + t.total, 0);
  const modal = S.cfg.mode === 'karyawan' ? (S.shift ? S.shift.modal : 0) : num(($('modalIn') || {}).value);
  const kas = openKas(), keluar = kas.filter(x => x.kind === 'keluar').reduce((a, x) => a + x.rp, 0), lunas = kas.filter(x => x.kind === 'lunas' && x.m === 'TUNAI').reduce((a, x) => a + x.rp, 0);
  return { ok, tunai: by('TUNAI'), qris: by('QRIS'), tf: by('TRANSFER'), kasbon: by('KASBON'), modal, keluar, lunas, kas };
}
function renderSum() {
  const k = S.cfg.mode === 'karyawan';
  if (!k && !$('modalIn')) document.querySelector('label[for=laci]').insertAdjacentHTML('beforebegin', '<label for="modalIn" class="note" style="display:block">Modal awal laci</label><input id="modalIn" inputmode="numeric" value="0" style="margin-bottom:8px">');
  const c = calc();
  $('sum').innerHTML = [k ? ['Modal awal laci', c.modal] : null, ['Tunai', c.tunai], ['QRIS', c.qris], ['Transfer', c.tf],
    c.kasbon ? ['Kasbon (belum dibayar, tidak di laci)', c.kasbon] : null, c.lunas ? ['Pelunasan kasbon tunai', c.lunas] : null, c.keluar ? ['Uang keluar dari laci', -c.keluar] : null,
    ['Seharusnya di laci', c.modal + c.tunai + c.lunas - c.keluar]].filter(Boolean)
    .map(([a, b]) => `<div class="kv"><span>${a}</span><b>${b < 0 ? '−' + rp(-b) : rp(b)}</b></div>`).join('') + `<p class="note">${c.ok.length} pesanan sejak tutup terakhir${k && S.shift ? ' · kasir ' + esc(S.shift.kasir) + ' sejak ' + S.shift.buka : ''}</p>`;
  $('close').disabled = k && !S.shift;
  const kl = c.kas.filter(x => x.kind === 'keluar');
  $('klList').innerHTML = kl.length ? kl.map(x => `<div class="kv"><span>${esc(x.jam)} · ${esc(x.ket)}${x.by ? ' <small class="note">(disetujui ' + esc(x.by) + ')</small>' : ''}</span><b>${rp(x.rp)}</b></div>`).join('') : '';
  $('klNote').textContent = 'Untuk belanja kecil (galon, es batu, plastik). Tercatat dan mengurangi uang yang seharusnya ada di laci.' + (karyawan() && !S.demo ? ' Lebih dari ' + rp(S.cfg.kmax || 50000) + ' butuh PIN owner/manager.' : '');
}
async function keluarUang() {
  const ket = $('klKet').value.trim(), jumlah = num($('klRp').value), kmax = S.cfg.kmax !== undefined ? S.cfg.kmax : 50000;
  if (!ket || !jumlah) { say('klMsg', 'Isi keterangan dan jumlah.'); return; }
  if (karyawan() && !S.shift) return;
  let tok = null, by = '';
  if (karyawan() && !S.demo && jumlah > kmax) {
    if ($('klPin').hidden) { $('klPin').hidden = false; $('klPin').focus(); say('klMsg', 'Lebih dari ' + rp(kmax) + '. Minta owner/manager memasukkan PIN.'); return; }
    say('klMsg', 'Memeriksa PIN…');
    try { const j = await api({ act: 'cek', pin: $('klPin').value, untuk: 'uang keluar ' + rp(jumlah) + ' (' + ket + ')', izin: { jenis: 'keluar', rp: jumlah } }); tok = j.tok; by = j.n; }
    catch (e) { $('klPin').value = ''; say('klMsg', pinMsg(e)); return; }
  }
  const x = { id: S.dev.code + '-K' + Date.now().toString(36), tgl: today(), jam: hhmm(), dev: S.dev.name, kasir: S.shift ? S.shift.kasir : 'Owner', ket, rp: jumlah, tok };
  S.kas.push({ kind: 'keluar', id: x.id, rp: jumlah, ket, jam: x.jam, by, shiftId: S.shift ? S.shift.id : null, tgl: x.tgl });
  queue({ kind: 'kas', eid: x.id, x });
  $('klKet').value = ''; $('klRp').value = ''; $('klPin').value = ''; $('klPin').hidden = true; say('klMsg', 'Tercatat: ' + ket + ' ' + rp(jumlah) + '.', true);
  renderSum();
}
function shiftEvent(laci) {
  const c = calc(), k = S.cfg.mode === 'karyawan', first = c.ok.length ? c.ok[0] : null;
  const s = { id: S.dev.code + '-S' + Date.now().toString(36), sesi: k && S.shift ? S.shift.sesi : null, dev: S.dev.name, kasir: k ? S.shift.kasir : 'Owner',
    buka: k ? S.shift.buka : (first ? tglID(first.tgl) + ' ' + first.jam : tglID(today())), tutup: tglID(today()) + ' ' + hhmm(), modal: c.modal, tunai: c.tunai, qris: c.qris, tf: c.tf, laci, n: c.ok.length,
    keluar: c.keluar, kasbon: c.kasbon, lunas: c.lunas };
  open_().forEach(t => { t.settled = s.id; });           // settlement: semua pesanan terbuka (termasuk batal) ditutup
  c.kas.forEach(x => { x.settled = s.id; });
  queue({ kind: 'shift', eid: s.id, s });
  return { s, c };
}
function closeShift() {
  const raw = $('laci').value.trim();
  if (!raw) { $('laciWarn').textContent = 'Hitung dan isi dulu uang di laci.'; return; }
  const laci = num(raw), { s, c } = shiftEvent(laci), sel = laci - (c.modal + c.tunai + c.lunas - c.keluar), k = S.cfg.mode === 'karyawan';
  const wait = S.q.filter(ev => ev.kind === 'trx').length;
  const txt = `${S.cfg.toko}\n${k ? 'Tutup shift ' + s.kasir : 'Tutup kasir'} · ${s.tutup}\nPesanan: ${s.n}\nOmzet: ${rp(c.tunai + c.qris + c.tf + c.kasbon)}\nTunai ${rp(c.tunai)} · QRIS ${rp(c.qris)} · Transfer ${rp(c.tf)}${c.kasbon ? '\nKasbon (belum dibayar) ' + rp(c.kasbon) : ''}${c.lunas ? '\nPelunasan kasbon tunai ' + rp(c.lunas) : ''}${c.keluar ? '\nUang keluar laci ' + rp(c.keluar) : ''}\nUang di laci: ${rp(laci)} (selisih ${sel > 0 ? '+' : sel < 0 ? '−' : ''}${rp(Math.abs(sel))})` + (wait ? `\nBelum terkirim ke Sheet: ${wait} pesanan` : '');
  const wa = S.cfg.wa ? `https://wa.me/${S.cfg.wa}?text=${encodeURIComponent(txt)}` : `https://wa.me/?text=${encodeURIComponent(txt)}`;
  $('rekapOut').innerHTML = `<div class="receipt" id="rkTxt"></div><a class="btn" target="_blank" rel="noopener" href="${wa}">Kirim ringkasan ke WA owner</a><p class="note">${S.demo ? 'Mode contoh: rekap tidak dikirim ke mana pun.' : 'Rincian setiap pesanan sudah tercatat di Google Sheet (sheet Transaksi, Item, Shift).'}</p>`;
  $('rkTxt').textContent = txt; $('laciWarn').textContent = ''; $('laci').value = '';
  if ($('modalIn')) $('modalIn').value = '0';
  if (k) { S.shift = null; $('tabs').hidden = true; renderTop(); $('rekapOut').insertAdjacentHTML('beforeend', '<button class="primary" id="toLogin">Selesai, ke layar masuk</button>'); }
  pruneTrx(); save(); renderSum();
}
// Owner/manager mengeluarkan kasir: shift ditutup paksa tanpa hitung laci, pesanan tetap terkirim.
function kicked(k) {
  if (!S.shift) return;
  const nama = S.shift.kasir;
  shiftEvent(null);
  S.shift = null; cart = []; save(); renderCart(); view = 'kasir'; route();
  $('lgWarn').textContent = nama + ' dikeluarkan dari perangkat ini' + (k && k.oleh ? ' (' + k.oleh.toLowerCase() + ')' : '') + '. Pesanan sebelumnya tetap tersimpan.';
}
// Simpan di perangkat hanya yang masih perlu: belum terkirim, belum ditutup, atau ditutup hari ini.
function pruneTrx() { S.trx = S.trx.filter(t => !t.sync || !t.settled || t.tgl === today()); S.kas = S.kas.filter(x => !x.settled || x.tgl === today()); }

/* ---------------- pesanan online ---------------- */
async function loadOnl() {
  if (S.demo || !S.conn || onlBusy) return;
  onlBusy = true;
  try { renderOnl((await RK.get(S.conn.u, { k: S.conn.k, a: 'onl' })).d); }
  catch (e) { if (!$('onlList').querySelector('.ocard')) $('onlList').innerHTML = `<p class="empty">${online() ? 'Gagal memuat pesanan online.' : 'Butuh internet untuk melihat pesanan online.'}</p>`; }
  finally { onlBusy = false; }
}
const ST_TAG = { Baru: 'o', Dibayar: 'g', Siap: 'g', Selesai: 'g', Batal: 'r' };
function renderOnl(list) {
  $('onlList').innerHTML = list.length ? list.map(o => {
    const pay = o.bayar === 'TUNAI' ? (o.meja ? 'Bayar di kasir' : 'Bayar di tempat') : o.bayar === 'QRIS' ? 'QRIS' : 'Transfer', terima = o.meja ? 'Meja ' + o.meja + ' · makan di tempat' : (o.cara === 'Antar' ? 'Diantar ' : 'Diambil ') + o.ambil;
    const msg = encodeURIComponent(`Halo ${o.nama}, pesanan ${o.no} di ${S.cfg.toko} ` + ({ Baru: 'sudah kami terima. Total ' + rp(o.total) + '.', Dibayar: 'sudah lunas dan sedang disiapkan.', Siap: 'sudah siap ' + (o.cara === 'Antar' ? 'diantar' : 'diambil') + '.' }[o.st] || 'sudah kami catat.'));
    const acts = o.st === 'Baru' ? `<button class="primary" data-ob="${esc(o.no)}" data-om="${o.bayar}">Sudah dibayar (${pay})</button><button data-os="Batal" data-on="${esc(o.no)}">Tolak</button>`
      : o.st === 'Dibayar' ? `<button class="primary" data-os="Siap" data-on="${esc(o.no)}">Siap ${o.meja ? 'diantar ke meja' : o.cara === 'Antar' ? 'diantar' : 'diambil'}</button>`
      : o.st === 'Siap' ? `<button class="primary" data-os="Selesai" data-on="${esc(o.no)}">Selesai</button>` : '';
    return `<div class="ocard"><header><b>${o.meja ? '<span class="tag g">Meja ' + esc(o.meja) + '</span> ' : ''}${esc(o.nama)} · ${rp(o.total)}</b><span class="tag ${ST_TAG[o.st] || 'o'}">${esc(o.st)}</span></header>
      <p class="note">${esc(o.no)} · masuk ${esc(o.w)} · ${esc(terima)} · ${pay}</p>
      <p style="margin:6px 0">${esc(o.pesanan)}</p>${o.cat ? `<p class="note">${esc(o.cat)}</p>` : ''}
      <div class="acts">${acts}${o.wa ? `<a class="ghost" target="_blank" rel="noopener" href="https://wa.me/${esc(o.wa)}?text=${msg}">Chat pembeli</a>` : ''}</div>
      <div data-opin="${esc(o.no)}" hidden><input inputmode="numeric" type="password" placeholder="PIN owner/manager untuk membatalkan" style="margin-top:8px"><button class="wide" data-oy="${esc(o.no)}">Batalkan pesanan</button></div><p class="warn" data-omsg="${esc(o.no)}"></p></div>`;
  }).join('') : '<p class="empty">Belum ada pesanan online yang perlu diproses.</p>';
}
async function onlSet(no, st, extra) {
  const m = document.querySelector(`[data-omsg="${CSS.escape(no)}"]`);
  if (m) m.textContent = 'Menyimpan…';
  try {
    const j = await api(Object.assign({ act: 'onl', no, st, kasir: S.shift ? S.shift.kasir : 'Owner', sesi: S.shift ? S.shift.sesi : null }, extra || {}));
    if (j.t) { // jadi penjualan perangkat ini: ikut di ringkasan tutup shift
      S.trx.push(Object.assign({ sync: true, shiftId: S.shift ? S.shift.id : null }, j.t)); save();
    }
    sync(true); loadOnl();
  } catch (e) {
    if (e.message === 'pin' || e.message === 'terkunci' || (st === 'Batal' && !extra)) {
      const w = document.querySelector(`[data-opin="${CSS.escape(no)}"]`); if (w) w.hidden = false;
      if (m) m.textContent = e.message === 'pin' && !extra ? 'Pesanan ini sudah dibayar. Pembatalan butuh PIN owner/manager.' : pinMsg(e);
    } else if (m) m.textContent = e.message === 'status' ? 'Status pesanan sudah berubah. Muat ulang.' : e.message === 'sesi' ? 'Sesi kasir sudah tidak aktif. Tutup shift lalu masuk ulang.' : pinMsg(e);
  }
}

/* ---------------- login, perangkat ---------------- */
function renderLogin() { $('lgName').innerHTML = (S.cfg.kasir || []).map((k, i) => `<option value="${i}">${esc(k.n)}</option>`).join(''); }
async function login() {
  const k = (S.cfg.kasir || [])[+$('lgName').value], pin = $('lgPin').value;
  if (!k) return;
  let sesi = null, offline = false;
  $('lgGo').disabled = true; $('lgWarn').textContent = 'Memeriksa…';
  try {
    if (S.demo) { if (!(await pinOk(pin, k.p))) throw Object.assign(new Error('pin'), { data: {} }); }
    else {
      try { sesi = (await api({ act: 'login', nama: k.n, pin })).sesi; }
      catch (e) {
        if (e.message !== 'AbortError' && e.name !== 'AbortError' && e.name !== 'TypeError' && online()) throw e;
        if (!(await pinOk(pin, k.p))) throw Object.assign(new Error('pin'), { data: {} });
        offline = true; sesi = S.dev.code + '-' + Date.now().toString(36);   // dicatat ke Sheet saat tersambung
      }
    }
  } catch (e) {
    $('lgWarn').textContent = e.message === 'aktif' ? `${k.n} masih masuk di ${e.data.di}. Tutup shift di sana, atau minta owner/manager mengeluarkannya lewat aplikasi Owner.` : pinMsg(e);
    $('lgPin').value = ''; $('lgGo').disabled = false; return;
  }
  $('lgGo').disabled = false;
  S.shift = { id: Date.now().toString(36), sesi, offline, kasir: k.n, modal: num($('lgModal').value), buka: tglID(today()) + ' ' + hhmm() };
  $('lgPin').value = ''; $('lgWarn').textContent = ''; save(); view = 'kasir'; $('rekapOut').innerHTML = '<p class="empty">Muncul setelah ditutup.</p>'; route();
  if (offline) sync(true);
}
async function renderDev() {
  const rows = [['Toko', S.cfg.toko], ['Perangkat', S.dev.name + ' (' + S.dev.code + ')'], ['Mode', S.cfg.mode === 'karyawan' ? 'Karyawan' : 'Sendiri'],
    ['Menunggu dikirim', S.demo ? '-' : S.q.length], ['Terakhir tersambung', S.lastOk ? new Date(S.lastOk).toLocaleString('id-ID') : 'Belum pernah'], ['Menu', menu().length + ' item']];
  if (S.cfg.rev) rows.push(['Versi', (S.cfg.be || '') + ' · rilis ' + S.cfg.rev]);
  $('devInfo').innerHTML = rows.map(([a, b]) => `<div class="kv"><span>${a}</span><b>${esc(b)}</b></div>`).join('') + (S.lastErr ? `<p class="warn">${esc(S.lastErr)}</p>` : '');
  $('syncNow').hidden = S.demo;
  $('installBtn').hidden = !installEv;
  const sub = await RK.currentSub();
  $('notifBtn').hidden = S.demo;
  $('notifBtn').textContent = sub && S.notifOn ? 'Notifikasi sudah menyala · kirim tes' : 'Nyalakan notifikasi';
}
async function notifOn() {
  $('notifTxt').textContent = 'Meminta izin notifikasi…';
  try {
    if (!S.cfg.vp) throw new Error('vp');
    const r = await RK.subscribe(S.cfg.vp);
    if (r.err) { $('notifTxt').textContent = RK.pushErr(r.err); return; }
    await api({ act: 'sub', sub: r.sub });
    await RK.pushConn('kasir', { u: S.conn.u, q: { k: S.conn.k }, since: Date.now() });
    S.notifOn = true; save();
    $('notifTxt').textContent = 'Notifikasi menyala. Perangkat ini akan berbunyi saat ada pesanan online atau stok habis.';
  } catch (e) { $('notifTxt').textContent = e.message === 'vp' ? 'Google Sheet toko belum mendukung notifikasi. Minta owner memperbarui kode.' : 'Gagal menyalakan notifikasi. Pastikan ada internet.'; }
  renderDev();
}
let unlinkArmed = false;
async function ownerAct(act) {
  const pin = $('ownPin').value;
  $('ownMsg').textContent = 'Memeriksa PIN…';
  try {
    if (S.demo) { if (String(pin).trim() !== '1234') throw Object.assign(new Error('pin'), { data: {} }); }
    else await api({ act: 'cek', pin, untuk: act === 'rename' ? 'ganti nama perangkat' : 'putuskan perangkat' });
  } catch (e) { $('ownMsg').textContent = pinMsg(e); $('ownPin').value = ''; return; }
  $('ownMsg').textContent = ''; $('ownPin').value = '';
  if (act === 'rename') {
    $('optDlg').innerHTML = `<h2>Nama perangkat</h2><input id="renIn" value="${esc(S.dev.name)}" style="margin:6px 0 12px"><button class="primary" id="renOk">Simpan</button><button class="wide" id="optX">Batal</button>`;
    $('optOv').classList.add('on'); return;
  }
  if (S.q.length && !unlinkArmed) { unlinkArmed = true; $('ownMsg').textContent = 'Masih ada ' + S.q.length + ' data belum terkirim dan akan hilang. Masukkan PIN dan ketuk sekali lagi untuk tetap memutuskan.'; return; }
  await RK.pushConn('kasir', null);
  try { localStorage.removeItem(KEY); } catch (e) {}
  location.replace(location.pathname);
}

/* ---------------- kejadian ---------------- */
document.addEventListener('click', e => {
  const n = e.target.closest('[data-note]'); if (n) return editNote(+n.dataset.note);
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
  if (d.v) show(d.v);
  else if (d.cat !== undefined) { cat = d.cat; query = ''; $('q').value = ''; renderMenu(); }
  else if (d.k !== undefined) tapItem(d.k);
  else if (d.vi !== undefined) { draft.sel[+d.vi] = +d.oj; b.parentNode.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); }
  else if (d.oq) { draft.q = Math.max(1, Math.min(draft.max === null || draft.max === undefined ? 99 : draft.max, draft.q + +d.oq)); $('optQ').textContent = draft.q; }
  else if (b.id === 'optAdd') addDraft();
  else if (b.id === 'optX') { stopScan(); $('optOv').classList.remove('on'); }
  else if (b.id === 'discBtn') discDlg();
  else if (d.dt) { document.querySelectorAll('#dsTipe button').forEach(x => x.setAttribute('aria-pressed', x === b)); $('dsV').value = ''; $('dsV').placeholder = d.dt === 'pct' ? 'mis. 10' : 'mis. 5.000'; $('dsV').focus(); discInfo(); }
  else if (b.id === 'dsOk') discOk();
  else if (b.id === 'dsDel') { disc = null; $('optOv').classList.remove('on'); renderCart(); }
  else if (b.id === 'scanBtn') startScan();
  else if (b.id === 'scanStop') stopScan();
  else if (d.kb) { b.hidden = true; document.querySelector(`[data-kbf="${CSS.escape(d.kb)}"]`).hidden = false; }
  else if (d.kbm) b.parentNode.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
  else if (d.kby) bayarKasbon(d.kby);
  else if (b.id === 'klGo') keluarUang();
  else if (d.pw) { S.pr.w = +d.pw; save(); renderPrinter(); }
  else if (b.id === 'prAuto') { S.pr.auto = !S.pr.auto; save(); renderPrinter(); }
  else if (b.id === 'prGo') { say('prMsg', 'Memilih printer…'); RKPrinter.connect().then(n => { S.pr.used = true; save(); say('prMsg', 'Tersambung ke ' + (n || 'printer') + '.', true); renderPrinter(); }).catch(e => { say('prMsg', RKPrinter.msg(e)); renderPrinter(); }); }
  else if (b.id === 'prTest') cetak((S.cfg ? S.cfg.toko : 'Kasir Readyku') + '\nTes printer ' + tglID(today()) + ' ' + hhmm() + '\n' + '-'.repeat(S.pr.w || 32) + '\nPrinter siap dipakai.\nKasir Readyku');
  else if (b.id === 'noteOk') { cart[+d.ni].note = $('noteIn').value.trim(); $('optOv').classList.remove('on'); renderCart(); }
  else if (b.id === 'renOk') { const v = $('renIn').value.trim(); if (v) { S.dev.name = v; save(); } $('optOv').classList.remove('on'); renderDev(); renderTop(); }
  else if (d.ci !== undefined) {
    const c = cart[+d.ci];
    if (+d.cd > 0 && avail(c.k) !== null && avail(c.k) <= 0) { $('payWarn').textContent = 'Stok ' + c.n + ' tidak cukup.'; return; }
    c.q += +d.cd; if (c.q < 1) cart.splice(+d.ci, 1); renderCart(); renderMenu();
  }
  else if (d.cash) { $('cash').value = (+d.cash).toLocaleString('id-ID'); updPay(); }
  else if (d.m) { method = d.m; document.querySelectorAll('#pay button').forEach(x => x.setAttribute('aria-pressed', x === b)); updPay(); }
  else if (d.o) { otype = d.o; document.querySelectorAll('#otype button').forEach(x => x.setAttribute('aria-pressed', x === b)); }
  else if (d.x) { b.hidden = true; const w = document.querySelector(`[data-pinw="${CSS.escape(d.x)}"]`); w.hidden = false; w.querySelector('input').focus(); }
  else if (d.y) { const w = document.querySelector(`[data-pinw="${CSS.escape(d.y)}"]`), inp = w.querySelector('input'); voidTrx(d.y, inp.value, inp); }
  else if (d.ob) onlSet(d.ob, 'Dibayar', { m: d.om });
  else if (d.os) onlSet(d.on, d.os);
  else if (d.oy) { const w = document.querySelector(`[data-opin="${CSS.escape(d.oy)}"]`); onlSet(d.oy, 'Batal', { pin: w.querySelector('input').value }); }
  else if (b.id === 'toLogin') { view = 'kasir'; route(); }
});
document.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.dataset && e.target.dataset.note !== undefined) { e.preventDefault(); editNote(+e.target.dataset.note); } });
$('q').addEventListener('input', e => { query = e.target.value; renderMenu(); });
$('q').addEventListener('keydown', e => {
  if (e.key !== 'Enter') return;
  const v = e.target.value.trim(); if (!v) return;
  if (byBarcode(v)) { e.preventDefault(); scanHit(v, false); query = ''; e.target.value = ''; renderMenu(); }
  else { const list = menu().filter(m => (m.n + ' ' + m.c + ' ' + m.k + ' ' + (m.b || '')).toLowerCase().includes(v.toLowerCase())); if (list.length === 1) { tapItem(list[0].k); query = ''; e.target.value = ''; renderMenu(); } }
});
$('cust').addEventListener('input', updPay);
document.addEventListener('input', e => { if (e.target.id === 'dsV') discInfo(); });
$('cash').addEventListener('input', updPay);
document.addEventListener('input', e => { if (e.target.id === 'modalIn') renderSum(); });
$('save').addEventListener('click', saveOrder);
$('toCart').addEventListener('click', () => $('cartCard').scrollIntoView({ behavior: 'smooth' }));
$('newTrx').addEventListener('click', () => $('rcOv').classList.remove('on'));
$('printBtn').addEventListener('click', () => cetak($('rcpt').textContent));
$('close').addEventListener('click', closeShift);
$('lgGo').addEventListener('click', login);
$('lgPin').addEventListener('keydown', e => { if (e.key === 'Enter') login(); });
$('sync').addEventListener('click', () => sync(true));
$('syncNow').addEventListener('click', async () => { $('syncMsg').textContent = ''; await sync(true); $('syncMsg').textContent = S.lastErr || 'Berhasil tersambung.'; });
$('renameBtn').addEventListener('click', () => ownerAct('rename'));
$('unlinkBtn').addEventListener('click', () => ownerAct('unlink'));
$('notifBtn').addEventListener('click', notifOn);
$('licRetry').addEventListener('click', async () => { lic = null; await sync(true); await checkLic(); route(); });
$('wGo').addEventListener('click', () => {
  const c = parseLink($('wLink').value);
  if (!c) { $('wWarn').textContent = 'Link tidak dikenali. Minta owner mengirim ulang: aplikasi Owner > Atur > Kasir & PIN > Pasang aplikasi kasir.'; return; }
  S.conn = c; S.demo = false; S.cfg = null; save(); route();
});
$('wDemo').addEventListener('click', async () => { S.demo = true; S.conn = null; S.cfg = await demoCfg(); lic = { ok: true }; S.dev = { name: 'Perangkat contoh', code: 'DEMO', seq: 0 }; save(); route(); });
$('nGo').addEventListener('click', async () => {
  const name = $('nName').value.trim() || 'Kasir 1';
  if (!S.dev) S.dev = { name, code: RK.devCode(), seq: 0 }; else S.dev.name = name;
  $('nGo').disabled = true; $('nWarn').textContent = 'Mengambil menu dari Google Sheet…';
  try { const j = await call(); S.cfg = j.cfg; S.stok = j.cfg.stok || {}; S.lastCfg = S.lastOk = Date.now(); S.lastErr = ''; save(); $('nWarn').textContent = ''; await checkLic(); route(); }
  catch (e) { $('nWarn').textContent = e && e.message === 'kunci' ? 'Link tidak berlaku. Minta link baru ke owner.' : 'Gagal tersambung. Pastikan ada internet, lalu coba lagi.'; }
  finally { $('nGo').disabled = false; }
});
window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); installEv = e; if (view === 'perangkat') renderDev(); });
$('installBtn').addEventListener('click', async () => { if (!installEv) return; installEv.prompt(); await installEv.userChoice; installEv = null; renderDev(); });
window.addEventListener('online', () => sync());
document.addEventListener('visibilitychange', () => { if (!document.hidden) sync(); });
if (navigator.serviceWorker) navigator.serviceWorker.addEventListener('message', e => { if (e.data && e.data.rk === 'notif') { sync(true); if (e.data.j === 'online' && S.cfg && S.cfg.onl) show('online'); } });

/* ---------------- mulai ---------------- */
function handleHash() {
  const fromHash = parseLink(location.hash);
  if (!fromHash) return false;
  const same = S.conn && S.conn.u === fromHash.u && S.conn.k === fromHash.k;
  if (!same) {
    // Pindah ke toko lain: data toko lama tidak boleh ikut terkirim ke toko baru.
    if (S.q.length) alertLater();
    Object.assign(S, { conn: fromHash, demo: false, cfg: null, shift: null, q: [], trx: [], dev: null, lastErr: '', lastCfg: 0, stok: {}, onl: 0, notifOn: false });
    lic = null;
  }
  history.replaceState(null, '', location.pathname); save();
  return true;
}
handleHash();
// readyku.github.io/kasir/#demo : calon pembeli langsung masuk mode contoh (hanya bila perangkat belum tersambung ke toko).
if (location.hash === '#demo') { history.replaceState(null, '', location.pathname); if (!S.conn) setTimeout(() => { const b = document.getElementById('wDemo'); if (b && !S.demo) b.click(); }, 0); }
// Kasir yang masuk sebelum v1.3 belum punya sesi di Sheet: daftarkan sebagai sesi lama supaya terlihat dan bisa dikeluarkan owner.
if (S.shift && S.shift.kasir && !S.shift.sesi && S.cfg && S.cfg.mode === 'karyawan' && S.dev) {
  Object.assign(S.shift, { sesi: S.dev.code + '-L' + Date.now().toString(36), offline: true, lama: true }); save();
}
window.addEventListener('hashchange', () => { if (handleHash()) { view = 'kasir'; route(); } });
function alertLater() { setTimeout(() => { const w = $('nWarn'); if (w) w.textContent = 'Perangkat ini sebelumnya tersambung ke toko lain. Pesanan lama yang belum terkirim tidak dipindahkan.'; }, 0); }
RK.sw(() => !cart.length && !busy && !document.querySelector('dialog[open]') && !(document.activeElement && /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)));
// Minta browser tidak menghapus data kasir saat memori HP penuh.
try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist(); } catch (e) {}
if (S.demo) lic = { ok: true };
route();
if (S.cfg && !S.demo) checkLic();
if (S.pr.used) RKPrinter.reconnect().catch(() => {});
if (S.onl) setOnl(S.onl);
setInterval(() => sync(), 15000);
setInterval(() => { if (view === 'online' && !document.hidden) loadOnl(); }, 20000);
setTimeout(() => sync(), 500);
window.__kasir = { state: () => S, sync };
})();
