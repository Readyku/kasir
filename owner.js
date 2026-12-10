/* Readyku Owner v1.5 - pantau penjualan, pesanan online, kasbon, kasir aktif, notifikasi, atur toko - readyku.id */
(() => {
'use strict';
const $ = id => document.getElementById(id);
const { rp, esc } = RK;
const KEY = 'readykuOwner';
let O = { conn: null, t: null, dev: null, cfg: null, notifOn: false };
try { const x = JSON.parse(localStorage.getItem(KEY)); if (x && typeof x === 'object') O = Object.assign(O, x); } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(O)); } catch (e) {} };
let view = 'pantau', dRange = 'hari', lastDash = null, busy = false, lic = null, onlAll = false, installEv = null;

const get = p => RK.get(O.conn.u, Object.assign({ o: O.conn.o, t: O.t }, p));
const post = b => RK.post(O.conn.u, Object.assign({ o: O.conn.o, t: O.t, dev: O.dev }, b));
function gagal(e) {
  if (e && e.message === 'masuk') { O.t = null; O.cfg = null; save(); route(); return true; }
  return false;
}

/* ---------------- alur ---------------- */
function show(v) {
  if (v === 'online' && !(O.cfg && O.cfg.onl)) v = 'pantau';
  view = v;
  document.querySelectorAll('.view').forEach(x => x.classList.toggle('on', x.id === 'v-' + v));
  document.querySelectorAll('#tabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.v === v));
  if (v === 'pantau') { if (lastDash) renderDash(lastDash); loadDash(); }
  if (v === 'online') loadOnl();
  if (v === 'kasir') { if (lastDash) renderSes(lastDash.sesi); loadDash(); }
  if (v === 'notif') renderNotif();
  if (v === 'atur') loadAtur();
}
function route() {
  const main = !!(O.conn && O.t && O.cfg);
  $('tabs').hidden = !main || (lic && !lic.ok);
  $('toko').textContent = O.cfg ? O.cfg.toko : (O.conn ? 'Toko' : 'Belum tersambung');
  $('who').hidden = !main; $('who').textContent = O.cfg ? (O.cfg.r === 'owner' ? 'Owner' : 'Manager: ' + O.cfg.n) : '';
  if (!O.conn) return show('welcome');
  if (!O.t || !O.cfg) return show('login');
  if (lic && !lic.ok) { $('licMsg').textContent = lic.msg; const own = O.cfg.r === 'owner'; $('licIsi').hidden = !own; $('licMgr').hidden = own; $('licMinta').href = mintaLisensi(); return show('lic'); }
  $('tabOnl').hidden = !O.cfg.onl;
  show(['pantau', 'online', 'kasir', 'notif', 'atur'].includes(view) ? view : 'pantau');
}
// Email ke Readyku berisi email Google pemilik Sheet (lisensi terikat ke email ini) dan nama toko; pembeli tinggal menambah nomor pesanan Lynk.
function mintaLisensi() {
  const e = (O.cfg && O.cfg.lic && O.cfg.lic.e) || '', t = (O.cfg && O.cfg.toko) || '';
  const body = 'Halo Readyku, saya minta kode lisensi Kasir Readyku.\n\nEmail Google pemilik Sheet: ' + e + '\nNama toko: ' + t + '\nNomor pesanan Lynk: \n\nTerima kasih.';
  return 'mailto:readyku.id@gmail.com?subject=' + encodeURIComponent('Kode lisensi Kasir Readyku') + '&body=' + encodeURIComponent(body);
}
async function checkLic() { lic = O.cfg ? await RK.checkLic(O.cfg.lic) : null; route(); }
async function refreshCfg() {
  try { O.cfg = (await get({ a: 'cfg' })).cfg; save(); await checkLic(); } catch (e) { gagal(e); }
}

/* ---------------- pantau ---------------- */
function rangeDates() {
  const t = new Date(), f = RK.ymd, h = n => new Date(t.getFullYear(), t.getMonth(), t.getDate() + n);
  if (dRange === 'kemarin') return [f(h(-1)), f(h(-1))];
  if (dRange === '7') return [f(h(-6)), f(t)];
  if (dRange === 'bulan') return [f(new Date(t.getFullYear(), t.getMonth(), 1)), f(t)];
  return [f(t), f(t)];
}
async function loadDash() {
  if (busy || !O.t || document.hidden) return;
  busy = true;
  const [a, b] = rangeDates();
  try {
    const j = await get({ a: 'dash', from: a, to: b });
    lastDash = j.d;
    if (view === 'pantau') renderDash(j.d);
    if (view === 'kasir') renderSes(j.d.sesi);
    badge('onlBadge', j.d.onlBaru); badge('sesBadge', j.d.sesi.filter(s => s.hidup).length);
    $('pUpd').textContent = 'Diperbarui ' + j.d.diperbarui + ' · otomatis tiap 20 detik';
    stat('');
  } catch (e) {
    if (gagal(e)) return;
    $('pUpd').textContent = 'Belum tersambung. Menampilkan data terakhir.'; stat(navigator.onLine === false ? 'Offline' : 'Belum tersambung');
  } finally { busy = false; }
}
function stat(t) { const s = $('stat'); s.hidden = !t; s.textContent = t; s.className = 'chip' + (t ? ' wait' : ''); }
function badge(id, n) { const b = $(id); b.hidden = !n; b.textContent = n; }
function renderDash(d) {
  const mx = a => Math.max(1, ...a), K = (l, v, c) => `<div class="kpi${c ? ' ' + c : ''}"><span>${l}</span><b>${v}</b></div>`;
  const bars = (rows, lab, val, fmt) => rows.length ? rows.map(r => `<div class="brow"><span>${esc(lab(r))}</span><div class="btrack"><i style="width:${Math.round(val(r) / mx(rows.map(val)) * 100)}%"></i></div><b>${fmt(r)}</b></div>`).join('') : '<p class="empty">Belum ada data.</p>';
  const cols = (vals, labs) => `<div class="cols">${vals.map((v, i) => `<div title="${esc(labs[i])}: ${rp(v)}"><i style="height:${Math.round(v / mx(vals) * 100)}%"></i><small>${esc(labs[i])}</small></div>`).join('')}</div>`;
  const tbl = (head, rows) => rows.length ? `<div class="scroll"><table><thead><tr>${head.map(x => `<th${/Omzet|Total|Selisih|Pesanan|Sisa/.test(x) ? ' class="r"' : ''}>${x}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>` : '<p class="empty">Belum ada data.</p>';
  const met = [['Tunai', d.metode.TUNAI], ['QRIS', d.metode.QRIS], ['Transfer', d.metode.TRANSFER]].concat(d.metode.KASBON ? [['Kasbon', d.metode.KASBON]] : []);
  const kb = d.kasbon || { n: 0, sisa: 0 };
  const jamIdx = d.jam.map((v, i) => i).filter(i => i >= 6 || d.jam[i] > 0);
  const tgl = s => s.slice(8, 10) + '/' + s.slice(5, 7) + s.slice(10);
  const aktif = d.sesi.filter(s => s.hidup);
  $('pBody').innerHTML = `<div class="kpis">${K('Omzet', rp(d.omzet), 'main')}${K('Pesanan', d.n)}${K('Rata-rata per pesanan', rp(d.n ? d.omzet / d.n : 0))}${K('Dibatalkan', d.batal)}${K(d.to === rangeDates()[1] && dRange !== 'kemarin' ? 'Omzet bulan ini' : 'Omzet bulan itu s.d. ' + d.to.slice(8) + '/' + d.to.slice(5, 7), rp(d.bulanIni))}</div>
  <div class="pgrid">
    ${d.diskonTanpaIzin ? `<div class="card"><h2>Perlu dicek</h2><p class="neg"><b>${d.diskonTanpaIzin} diskon</b> melewati batas tanpa persetujuan PIN. Lihat kolom Diskon disetujui di sheet Transaksi.</p></div>` : ''}
    ${kb.n || (O.cfg && O.cfg.kasbon) ? `<div class="card"><h2>Kasbon belum lunas</h2><div class="kv"><span>${kb.n} pelanggan</span><b>${rp(kb.sisa)}</b></div><div id="kbOwn"></div>${kb.n ? '<button class="wide" id="kbLoad" style="margin-top:8px">Lihat daftar & catat pelunasan</button>' : ''}</div>` : ''}
    ${d.diskon || d.keluar ? `<div class="card"><h2>Diskon & uang keluar laci</h2><div class="kv"><span>Diskon diberikan</span><b>${rp(d.diskon || 0)}</b></div><div class="kv"><span>Uang keluar dari laci</span><b>${rp(d.keluar || 0)}</b></div>${(d.keluarList || []).map(x => `<div class="kv"><span><small class="note">${esc(x.jam)} · ${esc(x.kasir)}${x.ok === 'TIDAK DISETUJUI' ? ' · <b class="neg">tanpa persetujuan</b>' : ''}</small><br>${esc(x.ket)}</span><b>${rp(x.rp)}</b></div>`).join('')}</div>` : ''}
    ${d.stokTipis.length ? `<div class="card"><h2>Stok perlu diisi</h2>${tbl(['Menu', 'Sisa'], d.stokTipis.map(s => `<tr><td>${esc(s.n)}</td><td class="r ${s.s <= 0 ? 'neg' : ''}">${s.s <= 0 ? 'Habis' : s.s}</td></tr>`))}</div>` : ''}
    <div class="card"><h2>Kasir sedang masuk</h2>${aktif.length ? aktif.map(s => `<div class="kv"><span>${esc(s.kasir)} · ${esc(s.dev)}</span><b>sejak ${esc(s.masuk)}</b></div>`).join('') : '<p class="empty">Tidak ada kasir yang sedang masuk.</p>'}</div>
    <div class="card"><h2>Cara bayar</h2>${bars(met, r => r[0], r => r[1], r => rp(r[1]))}</div>
    <div class="card"><h2>Menu terlaris</h2>${bars(d.top, r => r.nama, r => r.qty, r => r.qty + ' · ' + rp(r.omzet))}</div>
    <div class="card"><h2>Omzet 14 hari terakhir</h2>${cols(d.tren.map(t => t.omzet), d.tren.map(t => t.tgl.slice(8)))}</div>
    <div class="card"><h2>Jam ramai</h2>${cols(jamIdx.map(i => d.jam[i]), jamIdx.map(i => String(i)))}</div>
    <div class="card"><h2>Per kasir</h2>${tbl(['Kasir', 'Pesanan', 'Omzet'], d.kasir.map(k => `<tr><td>${esc(k.nama)}</td><td class="r">${k.n}</td><td class="r">${rp(k.omzet)}</td></tr>`))}</div>
    <div class="card"><h2>Per perangkat</h2>${tbl(['Perangkat', 'Pesanan', 'Terakhir masuk'], d.perangkat.map(k => `<tr><td>${esc(k.nama)}</td><td class="r">${k.n}</td><td>${esc(tgl(k.last))}</td></tr>`))}</div>
    <div class="card"><h2>Tutup shift / kasir</h2><p class="note" style="margin:-4px 0 8px">${d.shiftN || 0} kali tutup · total selisih kas <b class="${d.selisih ? 'neg' : ''}">${d.selisih > 0 ? '+' : d.selisih < 0 ? '−' : ''}${rp(Math.abs(d.selisih || 0))}</b>${d.shiftN > 20 ? ' · 20 terakhir ditampilkan' : ''}</p>${tbl(['Kasir', 'Tutup', 'Pesanan', 'Omzet', 'Selisih'], d.shift.map(s => `<tr><td>${esc(s.kasir)}<small class="note" style="display:block">${esc(s.dev)}</small></td><td>${esc(s.tutup)}</td><td class="r">${s.n}</td><td class="r">${rp(s.omzet)}</td><td class="r ${s.selisih ? 'neg' : ''}">${s.paksa ? '<span class="tag r">Dikeluarkan</span>' : (s.selisih > 0 ? '+' : s.selisih < 0 ? '−' : '') + rp(Math.abs(s.selisih))}</td></tr>`))}</div>
    <div class="card"><h2>Pesanan terakhir</h2>${tbl(['Jam', 'Kasir', 'Bayar', 'Total'], d.terakhir.map(t => `<tr class="${t.st === 'BATAL' ? 'batal' : ''}"><td>${d.from === d.to ? '' : esc(t.tgl.slice(8) + '/' + t.tgl.slice(5, 7)) + ' '}${esc(t.jam)}</td><td>${esc(t.kasir)}${t.dev === 'Pesan Online' ? ' <span class="tag g">Online</span>' : ''}</td><td>${esc(t.m)}</td><td class="r">${rp(t.total)}${t.st === 'BATAL' ? ' <span class="tag r">BATAL</span>' : ''}</td></tr>`))}</div>
  </div>`;
  $('notifBanner').hidden = O.notifOn;
  if (d.pushErr !== undefined) O.cfg.pushErr = d.pushErr;
  pushErr();
}
/* ---------------- kasbon ---------------- */
async function loadKbOwner() {
  const box = $('kbOwn'); if (!box) return; box.innerHTML = '<p class="note">Memuat…</p>';
  try {
    const list = (await get({ a: 'kasbon' })).d;
    box.innerHTML = list.map(k => `<div class="kbrow"><header><b>${esc(k.nama)}</b><b>${rp(k.sisa)}</b></header><p class="note">${esc(k.id)} · ${esc(k.tgl)} · kasir ${esc(k.kasir)}${k.dibayar ? ' · dibayar ' + rp(k.dibayar) : ''}</p>
      <div class="acts"><button data-okb="${esc(k.id)}">Catat pelunasan</button>${k.wa ? `<a class="ghost" target="_blank" rel="noopener" href="https://wa.me/${esc(k.wa)}?text=${encodeURIComponent('Halo ' + k.nama + ', kasbon di ' + O.cfg.toko + ' sebesar ' + rp(k.sisa) + ' (' + k.id + '). Terima kasih.')}">Ingatkan via WA</a>` : ''}</div>
      <div data-okbf="${esc(k.id)}" hidden><input inputmode="numeric" value="${k.sisa.toLocaleString('id-ID')}" aria-label="Jumlah dibayar" style="margin-top:6px">
        <div class="seg" style="margin-top:6px"><button aria-pressed="false" data-okbm="TUNAI">Tunai</button><button aria-pressed="false" data-okbm="QRIS">QRIS</button><button aria-pressed="true" data-okbm="TRANSFER">Transfer</button></div>
        <button class="primary" data-okby="${esc(k.id)}" style="margin-top:6px">Simpan pembayaran</button></div><p class="warn" data-okbmsg="${esc(k.id)}"></p></div>`).join('') || '<p class="empty">Tidak ada kasbon yang belum lunas.</p>';
    if ($('kbLoad')) $('kbLoad').hidden = true;
  } catch (e) { if (!gagal(e)) box.innerHTML = '<p class="empty">Gagal memuat kasbon.</p>'; }
}
async function lunasOwner(id) {
  const f = document.querySelector(`[data-okbf="${CSS.escape(id)}"]`), m = document.querySelector(`[data-okbmsg="${CSS.escape(id)}"]`);
  const jumlah = Number(String(f.querySelector('input').value).replace(/\D/g, '')), cara = (f.querySelector('[data-okbm][aria-pressed=true]') || {}).dataset.okbm || 'TRANSFER';
  m.textContent = 'Menyimpan…';
  try { const j = await post({ act: 'lunas', id, rp: jumlah, m: cara }); m.textContent = j.st === 'Lunas' ? 'Lunas.' : 'Tersimpan. Sisa ' + rp(j.sisa) + '.'; busy = false; await loadDash(); loadKbOwner(); }
  catch (e) { if (!gagal(e)) m.textContent = e.message === 'jumlah' ? 'Jumlah melebihi sisa kasbon.' : 'Gagal menyimpan. Coba lagi.'; }
}

/* ---------------- QR meja ---------------- */
function bukaQR(meja) {
  const link = O.cfg && O.cfg.linkPesan;
  if (!link) { $('qrMsg').textContent = 'Pesan online belum dinyalakan. Buka tab Atur > Pembayaran & pesan online, nyalakan Pesan online, lalu simpan.'; return; }
  const n = Math.max(1, Math.min(60, Number($('qrN').value) || 1));
  const isi = btoa(unescape(encodeURIComponent(JSON.stringify({ l: link, t: O.cfg.toko, n: meja ? n : 0 })))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  const w = window.open('qr.html#d=' + isi, '_blank');
  if (w) { try { w.opener = null; } catch (e) {} }
  $('qrMsg').textContent = w ? '' : 'Pop-up diblokir browser. Izinkan pop-up untuk situs ini.';
}

function pushErr() {
  const on = !!(O.cfg && O.cfg.pushErr); $('pushErr1').hidden = !on; $('pushErr2').hidden = !on;
  document.querySelectorAll('[data-izin]').forEach(x => { x.textContent = O.cfg && O.cfg.pushErr === 'jadwal' ? 'Ringkasan harian otomatis belum terpasang' : 'Notifikasi belum bisa dikirim'; });
}

/* ---------------- kasir aktif ---------------- */
function renderSes(list) {
  $('sesList').innerHTML = list && list.length ? list.map(s => `<div class="ocard"><header><b>${esc(s.kasir)}</b><span class="tag ${s.hidup ? 'g' : 'o'}">${s.hidup ? 'Aktif' : 'Tidak ada kabar'}</span></header>
    <p class="note">${esc(s.dev)} · masuk ${esc(s.masuk)} · kabar terakhir ${esc(s.last || '-')}</p>
    <div class="acts"><button data-kick="${esc(s.id)}" data-kn="${esc(s.kasir)}">Keluarkan ${esc(s.kasir)}</button></div><p class="warn" data-km="${esc(s.id)}"></p></div>`).join('')
    : '<p class="empty">Tidak ada kasir yang sedang masuk.</p>';
}
const armed = {};
async function kick(id, nama) {
  const m = document.querySelector(`[data-km="${CSS.escape(id)}"]`);
  if (!armed[id]) { armed[id] = true; m.textContent = 'Ketuk sekali lagi untuk mengeluarkan ' + nama + '.'; return; }
  m.textContent = 'Mengeluarkan…';
  try { await post({ act: 'kick', sesi: id }); $('sesMsg').textContent = nama + ' dikeluarkan. Perangkatnya kembali ke layar masuk dalam 30 detik.'; delete armed[id]; busy = false; loadDash(); }
  catch (e) { if (!gagal(e)) m.textContent = 'Gagal. Coba lagi.'; }
}

/* ---------------- pesanan online ---------------- */
const ST_TAG = { Baru: 'o', Dibayar: 'g', Siap: 'g', Selesai: 'g', Batal: 'r' };
async function loadOnl() {
  $('linkPesan').innerHTML = O.cfg && O.cfg.linkPesan ? `Link pesan untuk pembeli: <a href="${esc(O.cfg.linkPesan)}" target="_blank" rel="noopener">buka halaman pesan</a>` : '';
  try {
    const list = (await get({ a: 'onl', semua: onlAll ? '1' : '0' })).d;
    $('onlList').innerHTML = list.length ? list.map(o => {
      const pay = o.bayar === 'TUNAI' ? (o.meja ? 'Bayar di kasir' : 'Bayar di tempat') : o.bayar === 'QRIS' ? 'QRIS' : 'Transfer', terima = o.meja ? 'Meja ' + o.meja + ' · makan di tempat' : (o.cara === 'Antar' ? 'Diantar ' : 'Diambil ') + o.ambil;
      const acts = o.st === 'Baru' ? `<button class="primary" data-ob="${esc(o.no)}" data-om="${o.bayar}">Sudah dibayar (${pay})</button><button data-os="Batal" data-on="${esc(o.no)}">Tolak</button>`
        : o.st === 'Dibayar' ? `<button class="primary" data-os="Siap" data-on="${esc(o.no)}">Siap ${o.meja ? 'diantar ke meja' : o.cara === 'Antar' ? 'diantar' : 'diambil'}</button><button data-os="Batal" data-on="${esc(o.no)}" data-pin="1">Batalkan</button>`
        : o.st === 'Siap' ? `<button class="primary" data-os="Selesai" data-on="${esc(o.no)}">Selesai</button><button data-os="Batal" data-on="${esc(o.no)}" data-pin="1">Batalkan</button>` : '';
      return `<div class="ocard"><header><b>${o.meja ? '<span class="tag g">Meja ' + esc(o.meja) + '</span> ' : ''}${esc(o.nama)} · ${rp(o.total)}</b><span class="tag ${ST_TAG[o.st] || 'o'}">${esc(o.st)}</span></header>
        <p class="note">${esc(o.no)} · masuk ${esc(o.w)} · ${esc(terima)} · ${pay}${o.oleh ? ' · ' + esc(o.oleh) : ''}</p>
        <p style="margin:6px 0">${esc(o.pesanan)}</p>${o.cat ? `<p class="note">${esc(o.cat)}</p>` : ''}
        <div class="acts">${acts}${o.wa ? `<a class="ghost" target="_blank" rel="noopener" href="https://wa.me/${esc(o.wa)}">Chat pembeli</a>` : ''}</div>
        <div data-opin="${esc(o.no)}" hidden><input inputmode="numeric" type="password" placeholder="PIN owner/manager" style="margin-top:8px"><button class="wide" data-oy="${esc(o.no)}">Batalkan pesanan</button></div><p class="warn" data-omsg="${esc(o.no)}"></p></div>`;
    }).join('') : '<p class="empty">' + (onlAll ? 'Belum ada pesanan online.' : 'Tidak ada pesanan yang perlu diproses.') + '</p>';
  } catch (e) { if (!gagal(e)) $('onlList').innerHTML = '<p class="empty">Gagal memuat pesanan online.</p>'; }
}
async function onlSet(no, st, extra) {
  const m = document.querySelector(`[data-omsg="${CSS.escape(no)}"]`); m.textContent = 'Menyimpan…';
  try { await post(Object.assign({ act: 'onl', no, st }, extra || {})); loadOnl(); loadDash(); }
  catch (e) { if (!gagal(e)) m.textContent = e.message === 'pin' ? 'PIN salah.' : e.message === 'terkunci' ? 'PIN dikunci 15 menit.' : e.message === 'status' ? 'Status sudah berubah. Muat ulang.' : 'Gagal. Coba lagi.'; }
}

/* ---------------- notifikasi ---------------- */
const NAMA = { pesanan: 'Setiap pesanan masuk dari kasir', online: 'Pesanan online & pesanan dari meja', stok: 'Stok menipis atau habis', batal: 'Pesanan dibatalkan', selisih: 'Selisih laci saat tutup & uang keluar dari laci',
  keamanan: 'Keamanan (PIN salah, kasir dikeluarkan, diskon/uang keluar tanpa izin)', kasbon: 'Kasbon baru & pelunasan', ringkasan: 'Ringkasan harian' };
async function renderNotif() {
  const sub = await RK.currentSub();
  $('nOn').textContent = sub && O.notifOn ? 'Notifikasi menyala di HP ini' : 'Nyalakan notifikasi';
  $('nOn').disabled = !!(sub && O.notifOn);
  const owner = O.cfg.r === 'owner';
  $('nRole').textContent = owner ? 'Berlaku untuk semua HP owner dan manager.' : 'Hanya owner yang bisa mengubah pilihan ini.';
  $('nSet').innerHTML = Object.keys(NAMA).filter(k => O.cfg.notif[k] !== undefined).map(k => `<div class="toggle"><span>${NAMA[k]}${k === 'ringkasan' && O.cfg.jamRingkas !== undefined ? ' (jam ' + String(O.cfg.jamRingkas).padStart(2, '0') + '.00, ubah di tab Atur)' : ''}</span><button data-ns="${k}" aria-pressed="${!!O.cfg.notif[k]}" ${owner ? '' : 'disabled'}>${O.cfg.notif[k] ? 'Ya' : 'Tidak'}</button></div>`).join('');
  $('installBtn').hidden = !installEv; pushErr();
  try {
    const n = (await get({ a: 'notif', since: Date.now() - 3 * 864e5 })).n.reverse();
    $('nList').innerHTML = n.length ? n.map(x => `<div class="kv"><span><b>${esc(x.t)}</b><br><small class="note">${esc(x.i)}</small></span><b class="note">${new Date(x.w).toLocaleString('id-ID', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })}</b></div>`).join('') : '<p class="empty">Belum ada notifikasi 3 hari terakhir.</p>';
  } catch (e) { if (!gagal(e)) $('nList').innerHTML = '<p class="empty">Gagal memuat.</p>'; }
}
async function notifOn() {
  $('nTxt').textContent = 'Meminta izin notifikasi…';
  try {
    if (!O.cfg.vp) throw new Error('vp');
    const r = await RK.subscribe(O.cfg.vp);
    if (r.err) { $('nTxt').textContent = RK.pushErr(r.err); return; }
    await post({ act: 'sub', sub: r.sub });
    await RK.pushConn('owner', { u: O.conn.u, q: { o: O.conn.o, t: O.t }, since: Date.now() });
    O.notifOn = true; save();
    $('nTxt').textContent = 'Notifikasi menyala. HP ini akan berbunyi walau aplikasi ditutup.';
  } catch (e) { if (!gagal(e)) $('nTxt').textContent = e.message === 'vp' ? 'Kode Google Sheet toko perlu diperbarui untuk notifikasi.' : 'Gagal menyalakan notifikasi. Pastikan ada internet.'; }
  renderNotif();
}

/* ---------------- atur toko ---------------- */
// Semua pengaturan toko dari HP: menu & harga, kasir & PIN, pembayaran, aturan kasir. Owner tidak perlu membuka Google Sheet.
let A = null, aturBusy = false, ed = null, edFoto, contohArm = false;
const IMG = {}, openSec = new Set(['menu']);
const ya = v => /^(ya|y|1|true)$/i.test(String(v));
const SALAH = { angka: 'isi angka dalam batas yang benar', wa: 'nomor WA belum benar (contoh 0812xxxx)', kosong: 'tidak boleh kosong', panjang: 'terlalu panjang', format: 'pilihan tidak dikenal',
  nama: 'Nama wajib diisi.', harga: 'Harga belum benar.', namasama: 'Nama ini sudah dipakai.', barcodesama: 'Barcode ini sudah dipakai menu lain.', gambar: 'File bukan gambar.', besar: 'Gambar terlalu besar.',
  pinformat: 'PIN harus 4 sampai 8 angka.', pinsama: 'PIN ini sudah dipakai orang lain (atau sama dengan PIN owner). Pilih PIN lain.', pin: 'PIN lama salah.', terkunci: 'Terlalu banyak PIN salah. Coba lagi 15 menit lagi.',
  hak: 'Hanya owner yang bisa mengubah ini.', hilang: 'Data sudah berubah. Tutup lalu buka lagi.', sibuk: 'Sedang sibuk. Coba lagi sebentar.' };
const salah = e => SALAH[e && e.message] || 'Gagal menyimpan. Periksa internet lalu coba lagi.';
async function loadAtur() {
  if (aturBusy) return; aturBusy = true;
  if (!A) $('aturBody').innerHTML = '<p class="empty">Memuat…</p>';
  try { A = (await get({ a: 'atur' })).d; renderAtur(); muatGambar(); }
  catch (e) { if (!gagal(e)) $('aturBody').innerHTML = '<p class="empty">Gagal memuat. Periksa internet lalu buka tab ini lagi.</p>'; }
  finally { aturBusy = false; }
}
async function muatGambar() {
  const refs = (A.menu || []).map(m => m.f).concat(A.qris || []).filter(f => /^img:/.test(f) && !IMG[f]);
  for (let i = 0; i < refs.length; i += 10) {
    try { Object.assign(IMG, (await get({ a: 'img', ids: refs.slice(i, i + 10).join(',') })).d); } catch (e) { return; }
  }
  if (refs.length && view === 'atur' && !$('edOv').classList.contains('on')) renderAtur();
}
const fotoSrc = f => /^img:/.test(f || '') ? IMG[f] || '' : f || '';
const thumb = (f, n, cls) => { const src = fotoSrc(f); return `<span class="mph${cls ? ' ' + cls : ''}">${src ? `<img src="${esc(src)}" alt="" referrerpolicy="no-referrer">` : esc(String(n || '?').slice(0, 1).toUpperCase())}</span>`; };
function renderAtur() {
  const owner = A.r === 'owner', S = A.set || {};
  const fld = (k, label, o = {}) => `<label class="fld"><span>${label}</span><input data-set="${esc(k)}" value="${esc(S[k] === undefined ? '' : String(S[k]))}"${o.num ? ' inputmode="numeric"' : ''}${o.ph ? ` placeholder="${esc(o.ph)}"` : ''}>${o.help ? `<small class="note">${o.help}</small>` : ''}<small class="warn" data-err="${esc(k)}"></small></label>`;
  const tog = (k, label, help) => `<div class="toggle"><span>${label}${help ? `<br><small class="note">${help}</small>` : ''}</span><button data-tog="${esc(k)}" aria-pressed="${ya(S[k])}">${ya(S[k]) ? 'Ya' : 'Tidak'}</button></div>`;
  const simpan = id => `<button class="primary" data-simpan="${id}" style="margin-top:10px">Simpan</button><p class="warn" data-msg="${id}"></p>`;
  const sec = (id, judul, sub, isi) => `<details class="ac" data-sec="${id}"${openSec.has(id) ? ' open' : ''}><summary><span><b>${judul}</b>${sub ? `<small class="note">${sub}</small>` : ''}</span></summary><div class="acb">${isi}</div></details>`;
  const kat = {}; A.menu.forEach(m => (kat[m.c || 'Lainnya'] = kat[m.c || 'Lainnya'] || []).push(m));
  const q = ($('mCari') && $('mCari').value || '').trim().toLowerCase();
  const daftar = Object.keys(kat).map(c => {
    const rows = kat[c].filter(m => !q || m.n.toLowerCase().includes(q) || (m.b || '').includes(q));
    return rows.length ? `<h3 class="kat">${esc(c)}</h3>` + rows.map(m => {
      const tags = [m.s !== '' ? (m.s <= 0 ? '<span class="tag r">Habis</span>' : `<span class="tag">Stok ${m.s}</span>`) : '', m.aktif ? '' : '<span class="tag r">Tidak dijual</span>', m.aktif && !m.ol && S['Pesan online'] !== 'Tidak' ? '<span class="tag">Tidak tampil online</span>' : ''].join(' ');
      return `<button class="mrow" data-medit="${esc(m.k)}">${thumb(m.f, m.n)}<span class="mn"><b>${esc(m.n)}</b><small class="note">${m.p1 ? esc(m.p1) + ': ' + esc(m.i1) : ''} ${tags}</small></span><b class="mh">${rp(m.h)}</b></button>`;
    }).join('') : '';
  }).join('') || `<p class="empty">${q ? 'Tidak ada menu yang cocok.' : 'Belum ada menu. Ketuk Tambah menu.'}</p>`;
  const menu = sec('menu', 'Menu & harga', A.menu.length + ' menu · foto, stok, pilihan, barcode',
    `<div class="mtools"><input id="mCari" placeholder="Cari menu" aria-label="Cari menu" value="${esc(q)}"><button class="primary" data-medit="">+ Tambah menu</button></div><div id="mList">${daftar}</div>`);
  let html = '';
  if (owner && A.contoh) html += `<div class="card contoh"><h2>Masih ada data contoh</h2><p class="note">Menu contoh (Ayam geprek, Es teh, dst.) dan kasir contoh (Dina, Rudi, Sari). Hapus supaya aplikasi hanya berisi data toko Anda. Menu yang harganya sudah Anda ubah tidak ikut terhapus.</p><button class="wide" id="contohHapus">${contohArm ? 'Ketuk sekali lagi untuk menghapus' : 'Hapus menu & kasir contoh'}</button><p class="warn" data-msg="contoh"></p></div>`;
  html += menu;
  if (!owner) { $('aturBody').innerHTML = html + '<p class="note" style="margin-top:12px">Manager bisa mengubah menu, harga, dan stok. Bagian lain hanya bisa diubah owner.</p>'; return; }
  const karyawan = S['Mode'] === 'Karyawan';
  html += sec('kasir', 'Kasir & PIN', (A.kasir.filter(k => k.aktif).length) + ' orang · ' + (karyawan ? 'kasir masuk pakai PIN' : 'mode Saya sendiri'),
    `${karyawan ? '' : '<p class="warnbox">Mode sekarang <b>Saya sendiri</b>: aplikasi kasir tidak meminta nama & PIN. Kalau ada karyawan, ubah di bagian Toko. PIN manager tetap dipakai untuk menyetujui diskon & uang keluar.</p>'}
    ${A.kasir.map(k => `<button class="mrow" data-kedit="${esc(k.n)}">${thumb('', k.n)}<span class="mn"><b>${esc(k.n)}</b><small class="note">${k.mgr ? 'Manager' : 'Kasir'}${k.aktif ? '' : ' · <span class="tag r">Nonaktif</span>'}</small></span><span class="tag">Ubah</span></button>`).join('') || '<p class="empty">Belum ada kasir.</p>'}
    <button class="wide" data-kedit="">+ Tambah kasir</button>
    <button class="primary" id="pasangKasir" style="margin-top:10px">Pasang aplikasi kasir di HP/tablet (QR)</button>`);
  html += sec('toko', 'Toko', esc(S['Nama toko'] || ''),
    fld('Nama toko', 'Nama toko', { help: 'Tampil di struk dan halaman pesan online.' }) +
    fld('WA toko', 'Nomor WA toko', { num: 1, ph: '0812xxxx', help: 'Pembeli mengirim pesanan & bukti bayar ke nomor ini.' }) +
    fld('WA owner', 'Nomor WA owner', { num: 1, ph: '0812xxxx', help: 'Untuk ringkasan saat kasir tutup shift.' }) +
    `<p class="lbl">Siapa yang jaga kasir?</p><div class="seg two" data-segset="Mode"><button aria-pressed="${!karyawan}" data-val="Sendiri">Saya sendiri</button><button aria-pressed="${karyawan}" data-val="Karyawan">Ada karyawan</button></div><small class="note">Ada karyawan: kasir masuk pakai nama + PIN, setiap pesanan tercatat atas namanya.</small>` + simpan('toko'));
  const qris = fotoSrc(A.qris);
  html += sec('bayar', 'Pembayaran & pesan online', ya(S['Pesan online']) ? 'pesan online menyala' : 'pesan online mati',
    tog('Pesan online', 'Pesan online', 'Pembeli bisa pesan dari HP lewat link atau QR meja.') +
    `<p class="lbl">Gambar QRIS</p><div class="fotoed">${qris ? `<img class="qrisprev" src="${esc(qris)}" alt="QRIS">` : '<span class="mph big">QR</span>'}<div><label class="btnlike">${qris ? 'Ganti' : 'Unggah'} gambar QRIS<input type="file" accept="image/*" id="qrisFile" hidden></label>${A.qris ? '<button class="ghost sm" id="qrisHapus">Hapus</button>' : ''}<small class="note" style="display:block">Foto atau screenshot QRIS toko. Tampil saat pembeli memilih bayar QRIS.</small></div></div><p class="warn" data-msg="qris"></p>` +
    fld('Rekening (pesan online)', 'Rekening untuk transfer', { ph: 'BCA 123... a.n. ...', help: 'Kosongkan bila tidak menerima transfer.' }) +
    tog('Bayar di tempat (pesan online)', 'Boleh bayar di tempat', 'Pembeli bayar saat mengambil.') +
    tog('Diantar (pesan online)', 'Bisa diantar', 'Pembeli boleh minta diantar dan mengisi alamat.') +
    fld('Pesan paling cepat (hari)', 'Pesan paling cepat (hari)', { num: 1, help: '0 = bisa untuk hari ini. 1 atau lebih = sistem PO.' }) + simpan('bayar') +
    (O.cfg.linkPesan ? `<p class="note" style="margin-top:8px"><a href="${esc(O.cfg.linkPesan)}" target="_blank" rel="noopener">Buka halaman pesan</a> · QR meja ada di tab Online.</p>` : ''));
  html += sec('aturan', 'Aturan kasir', 'kasbon, batas diskon & uang keluar, ringkasan harian',
    tog('Kasbon', 'Boleh kasbon', 'Kasir boleh mencatat penjualan yang dibayar nanti.') +
    fld('Diskon tanpa persetujuan (maks %)', 'Diskon tanpa PIN, paling besar (%)', { num: 1, help: 'Lebih besar dari ini butuh PIN owner/manager.' }) +
    fld('Uang keluar tanpa persetujuan (maks Rp)', 'Ambil uang laci tanpa PIN, paling besar (Rp)', { num: 1, help: 'Untuk belanja kecil. Lebih besar butuh PIN.' }) +
    fld('Jam ringkasan harian', 'Jam ringkasan harian (0-23)', { num: 1, help: 'Jam ringkasan hari ini dikirim ke HP owner.' }) + simpan('aturan'));
  html += sec('pin', 'PIN owner', 'ganti PIN untuk masuk aplikasi ini',
    `<label class="fld"><span>PIN lama</span><input id="poLama" type="password" inputmode="numeric" autocomplete="off"></label><label class="fld"><span>PIN baru (4-8 angka)</span><input id="poBaru" type="password" inputmode="numeric" autocomplete="off"></label><label class="fld"><span>Ulangi PIN baru</span><input id="poUlang" type="password" inputmode="numeric" autocomplete="off"></label><button class="primary" id="poGo">Ganti PIN</button><p class="warn" data-msg="pin"></p>`);
  html += sec('lisensi', 'Lisensi', lic && lic.ok ? 'aktif' : 'belum aktif',
    `<p class="note">${lic && lic.ok ? 'Lisensi aktif untuk ' + esc(lic.info.e) + '.' : esc(lic ? lic.msg : '')}</p><label class="fld"><span>Kode lisensi</span><textarea data-set="Kode lisensi" rows="3">${esc(S['Kode lisensi'] || '')}</textarea></label>` + simpan('lisensi'));
  html += sec('lanjut', 'Lanjutan: ekspor ke template Excel Readyku', 'nama akun Buku Kas, Profit Seller',
    ['Akun tunai (Buku Kas)', 'Akun QRIS (Buku Kas)', 'Akun transfer (Buku Kas)', 'Kategori penjualan (Buku Kas)', 'Kanal (Buku Kas)', 'Kategori uang keluar (Buku Kas)', 'Nama toko (Profit Seller)'].map(k => fld(k, k)).join('') +
    '<small class="note">Samakan dengan nama di template Excel Anda. Ekspor dijalankan dari menu Readyku di Google Sheet.</small>' + simpan('lanjut'));
  const pb = A.pemb || {}, pbOn = String(S['Pembaruan otomatis'] || 'Ya') !== 'Tidak', pbRev = Math.max(pb.rev || 0, pb.unduh || 0);
  if (A.pemb) html += sec('pemb', 'Versi & pembaruan', 'versi ' + esc(pb.versi || '') + ' · rilis ' + pbRev + (pbOn ? ' · otomatis' : ' · otomatis mati'),
    `<p class="note">${pb.unduh > pb.rev ? 'Rilis ' + pb.unduh + ' sudah diunduh dan dipakai.' + (pb.catatan ? ' Isi: ' + esc(pb.catatan) : '') : pb.err ? '' : 'Sudah versi terbaru.'} Perbaikan dari Readyku dipasang sendiri ke Google Sheet toko Anda: tidak perlu pasang ulang, Deploy, atau membuka Apps Script.</p>` +
    (pb.err ? `<p class="warn">Kendala: ${esc(pb.err)}</p>` : '') + (pb.cek ? `<small class="note">Terakhir diperiksa ${esc(pb.cek)}</small>` : '') +
    `<div class="toggle"><span>Pembaruan otomatis<br><small class="note">Disarankan tetap Ya. Kalau Tidak, perbaikan hanya terpasang saat Anda menekan Periksa pembaruan.</small></span><button data-tog="Pembaruan otomatis" aria-pressed="${pbOn}">${pbOn ? 'Ya' : 'Tidak'}</button></div>` +
    simpan('pemb') + '<button class="wide" id="pbCek" style="margin-top:8px">Periksa pembaruan sekarang</button><p class="warn" data-msg="pbcek"></p>');
  html += '<div class="card bantu"><b>Butuh bantuan?</b><p class="note">Panduan bergambar dan video: pasang, atur menu, pasang kasir, pesan online, lisensi.</p>' +
    '<a class="btnlike" href="panduan.html" target="_blank" rel="noopener">Buka panduan lengkap</a> <a class="btnlike" href="mailto:readyku.id@gmail.com?subject=' + encodeURIComponent('Bantuan Kasir Readyku') + '">Email Readyku</a></div>';
  $('aturBody').innerHTML = html;
}
function kumpulkan(box) {
  const vals = {};
  box.querySelectorAll('[data-set]').forEach(i => { vals[i.dataset.set] = i.value; });
  box.querySelectorAll('[data-tog]').forEach(t => { vals[t.dataset.tog] = t.getAttribute('aria-pressed') === 'true'; });
  box.querySelectorAll('[data-segset]').forEach(g => { const p = g.querySelector('[aria-pressed=true]'); if (p) vals[g.dataset.segset] = p.dataset.val; });
  return vals;
}
async function simpanSec(id) {
  const box = document.querySelector(`[data-sec="${id}"]`), msg = box.querySelector(`[data-msg="${id}"]`);
  box.querySelectorAll('[data-err]').forEach(x => { x.textContent = ''; });
  msg.className = 'warn'; msg.textContent = 'Menyimpan…';
  try {
    const j = await post({ act: 'atur', vals: kumpulkan(box) });
    A = j.d; O.cfg = j.cfg; save(); lic = null; await RK.checkLic(O.cfg.lic).then(r => { lic = r; });
    renderAtur(); $('toko').textContent = O.cfg.toko; $('tabOnl').hidden = !O.cfg.onl;
    if (lic && !lic.ok) return route();
    const m = document.querySelector(`[data-msg="${id}"]`); m.className = 'warn good'; m.textContent = j.ubah.length ? 'Tersimpan. Aplikasi kasir ikut berubah dalam beberapa detik.' : 'Tidak ada yang berubah.';
  } catch (e) {
    if (gagal(e)) return;
    if (!e.data && !SALAH[e.message]) console.error('simpan', e);
    if (e.message === 'isian' && e.data && e.data.salah) { Object.keys(e.data.salah).forEach(k => { const x = box.querySelector(`[data-err="${CSS.escape(k)}"]`); if (x) x.textContent = SALAH[e.data.salah[k]] || 'belum benar'; }); msg.textContent = 'Ada isian yang belum benar.'; }
    else msg.textContent = salah(e);
  }
}
function kecilkan(file, max, batas) {   // perkecil foto di HP sebelum dikirim, supaya hemat kuota dan muat di Google Sheet
  return new Promise((res, rej) => {
    const url = URL.createObjectURL(file), im = new Image();
    im.onload = () => {
      URL.revokeObjectURL(url);
      let sc = Math.min(1, max / Math.max(im.naturalWidth, im.naturalHeight)), q = 0.9;
      for (let i = 0; i < 12; i++) {
        const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(im.naturalWidth * sc)); c.height = Math.max(1, Math.round(im.naturalHeight * sc));
        const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height);
        const out = c.toDataURL('image/jpeg', q);
        if (out.length <= batas) return res(out);
        if (q > 0.65) q -= 0.08; else sc *= 0.82;
      }
      rej(new Error('besar'));
    };
    im.onerror = () => { URL.revokeObjectURL(url); rej(new Error('gambar')); };
    im.src = url;
  });
}
function bukaEd(html) { $('edDlg').innerHTML = html; $('edOv').classList.add('on'); const f = $('edDlg').querySelector('input'); if (f && !('ontouchstart' in window)) f.focus(); }
function tutupEd() { $('edOv').classList.remove('on'); ed = null; edFoto = undefined; if (view === 'atur' && A) renderAtur(); }
function edMenu(k) {
  const m = k ? A.menu.find(x => x.k === k) : { k: '', n: '', c: '', h: '', aktif: true, ol: true, s: '', mn: '', p1: '', i1: '', p2: '', i2: '', b: '', d: '', f: '' };
  if (!m) return;
  ed = { t: 'menu', m, stok: m.s !== '' }; edFoto = undefined;
  const tg = (id, on, label, help) => `<div class="toggle"><span>${label}${help ? `<br><small class="note">${help}</small>` : ''}</span><button data-metog="${id}" aria-pressed="${on}">${on ? 'Ya' : 'Tidak'}</button></div>`;
  bukaEd(`<h2 id="edJudul">${k ? 'Ubah menu' : 'Tambah menu'}</h2>
    <div class="fotoed"><span id="meFoto">${thumb(m.f, m.n || '+', 'big')}</span><div><label class="btnlike">${m.f ? 'Ganti foto' : 'Tambah foto'}<input type="file" accept="image/*" id="meFile" hidden></label><button class="ghost sm" id="meFotoHapus"${m.f ? '' : ' hidden'}>Hapus foto</button><small class="note" style="display:block">Foto tampil di halaman pesan online.</small></div></div>
    <label class="fld"><span>Nama menu</span><input id="meN" maxlength="40" value="${esc(m.n)}" placeholder="contoh: Bakso urat"></label>
    <label class="fld"><span>Harga</span><input id="meH" inputmode="numeric" value="${m.h === '' ? '' : Number(m.h).toLocaleString('id-ID')}" placeholder="contoh: 15.000"></label>
    <label class="fld"><span>Kategori</span><input id="meC" list="meKat" maxlength="24" value="${esc(m.c)}" placeholder="contoh: Makanan"><datalist id="meKat">${A.kategori.map(c => `<option value="${esc(c)}">`).join('')}</datalist></label>
    ${tg('aktif', m.aktif, 'Dijual di kasir')}${tg('ol', m.ol, 'Tampil di pesan online')}${tg('stok', ed.stok, 'Hitung stok', 'Stok berkurang otomatis setiap terjual.')}
    <div class="duo" id="meStok"${ed.stok ? '' : ' hidden'}><label class="fld"><span>Stok sekarang</span><input id="meS" inputmode="numeric" value="${esc(String(m.s))}"></label><label class="fld"><span>Beri tahu saat sisa</span><input id="meMn" inputmode="numeric" value="${esc(String(m.mn))}"></label></div>
    <details class="ac2"${m.p1 ? ' open' : ''}><summary>Pilihan (level, ukuran, rasa)</summary>
      <label class="fld"><span>Nama pilihan 1</span><input id="meP1" maxlength="30" value="${esc(m.p1)}" placeholder="contoh: Ukuran"></label>
      <label class="fld"><span>Isi pilihan 1</span><input id="meI1" value="${esc(m.i1)}" placeholder="contoh: Biasa, Jumbo +5000"><small class="note">Pisahkan dengan koma. Tulis +harga bila pilihan itu menambah harga.</small></label>
      <label class="fld"><span>Nama pilihan 2</span><input id="meP2" maxlength="30" value="${esc(m.p2)}" placeholder="contoh: Level pedas"></label>
      <label class="fld"><span>Isi pilihan 2</span><input id="meI2" value="${esc(m.i2)}" placeholder="contoh: 0, 1, 2, 3"></label></details>
    <details class="ac2"${m.b || m.d ? ' open' : ''}><summary>Barcode & keterangan</summary>
      <label class="fld"><span>Barcode</span><input id="meB" inputmode="numeric" maxlength="30" value="${esc(m.b)}"><small class="note">Untuk scanner atau scan kamera di aplikasi kasir.</small></label>
      <label class="fld"><span>Keterangan di pesan online</span><textarea id="meD" rows="2" maxlength="200">${esc(m.d)}</textarea></label></details>
    <p class="warn" id="meMsg"></p>
    <div class="edacts"><button class="primary" id="meSimpan">Simpan</button><button id="edBatal">Batal</button>${k ? '<button class="ghost danger" id="meHapus">Hapus menu</button>' : ''}</div>`);
}
async function simpanMenu() {
  const v = id => $(id).value, m = { k: ed.m.k, n: v('meN').trim(), h: v('meH').replace(/\D/g, ''), c: v('meC').trim(), p1: v('meP1'), i1: v('meI1'), p2: v('meP2'), i2: v('meI2'), b: v('meB'), d: v('meD'),
    aktif: document.querySelector('[data-metog=aktif]').getAttribute('aria-pressed') === 'true', ol: document.querySelector('[data-metog=ol]').getAttribute('aria-pressed') === 'true',
    s: ed.stok ? (v('meS').trim() || '0') : '', mn: ed.stok ? v('meMn') : '' };
  if (!m.n) { $('meMsg').textContent = 'Nama menu wajib diisi.'; return; }
  if (m.h === '') { $('meMsg').textContent = 'Harga wajib diisi.'; return; }
  $('meSimpan').disabled = true; $('meMsg').className = 'warn'; $('meMsg').textContent = 'Menyimpan…';
  try {
    const b = { act: 'menu', m }; if (edFoto !== undefined) b.foto = edFoto;
    const j = await post(b); A = j.d;
    if (edFoto) { const f = (A.menu.find(x => x.k === j.k) || {}).f; if (f) IMG[f] = edFoto; }
    tutupEd(); toastO(m.n + ' tersimpan.');
  } catch (e) { if (!gagal(e)) { $('meMsg').textContent = salah(e); $('meSimpan').disabled = false; } }
}
function edKasir(n) {
  const k = n ? A.kasir.find(x => x.n === n) : { n: '', aktif: true, mgr: false };
  if (!k) return;
  ed = { t: 'kasir', k, mgr: k.mgr, aktif: k.aktif };
  bukaEd(`<h2 id="edJudul">${n ? 'Ubah kasir' : 'Tambah kasir'}</h2>
    <label class="fld"><span>Nama</span><input id="keN" maxlength="20" value="${esc(k.n)}" placeholder="contoh: Dina"></label>
    <label class="fld"><span>${n ? 'PIN baru' : 'PIN (4-8 angka)'}</span><input id="keP" type="password" inputmode="numeric" autocomplete="off" maxlength="8" placeholder="${n ? 'Kosongkan bila tidak diganti' : 'contoh: 2468'}"><small class="note">Dipakai untuk masuk aplikasi kasir. Jangan sama dengan PIN orang lain.</small></label>
    <p class="lbl">Peran</p><div class="seg two" id="keR"><button aria-pressed="${!k.mgr}" data-kr="0">Kasir</button><button aria-pressed="${k.mgr}" data-kr="1">Manager</button></div>
    <small class="note">Manager bisa menyetujui diskon & uang keluar, membatalkan pesanan, dan membuka aplikasi Owner untuk memantau & mengubah menu.</small>
    <div class="toggle"><span>Aktif<br><small class="note">Nonaktif = tidak bisa masuk, riwayatnya tetap tersimpan.</small></span><button data-ketog="1" aria-pressed="${k.aktif}">${k.aktif ? 'Ya' : 'Tidak'}</button></div>
    <p class="warn" id="keMsg"></p>
    <div class="edacts"><button class="primary" id="keSimpan">Simpan</button><button id="edBatal">Batal</button>${n ? '<button class="ghost danger" id="keHapus">Hapus kasir</button>' : ''}</div>`);
}
async function simpanKasir() {
  const nama = $('keN').value.trim(), pin = $('keP').value.trim();
  if (!nama) { $('keMsg').textContent = 'Nama wajib diisi.'; return; }
  if (!ed.k.n && !pin) { $('keMsg').textContent = 'PIN wajib diisi untuk kasir baru.'; return; }
  if (pin && !/^\d{4,8}$/.test(pin)) { $('keMsg').textContent = SALAH.pinformat; return; }
  $('keSimpan').disabled = true; $('keMsg').textContent = 'Menyimpan…';
  try { A = (await post({ act: 'kasir', lama: ed.k.n, n: nama, pin, mgr: ed.mgr, aktif: ed.aktif })).d; tutupEd(); toastO(nama + ' tersimpan.'); }
  catch (e) { if (!gagal(e)) { $('keMsg').textContent = salah(e); $('keSimpan').disabled = false; } }
}
async function hapus(jenis, id, btn, msgId) {
  if (btn.dataset.arm !== '1') { btn.dataset.arm = '1'; btn.textContent = 'Ketuk sekali lagi untuk menghapus'; return; }
  btn.disabled = true;
  try { A = (await post(jenis === 'menu' ? { act: 'menuhapus', k: id } : { act: 'kasirhapus', n: id })).d; tutupEd(); toastO('Dihapus.'); }
  catch (e) { if (!gagal(e)) { $(msgId).textContent = salah(e); btn.disabled = false; } }
}
let qrLib = null;
function muatQR() { return qrLib || (qrLib = new Promise((res, rej) => { if (window.qrcode) return res(); const s = document.createElement('script'); s.src = 'vendor/qrcode.js'; s.onload = res; s.onerror = rej; document.head.appendChild(s); })); }
async function pasangKasir() {
  const link = A.linkKasir;
  if (!link) { bukaEd('<h2 id="edJudul">Pasang aplikasi kasir</h2><p>Link Kasir belum ada. Selesaikan pemasangan di Google Sheet (tombol Mulai) dulu.</p><div class="edacts"><button id="edBatal">Tutup</button></div>'); return; }
  try { await muatQR(); } catch (e) {}
  let svg = ''; try { const q = qrcode(0, 'M'); q.addData(link); q.make(); svg = q.createSvgTag({ cellSize: 4, margin: 2, scalable: true }); } catch (e) {}
  bukaEd(`<h2 id="edJudul">Pasang aplikasi kasir</h2>
    <ol class="langkah"><li>Buka kamera di HP/tablet kasir, arahkan ke QR ini.</li><li>Ketuk link yang muncul. Aplikasi kasir terbuka.</li><li>Pilih <b>Tambahkan ke layar utama</b> supaya ada ikonnya.</li></ol>
    <div class="qrbox">${svg || '<p class="note">QR gagal dibuat. Pakai tombol kirim di bawah.</p>'}</div>
    <a class="btn" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent('Link aplikasi kasir ' + (O.cfg.toko || '') + ': ' + link)}">Kirim link lewat WhatsApp</a>
    <button class="wide" id="salinKasir">Salin link</button>
    <p class="note">Link ini berisi kunci toko. Kirim hanya ke HP/tablet kasir toko Anda.</p>
    <div class="edacts"><button id="edBatal">Tutup</button></div>`);
  window.__linkKasir = link;
}
async function gantiPinOwner() {
  const msg = document.querySelector('[data-msg="pin"]'), lama = $('poLama').value.trim(), baru = $('poBaru').value.trim();
  msg.className = 'warn';
  if (!/^\d{4,8}$/.test(baru)) { msg.textContent = SALAH.pinformat; return; }
  if (baru !== $('poUlang').value.trim()) { msg.textContent = 'PIN baru dan ulangannya belum sama.'; return; }
  msg.textContent = 'Menyimpan…';
  try { await post({ act: 'pinowner', lama, baru }); ['poLama', 'poBaru', 'poUlang'].forEach(i => { $(i).value = ''; }); msg.className = 'warn good'; msg.textContent = 'PIN owner diganti. Pakai PIN baru saat masuk berikutnya.'; }
  catch (e) { if (!gagal(e)) msg.textContent = salah(e); }
}
async function unggahQris(file) {
  const msg = document.querySelector('[data-msg="qris"]'); msg.className = 'warn'; msg.textContent = 'Mengunggah…';
  try { const foto = file ? await kecilkan(file, 1000, 130000) : ''; A = (await post({ act: 'qris', foto })).d; if (foto) IMG[A.qris] = foto; renderAtur(); toastO(foto ? 'Gambar QRIS tersimpan.' : 'Gambar QRIS dihapus.'); }
  catch (e) { if (!gagal(e)) msg.textContent = salah(e); }
}
function toastO(t) {
  let el = $('toastO'); if (!el) { el = document.createElement('div'); el.id = 'toastO'; el.className = 'toast toasto'; el.setAttribute('role', 'status'); document.body.appendChild(el); }
  el.textContent = t; el.classList.add('on'); clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove('on'), 2600);
}
function aturClick(b, d) {
  if (d.medit !== undefined) { edMenu(d.medit); return true; }
  if (d.kedit !== undefined) { edKasir(d.kedit); return true; }
  if (d.tog) { const on = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', on); b.textContent = on ? 'Ya' : 'Tidak'; return true; }
  if (d.val && b.parentNode.dataset.segset) { b.parentNode.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); return true; }
  if (d.simpan) { simpanSec(d.simpan); return true; }
  if (d.metog) {
    const on = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', on); b.textContent = on ? 'Ya' : 'Tidak';
    if (d.metog === 'stok') { ed.stok = on; $('meStok').hidden = !on; }
    return true;
  }
  if (d.kr !== undefined) { ed.mgr = d.kr === '1'; b.parentNode.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); return true; }
  if (d.ketog) { ed.aktif = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', ed.aktif); b.textContent = ed.aktif ? 'Ya' : 'Tidak'; return true; }
  const id = b.id;
  if (id === 'edBatal') { tutupEd(); return true; }
  if (id === 'meSimpan') { simpanMenu(); return true; }
  if (id === 'meHapus') { hapus('menu', ed.m.k, b, 'meMsg'); return true; }
  if (id === 'meFotoHapus') { edFoto = ''; $('meFoto').innerHTML = thumb('', $('meN').value || '+', 'big'); b.hidden = true; return true; }
  if (id === 'keSimpan') { simpanKasir(); return true; }
  if (id === 'keHapus') { hapus('kasir', ed.k.n, b, 'keMsg'); return true; }
  if (id === 'pasangKasir') { pasangKasir(); return true; }
  if (id === 'salinKasir') { navigator.clipboard && navigator.clipboard.writeText(window.__linkKasir).then(() => { b.textContent = 'Tersalin'; }, () => { b.textContent = 'Gagal menyalin'; }); return true; }
  if (id === 'poGo') { gantiPinOwner(); return true; }
  if (id === 'qrisHapus') { unggahQris(null); return true; }
  if (id === 'pbCek') {
    b.disabled = true; b.textContent = 'Memeriksa…';
    post({ act: 'pemb' }).then(j => {
      A.pemb = j.pemb; openSec.add('pemb'); renderAtur();
      const m = document.querySelector('[data-msg="pbcek"]'); if (m && !j.pemb.err) { m.className = 'warn good'; m.textContent = j.pemb.unduh > j.pemb.rev ? 'Rilis ' + j.pemb.unduh + ' terpasang. Tidak perlu melakukan apa pun.' : 'Sudah versi terbaru.'; }
    }).catch(e => { if (!gagal(e)) { b.disabled = false; b.textContent = 'Periksa pembaruan sekarang'; document.querySelector('[data-msg="pbcek"]').textContent = salah(e); } });
    return true;
  }
  if (id === 'contohHapus') {
    if (!contohArm) { contohArm = true; b.textContent = 'Ketuk sekali lagi untuk menghapus'; return true; }
    b.disabled = true; post({ act: 'contohhapus' }).then(j => { A = j.d; contohArm = false; renderAtur(); toastO('Data contoh dihapus.'); }).catch(e => { if (!gagal(e)) { b.disabled = false; document.querySelector('[data-msg="contoh"]').textContent = salah(e); } });
    return true;
  }
  return false;
}
document.addEventListener('toggle', e => { const s = e.target.closest && e.target.closest('details.ac'); if (s && s.dataset.sec) { if (s.open) openSec.add(s.dataset.sec); else openSec.delete(s.dataset.sec); } }, true);
document.addEventListener('input', e => {
  if (e.target.id === 'mCari') { const pos = e.target.selectionStart; renderAtur(); const c = $('mCari'); c.focus(); try { c.setSelectionRange(pos, pos); } catch (x) {} }
  if (e.target.id === 'meH') { const n = e.target.value.replace(/\D/g, ''); e.target.value = n ? Number(n).toLocaleString('id-ID') : ''; }
});
document.addEventListener('change', async e => {
  if (e.target.id === 'meFile' && e.target.files[0]) {
    $('meMsg').textContent = 'Memproses foto…';
    try { edFoto = await kecilkan(e.target.files[0], 480, 60000); $('meFoto').innerHTML = `<span class="mph big"><img src="${edFoto}" alt=""></span>`; $('meFotoHapus').hidden = false; $('meMsg').textContent = ''; }
    catch (x) { $('meMsg').textContent = salah(x); }
  }
  if (e.target.id === 'qrisFile' && e.target.files[0]) unggahQris(e.target.files[0]);
});
$('edOv').addEventListener('click', e => { if (e.target === $('edOv')) tutupEd(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && $('edOv').classList.contains('on')) tutupEd(); });
async function simpanLisensi() {
  const kode = $('licKode').value.trim(); if (!kode) { $('licWarn').textContent = 'Tempel kode lisensi dulu.'; return; }
  $('licSimpan').disabled = true; $('licWarn').textContent = 'Menyimpan…';
  try { const j = await post({ act: 'atur', vals: { 'Kode lisensi': kode } }); O.cfg = j.cfg; save(); $('licWarn').textContent = ''; $('licKode').value = ''; await checkLic(); if (lic && !lic.ok) $('licWarn').textContent = lic.msg; }
  catch (e) { if (!gagal(e)) $('licWarn').textContent = salah(e); }
  finally { $('licSimpan').disabled = false; }
}

/* ---------------- kejadian ---------------- */
document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
  if (aturClick(b, d)) return;
  if (d.v) show(d.v);
  else if (d.rg) { dRange = d.rg; document.querySelectorAll('#rangeSeg button').forEach(x => x.setAttribute('aria-pressed', x === b)); $('pUpd').textContent = 'Memuat…'; busy = false; loadDash(); }
  else if (d.of !== undefined) { onlAll = d.of === '1'; document.querySelectorAll('#onlSeg button').forEach(x => x.setAttribute('aria-pressed', x === b)); loadOnl(); }
  else if (d.kick) kick(d.kick, d.kn);
  else if (b.id === 'kbLoad') loadKbOwner();
  else if (d.okb) { b.hidden = true; document.querySelector(`[data-okbf="${CSS.escape(d.okb)}"]`).hidden = false; }
  else if (d.okbm) b.parentNode.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
  else if (d.okby) lunasOwner(d.okby);
  else if (b.id === 'qrGo') bukaQR(true);
  else if (b.id === 'qrToko') bukaQR(false);
  else if (d.ob) onlSet(d.ob, 'Dibayar', { m: d.om });
  else if (d.os) { if (d.pin) { document.querySelector(`[data-opin="${CSS.escape(d.on)}"]`).hidden = false; return; } onlSet(d.on, d.os); }
  else if (d.oy) onlSet(d.oy, 'Batal', { pin: document.querySelector(`[data-opin="${CSS.escape(d.oy)}"] input`).value });
  else if (d.ns && O.cfg.r === 'owner') {
    const val = b.getAttribute('aria-pressed') !== 'true';
    post({ act: 'notifset', key: d.ns, val }).then(j => { O.cfg = j.cfg; save(); renderNotif(); }).catch(gagal);
  }
});
$('wGo').addEventListener('click', () => {
  const c = RK.readLink($('wLink').value, 'o');
  if (!c || !c.o) { $('wWarn').textContent = RK.readLink($('wLink').value, 's') ? 'Ini Link Kasir. Pakai Link Owner dari menu Readyku > Link Owner.' : 'Link tidak dikenali.'; return; }
  O = { conn: { u: c.u, o: c.o }, t: null, dev: O.dev, cfg: null, notifOn: false }; save(); route();
});
async function login() {
  $('lgGo').disabled = true; $('lgWarn').textContent = 'Memeriksa…';
  if (!O.dev) O.dev = { code: RK.devCode(), name: '' };
  O.dev.name = $('lgDev').value.trim() || 'HP Owner';
  try {
    const j = await RK.post(O.conn.u, { o: O.conn.o, act: 'masuk', pin: $('lgPin').value, dev: O.dev });
    O.t = j.t; O.cfg = j.cfg; save(); $('lgWarn').textContent = ''; view = 'pantau'; await checkLic();
  } catch (e) {
    $('lgWarn').textContent = e.message === 'pin' ? 'PIN salah' + (e.data && e.data.sisa ? ' (sisa ' + e.data.sisa + ' kali).' : '.') : e.message === 'terkunci' ? 'Terlalu banyak PIN salah. Coba lagi 15 menit lagi.' : e.message === 'kunci' ? 'Link Owner tidak berlaku. Ambil link baru dari Google Sheet.' : 'Gagal tersambung. Pastikan ada internet.';
  } finally { $('lgGo').disabled = false; $('lgPin').value = ''; }
}
$('lgGo').addEventListener('click', login);
$('lgPin').addEventListener('keydown', e => { if (e.key === 'Enter') login(); });
$('nOn').addEventListener('click', notifOn);
$('licRetry').addEventListener('click', refreshCfg);
$('licSimpan').addEventListener('click', simpanLisensi);
$('stat').addEventListener('click', loadDash);
$('logout').addEventListener('click', async () => {
  try { await post({ act: 'keluar', sub: await RK.currentSub() }); } catch (e) {}
  await RK.pushConn('owner', null);
  O.t = null; O.cfg = null; O.notifOn = false; save(); route();
});
window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); installEv = e; if (view === 'notif') renderNotif(); });
$('installBtn').addEventListener('click', async () => { if (!installEv) return; installEv.prompt(); await installEv.userChoice; installEv = null; renderNotif(); });
document.addEventListener('visibilitychange', () => { if (!document.hidden && O.t) { loadDash(); if (view === 'online') loadOnl(); } });
if (navigator.serviceWorker) navigator.serviceWorker.addEventListener('message', e => { if (e.data && e.data.rk === 'notif') { loadDash(); show(e.data.j === 'online' && O.cfg && O.cfg.onl ? 'online' : view); } });

/* ---------------- mulai ---------------- */
function handleHash() {
  const c = RK.readLink(location.hash, 'o');
  if (location.hash === '#onl') { view = 'online'; history.replaceState(null, '', location.pathname); return; }
  if (!c || !c.o) return;
  if (!O.conn || O.conn.u !== c.u || O.conn.o !== c.o) O = { conn: { u: c.u, o: c.o }, t: null, dev: O.dev, cfg: null, notifOn: false };
  history.replaceState(null, '', location.pathname); save();
}
handleHash();
window.addEventListener('hashchange', () => { handleHash(); route(); });
RK.sw(() => !document.querySelector('dialog[open]') && !$('edOv').classList.contains('on') && !(document.activeElement && /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)));
route();
if (O.t) { refreshCfg(); }
setInterval(() => { if (O.t && (view === 'pantau' || view === 'kasir')) loadDash(); if (O.t && view === 'online' && !document.hidden) loadOnl(); }, 20000);
window.__owner = { state: () => O, loadDash, atur: () => A };
})();
