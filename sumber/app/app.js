/* Kasir Readyku v1.3 - readyku.id */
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

let S = { conn: null, demo: false, dev: null, cfg: null, q: [], trx: [], shift: null, lastOk: 0, lastErr: '', lastCfg: 0, lastBeat: 0, stok: {}, onl: 0, notifOn: false };
try { const x = JSON.parse(localStorage.getItem(KEY)); if (x && typeof x === 'object') S = Object.assign(S, x); } catch (e) {}
delete S.role; delete S.ownerHash;
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
let cart = [], cat = null, query = '', otype = 'Makan di sini', method = 'TUNAI', draft = null, view = 'kasir', installEv = null, busy = false, lic = null, onlBusy = false;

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
  if (v === 'riwayat') renderHist();
  if (v === 'tutup') renderSum();
  if (v === 'perangkat') renderDev();
  if (v === 'online') loadOnl();
}
function route() {
  const main = !!(S.dev && S.cfg && (S.conn || S.demo));
  $('tabs').hidden = !main || (S.cfg.mode === 'karyawan' && !S.shift) || (lic && !lic.ok);
  $('tabOnl').hidden = !main || !S.cfg.onl;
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
  who.hidden = !S.cfg; who.textContent = S.shift ? 'Kasir: ' + S.shift.kasir : (S.cfg && S.cfg.mode === 'karyawan' ? 'Belum masuk' : (S.dev ? S.dev.name : ''));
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
  const list = q ? menu().filter(m => (m.n + ' ' + m.c + ' ' + m.k).toLowerCase().includes(q)) : menu().filter(m => m.c === cat);
  $('grid').innerHTML = list.map(m => {
    const a = avail(m.k), habis = a !== null && a <= 0;
    const stk = a === null ? '' : `<em class="stk">${habis ? 'Habis' : 'Sisa ' + a}</em>`;
    return `<button class="p${habis ? ' habis' : ''}" data-k="${esc(m.k)}" ${habis ? 'aria-disabled="true"' : ''}><b>${esc(m.n)}</b><small>${m.v.length ? esc(m.v.map(v => v.l).join(', ')) : (q ? esc(m.c) : '&nbsp;')}</small>${stk}<span>${rp(m.h)}</span></button>`;
  }).join('') || `<p class="empty">${q ? 'Tidak ada menu yang cocok dengan "' + esc(query) + '".' : 'Menu kosong. Owner mengisi menu di Google Sheet.'}</p>`;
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
  cart = []; $('cash').value = ''; $('cust').value = ''; renderCart(); renderMenu(); renderTop();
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
function shiftEvent(laci) {
  const c = calc(), k = S.cfg.mode === 'karyawan', first = c.ok.length ? c.ok[0] : null;
  const s = { id: S.dev.code + '-S' + Date.now().toString(36), sesi: k && S.shift ? S.shift.sesi : null, dev: S.dev.name, kasir: k ? S.shift.kasir : 'Owner',
    buka: k ? S.shift.buka : (first ? tglID(first.tgl) + ' ' + first.jam : tglID(today())), tutup: tglID(today()) + ' ' + hhmm(), modal: c.modal, tunai: c.tunai, qris: c.qris, tf: c.tf, laci, n: c.ok.length };
  open_().forEach(t => { t.settled = s.id; });           // settlement: semua pesanan terbuka (termasuk batal) ditutup
  queue({ kind: 'shift', eid: s.id, s });
  return { s, c };
}
function closeShift() {
  const raw = $('laci').value.trim();
  if (!raw) { $('laciWarn').textContent = 'Hitung dan isi dulu uang di laci.'; return; }
  const laci = num(raw), { s, c } = shiftEvent(laci), sel = laci - (c.modal + c.tunai), k = S.cfg.mode === 'karyawan';
  const wait = S.q.filter(ev => ev.kind === 'trx').length;
  const txt = `${S.cfg.toko}\n${k ? 'Tutup shift ' + s.kasir : 'Tutup kasir'} · ${s.tutup}\nPesanan: ${s.n}\nOmzet: ${rp(c.tunai + c.qris + c.tf)}\nTunai ${rp(c.tunai)} · QRIS ${rp(c.qris)} · Transfer ${rp(c.tf)}\nUang di laci: ${rp(laci)} (selisih ${sel > 0 ? '+' : sel < 0 ? '−' : ''}${rp(Math.abs(sel))})` + (wait ? `\nBelum terkirim ke Sheet: ${wait} pesanan` : '');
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
function pruneTrx() { S.trx = S.trx.filter(t => !t.sync || !t.settled || t.tgl === today()); }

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
    const pay = o.bayar === 'TUNAI' ? 'Bayar di tempat' : o.bayar === 'QRIS' ? 'QRIS' : 'Transfer';
    const msg = encodeURIComponent(`Halo ${o.nama}, pesanan ${o.no} di ${S.cfg.toko} ` + ({ Baru: 'sudah kami terima. Total ' + rp(o.total) + '.', Dibayar: 'sudah lunas dan sedang disiapkan.', Siap: 'sudah siap ' + (o.cara === 'Antar' ? 'diantar' : 'diambil') + '.' }[o.st] || 'sudah kami catat.'));
    const acts = o.st === 'Baru' ? `<button class="primary" data-ob="${esc(o.no)}" data-om="${o.bayar}">Sudah dibayar (${pay})</button><button data-os="Batal" data-on="${esc(o.no)}">Tolak</button>`
      : o.st === 'Dibayar' ? `<button class="primary" data-os="Siap" data-on="${esc(o.no)}">Siap ${o.cara === 'Antar' ? 'diantar' : 'diambil'}</button>`
      : o.st === 'Siap' ? `<button class="primary" data-os="Selesai" data-on="${esc(o.no)}">Selesai</button>` : '';
    return `<div class="ocard"><header><b>${esc(o.nama)} · ${rp(o.total)}</b><span class="tag ${ST_TAG[o.st] || 'o'}">${esc(o.st)}</span></header>
      <p class="note">${esc(o.no)} · masuk ${esc(o.w)} · ${esc(o.cara === 'Antar' ? 'Diantar' : 'Diambil')} ${esc(o.ambil)} · ${pay}</p>
      <p style="margin:6px 0">${esc(o.pesanan)}</p>${o.cat ? `<p class="note">${esc(o.cat)}</p>` : ''}
      <div class="acts">${acts}<a class="ghost" target="_blank" rel="noopener" href="https://wa.me/${esc(o.wa)}?text=${msg}">Chat pembeli</a></div>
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
  else if (b.id === 'optX') $('optOv').classList.remove('on');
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
$('unlinkBtn').addEventListener('click', () => ownerAct('unlink'));
$('notifBtn').addEventListener('click', notifOn);
$('licRetry').addEventListener('click', async () => { lic = null; await sync(true); await checkLic(); route(); });
$('wGo').addEventListener('click', () => {
  const c = parseLink($('wLink').value);
  if (!c) { $('wWarn').textContent = 'Link tidak dikenali. Salin ulang dari menu Readyku > Siapkan Kasir di Google Sheet.'; return; }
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
// Kasir yang masuk sebelum v1.3 belum punya sesi di Sheet: daftarkan sebagai sesi lama supaya terlihat dan bisa dikeluarkan owner.
if (S.shift && S.shift.kasir && !S.shift.sesi && S.cfg && S.cfg.mode === 'karyawan' && S.dev) {
  Object.assign(S.shift, { sesi: S.dev.code + '-L' + Date.now().toString(36), offline: true, lama: true }); save();
}
window.addEventListener('hashchange', () => { if (handleHash()) { view = 'kasir'; route(); } });
function alertLater() { setTimeout(() => { const w = $('nWarn'); if (w) w.textContent = 'Perangkat ini sebelumnya tersambung ke toko lain. Pesanan lama yang belum terkirim tidak dipindahkan.'; }, 0); }
RK.sw();
// Minta browser tidak menghapus data kasir saat memori HP penuh.
try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist(); } catch (e) {}
if (S.demo) lic = { ok: true };
route();
if (S.cfg && !S.demo) checkLic();
if (S.onl) setOnl(S.onl);
setInterval(() => sync(), 15000);
setInterval(() => { if (view === 'online' && !document.hidden) loadOnl(); }, 20000);
setTimeout(() => sync(), 500);
window.__kasir = { state: () => S, sync };
})();
