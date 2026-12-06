// Backtest: simulasi 36 hari penjualan dari 3 perangkat lewat Code.gs asli,
// lalu jalankan 4 ekspor + dashboard dan cocokkan dengan hitungan independen.
const assert = require('assert'), fs = require('fs');
const { load } = require('./gas-mock');
const env = load({ periode: '11/2026' });
const { ctx, sheets, opts } = env;
const key = String(sheets.Setelan.d.find(r => r[0] === 'Kunci toko')[1]), okey = String(sheets.Setelan.d.find(r => r[0] === 'Kunci owner')[1]);
let tok;
const post = b => JSON.parse(ctx.doPost({ postData: { contents: JSON.stringify(b) } }).text);
const get = p => JSON.parse(ctx.doGet({ parameter: p }).text);
const sha = s => require('crypto').createHash('sha256').update(s).digest('hex');
let ok = 0; const t = (n, f) => { f(); ok++; console.log('  lulus:', n); };

// PRNG tetap supaya hasil bisa diulang
let seed = 20261129; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const pick = a => a[Math.floor(rnd() * a.length)];

const MENU = sheets.Menu.d.slice(1).map(r => ({ k: r[0], n: r[2], h: r[3], opt: r[6] }));
const RESEP = [['AYG', 'AYAM-01', 'Ayam potong', 1, 'Pcs'], ['AYG', 'BERAS-01', 'Beras', 0.15, 'Kg'], ['AYG', 'CABAI-01', 'Cabai rawit', 0.02, 'Kg'],
  ['NSG', 'BERAS-01', 'Beras', 0.2, 'Kg'], ['NSG', 'TELUR-01', 'Telur', 1, 'Pcs'], ['SOT', 'AYAM-01', 'Ayam potong', 0.5, 'Pcs'], ['SOT', 'BERAS-01', 'Beras', 0.15, 'Kg'],
  ['TLR', 'TELUR-01', 'Telur', 1, 'Pcs'], ['NSP', 'BERAS-01', 'Beras', 0.15, 'Kg']];
sheets['Resep Stok'].getRange(2, 1, RESEP.length, 5).setValues(RESEP);
const resepMap = {}; RESEP.forEach(r => (resepMap[r[0]] = resepMap[r[0]] || []).push({ sku: r[1], q: r[3] }));

const DEVS = [{ dev: 'Kasir Depan', kasir: 'Dina', c: 'KD' }, { dev: 'Tablet Dapur', kasir: 'Rudi', c: 'TD' }, { dev: 'HP Owner', kasir: 'Owner', c: 'HO' }];
const pad = n => String(n).padStart(2, '0');
const days = []; for (let i = 0; i < 36; i++) { const d = new Date(2026, 9, 25 + i); days.push(d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate())); }

const all = [], voids = new Set(), shifts = [];
days.forEach(tgl => DEVS.forEach(D => {
  let seq = 0; const n = 6 + Math.floor(rnd() * 18), mine = [];
  for (let i = 0; i < n; i++) {
    const items = []; const lines = 1 + Math.floor(rnd() * 4);
    for (let j = 0; j < lines; j++) {
      const m = pick(MENU); let add = 0, lbl = [];
      if (m.opt) { const o = pick(String(m.opt).split(',').map(s => s.trim())); lbl = [o.replace(/\s*\+\d+$/, '')]; const x = o.match(/\+(\d+)$/); if (x) add = +x[1]; }
      items.push({ k: m.k, n: m.n, h: m.h, add, lbl, note: '', q: 1 + Math.floor(rnd() * 3) });
    }
    const total = items.reduce((s, c) => s + (c.h + c.add) * c.q, 0), m = pick(['TUNAI', 'TUNAI', 'TUNAI', 'QRIS', 'QRIS', 'TRANSFER']);
    const id = D.c + tgl.replace(/-/g, '') + '-' + pad(++seq), jam = pad(7 + Math.floor(rnd() * 14)) + ':' + pad(Math.floor(rnd() * 60));
    const tr = { id, tgl, jam, dev: D.dev, kasir: D.kasir, ot: pick(['Makan di sini', 'Bungkus']), cust: '', m, total, bayar: m === 'TUNAI' ? Math.ceil(total / 10000) * 10000 : total, st: 'OK', items };
    all.push(tr); mine.push(tr);
    if (rnd() < 0.05) voids.add(id);
  }
  const okT = mine.filter(x => !voids.has(x.id)), s = k => okT.filter(x => x.m === k).reduce((a, x) => a + x.total, 0);
  const laci = 200000 + s('TUNAI') + (rnd() < 0.15 ? -5000 : 0);
  shifts.push({ id: D.c + '-S' + tgl, dev: D.dev, kasir: D.kasir, buka: tgl.split('-').reverse().join('/') + ' 07:00', tutup: tgl.split('-').reverse().join('/') + ' 21:30', modal: 200000, tunai: s('TUNAI'), qris: s('QRIS'), tf: s('TRANSFER'), laci, n: okT.length });
}));

// kirim seperti aplikasi: batch 40, sebagian dikirim ulang, batal menyusul
const events = [];
all.forEach(x => events.push({ kind: 'trx', eid: x.id, t: x }));
shifts.forEach(s => events.push({ kind: 'shift', eid: s.id, s }));
for (let i = 0; i < events.length; i += 40) {
  const batch = events.slice(i, i + 40), resend = i ? events.slice(i - 5, i) : [];
  const r = post({ k: key, ev: resend.concat(batch) });
  assert.strictEqual(r.ok, true);
}
// batal sekarang lewat PIN owner/manager yang dicek di server
[...voids].forEach((id, i) => assert.strictEqual(post({ k: key, act: 'void', id, pin: i % 2 ? '1234' : '5555', dev: { code: 'BT' + (i % 3), name: 'Uji' } }).ok, true));

// ---------- hitungan independen (bulan November) ----------
const inNov = x => x.tgl >= '2026-11-01' && x.tgl <= '2026-11-30';
const nov = all.filter(inNov), novOk = nov.filter(x => !voids.has(x.id));
const E = { omzet: 0, n: novOk.length, metode: { TUNAI: 0, QRIS: 0, TRANSFER: 0, KASBON: 0 }, qty: {}, sub: {}, stok: {}, lines: 0, kasHari: {} };
novOk.forEach(x => {
  E.omzet += x.total; E.metode[x.m] += x.total;
  E.kasHari[x.tgl + '|' + x.m] = (E.kasHari[x.tgl + '|' + x.m] || 0) + x.total;
  x.items.forEach(c => {
    E.lines++; E.qty[c.n] = (E.qty[c.n] || 0) + c.q; E.sub[c.n] = (E.sub[c.n] || 0) + (c.h + c.add) * c.q;
    (resepMap[c.k] || [{ sku: c.k, q: 1 }]).forEach(b => { E.stok[b.sku] = (E.stok[b.sku] || 0) + b.q * c.q; });
  });
});
console.log(`  data: ${all.length} pesanan (${nov.length} di November, ${voids.size} batal), ${shifts.length} tutup shift`);

const rowsOf = n => sheets[n].d.slice(4).filter(r => r.some(x => x !== '' && x != null));
const ymd = d => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
const r2 = x => Math.round(x * 10000) / 10000;

t('parsePeriode_: bulan, rentang, kosong, salah', () => {
  const p = ctx.parsePeriode_('11/2026'); assert.strictEqual(ymd(p.a), '2026-11-01'); assert.strictEqual(ymd(p.b), '2026-12-01');
  const q = ctx.parsePeriode_('01/11/2026 - 15/11/2026'); assert.strictEqual(ymd(q.a), '2026-11-01'); assert.strictEqual(ymd(q.b), '2026-11-16');
  const e = ctx.parsePeriode_('', new Date(2026, 11, 9)); assert.strictEqual(ymd(e.a), '2026-12-01');
  assert.strictEqual(ctx.parsePeriode_('november'), null); assert.strictEqual(ctx.parsePeriode_('15/11/2026-01/11/2026'), null);
});

// November masih berjalan (hari ini 29 Nov) -> terjual/bulan disetarakan dari hari yang sudah lewat
const now = new Date(), BULAN = (now.getFullYear() === 2026 && now.getMonth() === 10) ? now.getDate() / 30.4375 : 1;
let stokRows, kasRows, profRows, hppRows;
t('Ekspor Stok: bahan baku mengikuti Resep Stok, total cocok', () => {
  ctx.eksporStok(); stokRows = rowsOf('Ekspor Stok');
  const tot = {}; stokRows.forEach(r => { const sku = r[2].split(' | ')[0]; tot[sku] = r2((tot[sku] || 0) + r[3]); assert.strictEqual(r[1], 'Keluar / Out'); assert(inNov({ tgl: ymd(r[0]) })); });
  Object.keys(E.stok).forEach(s => assert.strictEqual(tot[s], r2(E.stok[s]), s));
  assert.strictEqual(Object.keys(tot).length, Object.keys(E.stok).length);
  assert(!tot.AYG && tot['AYAM-01'] > 0);
});
t('Ekspor Buku Kas: per hari per cara bayar, total = omzet', () => {
  ctx.eksporKas(); kasRows = rowsOf('Ekspor Buku Kas');
  assert.strictEqual(kasRows.reduce((a, r) => a + r[4], 0), E.omzet);
  assert.strictEqual(kasRows.length, Object.keys(E.kasHari).length);
  const AK = { 'Kas Tunai': 'TUNAI', 'QRIS / E-wallet': 'QRIS', 'Bank 1': 'TRANSFER' };
  kasRows.forEach(r => { assert.strictEqual(r[4], E.kasHari[ymd(r[0]) + '|' + AK[r[1]]]); assert.strictEqual(r[2], 'Penjualan Produk'); assert.strictEqual(r[6], 'Offline / Toko'); });
  assert.deepStrictEqual([...new Set(kasRows.map(r => r[1]))].sort(), ['Bank 1', 'Kas Tunai', 'QRIS / E-wallet']);
});
t('Ekspor Profit: satu baris per menu per hari, omzet & qty cocok', () => {
  ctx.eksporProfit(); profRows = rowsOf('Ekspor Profit');
  const g = new Set(); novOk.forEach(x => x.items.forEach(c => g.add(x.tgl + '|' + c.k + '|' + (c.h + c.add))));
  assert.strictEqual(profRows.length, g.size); assert(profRows.length < 600, 'muat bertahun-tahun di 5.000 baris');
  assert.strictEqual(profRows.reduce((a, r) => a + r[4] * r[5], 0), E.omzet);
  const q = {}; profRows.forEach(r => (q[r[3]] = (q[r[3]] || 0) + r[4]));
  MENU.forEach(m => assert.strictEqual(q[m.k] || 0, E.qty[m.n] || 0, m.k));
  assert(profRows.every(r => r[1] === 'Toko Offline' && r[10] === 'Selesai' && r[2] === 'KSR-' + ymd(r[0]).replace(/-/g, '')));
});
t('Ekspor HPP: ikut urutan nama dari HPP, nama tak terjual ditandai', () => {
  const urut = ['Kerupuk', 'Es Teh', 'Ayam geprek', 'Nasi goreng', 'Mie goreng', 'Soto ayam', 'Es jeruk', 'Kopi susu', 'Telur ceplok', 'Nasi putih', 'Pisang goreng'];
  sheets['Ekspor HPP'] = sheets['Ekspor HPP'] || ctx.SpreadsheetApp.getActiveSpreadsheet().insertSheet('Ekspor HPP');
  sheets['Ekspor HPP'].getRange(5, 1, urut.length, 1).setValues(urut.map(x => [x]));
  ctx.eksporHPP(); hppRows = rowsOf('Ekspor HPP');
  assert.deepStrictEqual(hppRows.map(r => r[0]), urut);
  assert.strictEqual(hppRows[1][3], E.qty['Es teh'], 'huruf besar/kecil tetap cocok');
  hppRows.slice(0, 10).forEach(r => { const n = Object.keys(E.qty).find(k => k.toLowerCase() === r[0].toLowerCase()); assert.strictEqual(r[3], E.qty[n]); assert.strictEqual(r[2], Math.round(E.sub[n] / E.qty[n])); assert.strictEqual(r[1], Math.round(r[3] / BULAN)); });
  assert.strictEqual(hppRows[10][4], 'Tidak ada penjualan');
});
t('Ekspor HPP: bulan kalender yang sudah lewat dihitung 1 bulan penuh', () => {
  opts.periode = '10/2026'; ctx.eksporHPP(); const r = rowsOf('Ekspor HPP').filter(x => x[3] > 0);
  assert(r.length > 0 && r.every(x => x[1] === x[3])); opts.periode = '11/2026'; ctx.eksporHPP();
});
t('Dashboard: hanya lewat aplikasi Owner + PIN', () => {
  assert.strictEqual(get({ o: okey, a: 'dash' }).err, 'masuk');
  assert.strictEqual(post({ o: okey, act: 'masuk', pin: '9999', dev: { code: 'OW', name: 'HP' } }).err, 'pin');
  assert.strictEqual(get({ k: key, a: 'dash' }).d, undefined, 'kunci kasir tidak bisa membuka dashboard');
  tok = post({ o: okey, act: 'masuk', pin: '1234', dev: { code: 'OW', name: 'HP Owner' } }).t; assert.ok(tok);
});
let dash;
t('Dashboard bulan November = hitungan independen', () => {
  const r = get({ o: okey, t: tok, a: 'dash', from: '2026-11-01', to: '2026-11-30' }); assert(r.ok, JSON.stringify(r)); dash = r.d;
  assert.strictEqual(dash.omzet, E.omzet); assert.strictEqual(dash.n, E.n); assert.strictEqual(dash.batal, nov.filter(x => voids.has(x.id)).length);
  assert.deepStrictEqual(dash.metode, E.metode);
  assert.strictEqual(dash.kasir.reduce((a, k) => a + k.omzet, 0), E.omzet); assert.strictEqual(dash.perangkat.length, 3);
  assert.strictEqual(dash.jam.reduce((a, b) => a + b, 0), E.omzet);
  const topQ = Math.max(...Object.values(E.qty)); assert.strictEqual(dash.top[0].qty, topQ);
  assert.strictEqual(dash.shiftN, 29 * 3); assert.strictEqual(dash.shift.length, 20); assert.strictEqual(dash.selisih, shifts.filter(s => s.tutup.slice(3, 10) === '11/2026').reduce((a, s) => a + s.laci - s.modal - s.tunai, 0)); assert(dash.selisih < 0); assert.strictEqual(dash.bulanIni, E.omzet); assert.strictEqual(dash.tren.length, 14);
  assert.strictEqual(dash.tren[13].tgl, '2026-11-30');
});
t('Dashboard satu hari + tren 14 hari menyeberang bulan', () => {
  const d = get({ o: okey, t: tok, a: 'dash', from: '2026-11-03', to: '2026-11-03' }).d;
  const day = all.filter(x => x.tgl === '2026-11-03' && !voids.has(x.id));
  assert.strictEqual(d.omzet, day.reduce((a, x) => a + x.total, 0));
  assert.strictEqual(d.tren[0].tgl, '2026-10-21');
  const okt = all.filter(x => x.tgl === '2026-10-28' && !voids.has(x.id)).reduce((a, x) => a + x.total, 0);
  assert.strictEqual(d.tren.find(x => x.tgl === '2026-10-28').omzet, okt);
  assert.strictEqual(d.bulanIni, all.filter(x => x.tgl >= '2026-11-01' && x.tgl <= '2026-11-03' && !voids.has(x.id)).reduce((a, x) => a + x.total, 0));
  assert.strictEqual(d.shift.length, 3); assert(d.terakhir.length <= 15);
});
t('Pesanan batal tidak masuk ekspor mana pun', () => {
  const v = [...voids].filter(id => inNov({ tgl: id.slice(2, 6) + '-' + id.slice(6, 8) + '-' + id.slice(8, 10) }));
  assert(v.length > 0);
  const vq = {}; nov.filter(x => voids.has(x.id)).forEach(x => x.items.forEach(c => (vq[c.k] = (vq[c.k] || 0) + c.q)));
  assert(Object.keys(vq).length > 0); // qty batal sudah dikecualikan: total qty Profit = qty pesanan OK (diuji di atas)
  assert.strictEqual(kasRows.reduce((a, r) => a + r[4], 0) + nov.filter(x => voids.has(x.id)).reduce((a, x) => a + x.total, 0), nov.reduce((a, x) => a + x.total, 0));
});

const out = { E, stokRows, kasRows, profRows, hppRows, menu: MENU, resep: RESEP, dash: { omzet: dash.omzet, n: dash.n } };
fs.writeFileSync(__dirname + '/backtest-out.json', JSON.stringify(out, function (k, v) { return this[k] instanceof Date ? ymd(this[k]) : v; }));
console.log(`\n${ok} uji backtest lulus. Omzet November Rp${E.omzet.toLocaleString('id-ID')} dari ${E.n} pesanan.`);
