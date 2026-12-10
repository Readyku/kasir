#!/usr/bin/env node
// Alat rilis pembaruan otomatis Kasir Readyku (lihat RILIS.md).
//   node alat/rilis.js siapkan                       -> salin Code.gs ke deploy/pembaruan/kasir-<REV>.js, cetak baris untuk ditandatangani
//   node alat/rilis.js terbit <tanda-tangan> <stabil|uji> "<catatan>"   -> cek tanda tangan, tulis deploy/pembaruan/kasir.json
//   node alat/rilis.js status                        -> isi kasir.json sekarang
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const AKAR = path.join(__dirname, '..'), SUMBER = path.join(AKAR, 'app/apps-script/Code.gs'), KELUAR = path.join(AKAR, 'deploy/pembaruan');
const DAFTAR = path.join(KELUAR, 'kasir.json');
const kode = fs.readFileSync(SUMBER, 'utf8');
const REV = Number((kode.match(/^var REV = (\d+);/m) || [])[1]), VERSI = (kode.match(/^var VERSI = '([^']+)'/m) || [])[1];
const PUB = (kode.match(/^var PEMB_PUB = '([^']+)'/m) || [])[1];
if (!REV || !PUB) throw new Error('REV / PEMB_PUB tidak ditemukan di Code.gs');
if (!/\nmuatPembaruan_\(\);\s*$/.test(kode)) throw new Error('baris terakhir Code.gs harus muatPembaruan_();');
const sha = t => crypto.createHash('sha256').update(t, 'utf8').digest('hex');
const berkas = 'kasir-' + REV + '.js', h = sha(kode);
const pubKey = crypto.createPublicKey({ key: { kty: 'EC', crv: 'P-256', x: Buffer.from(PUB, 'base64url').subarray(1, 33).toString('base64url'), y: Buffer.from(PUB, 'base64url').subarray(33).toString('base64url') }, format: 'jwk' });
const sah = (rev, hash, sig) => { try { return crypto.verify('sha256', Buffer.from('RILIS-KASIR|' + rev + '|' + hash), { key: pubKey, dsaEncoding: 'ieee-p1363' }, Buffer.from(sig, 'base64url')); } catch (e) { return false; } };
const baca = () => (fs.existsSync(DAFTAR) ? JSON.parse(fs.readFileSync(DAFTAR, 'utf8')) : { produk: 'Kasir Readyku' });
const [aksi, sig, saluran, catatan] = process.argv.slice(2);

if (aksi === 'siapkan') {
  fs.mkdirSync(KELUAR, { recursive: true });
  const tujuan = path.join(KELUAR, berkas);
  if (fs.existsSync(tujuan) && sha(fs.readFileSync(tujuan, 'utf8')) !== h) throw new Error(berkas + ' sudah ada dengan isi lain. Naikkan REV di Code.gs.');
  fs.writeFileSync(tujuan, kode);
  console.log('Versi ' + VERSI + ', rilis ' + REV + ' -> deploy/pembaruan/' + berkas + ' (' + kode.length + ' karakter)');
  console.log('Tempel baris ini di Sheet Lisensi Readyku > menu Lisensi Readyku > Tanda tangani pembaruan Kasir:');
  console.log(REV + '|' + h);
} else if (aksi === 'terbit') {
  if (!/^(stabil|uji)$/.test(saluran || '')) throw new Error('saluran harus stabil atau uji');
  const tujuan = path.join(KELUAR, berkas);
  if (!fs.existsSync(tujuan) || sha(fs.readFileSync(tujuan, 'utf8')) !== h) throw new Error('jalankan "siapkan" dulu (isi berkas rilis beda dengan Code.gs)');
  if (!sah(REV, h, sig || '')) throw new Error('tanda tangan TIDAK sah untuk rilis ' + REV + ' (sha ' + h.slice(0, 12) + '…)');
  const d = baca();
  d[saluran] = { rev: REV, versi: VERSI, file: berkas, sha: h, sig, catatan: String(catatan || '').slice(0, 300), tanggal: new Date().toISOString().slice(0, 10) };
  if (saluran === 'stabil' && d.uji && d.uji.rev < REV) d.uji = d[saluran];   // saluran uji tidak boleh tertinggal
  fs.writeFileSync(DAFTAR, JSON.stringify(d, null, 1) + '\n');
  console.log('kasir.json: ' + saluran + ' = rilis ' + REV + ' (tanda tangan sah). Commit + push deploy/pembaruan agar terbit.');
} else if (aksi === 'status') {
  const d = baca();
  ['stabil', 'uji'].forEach(s => { const x = d[s]; if (!x) return console.log(s + ': -');
    const f = path.join(KELUAR, x.file), ada = fs.existsSync(f), cocok = ada && sha(fs.readFileSync(f, 'utf8')) === x.sha;
    console.log(s + ': rilis ' + x.rev + ' ' + x.file + (cocok ? '' : ' (BERKAS TIDAK COCOK)') + (sah(x.rev, x.sha, x.sig) ? ', tanda tangan sah' : ', TANDA TANGAN TIDAK SAH') + ' · ' + x.catatan); });
  console.log('Code.gs sekarang: rilis ' + REV + ' sha ' + h.slice(0, 12) + '…');
} else console.log('Pakai: node alat/rilis.js siapkan | terbit <tanda-tangan> <stabil|uji> "<catatan>" | status');
