const assert = require('assert');
const { load } = require('./gas-mock');
const env = load(), { ctx, sheets, opts } = env;
const S = n => String(sheets.Setelan.d.find(r => r[0] === n)[1]);
const setS = (n, v) => { sheets.Setelan.d.find(r => r[0] === n)[1] = v; };
const key = S('Kunci toko'), okey = S('Kunci owner'), pkey = S('Kunci pesan');
const post = b => JSON.parse(ctx.doPost({ postData: { contents: JSON.stringify(b) } }).text);
const get = p => JSON.parse(ctx.doGet({ parameter: p }).text);
let ok = 0; const t = (n, f) => { f(); ok++; console.log('  lulus:', n); };
const dev = { code: 'TAB', name: 'Tablet' }, dev2 = { code: 'HPR', name: 'HP Rudi' };
const today = (() => { const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); })();
const trx = (id, total = 23000, st = 'OK', tgl = '2026-11-26') => ({ kind: 'trx', eid: id, t: { id, tgl, jam: '10:00', dev: 'Tablet', kasir: 'Dina', ot: 'Bungkus', cust: '', m: 'TUNAI', total, bayar: 50000, st,
  items: [{ k: 'AYG', n: 'Ayam geprek', h: 18000, add: 0, lbl: ['3'], note: 'pisah', q: 1 }, { k: 'ETH', n: 'Es teh', h: 5000, add: 0, lbl: ['Manis'], note: '', q: 1 }] } });
const row = (sh, id) => sheets[sh].d.find(r => r[0] === id);

t('struktur sheet dibuat, termasuk sheet baru', () => ['Setelan', 'Menu', 'Kasir', 'Transaksi', 'Item', 'Shift', 'Ringkasan', 'Sesi', 'Pesanan Online', 'Log', 'Notifikasi', 'Langganan Notif'].forEach(n => assert(sheets[n], n)));
t('tiga kunci berbeda, masing-masing 20 karakter', () => { assert([key, okey, pkey].every(k => k.length === 20)); assert.strictEqual(new Set([key, okey, pkey]).size, 3); });
t('kunci salah ditolak (GET & POST)', () => { assert.strictEqual(get({ k: 'x' }).ok, false); assert.strictEqual(post({ k: 'x', ev: [] }).err, 'kunci'); assert.strictEqual(get({ o: key, t: 'x', a: 'dash' }).err, 'kunci'); });
t('config tanpa PIN owner/manager, berisi menu, stok, lisensi, kunci push', () => {
  const c = get({ k: key }).cfg;
  assert.strictEqual(c.menu.length, 10); assert.strictEqual(c.po, undefined);
  assert.deepStrictEqual(c.menu.find(m => m.k === 'NSG').v[0].o, [['Biasa', 0], ['Spesial', 5000]]);
  assert.strictEqual(c.kasir.length, 3); assert.strictEqual(c.kasir[2].m, 1);
  assert.deepStrictEqual(c.stok, { TLR: 30 }); assert.strictEqual(c.vp.length, 87); assert.strictEqual(c.lic.e, 'pemilik@gmail.com');
  assert(!JSON.stringify(c).includes('1234'));
});
t('kunci kasir tidak bisa membuka Pantau', () => { assert.strictEqual(get({ k: key, a: 'dash' }).cfg !== undefined, true); assert.strictEqual(get({ o: okey, a: 'dash' }).err, 'masuk'); });
t('transaksi + item tersimpan, stok berkurang', () => {
  const r = post({ k: key, dev, ev: [trx('T1-0001')] });
  assert.deepStrictEqual(r.acked, ['T1-0001']);
  assert.strictEqual(sheets.Transaksi.getLastRow(), 2); assert.strictEqual(sheets.Item.getLastRow(), 3);
  assert.strictEqual(sheets.Item.d[1][4], '3'); assert.strictEqual(sheets.Item.d[1][8], 18000);
  assert(sheets.Transaksi.d[1][1] instanceof Date);
});
t('kirim ulang tidak dobel', () => { const r = post({ k: key, dev, ev: [trx('T1-0001'), trx('T1-0001')] }); assert.strictEqual(r.dup, 2); assert.strictEqual(sheets.Transaksi.getLastRow(), 2); });
t('duplikat dalam satu kiriman', () => { post({ k: key, dev, ev: [trx('H2-0001'), trx('H2-0001')] }); assert.strictEqual(sheets.Transaksi.getLastRow(), 3); });
t('event batal lama (tanpa PIN) diabaikan', () => {
  post({ k: key, dev, ev: [{ kind: 'void', eid: 'void:T1-0001', id: 'T1-0001' }] });
  assert.strictEqual(row('Transaksi', 'T1-0001')[10], 'OK');
});
t('batal butuh PIN owner/manager di server; PIN kasir ditolak', () => {
  assert.strictEqual(post({ k: key, act: 'void', id: 'T1-0001', pin: '1111', dev }).err, 'pin');
  const r = post({ k: key, act: 'void', id: 'T1-0001', pin: '5555', dev, kasir: 'Dina' });
  assert.strictEqual(r.ok, true); assert.strictEqual(r.oleh, 'Sari');
  assert.strictEqual(row('Transaksi', 'T1-0001')[10], 'BATAL');
  assert.ok(sheets.Item.d.filter(r => r[0] === 'T1-0001').every(r => r[9] === 'BATAL'));
  assert(sheets.Log.d.some(r => r[1] === 'Batal' && r[2] === 'Sari'));
  assert.strictEqual(post({ k: key, act: 'void', id: 'BELUM-ADA', pin: '1234', dev }).err, 'belum');
});
t('5 kali PIN salah -> terkunci 15 menit, owner dapat notifikasi', () => {
  const d = { code: 'BRT', name: 'Tablet iseng' }; let r;
  for (let i = 0; i < 5; i++) r = post({ k: key, act: 'cek', pin: '000' + i, dev: d, untuk: 'ganti nama' });
  assert.strictEqual(r.err, 'terkunci');
  assert.strictEqual(post({ k: key, act: 'cek', pin: '1234', dev: d }).err, 'terkunci', 'PIN benar pun ditolak selama terkunci');
  assert(sheets.Notifikasi.d.some(r => /dikunci/.test(r[3])));
  assert.strictEqual(post({ k: key, act: 'cek', pin: '1234', dev }).r, 'owner', 'perangkat lain tidak ikut terkunci');
});
t('shift tercatat dengan selisih + notifikasi selisih', () => {
  post({ k: key, dev, ev: [{ kind: 'shift', eid: 'S1', s: { id: 'S1', dev: 'Tablet', kasir: 'Dina', buka: '08:00', tutup: '16:00', modal: 200000, tunai: 23000, qris: 0, tf: 0, laci: 220000, n: 1 } }] });
  assert.strictEqual(sheets.Shift.d[1][10], -3000);
  assert(sheets.Notifikasi.d.some(r => /Selisih laci/.test(r[3])));
});
t('menu nonaktif tidak dikirim, harga berubah -> versi berubah', () => {
  const v1 = get({ k: key }).cfg.ver;
  sheets.Menu.d[1][3] = 20000; sheets.Menu.d[10][4] = 'Tidak';
  const c = get({ k: key }).cfg;
  assert.notStrictEqual(c.ver, v1); assert.strictEqual(c.menu.length, 9); assert.strictEqual(c.menu[0].h, 20000);
  sheets.Menu.d[10][4] = 'Ya';
});

// ---------- sesi kasir ----------
let sesiDina;
t('masuk kasir dicek di server: PIN salah ditolak, benar dapat sesi', () => {
  assert.strictEqual(post({ k: key, act: 'login', nama: 'Dina', pin: '9999', dev }).err, 'pin');
  const r = post({ k: key, act: 'login', nama: 'Dina', pin: '1111', dev }); assert.ok(r.sesi); sesiDina = r.sesi;
  assert.strictEqual(sheets.Sesi.d.filter(r => r[6] === 'Aktif').length, 1);
});
t('satu kasir satu perangkat: masuk di perangkat lain ditolak', () => {
  const r = post({ k: key, act: 'login', nama: 'Dina', pin: '1111', dev: dev2 });
  assert.strictEqual(r.err, 'aktif'); assert.strictEqual(r.di, 'Tablet');
  assert(sheets.Notifikasi.d.some(x => /Masuk ganda/.test(x[3])));
});
t('sesi yang sudah diam > 5 menit boleh digantikan', () => {
  const s = sheets.Sesi.d.find(r => r[0] === sesiDina); const lama = s[5]; s[5] = new Date(Date.now() - 6 * 60000);
  const r = post({ k: key, act: 'login', nama: 'Dina', pin: '1111', dev: dev2 }); assert.ok(r.sesi);
  assert.strictEqual(s[6], 'Selesai'); s[5] = lama;
  post({ k: key, act: 'login', nama: 'Dina', pin: '1111', dev: { code: 'XXX', name: 'tmp' } }); // ditolak (aktif di HP Rudi)
  sheets.Sesi.d.forEach(x => { if (x[6] === 'Aktif') x[6] = 'Selesai'; });
  sesiDina = post({ k: key, act: 'login', nama: 'Dina', pin: '1111', dev }).sesi;
});

// ---------- aplikasi owner ----------
let tok, tokM;
t('aplikasi Owner: masuk dengan PIN owner / manager, PIN kasir ditolak', () => {
  assert.strictEqual(post({ o: okey, act: 'masuk', pin: '1111', dev: { code: 'OWN', name: 'HP Owner' } }).err, 'pin');
  const r = post({ o: okey, act: 'masuk', pin: '1234', dev: { code: 'OWN', name: 'HP Owner' } });
  assert.strictEqual(r.t.length, 40); assert.strictEqual(r.cfg.r, 'owner'); tok = r.t;
  tokM = post({ o: okey, act: 'masuk', pin: '5555', dev: { code: 'MGR', name: 'HP Sari' } }).t;
  assert.ok(tokM);
  assert.strictEqual(post({ k: key, act: 'masuk', pin: '1234' }).t, undefined, 'kunci kasir tidak bisa masuk aplikasi owner');
});
t('Pantau lewat token: omzet, sesi aktif, stok menipis', () => {
  const r = get({ o: okey, t: tok, a: 'dash', from: '2026-11-26', to: '2026-11-26' });
  assert.ok(r.ok); assert.strictEqual(r.d.omzet, 23000); // H2-0001 OK, T1-0001 batal
  assert.strictEqual(r.d.batal, 1); assert.strictEqual(r.d.sesi.length, 1); assert.strictEqual(r.d.sesi[0].kasir, 'Dina');
  assert.strictEqual(get({ o: okey, t: 'f'.repeat(40), a: 'dash' }).err, 'masuk');
});
t('keluarkan paksa: perangkat kasir diberi tahu pada sinkron berikutnya', () => {
  const s = get({ o: okey, t: tokM, a: 'dash' }).d.sesi[0];
  assert.ok(post({ o: okey, t: tokM, act: 'kick', sesi: s.id }).ok);
  const r = post({ k: key, dev, sesi: sesiDina, ev: [] });
  assert.ok(r.kick); assert.match(r.kick.oleh, /Sari/);
  post({ k: key, dev, sesi: sesiDina, ev: [{ kind: 'shift', eid: 'SK1', s: { id: 'SK1', sesi: sesiDina, dev: 'Tablet', kasir: 'Dina', buka: '08:00', tutup: '26/11/2026 12:00', modal: 200000, tunai: 0, qris: 0, tf: 0, laci: null, n: 0 } }] });
  assert.strictEqual(row('Shift', 'SK1')[9], 'Dikeluarkan');
  assert(sheets.Log.d.some(r => r[1] === 'Kasir dikeluarkan'));
});
t('manager yang dihapus dari sheet Kasir otomatis keluar dari aplikasi Owner', () => {
  const m = sheets.Kasir.d.find(r => r[0] === 'Sari'); m[2] = 'Tidak';
  assert.strictEqual(get({ o: okey, t: tokM, a: 'dash' }).err, 'masuk'); m[2] = 'Ya';
});
t('hanya owner yang bisa mengubah pengaturan notifikasi', () => {
  tokM = post({ o: okey, act: 'masuk', pin: '5555', dev: { code: 'MGR', name: 'HP Sari' } }).t;
  assert.strictEqual(post({ o: okey, t: tokM, act: 'notifset', key: 'pesanan', val: false }).err, 'hak');
  assert.strictEqual(post({ o: okey, t: tok, act: 'notifset', key: 'pesanan', val: false }).cfg.notif.pesanan, false);
  post({ o: okey, t: tok, act: 'notifset', key: 'pesanan', val: true });
});

// ---------- notifikasi push ----------
t('langganan push + colekan VAPID terkirim ke owner saat pesanan masuk', () => {
  post({ o: okey, t: tok, act: 'sub', sub: { endpoint: 'https://fcm.googleapis.com/fcm/send/abc' }, dev: { name: 'HP Owner' } });
  post({ k: key, act: 'sub', sub: { endpoint: 'https://updates.push.services.mozilla.com/wpush/v2/xyz' }, dev });
  opts.fetched.length = 0;
  post({ k: key, dev, ev: [trx('P1-0001', 23000, 'OK', today)] });
  assert.strictEqual(opts.fetched.length, 1, 'hanya owner untuk pesanan masuk');
  const f = opts.fetched[0]; assert.match(f.headers.Authorization, /^vapid t=[\w-]+\.[\w-]+\.[\w-]+, k=[\w-]{87}$/); assert.strictEqual(f.payload, '');
  const n = get({ o: okey, t: tok, a: 'notif', since: Date.now() - 5000 }).n; assert(n.some(x => /pesanan masuk/.test(x.t)));
  assert.strictEqual(get({ k: key, a: 'notif', since: Date.now() - 5000 }).n.filter(x => /pesanan masuk/.test(x.t)).length, 0);
});
t('langganan yang sudah mati (410) dihapus otomatis', () => {
  opts.pushCode = r => (r.url.includes('abc') ? 410 : 201);
  post({ k: key, dev, ev: [trx('P1-0002', 23000, 'OK', today)] });
  assert.strictEqual(sheets['Langganan Notif'].d.filter(r => String(r[0]).includes('abc')).length, 0);
  opts.pushCode = null;
});
t('izin "layanan eksternal" belum dicentang: dicatat sekali, owner diberi tahu, pulih setelah tes notifikasi', () => {
  post({ o: okey, t: tok, act: 'sub', sub: { endpoint: 'https://fcm.googleapis.com/fcm/send/izin1' }, dev: { name: 'HP Owner' } });
  const nLog = () => sheets.Log.d.filter(r => r[1] === 'Push gagal').length, awal = nLog();
  opts.fetchThrow = 'Exception: Anda tidak memiliki izin untuk memanggil UrlFetchApp.fetchAll. Izin yang diperlukan: https://www.googleapis.com/auth/script.external_request';
  post({ k: key, dev, ev: [trx('P1-0003', 23000, 'OK', today)] });
  post({ k: key, dev, ev: [trx('P1-0004', 23000, 'OK', today)] });
  assert.strictEqual(nLog() - awal, 1, 'log tidak berulang');
  assert.strictEqual(get({ o: okey, t: tok, a: 'cfg' }).cfg.pushErr, 'izin');
  assert.strictEqual(get({ o: okey, t: tok, a: 'dash', from: today, to: today }).d.pushErr, 'izin');
  delete opts.fetchThrow; opts.fetched.length = 0; const minta = opts.izinDiminta || 0;
  ctx.tesNotifikasi();
  assert.strictEqual(opts.izinDiminta, minta + 1, 'menu meminta izin Google');
  assert.ok(opts.fetched.length >= 1, 'tes terkirim');
  assert.strictEqual(get({ o: okey, t: tok, a: 'cfg' }).cfg.pushErr, '');
  const L = sheets['Langganan Notif'].d; L.splice(L.findIndex(r => String(r[0]).includes('izin1')), 1);
});
t('stok: berkurang, notif menipis lalu habis ke owner+kasir', () => {
  sheets.Menu.d.find(r => r[0] === 'TLR')[9] = 6; sheets.Menu.d.find(r => r[0] === 'TLR')[10] = 5;
  const tl = (id, q) => ({ kind: 'trx', eid: id, t: { id, tgl: today, jam: '11:00', dev: 'Tablet', kasir: 'Dina', ot: 'Bungkus', m: 'QRIS', total: 4000 * q, bayar: 4000 * q, st: 'OK', items: [{ k: 'TLR', n: 'Telur ceplok', h: 4000, add: 0, lbl: [], note: '', q }] } });
  opts.fetched.length = 0;
  const r = post({ k: key, dev, ev: [tl('ST-1', 2)] }); assert.strictEqual(r.stok.TLR, 4);
  assert(sheets.Notifikasi.d.some(x => /menipis: Telur/.test(x[3]))); assert.strictEqual(opts.fetched.length, 1, 'kasir dapat notif stok');
  post({ k: key, dev, ev: [tl('ST-2', 4)] });
  assert(sheets.Notifikasi.d.some(x => /habis: Telur/.test(x[3])));
  post({ k: key, act: 'void', id: 'ST-2', pin: '1234', dev }); assert.strictEqual(sheets.Menu.d.find(r => r[0] === 'TLR')[9], 4, 'batal mengembalikan stok');
});

// ---------- pesan online ----------
const pesan = o => post({ p: pkey, act: 'pesan', o: Object.assign({ nama: 'Bu Ani', wa: '0812-3456-7890', cara: 'Ambil', tgl: today, bayar: 'TRANSFER', items: [{ k: 'NSG', q: 2, sel: [1] }, { k: 'TLR', q: 1 }] }, o) });
t('pesan online tertutup saat Setelan Pesan online = Tidak', () => { assert.strictEqual(pesan({}).err, 'tutup'); setS('Pesan online', 'Ya'); });
t('halaman toko publik: hanya menu tampil online, tanpa kunci/PIN', () => {
  sheets.Menu.d.find(r => r[0] === 'KRP')[12] = 'Tidak';
  const r = get({ p: pkey }); assert.ok(r.ok); assert.strictEqual(r.toko.menu.length, 9); assert.strictEqual(r.toko.rek.length > 5, true);
  assert(![key, okey, '"1111"', 'kasir'].some(x => JSON.stringify(r).includes(x)));
  assert.strictEqual(get({ p: key }).err, 'kunci');
});
let noOnl;
t('pesan online: harga dihitung ulang di server, stok dipesan, notif ke owner & kasir', () => {
  opts.fetched.length = 0;
  const r = post({ p: pkey, act: 'pesan', o: { nama: 'Bu Ani', wa: '0812-3456-7890', cara: 'Ambil', tgl: today, bayar: 'TRANSFER', items: [{ k: 'NSG', q: 2, sel: [1], h: 1 }, { k: 'TLR', q: 1 }] } });
  assert.ok(r.ok, JSON.stringify(r)); noOnl = r.no;
  assert.strictEqual(r.total, (17000 + 5000) * 2 + 4000);
  const o = row('Pesanan Online', r.no); assert.strictEqual(o[3], '6281234567890'); assert.strictEqual(o[10], 'Baru');
  assert.strictEqual(sheets.Menu.d.find(x => x[0] === 'TLR')[9], 3);
  assert.strictEqual(opts.fetched.length, 1); // owner (kasir lama sudah dihapus? tidak: 1 kasir + owner mati) -> hanya langganan aktif
});
t('pesan online ditolak: stok kurang, data kurang, tanggal sebelum batas PO', () => {
  assert.strictEqual(pesan({ items: [{ k: 'TLR', q: 9 }] }).err, 'stok');
  assert.strictEqual(pesan({ wa: '08' }).err, 'data');
  setS('Pesan paling cepat (hari)', '1'); assert.strictEqual(pesan({}).err, 'tanggal'); setS('Pesan paling cepat (hari)', '0');
  setS('Link gambar QRIS', ''); assert.strictEqual(pesan({ bayar: 'QRIS' }).err, 'bayar');
});
t('cek status pesanan butuh 4 digit akhir WA', () => {
  assert.strictEqual(get({ p: pkey, a: 'status', no: noOnl, wa4: '0000' }).err, 'tidak');
  assert.strictEqual(get({ p: pkey, a: 'status', no: noOnl, wa4: '7890' }).d.st, 'Baru');
  for (let i = 0; i < 8; i++) get({ p: pkey, a: 'status', no: noOnl, wa4: String(1000 + i) });
  assert.strictEqual(get({ p: pkey, a: 'status', no: noOnl, wa4: '7890' }).err, 'sibuk', 'tebakan 4 digit dibatasi');
  ctx.CacheService.getScriptCache().remove('stat_' + noOnl);
});
t('maks 3 pesanan terbuka per nomor WA', () => { pesan({}); pesan({}); assert.strictEqual(pesan({}).err, 'banyak'); });
t('kasir: Dibayar -> jadi transaksi; Siap; Selesai; urutan salah ditolak', () => {
  assert.strictEqual(post({ k: key, act: 'onl', no: noOnl, st: 'Selesai', dev, kasir: 'Dina' }).err, 'status');
  const r = post({ k: key, act: 'onl', no: noOnl, st: 'Dibayar', m: 'TRANSFER', dev, kasir: 'Dina' });
  assert.ok(r.t); assert.strictEqual(row('Transaksi', noOnl)[3], 'Pesan Online'); assert.strictEqual(row('Transaksi', noOnl)[8], 48000);
  assert.strictEqual(sheets.Item.d.filter(x => x[0] === noOnl).length, 2);
  assert.ok(post({ k: key, act: 'onl', no: noOnl, st: 'Siap', dev, kasir: 'Dina' }).ok);
  assert.strictEqual(get({ p: pkey, a: 'status', no: noOnl, wa4: '7890' }).d.st, 'Siap');
});
t('batal pesanan online yang sudah dibayar butuh PIN, stok kembali', () => {
  const s0 = sheets.Menu.d.find(x => x[0] === 'TLR')[9];
  assert.strictEqual(post({ k: key, act: 'onl', no: noOnl, st: 'Batal', dev, kasir: 'Dina' }).err, 'pin');
  assert.ok(post({ k: key, act: 'onl', no: noOnl, st: 'Batal', pin: '1234', dev, kasir: 'Dina' }).ok);
  assert.strictEqual(row('Transaksi', noOnl)[10], 'BATAL'); assert.strictEqual(sheets.Menu.d.find(x => x[0] === 'TLR')[9], s0 + 1);
});
t('daftar pesanan online untuk kasir & owner, jumlah Baru ikut di sinkron', () => {
  assert.strictEqual(get({ k: key, a: 'onl' }).d.length, 2);
  assert.strictEqual(post({ k: key, dev, ev: [] }).onl, 2);
  assert.strictEqual(get({ o: okey, t: tok, a: 'onl' }).d.length, 2);
});

// ---------- lisensi & link ----------
t('lisensi: email berbeda terdeteksi di Sheet', () => {
  const kode = Buffer.from(JSON.stringify({ e: 'orang.lain@gmail.com', n: 'X' })).toString('base64url') + '.sig';
  setS('Kode lisensi', kode); ctx.CTX = {}; assert.match(ctx.statusLisensi_().pesan, /orang\.lain/);
  setS('Kode lisensi', Buffer.from(JSON.stringify({ e: 'pemilik@gmail.com', n: 'Warung' })).toString('base64url') + '.sig'); ctx.CTX = {}; assert.ok(ctx.statusLisensi_().ok);
});
t('500 transaksi dari 3 perangkat acak + kirim ulang acak', () => {
  const all = [];
  for (let d = 1; d <= 3; d++) for (let i = 1; i <= 167; i++) all.push(trx('D' + d + '-' + String(i).padStart(4, '0'), 1000 * i));
  let sent = 0;
  while (sent < all.length) {
    const n = 1 + Math.floor(Math.random() * 15), batch = all.slice(sent, sent + n);
    const resend = all.slice(Math.max(0, sent - 5), sent);
    post({ k: key, dev, ev: resend.concat(batch) }); sent += n;
  }
  const ids = sheets.Transaksi.d.slice(1).map(r => r[0]).filter(x => /^D\d-/.test(x));
  assert.strictEqual(ids.length, 501); assert.strictEqual(new Set(ids).size, 501);
});
t('siapkanKasir membuat Link Kasir, Link Owner, Link Pesan dengan kunci masing-masing', () => {
  ctx.siapkanKasir();
  const dec = (n, f) => JSON.parse(Buffer.from(S(n).split('#' + f + '=')[1], 'base64url').toString());
  assert.strictEqual(dec('Link Kasir', 's').k, key); assert.strictEqual(dec('Link Owner', 'o').o, okey); assert.strictEqual(dec('Link Pesan Online', 'p').p, pkey);
  assert.ok(S('Link Owner').startsWith('https://readyku.github.io/kasir/owner.html#o='));
});
t('email pemilik tetap terbaca walau Session kosong di aplikasi web', () => {
  ctx.CTX = {}; opts.email = 'Pemilik@Gmail.com'; ctx.buatStruktur();          // owner membuka menu: email tersimpan
  ctx.CTX = {}; opts.email = '';                                                  // aplikasi web: Session kosong
  assert.strictEqual(ctx.lisensi_().e, 'pemilik@gmail.com');
  ctx.CTX = {}; opts.ownerEmail = 'pemilik@gmail.com'; assert.strictEqual(ctx.emailPemilik_(), 'pemilik@gmail.com');
  delete opts.email; delete opts.ownerEmail; ctx.CTX = {};
});
t('Sheet penuh: baris baru dibuat 500+ sekaligus dan tetap berformat (jam teks, tanggal hari/bulan/tahun)', () => {
  const T = sheets.Transaksi; T.setMaxRowsUji(T.getLastRow());
  post({ k: key, dev, ev: [trx('FMT-0001', 15000, 'OK', today)] });
  const r = T.getLastRow();
  assert.strictEqual(T.d[r - 1][0], 'FMT-0001'); assert.strictEqual(T.d[r - 1][2], '10:00');
  assert.strictEqual(T.fmtUji(r, 3), '@'); assert.strictEqual(T.fmtUji(r, 2), 'dd/mm/yyyy'); assert.strictEqual(T.fmtUji(r, 12), 'dd/mm/yyyy hh:mm');
  assert.ok(T.getMaxRows() >= r + 499, 'baris cadangan disediakan');
  assert.strictEqual(sheets.Item.fmtUji(sheets.Item.getLastRow(), 2), 'dd/mm/yyyy');
});
t('Buat struktur merapikan jam yang terlanjur jadi nilai waktu', () => {
  const T = sheets.Transaksi, r = T.getLastRow(); T.d[r - 1][2] = new Date(1899, 11, 30, 23, 58);
  ctx.buatStruktur(); assert.strictEqual(T.d[r - 1][2], '23:58');
});
t('kasir yang masuk sebelum v1.3 didaftarkan sebagai sesi lama + owner diberi tahu', () => {
  const r = post({ k: key, dev: { code: 'OLD', name: 'HP Lama' }, ev: [], sesi: 'OLD-L1', sesiInfo: { kasir: 'Dina', lama: true } });
  assert.ok(r.ok); const se = sheets.Sesi.d.find(x => x[0] === 'OLD-L1');
  assert.ok(se && se[6] === 'Aktif' && /Sesi lama/.test(se[7]));
  assert.ok(sheets.Notifikasi.d.some(x => /masih memakai sesi lama/.test(x[3])));
});
t('mode Karyawan: pesanan online hanya diproses kasir dengan sesi aktif, nama dari sesi', () => {
  setS('Mode', 'Karyawan'); ctx.CTX = {};
  const no = pesan({ wa: '0813-1111-2222', nama: 'Pak Budi' }).no;
  assert.strictEqual(post({ k: key, act: 'onl', no, st: 'Dibayar', m: 'TUNAI', dev, kasir: 'Dina' }).err, 'sesi', 'tanpa sesi ditolak');
  const sesi = post({ k: key, act: 'login', nama: 'Rudi', pin: '2222', dev: { code: 'ONT', name: 'Tablet Online' } }).sesi; assert.ok(sesi);
  assert.ok(post({ k: key, act: 'onl', no, st: 'Dibayar', m: 'TUNAI', dev, kasir: 'Nama Palsu', sesi }).ok);
  assert.strictEqual(row('Transaksi', no)[4], 'Rudi', 'nama kasir diambil dari sesi, bukan dari kiriman');
  assert.ok(post({ o: okey, t: tok, act: 'kick', sesi }).ok);
  assert.strictEqual(post({ k: key, act: 'onl', no, st: 'Siap', dev, sesi }).err, 'sesi', 'setelah dikeluarkan ditolak');
  setS('Mode', 'Sendiri'); ctx.CTX = {};
});
// ================= Fitur v1.4 =================
const trxD = (id, items, extra) => { const e = trx(id, 0, 'OK', today); Object.assign(e.t, { items }, extra || {}); return e; };
const it = (k, n, h, q) => ({ k, n, h, add: 0, lbl: [], note: '', q });
const notifAda = re => sheets.Notifikasi.d.some(x => re.test(String(x[3])));
t('config: barcode menu, batas diskon/uang keluar, kasbon dikirim ke kasir', () => {
  sheets.Menu.d.find(x => x[0] === 'ETH')[14] = '8991234567890';
  ctx.CTX = {}; const c = get({ k: key }).cfg;
  assert.strictEqual(c.menu.find(m => m.k === 'ETH').b, '8991234567890'); assert.strictEqual(c.dmax, 10); assert.strictEqual(c.kmax, 50000); assert.strictEqual(c.kasbon, 1);
});
t('diskon dalam batas: tercatat, dibagi ke item, total sesudah diskon', () => {
  setS('Mode', 'Karyawan'); ctx.CTX = {};
  post({ k: key, dev, ev: [trxD('D-0001', [it('SOT', 'Soto ayam', 16000, 2), it('ETH', 'Es teh', 5000, 2)], { sub: 42000, disc: 4000, total: 38000, bayar: 38000 })] });
  const r = row('Transaksi', 'D-0001'); assert.strictEqual(r[8], 38000); assert.strictEqual(r[12], 4000); assert.strictEqual(r[13], 'Dina');
  const its = sheets.Item.d.filter(x => x[0] === 'D-0001'); assert.strictEqual(its.reduce((a, x) => a + Number(x[10] || 0), 0), 4000);
});
t('diskon di atas batas: perlu bukti PIN owner/manager, sekali pakai', () => {
  const izin = post({ k: key, act: 'cek', pin: '5555', untuk: 'diskon 20%', izin: { jenis: 'diskon', rp: 8400 }, dev });
  assert.ok(izin.ok && izin.tok);
  post({ k: key, dev, ev: [trxD('D-0002', [it('SOT', 'Soto ayam', 16000, 2), it('ETH', 'Es teh', 5000, 2)], { sub: 42000, disc: 8400, total: 33600, bayar: 33600, discTok: izin.tok })] });
  assert.strictEqual(row('Transaksi', 'D-0002')[13], 'Sari');
  post({ k: key, dev, ev: [trxD('D-0003', [it('SOT', 'Soto ayam', 16000, 2)], { sub: 32000, disc: 8000, total: 24000, bayar: 24000, discTok: izin.tok })] });
  assert.strictEqual(row('Transaksi', 'D-0003')[13], 'TIDAK DISETUJUI', 'bukti tidak bisa dipakai dua kali');
  assert.ok(notifAda(/Diskon tanpa persetujuan/));
});
t('uang keluar dari laci: kecil langsung, besar perlu PIN, tercatat di sheet Uang Keluar + notif', () => {
  const ke = (id, rp, tok) => ({ kind: 'kas', eid: id, x: { id, tgl: today, jam: '11:00', dev: 'Tablet', kasir: 'Dina', ket: 'beli galon', rp, tok } });
  post({ k: key, dev, ev: [ke('K-1', 20000)] });
  const izin = post({ k: key, act: 'cek', pin: '1234', untuk: 'uang keluar', izin: { jenis: 'keluar', rp: 150000 }, dev });
  post({ k: key, dev, ev: [ke('K-2', 150000, izin.tok), ke('K-3', 90000), ke('K-1', 20000)] });
  const K = sheets['Uang Keluar'].d.slice(1);
  assert.strictEqual(K.length, 3, 'kiriman ulang tidak dobel');
  assert.deepStrictEqual(K.map(r => r[7]), ['Dina', 'Owner', 'TIDAK DISETUJUI']);
  assert.ok(notifAda(/Uang keluar dari laci Rp20\.000/)); assert.ok(notifAda(/Uang keluar dari laci Rp90\.000 tanpa persetujuan/));
});
t('tutup shift: uang keluar & pelunasan tunai ikut dihitung di laci', () => {
  post({ k: key, dev, ev: [{ kind: 'shift', eid: 'SH-K1', s: { id: 'SH-K1', dev: 'Tablet', kasir: 'Dina', buka: '07/12/2026 08:00', tutup: '07/12/2026 16:00', modal: 200000, tunai: 300000, qris: 0, tf: 0, laci: 455000, n: 10, keluar: 70000, kasbon: 45000, lunas: 25000 } }] });
  const r = sheets.Shift.d.find(x => x[0] === 'SH-K1'); assert.strictEqual(r[10], 0, '200+300+25-70 = 455 -> selisih 0'); assert.deepStrictEqual(r.slice(12), [70000, 45000, 25000]);
});
let kbId;
t('kasbon: tercatat di sheet Kasbon, notif owner, tampil di daftar', () => {
  kbId = 'KB-0001';
  post({ k: key, dev, ev: [trxD(kbId, [it('NSG', 'Nasi goreng', 17000, 2)], { m: 'KASBON', total: 34000, bayar: 0, cust: 'Pak Budi', wa: '0813-1111-2222' })] });
  const k = sheets.Kasbon.d.find(x => x[0] === kbId); assert.deepStrictEqual([k[2], k[3], k[4], k[6], k[7]], ['Pak Budi', '6281311112222', 34000, 34000, 'Belum lunas']);
  assert.ok(notifAda(/Kasbon Rp34\.000 · Pak Budi/));
  assert.ok(get({ k: key, a: 'kasbon' }).d.some(x => x.id === kbId && x.sisa === 34000));
  assert.ok(get({ o: okey, t: tok, a: 'dash', from: today, to: today }).d.kasbon.sisa >= 34000);
});
t('kasbon: cicil (sesi kasir wajib di mode Karyawan), lebih bayar ditolak, lunas lewat Owner', () => {
  assert.strictEqual(post({ k: key, act: 'lunas', id: kbId, rp: 10000, m: 'TUNAI', dev }).err, 'sesi');
  const sesi = post({ k: key, act: 'login', nama: 'Rudi', pin: '2222', dev: { code: 'KBT', name: 'Tablet Kasbon' } }).sesi;
  const r1 = post({ k: key, act: 'lunas', id: kbId, rp: 10000, m: 'TUNAI', sesi, dev }); assert.ok(r1.ok); assert.strictEqual(r1.sisa, 24000); assert.strictEqual(r1.st, 'Dicicil');
  assert.strictEqual(post({ k: key, act: 'lunas', id: kbId, rp: 99000, m: 'TUNAI', sesi, dev }).err, 'jumlah');
  const r2 = post({ o: okey, t: tok, act: 'lunas', id: kbId, rp: 24000, m: 'TRANSFER', dev: { name: 'HP Owner' } }); assert.strictEqual(r2.st, 'Lunas');
  assert.ok(!get({ k: key, a: 'kasbon' }).d.some(x => x.id === kbId));
  assert.deepStrictEqual(sheets['Pelunasan Kasbon'].d.slice(1).map(r => [r[3], r[4], r[5]]), [[10000, 'TUNAI', 'Rudi'], [24000, 'TRANSFER', 'Owner']]);
  assert.ok(notifAda(/Kasbon dibayar Rp24\.000/));
});
t('kasbon yang dibatalkan ikut batal di sheet Kasbon', () => {
  post({ k: key, dev, ev: [trxD('KB-0002', [it('SOT', 'Soto ayam', 16000, 1)], { m: 'KASBON', total: 16000, bayar: 0, cust: 'Bu Rina' })] });
  assert.ok(post({ k: key, act: 'void', id: 'KB-0002', pin: '1234', dev }).ok);
  assert.strictEqual(sheets.Kasbon.d.find(x => x[0] === 'KB-0002')[7], 'Batal'); assert.ok(!get({ k: key, a: 'kasbon' }).d.some(x => x.id === 'KB-0002'));
});
t('ekspor Buku Kas: kasbon masuk saat dilunasi, uang keluar jadi pengeluaran, no. nota unik per metode', () => {
  ctx.CTX = {}; const a = new Date(); a.setHours(0, 0, 0, 0); const rows = ctx.barisKas_({ a, b: new Date(a.getTime() + 864e5) });
  assert.ok(!rows.some(r => /KASBON/.test(r[3])), 'penjualan kasbon tidak dihitung sebagai uang masuk');
  assert.ok(rows.some(r => /Pelunasan kasbon TUNAI/.test(r[3]) && r[4] === 10000) && rows.some(r => /Pelunasan kasbon TRANSFER/.test(r[3]) && r[4] === 24000));
  const klr = rows.filter(r => /^KLR-/.test(r[9])); assert.strictEqual(klr.length, 3); assert.ok(klr.every(r => r[2] === 'Beban Operasional Lain' && r[1] === 'Kas Tunai'));
  const notas = rows.map(r => r[9]); assert.strictEqual(new Set(notas).size, notas.length, 'no. nota tidak dobel');
});
t('ekspor Profit: diskon ikut di kolom Diskon', () => {
  const a = new Date(); a.setHours(0, 0, 0, 0); const rows = ctx.barisProfit_({ a, b: new Date(a.getTime() + 864e5) });
  assert.ok(rows.reduce((s, r) => s + r[6], 0) >= 4000 + 8400 + 8000);
});
t('Pantau: diskon, uang keluar, kasbon', () => {
  const d = get({ o: okey, t: tok, a: 'dash', from: today, to: today }).d;
  assert.ok(d.diskon >= 20400); assert.strictEqual(d.diskonTanpaIzin, 1); assert.strictEqual(d.keluar, 260000); assert.ok(d.metode.KASBON >= 34000);
});
let noMeja, kodeMeja;
t('pesan dari meja: tanpa WA, kode cek 4 angka, notif "Pesanan Meja 5", bayar di kasir', () => {
  const r = post({ p: pkey, act: 'pesan', o: { meja: '5', nama: '', bayar: 'TUNAI', items: [{ k: 'SOT', q: 1 }] } });
  assert.ok(r.ok, JSON.stringify(r)); assert.match(r.kode, /^\d{4}$/); assert.strictEqual(r.meja, '5'); noMeja = r.no; kodeMeja = r.kode;
  const o = sheets['Pesanan Online'].d.find(x => x[0] === noMeja); assert.deepStrictEqual([o[2], o[3], o[4], o[14]], ['Meja 5', '', 'Meja 5', '5']);
  assert.ok(notifAda(/Pesanan Meja 5 Rp16\.000/));
  assert.strictEqual(get({ p: pkey, a: 'status', no: noMeja, wa4: kodeMeja }).d.st, 'Baru');
  assert.strictEqual(get({ p: pkey, a: 'status', no: noMeja, wa4: '' }).err, 'tidak', 'kode kosong tidak boleh lolos');
  assert.ok(get({ k: key, a: 'onl' }).d.some(x => x.no === noMeja && x.meja === '5'));
});
t('pesan dari meja: maksimal 5 pesanan terbuka per meja', () => {
  for (let i = 0; i < 4; i++) assert.ok(post({ p: pkey, act: 'pesan', o: { meja: '5', bayar: 'TUNAI', items: [{ k: 'ETH', q: 1 }] } }).ok);
  assert.strictEqual(post({ p: pkey, act: 'pesan', o: { meja: '5', bayar: 'TUNAI', items: [{ k: 'ETH', q: 1 }] } }).err, 'banyak');
  assert.ok(post({ p: pkey, act: 'pesan', o: { meja: '6', bayar: 'TUNAI', items: [{ k: 'ETH', q: 1 }] } }).ok, 'meja lain tetap bisa');
});
t('ringkasan harian: terkirim sekali pada jamnya, isi omzet & kasbon & uang keluar', () => {
  opts.triggers = []; ctx.siapkanKasir();
  assert.deepStrictEqual(opts.triggers, ['jadwalPerJam']); ctx.siapkanKasir(); assert.strictEqual(opts.triggers.length, 1, 'pemicu tidak dobel');
  setS('Jam ringkasan harian', String((new Date().getHours() + 1) % 24)); ctx.CTX = {};
  assert.strictEqual(ctx.jadwalPerJam(), 'lewat', 'bukan jamnya');
  setS('Jam ringkasan harian', String(new Date().getHours())); ctx.CTX = {}; opts.fetched.length = 0;
  const r = ctx.jadwalPerJam(); assert.match(r.judul, /^Ringkasan \d{2}\/\d{2}: Rp/); assert.match(r.isi, /Uang keluar laci Rp260\.000/);
  assert.ok(notifAda(/^Ringkasan /));
  assert.strictEqual(ctx.jadwalPerJam(), 'lewat', 'hari ini sudah terkirim');
  setS('Mode', 'Sendiri'); ctx.CTX = {};
});
t('kode baru ditempel ke toko lama: permintaan pertama melengkapi sheet, kolom, Setelan, dan jadwal, sekali saja', () => {
  const lama = load(), L = lama.sheets;
  ['Kasbon', 'Uang Keluar', 'Pelunasan Kasbon'].forEach(n => delete L[n]);
  L.Transaksi.d[0] = L.Transaksi.d[0].slice(0, 12); L.Menu.d[0] = L.Menu.d[0].slice(0, 14);
  for (let i = L.Setelan.d.length - 1; i > 0; i--) if (/^(Kasbon|Jam ringkasan harian|Diskon tanpa persetujuan)/.test(L.Setelan.d[i][0])) L.Setelan.d.splice(i, 1);
  lama.props.set('struktur', '1.3'); lama.opts.triggers = [];
  const k = String(L.Setelan.d.find(r => r[0] === 'Kunci toko')[1]);
  const c = JSON.parse(lama.ctx.doGet({ parameter: { k } }).text).cfg;
  ['Kasbon', 'Uang Keluar', 'Pelunasan Kasbon'].forEach(n => assert(L[n], n + ' dibuat'));
  assert.strictEqual(L.Transaksi.d[0][12], 'Diskon'); assert.strictEqual(L.Menu.d[0][14], 'Barcode');
  assert.ok(L.Setelan.d.some(r => r[0] === 'Kasbon') && L.Setelan.d.some(r => r[0] === 'Jam ringkasan harian'));
  assert.strictEqual(c.kasbon, 1); assert.strictEqual(lama.props.get('struktur'), lama.ctx.VERSI + '.' + lama.ctx.REV);
  assert.deepStrictEqual(lama.opts.triggers, ['jadwalPerJam']);
  assert.strictEqual(String(L.Setelan.d.find(r => r[0] === 'Kunci toko')[1]), k, 'kunci toko tidak berubah');
  const n = L.Setelan.d.length; lama.ctx.doGet({ parameter: { k } }); assert.strictEqual(L.Setelan.d.length, n, 'tidak diulang');
});
t('izin "berjalan saat Anda tidak ada" belum dicentang: owner diberi tahu, dicoba ulang sejam sekali, pulih setelah izin', () => {
  const x = load(), L = x.sheets; x.props.set('struktur', '1.3'); x.opts.triggers = []; x.opts.triggerThrow = true;
  const k = String(L.Setelan.d.find(r => r[0] === 'Kunci toko')[1]), ok_ = String(L.Setelan.d.find(r => r[0] === 'Kunci owner')[1]);
  x.ctx.doGet({ parameter: { k } });
  assert.strictEqual(x.props.get('struktur'), x.ctx.VERSI + '.' + x.ctx.REV, 'struktur tetap diperbarui');
  assert.strictEqual(x.props.get('jadwal_err'), '1');
  assert.strictEqual(L.Log.d.filter(r => r[1] === 'Jadwal ringkasan gagal dipasang').length, 1);
  assert.ok(/berjalan saat Anda tidak ada/.test(L.Log.d.find(r => r[1] === 'Jadwal ringkasan gagal dipasang')[4]));
  const login = JSON.parse(x.ctx.doPost({ postData: { contents: JSON.stringify({ o: ok_, act: 'masuk', pin: '1234', dev: { name: 'HP Owner' } }) } }).text);
  assert.strictEqual(login.cfg.pushErr, 'jadwal', 'aplikasi Owner menampilkan peringatan ringkasan harian');
  x.opts.triggerThrow = false; x.ctx.doGet({ parameter: { k } });
  assert.deepStrictEqual(x.opts.triggers, [], 'belum sejam: tidak dicoba ulang');
  x.cache.delete('jadwal_coba'); x.ctx.doGet({ parameter: { k } });
  assert.deepStrictEqual(x.opts.triggers, ['jadwalPerJam'], 'dicoba ulang dan berhasil');
  assert.strictEqual(x.props.get('jadwal_err'), undefined);
  assert.strictEqual(L.Log.d.filter(r => r[1] === 'Jadwal ringkasan gagal dipasang').length, 1, 'log tidak berulang');
});
t('Atur dari aplikasi Owner: setelan, PIN owner, menu + foto, kasir, QRIS, data contoh; manager hanya menu', () => {
  const x = load(), L = x.sheets, Sx = n => String(L.Setelan.d.find(r => r[0] === n)[1]);
  const P = b => JSON.parse(x.ctx.doPost({ postData: { contents: JSON.stringify(b) } }).text), G = p => JSON.parse(x.ctx.doGet({ parameter: p }).text);
  const ok_ = Sx('Kunci owner'), pk = Sx('Kunci pesan'), d0 = { code: 'HPO', name: 'HP Owner' };
  const tok = P({ o: ok_, act: 'masuk', pin: '1234', dev: d0 }).t, A = b => P(Object.assign({ o: ok_, t: tok, dev: d0 }, b));
  let d = G({ o: ok_, t: tok, a: 'atur' }).d;
  assert.strictEqual(d.menu.length, 10); assert.strictEqual(d.kasir.length, 3); assert.strictEqual(d.contoh, true);
  assert.ok(!JSON.stringify(d).includes('1111') && !JSON.stringify(d).includes('"1234"'), 'PIN tidak pernah dikirim');
  assert.strictEqual(d.set['Nama toko'], 'Warung Makan Contoh');
  // setelan
  let r = A({ act: 'atur', vals: { 'Nama toko': 'Warung Bu Sri', 'WA toko': '0812-3456-7890', 'Mode': 'Karyawan', 'Kasbon': false, 'Jam ringkasan harian': '20', 'Pesan online': true } });
  assert.ok(r.ok); assert.strictEqual(Sx('Nama toko'), 'Warung Bu Sri'); assert.strictEqual(Sx('WA toko'), '6281234567890'); assert.strictEqual(Sx('Kasbon'), 'Tidak');
  assert.strictEqual(Sx('Jam ringkasan harian'), '20'); assert.strictEqual(r.cfg.toko, 'Warung Bu Sri'); assert.strictEqual(r.cfg.mode, 'karyawan');
  r = A({ act: 'atur', vals: { 'Jam ringkasan harian': '25', 'WA toko': '123', 'Mode': 'Bebas', 'PIN owner': '0000' } });
  assert.strictEqual(r.err, 'isian'); assert.deepStrictEqual(Object.keys(r.salah).sort(), ['Jam ringkasan harian', 'Mode', 'PIN owner', 'WA toko']);
  assert.strictEqual(Sx('PIN owner'), '1234', 'PIN owner tidak bisa diubah lewat setelan biasa');
  // PIN owner
  assert.strictEqual(A({ act: 'pinowner', lama: '9999', baru: '4321' }).err, 'pin');
  assert.strictEqual(A({ act: 'pinowner', lama: '1234', baru: '1111' }).err, 'pinsama');
  assert.strictEqual(A({ act: 'pinowner', lama: '1234', baru: '12' }).err, 'pinformat');
  assert.ok(A({ act: 'pinowner', lama: '1234', baru: '4321' }).ok); assert.strictEqual(Sx('PIN owner'), '4321');
  assert.ok(L.Notifikasi.d.some(n => n[3] === 'PIN owner diganti'));
  // menu baru + foto
  const foto = 'data:image/jpeg;base64,' + 'A'.repeat(60000);
  r = A({ act: 'menu', m: { n: 'Bakso urat', c: 'Makanan', h: '20.000', p1: 'Ukuran', i1: 'Biasa, Jumbo + 5.000', s: '25', mn: '5', b: '899 1234 000017' }, foto });
  assert.ok(r.ok, JSON.stringify(r)); assert.strictEqual(r.k, 'BU');
  const mb = L.Menu.d.find(m => m[0] === 'BU');
  assert.deepStrictEqual([mb[2], mb[3], mb[5], mb[6], mb[9], mb[10], mb[14]], ['Bakso urat', 20000, 'Ukuran', 'Biasa, Jumbo +5000', 25, 5, '8991234000017']);
  assert.ok(/^img:m:BU:[0-9a-f]{8}$/.test(mb[11]));
  const g = L.Gambar.d.find(z => z[0] === 'm:BU'); assert.strictEqual(g[2].length, 45000); assert.strictEqual((g[2] + g[3] + g[4]).length, foto.length);
  const kc = G({ k: Sx('Kunci toko') }).cfg; assert.deepStrictEqual(kc.menu.find(m => m.k === 'BU').v[0].o, [['Biasa', 0], ['Jumbo', 5000]]); assert.strictEqual(kc.stok.BU, 25);
  const pub = G({ p: pk }).toko.menu.find(m => m.k === 'BU'); assert.strictEqual(pub.f, mb[11]);
  assert.strictEqual(G({ p: pk, a: 'img', ids: pub.f })[ 'd'][pub.f], foto, 'halaman pesan mengambil foto');
  assert.strictEqual(A({ act: 'menu', m: { n: 'bakso URAT', h: 1 } }).err, 'namasama');
  assert.strictEqual(A({ act: 'menu', m: { n: 'Es teh', k: 'ETH', h: 6000, b: '8991234000017' } }).err, 'barcodesama');
  assert.strictEqual(A({ act: 'menu', m: { n: 'X', h: 1 }, foto: 'data:text/html;base64,AAAA' }).err, 'gambar');
  // ubah harga menu lama, sembunyikan dari pesan online -> foto tidak bisa diambil publik
  r = A({ act: 'menu', m: { k: 'BU', n: 'Bakso urat', c: 'Makanan', h: 22000, ol: false, s: '25', mn: '5' } });
  assert.strictEqual(L.Menu.d.find(m => m[0] === 'BU')[3], 22000); assert.strictEqual(L.Menu.d.find(m => m[0] === 'BU')[11], mb[11], 'foto tetap');
  assert.deepStrictEqual(G({ p: pk, a: 'img', ids: mb[11] }).d, {}, 'foto menu yang tidak tampil online tidak bisa diambil');
  assert.ok(L.Log.d.some(l => l[1] === 'Menu diubah' && /sebelumnya Rp20\.000/.test(l[4])));
  // kasir
  assert.strictEqual(A({ act: 'kasir', n: 'Tono', pin: '4321' }).err, 'pinsama', 'tidak boleh sama dengan PIN owner');
  assert.strictEqual(A({ act: 'kasir', n: 'Tono', pin: '1111' }).err, 'pinsama');
  assert.strictEqual(A({ act: 'kasir', n: 'Tono' }).err, 'pinformat');
  assert.ok(A({ act: 'kasir', n: 'Tono', pin: '7788', mgr: false }).ok);
  assert.ok(A({ act: 'kasir', lama: 'Rudi', n: 'Rudi Hartono', mgr: true }).ok);
  const rk = L.Kasir.d.find(k => k[0] === 'Rudi Hartono'); assert.deepStrictEqual(rk, ['Rudi Hartono', '2222', 'Ya', 'Manager'], 'PIN lama tetap');
  assert.ok(A({ act: 'kasir', lama: 'Dina', n: 'Dina', aktif: false, pin: '' }).ok); assert.strictEqual(L.Kasir.d.find(k => k[0] === 'Dina')[2], 'Tidak');
  assert.ok(!G({ k: Sx('Kunci toko') }).cfg.kasir.some(k => k.n === 'Dina'), 'kasir nonaktif tidak bisa masuk');
  // manager hanya menu
  const tm = P({ o: ok_, act: 'masuk', pin: '2222', dev: { code: 'HPM', name: 'HP Rudi' } }).t, M = b => P(Object.assign({ o: ok_, t: tm, dev: { code: 'HPM', name: 'HP Rudi' } }, b));
  const dm = G({ o: ok_, t: tm, a: 'atur' }).d; assert.ok(dm.menu.length && !dm.kasir && !dm.set, 'manager tidak melihat kasir & setelan');
  assert.strictEqual(M({ act: 'kasir', n: 'Siti', pin: '9090' }).err, 'hak'); assert.strictEqual(M({ act: 'atur', vals: { 'Kasbon': true } }).err, 'hak');
  assert.ok(M({ act: 'menu', m: { k: 'ETH', n: 'Es teh', c: 'Minuman', h: 6000, p1: 'Rasa', i1: 'Manis, Tawar' } }).ok);
  // QRIS
  r = A({ act: 'qris', foto: 'data:image/png;base64,iVBORw0KGgo' });
  assert.ok(/^img:qris:/.test(Sx('Link gambar QRIS'))); const tq = G({ p: pk }).toko; assert.ok(/^img:qris:/.test(tq.qris));
  assert.strictEqual(Object.values(G({ p: pk, a: 'img', ids: tq.qris }).d)[0], 'data:image/png;base64,iVBORw0KGgo');
  // hapus contoh: menu & kasir contoh (yang PIN-nya masih contoh) hilang, buatan sendiri tetap
  r = A({ act: 'contohhapus' }); assert.ok(r.ok);
  assert.deepStrictEqual(L.Menu.d.slice(1).filter(m => m[0]).map(m => m[0]).sort(), ['BU', 'ETH'], 'Es teh yang harganya sudah diubah dianggap milik toko');
  assert.deepStrictEqual(L.Kasir.d.slice(1).map(k => k[0]).sort(), ['Dina', 'Rudi Hartono', 'Tono'], 'Dina sudah dinonaktifkan owner = bukan contoh lagi');
  assert.strictEqual(r.d.contoh, false);
  // hapus menu + gambarnya
  assert.ok(A({ act: 'menuhapus', k: 'BU' }).ok); assert.ok(!L.Menu.d.some(m => m[0] === 'BU')); assert.ok(!L.Gambar.d.some(z => z[0] === 'm:BU'));
  assert.ok(A({ act: 'kasirhapus', n: 'Tono' }).ok); assert.ok(!L.Kasir.d.some(k => k[0] === 'Tono'));
});
t('pasang tanpa google.script.run: 3 kotak isian, 3 klik Deploy, link /exec menampilkan QR; cadangan tempel alamat; master terlindungi', () => {
  const x = load(), L = x.sheets, C = x.ctx, O = x.opts, Sx = n => String(L.Setelan.d.find(r => r[0] === n)[1]);
  O.triggers = []; O.url = 'https://script.google.com/macros/s/AKfycbHEAD/exec';   // di luar aplikasi web Google memberi alamat HEAD palsu
  ['URL web app', 'Link Kasir', 'Link Owner', 'Link Pesan Online'].forEach(k => { L.Setelan.d.find(r => r[0] === k)[1] = ''; });
  const src = require('fs').readFileSync(__dirname + '/../app/apps-script/Code.gs', 'utf8');
  const dialogSrc = src.slice(src.indexOf('function mulai()'), src.indexOf('function urlWebApp_('));
  assert.ok(!/google\.script\.run/.test(dialogSrc), 'panduan pasang tidak memakai google.script.run (gagal bila browser masuk >1 akun)');
  // Batal di kotak pertama: tidak ada yang berubah
  O.jawab = [null]; C.mulai(); assert.strictEqual(Sx('Nama toko'), 'Warung Makan Contoh'); assert.ok(!(O.dialogs || []).length);
  // Nama kosong diulang, WA salah diulang, PIN salah / PIN kasir contoh diulang
  O.jawab = ['', 'Warung Bu Sri', '0812', '0812-3456-7890', '12', '1111', '2468']; O.alerts = []; O.prompts = []; C.mulai();
  assert.strictEqual(O.prompts.filter(t => /nama toko/.test(t)).length, 2); assert.strictEqual(O.prompts.filter(t => /PIN owner/.test(t)).length, 3);
  assert.ok(O.alerts.some(a => /WA belum benar/.test(a)) && O.alerts.some(a => /4 sampai 8 angka/.test(a)) && O.alerts.some(a => /kasir contoh/.test(a)));
  assert.deepStrictEqual(['Nama toko', 'PIN owner', 'WA toko', 'WA owner'].map(Sx), ['Warung Bu Sri', '2468', '6281234567890', '6281234567890']);
  assert.ok(L.Menu.d.slice(1).filter(m => m[0]).length > 0, 'menu contoh tetap ada (hapus nanti di Atur)');
  let dl = O.dialogs.pop(); assert.ok(/New deployment/.test(dl.html) && dl.html.includes('https://script.google.com/d/SCRIPTID/edit') && /link biru/.test(dl.html));
  assert.ok(!/#o=|#s=/.test(dl.html)); assert.strictEqual(x.props.get('url_head'), 'https://script.google.com/macros/s/AKfycbHEAD/exec');
  // alamat HEAD palsu tidak pernah dipakai
  let pg = C.doGet({ parameter: {} }); assert.ok(/tempel alamat/.test(pg.html)); assert.strictEqual(Sx('URL web app'), '');
  // klik MULAI PASANG lagi sebelum Deploy: kotak tempel alamat, Cancel -> langkah Deploy lagi; data toko tidak ditanya ulang
  O.jawab = [null]; O.prompts = []; C.mulai(); assert.ok(/Sudah klik Deploy/.test(O.prompts[0])); assert.ok(/New deployment/.test(O.dialogs.pop().html));
  // pembeli klik Deploy lalu membuka link /exec: QR langsung tampil di halaman itu
  O.url = 'https://script.google.com/macros/s/AKfycbTOKO/exec';
  pg = C.doGet({ parameter: {} }); assert.ok(/Berhasil, aplikasi sudah terbit/.test(pg.html) && /vendor\/qrcode\.js/.test(pg.html));
  assert.strictEqual(Sx('URL web app'), 'https://script.google.com/macros/s/AKfycbTOKO/exec');
  assert.ok(pg.html.includes(JSON.stringify(Sx('Link Owner'))) && Sx('Link Owner').includes('owner.html#o='), 'QR berisi Link Owner');
  assert.deepStrictEqual(JSON.parse(Buffer.from(Sx('Link Owner').split('#o=')[1], 'base64url').toString()), { u: 'https://script.google.com/macros/s/AKfycbTOKO/exec', o: Sx('Kunci owner') });
  assert.deepStrictEqual(O.triggers, ['jadwalPerJam']); assert.ok(x.props.get('terpasang'));
  pg = C.doGet({ parameter: {} }); assert.ok(/Kasir Readyku aktif/.test(pg.html) && !/#o=|#s=/.test(pg.html), 'dibuka lagi: tidak menampilkan link berkunci');
  // MULAI PASANG setelah terpasang: dialog QR, tanpa kotak isian
  O.jawab = []; O.prompts = []; C.mulai(); dl = O.dialogs.pop(); assert.ok(/Aplikasi siap/.test(dl.html) && dl.html.includes(JSON.stringify(Sx('Link Owner')))); assert.strictEqual(O.prompts.length, 0);
  // toko lama yang dipasang manual: alamat tidak pernah ditimpa dari halaman /exec
  const lama = load(); lama.opts.url = 'https://script.google.com/macros/s/AKfycbPALSU/exec';
  lama.sheets.Setelan.d.find(q => q[0] === 'URL web app')[1] = 'https://script.google.com/macros/s/AKfycbASLI/exec'; lama.ctx.doGet({ parameter: {} });
  assert.strictEqual(String(lama.sheets.Setelan.d.find(q => q[0] === 'URL web app')[1]), 'https://script.google.com/macros/s/AKfycbASLI/exec');
  // cadangan: tempel alamat (menu atau MULAI PASANG kali kedua), berbagai bentuk
  const z = load(), zS = n => String(z.sheets.Setelan.d.find(r => r[0] === n)[1]); z.opts.url = 'https://script.google.com/macros/s/AKfycbZHEAD/exec';
  z.opts.jawab = ['Toko Z', '', '2468']; z.ctx.mulai(); assert.strictEqual(zS('WA toko'), '', 'WA contoh dikosongkan');
  z.opts.jawab = ['https://script.google.com/d/SCRIPTID/edit']; z.opts.alerts = []; z.ctx.mulai();
  assert.ok(z.opts.alerts.some(a => /link biru/.test(a)), 'link editor ditolak'); assert.ok(/New deployment/.test(z.opts.dialogs.pop().html));
  z.opts.jawab = ['AKfycbDEPLOYID']; z.ctx.mulai(); assert.strictEqual(zS('URL web app'), 'https://script.google.com/macros/s/AKfycbDEPLOYID/exec');
  assert.ok(/Aplikasi siap/.test(z.opts.dialogs.pop().html), 'Deployment ID dari tombol Copy pertama diterima');
  [['  https://script.google.com/macros/s/AKfycbDEV/dev ', 'https://script.google.com/macros/s/AKfycbDEV/exec'],
   ['https://script.google.com/u/0/macros/s/AKfycbU0/exec?x=1', 'https://script.google.com/macros/s/AKfycbU0/exec'],
   ['https://script.google.com/a/macros/toko.co.id/s/AKfycbWS/exec', 'https://script.google.com/a/macros/toko.co.id/s/AKfycbWS/exec']].forEach(([masuk, jadi]) => {
    z.opts.jawab = [masuk]; z.ctx.tempelAlamat(); assert.strictEqual(zS('URL web app'), jadi, masuk);
    assert.strictEqual(z.ctx.wzStatus().selesai.owner, zS('Link Owner'));
  });
  assert.ok(/belum diterbitkan/.test(z.ctx.wzUrl('https://script.google.com/macros/s/AKfycbZHEAD/exec').err), 'alamat HEAD palsu ditolak walau ditempel');
  // Sheet master Readyku: panduan pasang tidak jalan di sana
  const ms = load({ ssId: '178RVm2qtBFZqn8ZHIGp0GqLlP85n_i-s41nlwgetlns' }); const sebelum = JSON.stringify(ms.sheets.Setelan.d);
  ms.opts.jawab = ['Warung Abbah', '', '2468']; ms.opts.alerts = []; ms.ctx.mulai(); ms.ctx.tempelAlamat();
  assert.ok(ms.opts.alerts.length === 2 && ms.opts.alerts.every(a => /Buat salinan/.test(a))); assert.strictEqual(ms.opts.jawab.length, 3, 'tidak ada kotak isian');
  assert.ok(/Buat salinan/.test(ms.ctx.wzSimpan({ toko: 'Warung Abbah', pin: '2468' }).err) && /Buat salinan/.test(ms.ctx.wzUrl('AKfycbXYZ12').err));
  assert.strictEqual(JSON.stringify(ms.sheets.Setelan.d), sebelum, 'master tidak berubah');
  // Readyku menyiapkan ulang master: semua kembali ke bawaan
  const rm = load(); rm.opts.jawab = ['Warung Abbah', '0812-3456-7890', '2468']; rm.ctx.mulai(); rm.ctx.hapusContoh_({ r: 'owner', n: 'Owner' }, 'Tes');
  rm.ctx.siapkanMasterReadyku(); const rS = n => String(rm.sheets.Setelan.d.find(r => r[0] === n)[1]);
  assert.deepStrictEqual(['Nama toko', 'PIN owner', 'WA toko', 'Kunci owner', 'URL web app'].map(rS), ['Warung Makan Contoh', '1234', '6281200000000', '', '']);
  assert.ok(rm.sheets.Menu.d.slice(1).filter(m => m[0]).length === 10 && rm.sheets.Kasir.d.slice(1).filter(k => k[0]).length === 3, 'data contoh kembali');
});
console.log(ok + ' uji backend lulus');
