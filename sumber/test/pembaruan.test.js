// Uji pembaruan otomatis: Sheet pembeli mengambil kode baru yang ditandatangani Readyku, tanpa pasang ulang & tanpa Deploy.
const fs = require('fs'), vm = require('vm'), crypto = require('crypto'), assert = require('assert');
const { load } = require('./gas-mock');

const SUMBER = fs.readFileSync(__dirname + '/../app/apps-script/Code.gs', 'utf8');
const PUB_ASLI = SUMBER.match(/var PEMB_PUB = '([^']+)'/)[1];
const kunci = () => {
  const { privateKey, publicKey } = crypto.generateKeyPairSync('ec', { namedCurve: 'P-256' }), j = publicKey.export({ format: 'jwk' });
  return { priv: privateKey, pub: Buffer.concat([Buffer.from([4]), Buffer.from(j.x, 'base64url'), Buffer.from(j.y, 'base64url')]).toString('base64url') };
};
const K = kunci(), PALSU = kunci();
const sha = t => crypto.createHash('sha256').update(t, 'utf8').digest('hex');
const tanda = (rev, h, k = K) => crypto.sign('sha256', Buffer.from('RILIS-KASIR|' + rev + '|' + h), { key: k.priv, dsaEncoding: 'ieee-p1363' }).toString('base64url');
// Kode rilis = Code.gs dengan nomor rilis lain (+ tambahan sebelum baris terakhir), kunci publik uji.
const kode = (rev, tambah = '') => {
  const s = SUMBER.replace(PUB_ASLI, K.pub).replace(/var REV = \d+;/, 'var REV = ' + rev + ';');
  const i = s.lastIndexOf('muatPembaruan_();');
  return s.slice(0, i) + 'function penandaRilis_() { return "rilis-' + rev + '"; }\n' + tambah + '\n' + s.slice(i);
};
// Web Readyku tiruan: daftar rilis + berkas kode.
function web() {
  const w = { berkas: {}, daftar: {}, terbit(saluran, rev, isi, ubah = {}) {
    const f = 'kasir-' + rev + '.js'; w.berkas[f] = isi;
    w.daftar[saluran] = Object.assign({ rev, file: f, sha: sha(isi), sig: tanda(rev, sha(isi)), catatan: 'Perbaikan uji ' + rev }, ubah);
  } };
  w.layani = url => {
    const nama = url.replace(/^.*\/pembaruan\//, '').replace(/\?.*$/, '');
    if (nama === 'kasir.json') return { code: 200, body: JSON.stringify(w.daftar) };
    return w.berkas[nama] !== undefined ? { code: 200, body: w.berkas[nama] } : { code: 404, body: 'Not found' };
  };
  return w;
}
// Satu "eksekusi" Apps Script: muat ulang skrip dengan Script Properties & cache yang sama.
const jalan = (bersama, w, o = {}) => load(Object.assign({ props: bersama.props, cache: bersama.cache, sheets: bersama.sheets, kode: o.kode || kode(1), web: w.layani, tanpaStruktur: true }, o));

let ok = 0;
const t = (nama, f) => { f(); ok++; console.log('  lulus: ' + nama); };

t('rilis baru diunduh, dicek SHA-256 + tanda tangan, lalu dipakai pada eksekusi berikutnya tanpa Deploy', () => {
  const w = web(); w.terbit('stabil', 2, kode(2));
  const a = load({ kode: kode(1), web: w.layani });
  assert.strictEqual(a.ctx.REV, 1);
  const s = a.ctx.cekPembaruan_(true);
  assert.strictEqual(s.unduh, 2); assert.strictEqual(s.rev, 1); assert.strictEqual(s.err, '');
  assert.ok(Number(a.props.get('pb_n')) >= 3, 'kode dipotong ke beberapa Script Properties');
  assert.ok([...a.props.keys()].filter(k => /^pb_\d+$/.test(k)).every(k => a.props.get(k).length <= 8000));
  assert.ok(a.sheets.Log.d.some(r => r[1] === 'Pembaruan diunduh' && /Rilis 2/.test(r[4])));
  assert.ok(/sudah diunduh dan dipakai/.test(a.ctx.teksPembaruan_(s)));
  const b = jalan(a, w);
  assert.strictEqual(b.ctx.REV, 2); assert.strictEqual(b.ctx.penandaRilis_(), 'rilis-2'); assert.strictEqual(b.ctx.revBawaan_(), 1);
  assert.deepStrictEqual(JSON.parse(b.ctx.doGet({ parameter: { v: '1' } }).text), { ok: true, be: '1.5', rev: 2 });
  const c = jalan({ props: a.props, cache: new Map(), sheets: a.sheets }, w);   // cache habis: dibaca dari Script Properties
  assert.strictEqual(c.ctx.REV, 2);
  assert.strictEqual(c.ctx.cekPembaruan_(true).unduh, 2, 'sudah terbaru: tidak mengunduh lagi');
});

t('tanda tangan palsu, isi diubah, atau SHA tidak cocok: ditolak, kode lama tetap jalan', () => {
  const kasus = [
    ['tanda tangan kunci lain', w => w.terbit('stabil', 2, kode(2), { sig: tanda(2, sha(kode(2)), PALSU) }), /tanda tangan/],
    ['isi diubah setelah ditandatangani', w => { w.terbit('stabil', 2, kode(2)); const jahat = kode(2, 'function curi_() {}'); w.berkas['kasir-2.js'] = jahat; w.daftar.stabil.sha = sha(jahat); }, /tanda tangan/],
    ['SHA daftar tidak cocok', w => { w.terbit('stabil', 2, kode(2)); w.berkas['kasir-2.js'] += '\n// ubah'; }, /tidak cocok/],
    ['nomor rilis ditukar', w => { w.terbit('stabil', 2, kode(2)); w.daftar.stabil.rev = 3; w.daftar.stabil.file = 'kasir-2.js'; }, /tanda tangan/],
    ['nama berkas aneh', w => { w.terbit('stabil', 2, kode(2)); w.daftar.stabil.file = '../../evil.js'; }, /tidak dikenali/],
    ['berkas tidak ada', w => { w.terbit('stabil', 2, kode(2)); delete w.berkas['kasir-2.js']; }, /tidak terbaca/]
  ];
  kasus.forEach(([nama, siapkan, pola]) => {
    const w = web(); siapkan(w);
    const a = load({ kode: kode(1), web: w.layani }), s = a.ctx.cekPembaruan_(true);
    assert.ok(pola.test(s.err), nama + ': ' + s.err); assert.strictEqual(s.unduh, 0, nama);
    assert.strictEqual(jalan(a, w).ctx.REV, 1, nama + ': tetap rilis 1');
  });
});

t('rilis yang rusak (sintaks / gagal jalan) tidak dipasang; yang gagal saat dijalankan ditandai dan dilewati', () => {
  const w = web(); w.terbit('stabil', 2, kode(2).replace('function penandaRilis_()', 'function penandaRilis_( {'));
  const a = load({ kode: kode(1), web: w.layani }); let s = a.ctx.cekPembaruan_(true);
  assert.ok(s.err && s.unduh === 0, 'sintaks rusak: ' + s.err);
  w.terbit('stabil', 2, kode(2, 'throw new Error("rusak di atas");')); s = a.ctx.cekPembaruan_(true);
  assert.ok(/rusak di atas/.test(s.err) && s.unduh === 0, 'gagal saat uji jalan');
  w.terbit('stabil', 2, kode(2, 'var REV = 7;')); s = a.ctx.cekPembaruan_(true);
  assert.ok(/uji jalan/.test(s.err), 'nomor di dalam kode harus sama dengan daftar');
  // Kode tersimpan yang ternyata gagal saat dijalankan sungguhan: ditandai buruk, kembali ke kode bawaan, tidak diunduh ulang.
  const b = load({ kode: kode(1), web: w.layani });
  b.ctx.simpanPembaruan_(b.ctx.props_(), 3, 'throw new Error("meledak");', { sig: 'x' });
  const c = jalan(b, w);
  assert.strictEqual(c.ctx.REV, 1); assert.strictEqual(b.props.get('pb_buruk'), '3'); assert.ok(/meledak/.test(b.props.get('pb_err')));
  w.terbit('stabil', 3, kode(3)); b.props.set('pb_rev', '3');
  assert.ok(/gagal dijalankan/.test(c.ctx.cekPembaruan_(true).err), 'tidak dicoba ulang sampai ada rilis baru');
  assert.strictEqual(jalan(b, w).ctx.REV, 1);
  w.terbit('stabil', 4, kode(4)); assert.strictEqual(c.ctx.cekPembaruan_(true).unduh, 4, 'rilis perbaikan berikutnya terpasang');
  assert.strictEqual(jalan(b, w).ctx.REV, 4);
});

t('tarik rilis: daftar kembali ke rilis lama -> Sheet kembali ke kode bawaan / rilis yang ditunjuk', () => {
  const w = web(); w.terbit('stabil', 3, kode(3));
  const a = load({ kode: kode(1), web: w.layani }); a.ctx.cekPembaruan_(true);
  assert.strictEqual(jalan(a, w).ctx.REV, 3);
  w.terbit('stabil', 2, kode(2)); jalan(a, w).ctx.cekPembaruan_(true);
  assert.strictEqual(jalan(a, w).ctx.REV, 2, 'turun ke rilis 2');
  w.terbit('stabil', 1, kode(1)); jalan(a, w).ctx.cekPembaruan_(true);
  assert.strictEqual(a.props.get('pb_rev'), undefined); assert.strictEqual(jalan(a, w).ctx.REV, 1, 'kembali ke kode bawaan');
  assert.ok(![...a.props.keys()].some(k => /^pb_\d+$/.test(k)), 'potongan kode dibersihkan');
});

t('saluran Uji (toko pilot) dapat rilis lebih dulu; Setelan Tidak = tidak memeriksa sendiri', () => {
  const w = web(); w.terbit('stabil', 2, kode(2)); w.terbit('uji', 3, kode(3));
  const set = (x, v) => { const r = x.sheets.Setelan.d.find(r => r[0] === 'Pembaruan otomatis'); r[1] = v; x.ctx.CTX = {}; };
  const a = load({ kode: kode(1), web: w.layani });
  assert.strictEqual(a.sheets.Setelan.d.find(r => r[0] === 'Pembaruan otomatis')[1], 'Ya', 'baris Setelan baru');
  assert.strictEqual(a.ctx.cekPembaruan_(true).unduh, 2);
  set(a, 'Uji'); assert.strictEqual(a.ctx.cekPembaruan_(true).unduh, 3);
  const b = load({ kode: kode(1), web: w.layani }); set(b, 'Tidak'); b.opts.unduhan = [];
  assert.strictEqual(b.ctx.cekPembaruan_(), null); assert.strictEqual(b.opts.unduhan.length, 0);
  assert.strictEqual(b.ctx.cekPembaruan_(true).unduh, 2, 'tombol Periksa tetap bisa');
  // simpan dari aplikasi Owner: Uji tetap Uji saat dinyalakan
  set(a, 'Uji'); assert.strictEqual(a.ctx.aturNilai_('Pembaruan otomatis', true).v, 'Uji');
  set(a, 'Ya'); assert.strictEqual(a.ctx.aturNilai_('Pembaruan otomatis', true).v, 'Ya');
  assert.strictEqual(a.ctx.aturNilai_('Pembaruan otomatis', false).v, 'Tidak');
});

t('pemeriksaan otomatis paling sering tiap 3 jam, hanya dari aplikasi Kasir/Owner dan pemicu jam-an', () => {
  const w = web(); w.terbit('stabil', 2, kode(2));
  const a = load({ kode: kode(1), web: w.layani }); a.ctx.mulai && 0;
  const key = String(a.sheets.Setelan.d.find(r => r[0] === 'Kunci toko')[1] || ''); a.ctx.siapkanKasir();
  const k = String(a.sheets.Setelan.d.find(r => r[0] === 'Kunci toko')[1]);
  a.opts.unduhan = [];
  a.ctx.doGet({ parameter: { v: '1' } }); a.ctx.doGet({ parameter: {} });
  assert.strictEqual(a.opts.unduhan.length, 0, 'halaman /exec dan ?v=1 tidak memeriksa');
  a.ctx.doGet({ parameter: { k } });
  assert.ok(a.opts.unduhan.length === 2 && a.props.get('pb_rev') === '2', 'sinkron kasir memicu pemeriksaan + unduhan');
  a.ctx.doGet({ parameter: { k } }); a.ctx.jadwalPerJam();
  assert.strictEqual(a.opts.unduhan.length, 2, 'dalam 3 jam tidak memeriksa lagi');
  a.cache.delete('pb_cek'); a.ctx.jadwalPerJam();
  assert.strictEqual(a.opts.unduhan.length, 3, 'pemicu jam-an memeriksa setelah jeda habis');
  void key;
});

t('migrasi per rilis jalan sekali; sheet/Setelan baru ditambah otomatis', () => {
  const w = web(); w.terbit('stabil', 2, kode(2, "MIGRASI[2] = function () { setSet_('Nama toko', 'Sudah dimigrasi'); };\nSET_ROWS.push(['Fitur baru rilis 2', 'Ya', 'contoh']);"));
  const a = load({ kode: kode(1), web: w.layani }); a.ctx.siapkanKasir();
  const k = String(a.sheets.Setelan.d.find(r => r[0] === 'Kunci toko')[1]), nama = () => a.sheets.Setelan.d.find(r => r[0] === 'Nama toko')[1];
  jalan(a, w, { tanpaStruktur: false }).ctx.doGet({ parameter: { k } });
  assert.strictEqual(a.props.get('migrasi_rev'), '1', 'pasang baru: tidak menjalankan migrasi lama');
  a.ctx.cekPembaruan_(true);
  const b = jalan(a, w); b.ctx.doGet({ parameter: { k } });
  assert.strictEqual(nama(), 'Sudah dimigrasi'); assert.strictEqual(a.props.get('migrasi_rev'), '2');
  assert.ok(a.sheets.Setelan.d.some(r => r[0] === 'Fitur baru rilis 2'), 'Setelan baru muncul');
  a.sheets.Setelan.d.find(r => r[0] === 'Nama toko')[1] = 'Diubah owner';
  jalan(a, w).ctx.doGet({ parameter: { k } });
  assert.strictEqual(nama(), 'Diubah owner', 'migrasi tidak diulang');
});

t('aplikasi Owner: status di tab Atur, tombol Periksa hanya untuk owner; menu Sheet', () => {
  const w = web(); w.terbit('stabil', 2, kode(2));
  const a = load({ kode: kode(1), web: w.layani });
  const tOwn = a.ctx.tokenBaru_({ r: 'owner', n: 'Owner' }, 'HP'), tMgr = a.ctx.tokenBaru_({ r: 'manager', n: 'Sari' }, 'HP2');
  assert.strictEqual(a.ctx.ownerPost_({ act: 'pemb', t: tMgr }).err, 'hak');
  const r = a.ctx.ownerPost_({ act: 'pemb', t: tOwn });
  assert.ok(r.ok && r.pemb.unduh === 2);
  const d = a.ctx.aturData_({ r: 'owner', n: 'Owner' });
  assert.strictEqual(d.pemb.rev, 1); assert.strictEqual(d.pemb.unduh, 2); assert.strictEqual(d.set['Pembaruan otomatis'], 'Ya');
  assert.strictEqual(a.ctx.ownerCfg_({ r: 'owner', n: 'Owner' }).rev, 1);
  assert.strictEqual(a.ctx.config_().rev, 1);
  a.opts.alerts = []; a.ctx.periksaPembaruan();
  assert.ok(/rilis 1\. Rilis 2 sudah diunduh/.test(a.opts.alerts[0]), a.opts.alerts[0]);
});

t('tanda tangan dari Sheet Lisensi Readyku sah di Sheet pembeli (kunci publik asli)', () => {
  const env = load(); const ctx = env.ctx;
  vm.runInContext(fs.readFileSync(__dirname + '/../lisensi/Lisensi.gs', 'utf8').replace(/function onOpen\(\)/, 'function onOpenLis()').replace(/function hash_\(/, 'function hashL_(').replace(/function hexB_\(/, 'function hexBL_('), ctx);
  const k = ctx.kunci_(), isi = kode(5), h = sha(isi), r = ctx.sahkanRilis_('5|' + h);
  assert.strictEqual(r.rev, 5); assert.strictEqual(r.sha, h);
  ctx.PEMB_PUB = k.pub;
  assert.ok(ctx.verifRilis_(5, h, r.sig)); assert.ok(!ctx.verifRilis_(6, h, r.sig)); assert.ok(!ctx.verifRilis_(5, sha('x'), r.sig));
  assert.throws(() => ctx.sahkanRilis_('5|abc'), /format/);
  assert.ok(env.sheets['Rilis Kasir'].d.length === 2, 'dicatat di sheet Rilis Kasir');
  // tanda tangan rilis tidak bisa dipakai sebagai lisensi (pesan diawali RILIS-KASIR)
  ctx.PEMB_PUB = PUB_ASLI;
  const t0 = Date.now(); assert.ok(!ctx.verifRilis_(5, h, r.sig)); console.log('    (cek tanda tangan ' + (Date.now() - t0) + ' ms di Node)');
});

t('Sheet master: siapkanMasterReadyku menghapus kode pembaruan yang tersimpan', () => {
  const w = web(); w.terbit('stabil', 2, kode(2));
  const a = load({ kode: kode(1), web: w.layani }); a.ctx.cekPembaruan_(true);
  assert.ok(a.props.get('pb_rev')); a.ctx.siapkanMasterReadyku();
  assert.ok(![...a.props.keys()].some(k => /^pb_/.test(k)));
});

console.log(ok + ' uji pembaruan otomatis lulus');
