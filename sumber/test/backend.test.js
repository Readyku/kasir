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
console.log(ok + ' uji backend lulus');
