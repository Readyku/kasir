/* Readyku Owner v1.4 - pantau penjualan, pesanan online, kasbon, kasir aktif, notifikasi - readyku.id */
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
}
function route() {
  const main = !!(O.conn && O.t && O.cfg);
  $('tabs').hidden = !main || (lic && !lic.ok);
  $('toko').textContent = O.cfg ? O.cfg.toko : (O.conn ? 'Toko' : 'Belum tersambung');
  $('who').hidden = !main; $('who').textContent = O.cfg ? (O.cfg.r === 'owner' ? 'Owner' : 'Manager: ' + O.cfg.n) : '';
  if (!O.conn) return show('welcome');
  if (!O.t || !O.cfg) return show('login');
  if (lic && !lic.ok) { $('licMsg').textContent = lic.msg; return show('lic'); }
  $('tabOnl').hidden = !O.cfg.onl;
  show(['pantau', 'online', 'kasir', 'notif'].includes(view) ? view : 'pantau');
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
  if (!link) { $('qrMsg').textContent = 'Link Pesan Online belum ada. Di Google Sheet: Pesan online = Ya, lalu menu Readyku > Link Pesan Online.'; return; }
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
  $('nSet').innerHTML = Object.keys(NAMA).filter(k => O.cfg.notif[k] !== undefined).map(k => `<div class="toggle"><span>${NAMA[k]}${k === 'ringkasan' && O.cfg.jamRingkas !== undefined ? ' (jam ' + String(O.cfg.jamRingkas).padStart(2, '0') + '.00, atur di Setelan)' : ''}</span><button data-ns="${k}" aria-pressed="${!!O.cfg.notif[k]}" ${owner ? '' : 'disabled'}>${O.cfg.notif[k] ? 'Ya' : 'Tidak'}</button></div>`).join('');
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

/* ---------------- kejadian ---------------- */
document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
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
RK.sw();
route();
if (O.t) { refreshCfg(); }
setInterval(() => { if (O.t && (view === 'pantau' || view === 'kasir')) loadDash(); if (O.t && view === 'online' && !document.hidden) loadOnl(); }, 20000);
window.__owner = { state: () => O, loadDash };
})();
