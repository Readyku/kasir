/* Readyku Pesan Online v1.5 - halaman pesan untuk pembeli (termasuk QR meja) - readyku.id */
(() => {
'use strict';
const $ = id => document.getElementById(id);
const { rp, esc } = RK;
let conn = RK.readLink(location.hash, 'p');
const KEY = 'readykuPesan';
// QR meja: nomor meja ikut di link. Disimpan per tab saja, supaya membuka link biasa di rumah tidak tercatat sebagai pesanan meja.
let meja = '';
try { if (conn) { meja = conn.m ? String(conn.m).slice(0, 10) : ''; sessionStorage.setItem('rkMeja', meja); } else meja = sessionStorage.getItem('rkMeja') || ''; } catch (e) { meja = conn && conn.m ? String(conn.m) : ''; }
let M = {}; try { M = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
if (conn && conn.p) M.conn = { u: conn.u, p: conn.p };
conn = M.conn;
const st = () => (M[conn.p] = M[conn.p] || { cart: [], my: [], nama: '', wa: '' });
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(M)); } catch (e) {} };
let T = null, cat = '', query = '', draft = null, cara = 'Ambil', bayar = '';

function show(v) { document.querySelectorAll('.view').forEach(x => x.classList.toggle('on', x.id === 'v-' + v)); window.scrollTo(0, 0); }
function err(h, p) { $('errH').textContent = h; $('errP').textContent = p; show('err'); }

async function load() {
  if (!conn) return err('Link pesan tidak lengkap', 'Buka halaman ini dari link yang dibagikan toko.');
  show('load');
  try {
    T = (await RK.get(conn.u, { p: conn.p })).toko;
    const l = await RK.checkLic(T.lic);
    if (!l.ok) return err('Toko belum aktif', 'Halaman pesan online toko ini belum bisa dipakai. Hubungi toko secara langsung.');
    document.title = 'Pesan · ' + T.nama + (meja ? ' · Meja ' + meja : ''); $('toko').textContent = T.nama;
    $('mejaChip').hidden = !meja; $('mejaChip').textContent = 'Meja ' + meja;
    $('tutup').hidden = T.buka;
    rapikan(); $('myBtn').hidden = !st().my.length;
    // buang isi keranjang yang sudah tidak dijual
    st().cart = st().cart.filter(c => T.menu.some(m => m.k === c.k)); save();
    T.menu.forEach(m => { if (/^img:/.test(m.f || '')) { m.fr = m.f; m.f = fotoLokal(m.fr); } });
    if (/^img:/.test(T.qris || '')) { T.qrisRef = T.qris; T.qris = fotoLokal(T.qrisRef) || T.qris; }
    renderMenu(); show('menu');
    gambar();
  } catch (e) {
    err(e.message === 'kunci' ? 'Link pesan tidak berlaku' : 'Gagal memuat menu', e.message === 'kunci' ? 'Minta link terbaru ke toko.' : 'Periksa internet, lalu muat ulang halaman ini.');
  }
}

const IMGP = {};
const fotoLokal = r => { try { return localStorage.getItem('rkImg:' + r) || IMGP[r] || ''; } catch (e) { return IMGP[r] || ''; } };
/* Foto menu & QRIS yang diunggah dari aplikasi Owner disimpan di Google Sheet toko (img:...). Diambil sekali lalu disimpan di HP ini. */
async function gambar() {
  const refs = T.menu.map(m => m.fr).concat(T.qrisRef || []).filter(Boolean);
  try { Object.keys(localStorage).forEach(k => { if (k.startsWith('rkImg:') && !refs.includes(k.slice(6))) localStorage.removeItem(k); }); } catch (e) {}   // foto lama yang sudah diganti
  const perlu = refs.filter(r => !fotoLokal(r));
  for (let i = 0; i < perlu.length; i += 8) {
    try {
      const d = (await RK.get(conn.u, { p: conn.p, a: 'img', ids: perlu.slice(i, i + 8).join(',') })).d;
      Object.keys(d).forEach(r => { IMGP[r] = d[r]; try { localStorage.setItem('rkImg:' + r, d[r]); } catch (e) {} });
    } catch (e) { break; }
  }
  if (!perlu.length) return;
  T.menu.forEach(m => { if (m.fr) m.f = fotoLokal(m.fr); });
  if (T.qrisRef) T.qris = fotoLokal(T.qrisRef) || T.qris;
  if (document.getElementById('v-menu').classList.contains('on')) renderMenu();
}

/* Riwayat di HP ini saja: pesanan yang sudah selesai/batal lebih dari 12 jam, atau lewat 2 hari dari tanggal ambil, dihapus. */
function tglAmbil(o) { const m = String(o.ambil || '').match(/(\d{1,2})\/(\d{1,2})\/(\d{4})/); return m ? new Date(+m[3], +m[2] - 1, +m[1]).getTime() : (o.w || 0); }
function rapikan() {
  const now = Date.now(), H = 36e5;
  st().my = st().my.filter(o => !((o.st === 'Selesai' || o.st === 'Batal') && now - (o.u || o.w || 0) > 12 * H) && now - Math.max(o.w || 0, tglAmbil(o) + 24 * H) < 48 * H);
  save();
}
/* HP bersama (tablet di meja, HP owner untuk mencoba): lupakan nama, nomor, dan riwayat pemesan sebelumnya. */
function lupakan(keranjang) {
  const s = st(); s.nama = ''; s.wa = ''; s.my = []; if (!keranjang) s.cart = []; save();
  ['fNama', 'fWa', 'fAlamat', 'fCat', 'fJam'].forEach(id => { $(id).value = ''; });
  $('myBtn').hidden = true;
}

/* ---------------- menu ---------------- */
const cart = () => st().cart;
const inCart = k => cart().filter(c => c.k === k).reduce((a, c) => a + c.q, 0);
const left = m => (m.sisa === null || m.sisa === undefined ? 99 : m.sisa - inCart(m.k));
function renderMenu() {
  const cs = [...new Set(T.menu.map(m => m.c))];
  if (cat && !cs.includes(cat)) cat = '';
  if (cs.length < 2) cat = '';
  const q = query.trim().toLowerCase();
  $('cats').innerHTML = (cs.length > 1 ? `<button data-cat="" aria-pressed="${!q && cat === ''}">Semua</button>` : '') + cs.map(c => `<button data-cat="${esc(c)}" aria-pressed="${!q && c === cat}">${esc(c)}</button>`).join('');
  const list = T.menu.filter(m => q ? (m.n + ' ' + m.c + ' ' + m.d).toLowerCase().includes(q) : (!cat || m.c === cat));
  $('grid').innerHTML = list.map(m => {
    const habis = m.habis || left(m) <= 0, n = inCart(m.k);
    return `<div class="prod${habis ? ' off' : ''}"><div class="ph">${m.f ? `<img src="${esc(m.f)}" alt="${esc(m.n)}" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.textContent=this.alt.slice(0,1).toUpperCase()">` : esc(m.n.slice(0, 1).toUpperCase())}</div>
      <div class="bd"><b>${esc(m.n)}</b>${m.d ? `<span class="ds">${esc(m.d)}</span>` : ''}<span class="pr">${rp(m.h)}${m.sisa !== null && m.sisa !== undefined && !m.habis && m.sisa <= 10 ? ` <small class="note">· sisa ${m.sisa}</small>` : ''}</span>
      <button class="add${n ? '' : ' primary'}" data-k="${esc(m.k)}" ${habis || !T.buka ? 'disabled' : ''}>${habis ? 'Habis' : n ? 'Tambah lagi (' + n + ')' : 'Tambah'}</button></div></div>`;
  }).join('') || `<p class="empty">${q ? 'Tidak ada menu yang cocok.' : 'Belum ada menu.'}</p>`;
  renderBar();
}
function renderBar() {
  const n = cart().reduce((a, c) => a + c.q, 0), t = cart().reduce((a, c) => a + (c.h + c.add) * c.q, 0);
  $('cbar').hidden = !n; $('cN').textContent = n + ' item'; $('cT').textContent = rp(t);
}
function tap(k) {
  const m = T.menu.find(x => x.k === k); if (!m) return;
  draft = { k, sel: m.v.map(() => 0), q: 1 };
  $('optDlg').innerHTML = (m.f ? `<img src="${esc(m.f)}" alt="" style="width:100%;border-radius:12px;margin-bottom:8px;aspect-ratio:16/10;object-fit:cover" referrerpolicy="no-referrer" onerror="this.remove()">` : '') +
    `<h2>${esc(m.n)}</h2>${m.d ? `<p class="note">${esc(m.d)}</p>` : ''}` +
    m.v.map((v, i) => `<p class="note" style="margin-top:8px">${esc(v.l)}</p><div class="opts">${v.o.map((o, j) => `<button data-vi="${i}" data-oj="${j}" aria-pressed="${j === 0}">${esc(o[0])}${o[1] ? ' +' + rp(o[1]) : ''}</button>`).join('')}</div>`).join('') +
    `<p class="note">Catatan (opsional)</p><input id="optNote" placeholder="mis. tidak pedas" style="margin:6px 0 12px" maxlength="80"><div class="q" style="justify-content:center;margin-bottom:12px"><button data-oq="-1" aria-label="Kurangi">−</button><b id="optQ" style="min-width:30px;text-align:center">1</b><button data-oq="1" aria-label="Tambah">+</button></div><button class="primary" id="optAdd">Masukkan ke pesanan</button><button class="wide" id="optX">Batal</button>`;
  $('optOv').classList.add('on');
}
function addDraft() {
  const m = T.menu.find(x => x.k === draft.k), sel = m.v.map((v, i) => v.o[draft.sel[i]]);
  const line = { k: m.k, n: m.n, h: m.h, sel: draft.sel.slice(), add: sel.reduce((a, o) => a + o[1], 0), lbl: m.v.map((v, i) => (/pedas/i.test(v.l) ? 'Lv ' : '') + sel[i][0]), note: $('optNote').value.trim(), q: draft.q };
  const same = cart().find(c => c.k === line.k && c.lbl.join() === line.lbl.join() && c.note === line.note);
  same ? (same.q += line.q) : cart().push(line);
  save(); $('optOv').classList.remove('on'); renderMenu();
}

/* ---------------- checkout ---------------- */
function checkout() {
  const s = st();
  $('cList').innerHTML = cart().map((c, i) => `<div class="row"><div class="n">${esc(c.n)}<small>${esc([...c.lbl, c.note].filter(Boolean).join(' · '))} ${rp(c.h + c.add)}</small></div><div class="q"><button data-ci="${i}" data-cd="-1" aria-label="Kurangi">−</button><b>${c.q}</b><button data-ci="${i}" data-cd="1" aria-label="Tambah">+</button></div></div>`).join('') || '<p class="empty">Pesanan kosong.</p>';
  $('ckT').textContent = rp(cart().reduce((a, c) => a + (c.h + c.add) * c.q, 0));
  $('fNama').value = $('fNama').value || s.nama; $('fWa').value = $('fWa').value || s.wa;
  $('siapaBox').hidden = !s.nama; $('siapaNama').textContent = s.nama;
  $('caraBox').hidden = !T.antar || !!meja; if (!T.antar || meja) cara = 'Ambil';
  $('alamatBox').hidden = cara !== 'Antar';
  $('waktuBox').hidden = !!meja; $('waLbl').textContent = meja ? 'Nomor WhatsApp (opsional)' : 'Nomor WhatsApp';
  $('fNama').placeholder = meja ? 'Boleh dikosongkan' : '';
  const min = new Date(); min.setDate(min.getDate() + T.po);
  $('fTgl').min = RK.ymd(min); const max = new Date(min); max.setDate(max.getDate() + 60); $('fTgl').max = RK.ymd(max);
  if (!$('fTgl').value || $('fTgl').value < $('fTgl').min) $('fTgl').value = $('fTgl').min;
  $('tglLbl').textContent = (cara === 'Antar' ? 'Tanggal diantar' : 'Tanggal ambil') + (T.po ? ' (pesan paling cepat H-' + T.po + ')' : '');
  const opsi = [['QRIS', T.qris, 'QRIS'], ['TRANSFER', T.rek, 'Transfer'], ['TUNAI', T.cod || meja, meja ? 'Bayar di kasir' : 'Bayar di tempat']].filter(x => x[1]);
  if (meja && !bayar) bayar = 'TUNAI'; // di meja, bayar di kasir paling umum
  if (!opsi.some(x => x[0] === bayar)) bayar = opsi.length ? opsi[0][0] : '';
  $('bayar').className = 'seg' + (opsi.length === 2 ? ' two' : '');
  $('bayar').innerHTML = opsi.map(x => `<button data-bayar="${x[0]}" aria-pressed="${x[0] === bayar}">${x[2]}</button>`).join('');
  $('kirim').disabled = !cart().length || !T.buka;
  show('checkout');
}
const ERR = { tutup: 'Toko sedang tidak menerima pesanan online.', data: 'Isi nama dan nomor WhatsApp yang benar.', alamat: 'Isi alamat lengkap untuk pengantaran.', bayar: 'Pilih cara bayar.',
  tanggal: 'Tanggal belum bisa dipilih. Pilih tanggal lain.', kosong: 'Pesanan masih kosong.', banyak: 'Nomor ini masih punya 3 pesanan yang belum dibayar. Selesaikan dulu atau hubungi toko.', sibuk: 'Toko sedang ramai. Coba kirim lagi sebentar.' };
async function kirim() {
  const s = st(), nama = $('fNama').value.trim(), wa = $('fWa').value.trim();
  if (!meja && (!nama || wa.replace(/\D/g, '').length < 9)) { $('ckWarn').textContent = ERR.data; return; }
  if (cara === 'Antar' && $('fAlamat').value.trim().length < 8) { $('ckWarn').textContent = ERR.alamat; return; }
  $('kirim').disabled = true; $('ckWarn').textContent = 'Mengirim pesanan…';
  try {
    const j = await RK.post(conn.u, { p: conn.p, act: 'pesan', o: { nama, wa, cara, meja, alamat: $('fAlamat').value.trim(), tgl: $('fTgl').value, jam: $('fJam').value, catatan: $('fCat').value.trim(), bayar,
      items: cart().map(c => ({ k: c.k, q: c.q, sel: c.sel, note: c.note })) } });
    if (nama) s.nama = nama; if (wa) s.wa = wa;
    const o = { no: j.no, total: j.total, pesanan: j.pesanan, ambil: j.ambil, bayar, cara: meja ? 'Meja ' + meja : cara, meja, wa4: j.kode || wa.replace(/\D/g, '').slice(-4), w: Date.now(), st: 'Baru' };
    s.my.unshift(o); s.my = s.my.slice(0, 10); s.cart = []; save();
    $('ckWarn').textContent = ''; done(o);
  } catch (e) {
    $('ckWarn').textContent = e.message === 'stok' ? 'Stok tidak cukup: ' + e.data.habis.map(h => h.n + ' (sisa ' + h.sisa + ')').join(', ') + '. Kurangi jumlahnya.'
      : e.message === 'banyak' && meja ? 'Meja ini masih punya 5 pesanan yang belum dibayar. Bayar dulu di kasir, lalu pesan lagi.' : ERR[e.message] || 'Gagal mengirim. Periksa internet lalu coba lagi.';
    if (e.message === 'stok') { try { T = (await RK.get(conn.u, { p: conn.p })).toko; } catch (x) {} }
  } finally { $('kirim').disabled = false; }
}
function waText(o) {
  return `Halo ${T.nama}, saya ${st().nama || (o.meja ? 'dari Meja ' + o.meja : '')}. Pesanan ${o.no}:\n${o.pesanan.split('; ').join('\n')}\nTotal ${rp(o.total)}\n${o.meja ? 'Makan di tempat, Meja ' + o.meja : (o.cara === 'Antar' ? 'Diantar' : 'Diambil') + ': ' + o.ambil}\nBayar: ${o.bayar === 'TUNAI' ? 'di tempat' : o.bayar === 'QRIS' ? 'QRIS (bukti bayar terlampir)' : 'transfer (bukti bayar terlampir)'}`;
}
function done(o) {
  const pay = o.bayar === 'QRIS' ? `<p>Scan QRIS di bawah, bayar <b>${rp(o.total)}</b>, lalu kirim bukti bayar lewat WhatsApp.</p>${(T.qrisRef ? fotoLokal(T.qrisRef) : T.qris) ? `<img class="qris" src="${esc(T.qrisRef ? fotoLokal(T.qrisRef) : T.qris)}" alt="QRIS ${esc(T.nama)}" referrerpolicy="no-referrer">` : '<p class="note">Gambar QRIS belum termuat. Minta QRIS lewat WhatsApp toko.</p>'}`
    : o.bayar === 'TRANSFER' ? `<p>Transfer <b>${rp(o.total)}</b> ke rekening berikut, lalu kirim bukti bayar lewat WhatsApp.</p><div class="copy"><code id="rek">${esc(T.rek)}</code><button id="cpRek">Salin</button></div>`
    : o.meja ? `<p>Bayar <b>${rp(o.total)}</b> di kasir. Sebutkan nomor pesanan atau Meja ${esc(o.meja)}. Pesanan diantar ke mejamu.</p>`
    : `<p>Bayar <b>${rp(o.total)}</b> saat ${o.cara === 'Antar' ? 'pesanan diantar' : 'mengambil pesanan'}.</p>`;
  $('doneBox').innerHTML = `<h2>Pesanan terkirim</h2><p class="note">Nomor pesanan</p><p class="big" style="margin:0">${esc(o.no)}</p>
    <div class="kv"><span>Total</span><b>${rp(o.total)}</b></div><div class="kv"><span>${o.meja ? 'Makan di tempat' : o.cara === 'Antar' ? 'Diantar' : 'Diambil'}</span><b>${o.meja ? 'Meja ' + esc(o.meja) : esc(o.ambil)}</b></div>
    <div style="margin:12px 0">${pay}</div>
    ${T.wa && !(o.meja && o.bayar === 'TUNAI') ? `<a class="btn" target="_blank" rel="noopener" href="https://wa.me/${esc(T.wa)}?text=${encodeURIComponent(waText(o))}">Kirim pesanan${o.bayar === 'TUNAI' ? '' : ' & bukti bayar'} ke WA toko</a>` : ''}
    <button class="wide" id="toMy">Cek status pesanan</button><button class="wide" id="myBack2">Kembali ke menu</button>
    <button class="wide ghost" id="orangLain">Selesai, ganti pemesan berikutnya</button>
    <p class="note" style="margin-top:6px">Pakai tombol ini kalau HP/tablet ini dipakai bergantian, supaya pemesan berikutnya tidak melihat pesanan kamu.</p>`;
  $('myBtn').hidden = false;
  show('done');
}
async function my() {
  const list = st().my;
  $('myList').innerHTML = list.length ? list.map((o, i) => `<div class="ocard"><header><b>${esc(o.no)}</b><span class="tag ${o.st === 'Batal' ? 'r' : o.st === 'Baru' ? 'o' : 'g'}" data-mst="${i}">${esc(o.st)}</span></header><p class="note">${esc(o.pesanan)}</p><p class="note">${rp(o.total)} · ${esc(o.ambil)}</p><div class="acts"><button data-mi="${i}">Lihat cara bayar</button></div></div>`).join('') : '<p class="empty">Belum ada pesanan.</p>';
  show('my');
  const LABEL = { Baru: 'Menunggu konfirmasi', Dibayar: 'Lunas, sedang disiapkan', Siap: 'Siap', Selesai: 'Selesai', Batal: 'Dibatalkan' };
  await Promise.all(list.map(async (o, i) => {
    try { const d = (await RK.get(conn.u, { p: conn.p, a: 'status', no: o.no, wa4: o.wa4 })).d; if (o.st !== d.st) o.u = Date.now(); o.st = d.st; const t = document.querySelector(`[data-mst="${i}"]`); if (t) { t.textContent = LABEL[d.st] || d.st; t.className = 'tag ' + (d.st === 'Batal' ? 'r' : d.st === 'Baru' ? 'o' : 'g'); } } catch (e) {}
  }));
  save();
}

/* ---------------- kejadian ---------------- */
document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
  if (d.cat !== undefined) { cat = d.cat; query = ''; $('q').value = ''; renderMenu(); }
  else if (d.k) tap(d.k);
  else if (d.vi !== undefined) { draft.sel[+d.vi] = +d.oj; b.parentNode.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); }
  else if (d.oq) { const m = T.menu.find(x => x.k === draft.k); draft.q = Math.max(1, Math.min(left(m), draft.q + +d.oq)); $('optQ').textContent = draft.q; }
  else if (b.id === 'optAdd') addDraft();
  else if (b.id === 'optX') $('optOv').classList.remove('on');
  else if (d.ci !== undefined) {
    const c = cart()[+d.ci], m = T.menu.find(x => x.k === c.k);
    if (+d.cd > 0 && left(m) <= 0) return;
    c.q += +d.cd; if (c.q < 1) cart().splice(+d.ci, 1); save(); checkout();
  }
  else if (d.cara) { cara = d.cara; document.querySelectorAll('#cara button').forEach(x => x.setAttribute('aria-pressed', x === b)); checkout(); }
  else if (d.bayar) { bayar = d.bayar; document.querySelectorAll('#bayar button').forEach(x => x.setAttribute('aria-pressed', x === b)); }
  else if (d.mi !== undefined) done(st().my[+d.mi]);
  else if (b.id === 'toCheckout') checkout();
  else if (b.id === 'backMenu' || b.id === 'myBack' || b.id === 'myBack2') { renderMenu(); show('menu'); }
  else if (b.id === 'kirim') kirim();
  else if (b.id === 'gantiOrang') { lupakan(true); $('siapaBox').hidden = true; $('fNama').focus(); }
  else if (b.id === 'orangLain') { lupakan(); renderMenu(); show('menu'); }
  else if (b.id === 'toMy' || b.id === 'myBtn') my();
  else if (b.id === 'cpRek') { navigator.clipboard && navigator.clipboard.writeText(T.rek.replace(/^\D*?(\d[\d\s.-]{5,}\d).*$/, '$1').replace(/\D/g, '') || T.rek); b.textContent = 'Tersalin'; }
});
$('q').addEventListener('input', e => { query = e.target.value; renderMenu(); });
load();
window.__pesan = { state: () => M, toko: () => T };
})();
