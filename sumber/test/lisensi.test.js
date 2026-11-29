// Uji alat Lisensi.gs: kode yang dibuat di Apps Script lolos pemeriksaan WebCrypto seperti di aplikasi.
const fs = require('fs'), vm = require('vm'), crypto = require('crypto'), assert = require('assert');
const { load } = require('./gas-mock');
const env = load();                       // pinjam lingkungan tiruan
const ctx = env.ctx;
vm.runInContext(fs.readFileSync(__dirname + '/../lisensi/Lisensi.gs', 'utf8').replace(/function onOpen\(\)/, 'function onOpenLis()').replace(/function hash_\(/, 'function hashL_(').replace(/function hexB_\(/, 'function hexBL_('), ctx);
(async () => {
  const k = ctx.kunci_(), k2 = ctx.kunci_();
  assert.strictEqual(k.d, k2.d, 'kunci dibuat sekali lalu dipakai ulang');
  const kode = ctx.kode_('Pembeli@Gmail.com', 'Warung Bu Ani', 'LYNK-123');
  const [p, s] = kode.split('.');
  const info = JSON.parse(Buffer.from(p, 'base64url').toString());
  assert.strictEqual(info.e, 'pembeli@gmail.com');
  const key = await crypto.webcrypto.subtle.importKey('raw', Buffer.from(k.pub, 'base64url'), { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify']);
  const v = sig => crypto.webcrypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, key, Buffer.from(sig, 'base64url'), new TextEncoder().encode(p));
  assert.ok(await v(s), 'tanda tangan sah');
  const palsu = Buffer.from(JSON.stringify(Object.assign(info, { e: 'teman@gmail.com' }))).toString('base64url');
  assert.ok(!(await crypto.webcrypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, key, Buffer.from(s, 'base64url'), new TextEncoder().encode(palsu))), 'email diubah -> tidak sah');
  const r = ctx.simpanLisensi({ e: 'a@b.co', n: 'X', i: '1', w: '0812' });
  assert.ok(r.wa.startsWith('https://wa.me/62812?text='));
  assert.strictEqual(env.sheets.Lisensi.d.length, 2);
  console.log('4 uji lisensi lulus');
})().catch(e => { console.error(e); process.exit(1); });
