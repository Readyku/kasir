// Server uji: menyajikan aplikasi (port 8788) dan tiruan Apps Script dengan Code.gs asli (port 8789).
const http = require('http'), fs = require('fs'), path = require('path');
const { load } = require('./gas-mock');
const crypto = require('crypto');
const TK = crypto.generateKeyPairSync('ec', { namedCurve: 'P-256' });   // kunci lisensi khusus uji
const TPUB = TK.publicKey.export({ format: 'jwk' }), TPUB_RAW = Buffer.concat([Buffer.from([4]), Buffer.from(TPUB.x, 'base64url'), Buffer.from(TPUB.y, 'base64url')]).toString('base64url');
function lisensi(email) { const p = Buffer.from(JSON.stringify({ e: email, n: 'Toko Uji', i: 'UJI-1', t: '2026-11-29' })).toString('base64url'); return p + '.' + crypto.sign('sha256', Buffer.from(p), { key: TK.privateKey, dsaEncoding: 'ieee-p1363' }).toString('base64url'); }
function fresh() { const g = load(); g.sheets.Setelan.d.find(x => x[0] === 'Kode lisensi')[1] = lisensi('pemilik@gmail.com'); return g; }
let G = fresh(), ctl = { fail: 0, lost: 0, down: false };
const setv = n => String(G.sheets.Setelan.d.find(r => r[0] === n)[1]);
const key = () => setv('Kunci toko');
const APP = path.join(__dirname, '../app');
const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
http.createServer((q, r) => {
  let p = decodeURIComponent(new URL(q.url, 'http://x').pathname).replace(/^\/kasir/, '');
  if (p === '' ) { r.writeHead(301, { Location: '/kasir/' }); return r.end(); }
  if (p.endsWith('/')) p += 'index.html';
  const f = path.join(APP, p);
  if (!f.startsWith(APP) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-cache' });
  if (p === '/lib.js') return r.end(fs.readFileSync(f, 'utf8').replace(/const LIC_PUB = '[^']*'/, "const LIC_PUB = '" + TPUB_RAW + "'"));
  fs.createReadStream(f).pipe(r);
}).listen(8788);
http.createServer((q, r) => {
  const u = new URL(q.url, 'http://x'), cors = { 'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json' };
  if (u.pathname === '/__ctl') { // kendali uji
    const a = Object.fromEntries(u.searchParams);
    if (a.reset) { G = fresh(); }
    if (a.menu) { // menu besar untuk uji beban
      const cats = ['Makanan', 'Minuman', 'Camilan', 'Paket', 'Kopi', 'Jus', 'Roti', 'Tambahan'], M = G.sheets.Menu.d;
      M.length = 1;
      for (let i = 0; i < +a.menu; i++) M.push(['M' + String(i).padStart(3, '0'), cats[i % 8], 'Menu uji ' + (i + 1) + ' ' + ['ayam', 'nasi', 'teh', 'kopi', 'roti', 'jus', 'mie', 'tahu'][i % 8], 5000 + (i % 20) * 1000, 'Ya', i % 3 ? '' : 'Ukuran', i % 3 ? '' : 'Kecil, Besar +3000', '', '', i % 5 ? '' : 500, i % 5 ? '' : 20, '', 'Ya', '']);
    }
    if (a.set) { const i = a.set.indexOf(':'), n = a.set.slice(0, i), v = a.set.slice(i + 1); G.sheets.Setelan.d.find(x => x[0] === n)[1] = v; }
    if (a.lic) G.sheets.Setelan.d.find(x => x[0] === 'Kode lisensi')[1] = a.lic === 'ok' ? lisensi('pemilik@gmail.com') : lisensi('orang.lain@gmail.com');
    if (a.stok) { const [k, n] = a.stok.split(':'); G.sheets.Menu.d.find(x => x[0] === k)[9] = n === '' ? '' : +n; }
    if (a.foto) { const [k, u] = a.foto.split('|'); G.sheets.Menu.d.find(x => x[0] === k)[11] = u; }
    if (a.fail !== undefined) ctl.fail = +a.fail; if (a.lost !== undefined) ctl.lost = +a.lost; if (a.down !== undefined) ctl.down = a.down === '1';
    if (a.price) { const [k, h] = a.price.split(':'); G.sheets.Menu.d.find(x => x[0] === k)[3] = +h; }
    if (a.mode) G.sheets.Setelan.d.find(x => x[0] === 'Mode')[1] = a.mode;
    if (a.stokmin) { const [k, n] = a.stokmin.split(':'); G.sheets.Menu.d.find(x => x[0] === k)[10] = n === '' ? '' : +n; }
    if (a.clearfetched) G.opts.fetched.length = 0;
    if (a.imgfile) { const [k, f] = a.imgfile.split('|'), data = 'data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64'), h = G.ctx.simpanGambar_(k === 'QRIS' ? 'qris' : 'm:' + k, data);
      if (k === 'QRIS') G.sheets.Setelan.d.find(x => x[0] === 'Link gambar QRIS')[1] = h.ref; else G.sheets.Menu.d.find(x => x[0] === k)[11] = h.ref; }
    if (a.jadwalerr !== undefined) { G.opts.triggerThrow = a.jadwalerr === '1'; if (a.jadwalerr === '1') { G.props.set('jadwal_err', '1'); G.cache.delete('jadwal_coba'); } else { G.props.delete('jadwal_err'); G.cache.delete('jadwal_coba'); } }
    if (a.fetchthrow !== undefined) { if (a.fetchthrow) G.opts.fetchThrow = 'Exception: Anda tidak memiliki izin untuk memanggil UrlFetchApp.fetchAll. Izin yang diperlukan: https://www.googleapis.com/auth/script.external_request'; else delete G.opts.fetchThrow; }
    if (a.run === 'tes') G.ctx.tesNotifikasi();
    if (a.run === 'ringkas') G.ctx.ringkasanSekarang();
    if (a.barcode) { const [k, b] = a.barcode.split(':'); G.sheets.Menu.d.find(x => x[0] === k)[14] = b; }
    r.writeHead(200, cors);
    const sl = n => G.sheets[n].d.slice(1);
    return r.end(JSON.stringify({ key: key(), okey: setv('Kunci owner'), pkey: setv('Kunci pesan'), trx: sl('Transaksi'), item: sl('Item'), shift: sl('Shift'), sesi: sl('Sesi'), onl: sl('Pesanan Online'), notif: sl('Notifikasi'), sub: sl('Langganan Notif'), log: sl('Log'), menu: sl('Menu'), fetched: G.opts.fetched.map(f => f.url), keluar: sl('Uang Keluar'), kasbon: sl('Kasbon'), lunas: sl('Pelunasan Kasbon'), kasir: sl('Kasir'), gambar: (G.sheets.Gambar ? G.sheets.Gambar.d.slice(1) : []).map(x => [x[0], x[1], String(x[2] || '').length + String(x[3] || '').length + String(x[4] || '').length]), setelan: Object.fromEntries(G.sheets.Setelan.d.slice(1).map(x => [x[0], x[1]])) }));
  }
  if (ctl.down) { q.socket.destroy(); return; }
  let body = '';
  q.on('data', c => body += c).on('end', () => {
    if (Math.random() < ctl.fail) { r.writeHead(500, cors); return r.end('{"ok":false,"err":"server"}'); }
    const out = q.method === 'POST' ? G.ctx.doPost({ postData: { contents: body } }) : G.ctx.doGet({ parameter: Object.fromEntries(u.searchParams) });
    if (Math.random() < ctl.lost) { q.socket.destroy(); return; } // tersimpan tapi balasan hilang
    r.writeHead(200, cors); r.end(out.text);
  });
}).listen(8789);
console.log('server uji siap');
