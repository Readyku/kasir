/**
 * Kasir Readyku - backend Google Sheet
 * Readyku - Ready to use templates (readyku.id)
 *
 * Cara pasang (ringkas):
 * 1. Menu Ekstensi > Apps Script, tempel kode ini, Simpan.
 * 2. Terapkan > Deployment baru > Jenis: Aplikasi web.
 *    Jalankan sebagai: Saya. Yang memiliki akses: Siapa saja. Terapkan, lalu izinkan akses.
 * 3. Kembali ke Sheet, muat ulang, lalu menu Readyku > Siapkan Kasir.
 */

var APP_URL = 'https://readyku.github.io/kasir/'; // alamat aplikasi Kasir
var SH = { SET: 'Setelan', MENU: 'Menu', KASIR: 'Kasir', TRX: 'Transaksi', ITEM: 'Item', SHIFT: 'Shift', RING: 'Ringkasan', RESEP: 'Resep Stok' };
var H = {
  MENU: ['Kode', 'Kategori', 'Nama', 'Harga', 'Aktif', 'Pilihan 1', 'Isi pilihan 1', 'Pilihan 2', 'Isi pilihan 2'],
  KASIR: ['Nama', 'PIN', 'Aktif'],
  TRX: ['ID', 'Tanggal', 'Jam', 'Perangkat', 'Kasir', 'Jenis', 'Pelanggan', 'Metode', 'Total', 'Dibayar', 'Status', 'Diterima'],
  ITEM: ['ID transaksi', 'Tanggal', 'Kode', 'Nama', 'Pilihan', 'Catatan', 'Qty', 'Harga', 'Subtotal', 'Status'],
  SHIFT: ['ID', 'Perangkat', 'Kasir', 'Buka', 'Tutup', 'Modal', 'Tunai', 'QRIS', 'Transfer', 'Uang laci', 'Selisih', 'Jumlah pesanan'],
  RESEP: ['Kode menu', 'SKU barang (Manajer Stok)', 'Nama barang', 'Qty per porsi', 'Satuan']
};
var SET_ROWS = [
  ['Nama toko', 'Warung Makan Contoh', 'Tampil di struk'],
  ['Mode', 'Sendiri', 'Sendiri = owner jadi kasir. Karyawan = kasir masuk pakai nama + PIN'],
  ['WA owner', '6281200000000', 'Format 62xxx, untuk ringkasan tutup shift'],
  ['PIN owner', '1234', 'Untuk membatalkan pesanan dan membuka setelan di Kasir'],
  ['Kunci toko', '', 'Dibuat otomatis. Jangan dibagikan selain lewat Link Kasir'],
  ['URL web app', '', 'Diisi otomatis. Isi manual hanya bila diminta'],
  ['Link Kasir', '', 'Buka link ini di HP/tablet kasir'],
  ['Akun tunai (Buku Kas)', 'Kas Tunai', 'Nama akun di template Buku Kas & Laba Rugi untuk uang tunai'],
  ['Akun QRIS (Buku Kas)', 'QRIS / E-wallet', 'Nama akun di Buku Kas untuk pembayaran QRIS'],
  ['Akun transfer (Buku Kas)', 'Bank 1', 'Nama akun di Buku Kas untuk transfer bank'],
  ['Kategori penjualan (Buku Kas)', 'Penjualan Produk', 'Kategori pemasukan di Buku Kas'],
  ['Kanal (Buku Kas)', 'Offline / Toko', 'Kanal penjualan di Buku Kas'],
  ['Nama toko (Profit Seller)', 'Toko Offline', 'Profil toko di template Profit Seller (platform Lainnya)']
];

/* ================= Menu di Google Sheet ================= */
function onOpen() {
  SpreadsheetApp.getUi().createMenu('Readyku')
    .addItem('Siapkan Kasir', 'siapkanKasir')
    .addSeparator()
    .addItem('Ekspor ke Manajer Stok Barang', 'eksporStok')
    .addItem('Ekspor ke Kalkulator HPP', 'eksporHPP')
    .addItem('Ekspor ke Buku Kas & Laba Rugi', 'eksporKas')
    .addItem('Ekspor ke Profit Seller', 'eksporProfit')
    .addSeparator()
    .addItem('Buat struktur sheet', 'buatStruktur')
    .addToUi();
}

function buatStruktur() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var s = ensureSheet_(ss, SH.SET, ['Setelan', 'Isi', 'Keterangan']);
  if (s.getLastRow() < 2) s.getRange(2, 1, SET_ROWS.length, 3).setValues(SET_ROWS);
  else {
    var ada = setMap_().row;
    SET_ROWS.forEach(function (r) { if (!ada[r[0]]) s.getRange(s.getLastRow() + 1, 1, 1, 3).setValues([r]); });
  }
  var m = ensureSheet_(ss, SH.MENU, H.MENU);
  if (m.getLastRow() < 2) m.getRange(2, 1, CONTOH_MENU.length, H.MENU.length).setValues(CONTOH_MENU);
  var k = ensureSheet_(ss, SH.KASIR, H.KASIR);
  if (k.getLastRow() < 2) k.getRange(2, 1, 2, 3).setValues([['Dina', '1111', 'Ya'], ['Rudi', '2222', 'Ya']]);
  ensureSheet_(ss, SH.TRX, H.TRX);
  ensureSheet_(ss, SH.ITEM, H.ITEM);
  ensureSheet_(ss, SH.SHIFT, H.SHIFT);
  ensureSheet_(ss, SH.RESEP, H.RESEP);
  buatRingkasan_(ss);
  formatKolom_(ss);
  kunciToko_();
  return 'ok';
}

// Tanggal tampil hari/bulan/tahun dan angka pakai pemisah ribuan, apa pun pengaturan wilayah Sheet.
function formatKolom_(ss) {
  try { ss.setSpreadsheetTimeZone('Asia/Jakarta'); } catch (e) {}
  var f = [[SH.TRX, 3, '@'], [SH.SHIFT, 4, '@'], [SH.SHIFT, 5, '@'], [SH.TRX, 2, 'dd/mm/yyyy'], [SH.TRX, 12, 'dd/mm/yyyy hh:mm'], [SH.TRX, 9, '#,##0'], [SH.TRX, 10, '#,##0'],
    [SH.ITEM, 2, 'dd/mm/yyyy'], [SH.ITEM, 8, '#,##0'], [SH.ITEM, 9, '#,##0'], [SH.MENU, 4, '#,##0'],
    [SH.SHIFT, 6, '#,##0'], [SH.SHIFT, 7, '#,##0'], [SH.SHIFT, 8, '#,##0'], [SH.SHIFT, 9, '#,##0'], [SH.SHIFT, 10, '#,##0'], [SH.SHIFT, 11, '#,##0'],
    [SH.RING, 2, '#,##0']];
  f.forEach(function (x) {
    var sh = ss.getSheetByName(x[0]);
    if (sh) sh.getRange(2, x[1], Math.max(sh.getMaxRows() - 1, 1), 1).setNumberFormat(x[2]);
  });
  var r = ss.getSheetByName(SH.RING);
  if (r) r.getRange(2, 2).setNumberFormat('dd/mm/yyyy');
}

var CONTOH_MENU = [
  ['AYG', 'Makanan', 'Ayam geprek', 18000, 'Ya', 'Level pedas', '0, 1, 2, 3, 5', '', ''],
  ['NSG', 'Makanan', 'Nasi goreng', 17000, 'Ya', 'Porsi', 'Biasa, Spesial +5000', '', ''],
  ['MIG', 'Makanan', 'Mie goreng', 15000, 'Ya', 'Porsi', 'Biasa, Spesial +5000', '', ''],
  ['SOT', 'Makanan', 'Soto ayam', 16000, 'Ya', '', '', '', ''],
  ['ETH', 'Minuman', 'Es teh', 5000, 'Ya', 'Rasa', 'Manis, Tawar', '', ''],
  ['EJR', 'Minuman', 'Es jeruk', 7000, 'Ya', '', '', '', ''],
  ['KSU', 'Minuman', 'Kopi susu', 12000, 'Ya', 'Sajian', 'Panas, Es +2000', '', ''],
  ['TLR', 'Tambahan', 'Telur ceplok', 4000, 'Ya', '', '', '', ''],
  ['NSP', 'Tambahan', 'Nasi putih', 5000, 'Ya', '', '', '', ''],
  ['KRP', 'Tambahan', 'Kerupuk', 2000, 'Ya', '', '', '', '']
];

function ensureSheet_(ss, name, header) {
  var sh = ss.getSheetByName(name);
  if (!sh) sh = ss.insertSheet(name);
  if (sh.getLastRow() < 1) {
    sh.getRange(1, 1, 1, header.length).setValues([header]);
    sh.getRange(1, 1, 1, header.length).setFontWeight('bold').setBackground('#0E7C6E').setFontColor('#ffffff');
    sh.setFrozenRows(1);
  }
  return sh;
}

function buatRingkasan_(ss) {
  var sh = ss.getSheetByName(SH.RING);
  if (sh) return;
  sh = ss.insertSheet(SH.RING);
  var rows = [
    ['Ringkasan', ''],
    ['Tanggal', '=TODAY()'],
    ['Omzet hari ini', '=SUMIFS(Transaksi!I:I,Transaksi!B:B,B2,Transaksi!K:K,"OK")'],
    ['Pesanan hari ini', '=COUNTIFS(Transaksi!B:B,B2,Transaksi!K:K,"OK")'],
    ['Tunai hari ini', '=SUMIFS(Transaksi!I:I,Transaksi!B:B,B2,Transaksi!K:K,"OK",Transaksi!H:H,"TUNAI")'],
    ['QRIS hari ini', '=SUMIFS(Transaksi!I:I,Transaksi!B:B,B2,Transaksi!K:K,"OK",Transaksi!H:H,"QRIS")'],
    ['Transfer hari ini', '=SUMIFS(Transaksi!I:I,Transaksi!B:B,B2,Transaksi!K:K,"OK",Transaksi!H:H,"TRANSFER")'],
    ['Dibatalkan hari ini', '=COUNTIFS(Transaksi!B:B,B2,Transaksi!K:K,"BATAL")'],
    ['Omzet bulan ini', '=SUMIFS(Transaksi!I:I,Transaksi!B:B,">="&EOMONTH(B2,-1)+1,Transaksi!B:B,"<="&EOMONTH(B2,0),Transaksi!K:K,"OK")']
  ];
  sh.getRange(1, 1, rows.length, 2).setValues(rows);
  sh.getRange(1, 1, 1, 2).setFontWeight('bold');
}

function setMap_() {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.SET);
  var v = sh.getRange(2, 1, Math.max(sh.getLastRow() - 1, 1), 2).getValues();
  var map = {}, row = {};
  for (var i = 0; i < v.length; i++) { map[String(v[i][0]).trim()] = v[i][1]; row[String(v[i][0]).trim()] = i + 2; }
  return { v: map, row: row, sh: sh };
}
function setSet_(name, value) {
  var m = setMap_();
  if (m.row[name]) m.sh.getRange(m.row[name], 2).setValue(value);
}
function kunciToko_() {
  var m = setMap_();
  var k = String(m.v['Kunci toko'] || '');
  if (!k) { k = Utilities.getUuid().replace(/-/g, '').slice(0, 20); setSet_('Kunci toko', k); }
  return k;
}

function siapkanKasir() {
  buatStruktur();
  var ui = SpreadsheetApp.getUi();
  var m = setMap_();
  var url = String(m.v['URL web app'] || '').trim();
  var pola = /^https:\/\/script\.google\.com\/macros\/s\/[\w-]+\/exec$/;
  if (!pola.test(url)) {
    var r = ui.prompt('Tempel URL aplikasi web',
      'Di Apps Script: Terapkan > Kelola deployment > salin URL Aplikasi web (berakhiran /exec), lalu tempel di sini.', ui.ButtonSet.OK_CANCEL);
    if (r.getSelectedButton() !== ui.Button.OK) return;
    url = String(r.getResponseText()).trim();
    if (!pola.test(url)) {
      ui.alert('URL belum benar', 'URL harus diawali https://script.google.com/macros/s/ dan berakhiran /exec. Kalau belum ada, buat dulu: Terapkan > Deployment baru > Aplikasi web (akses: Siapa saja).', ui.ButtonSet.OK);
      return;
    }
  }
  setSet_('URL web app', url);
  var link = APP_URL + '#s=' + Utilities.base64EncodeWebSafe(JSON.stringify({ u: url, k: kunciToko_() })).replace(/=+$/, '');
  setSet_('Link Kasir', link);
  var html = HtmlService.createHtmlOutput(
    '<div style="font-family:sans-serif;font-size:14px">' +
    '<p>Buka link ini di HP atau tablet kasir, lalu pilih <b>Tambahkan ke layar utama</b>.</p>' +
    '<textarea id="l" style="width:100%;height:90px" readonly>' + link + '</textarea>' +
    '<p><button onclick="var t=document.getElementById(\'l\');t.select();document.execCommand(\'copy\');this.textContent=\'Tersalin\'">Salin link</button> ' +
    '<a target="_blank" href="https://wa.me/?text=' + encodeURIComponent('Link Kasir Readyku: ' + link) + '">Kirim lewat WhatsApp</a></p>' +
    '<p style="color:#666">Link ini berisi kunci toko. Bagikan hanya ke perangkat kasir toko kamu.</p></div>'
  ).setWidth(460).setHeight(300);
  ui.showModalDialog(html, 'Link Kasir Readyku');
}

/* ================= API untuk aplikasi Kasir ================= */
function out_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
function hash_(s) {
  var b = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, s, Utilities.Charset.UTF_8);
  return b.map(function (x) { return ('0' + (x & 255).toString(16)).slice(-2); }).join('');
}
function parseIsi_(s) {
  return String(s || '').split(',').map(function (x) { return x.trim(); }).filter(String).map(function (x) {
    var m = x.match(/^(.*?)\s*\+\s*([\d.]+)$/);
    return m ? [m[1].trim(), Number(m[2].replace(/\./g, ''))] : [x, 0];
  });
}
function config_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var set = setMap_().v, key = String(set['Kunci toko']);
  var mv = ss.getSheetByName(SH.MENU).getDataRange().getValues().slice(1);
  var menu = [];
  mv.forEach(function (r) {
    if (!r[0] || !r[2] || String(r[4]).toLowerCase() === 'tidak') return;
    var v = [];
    if (r[5] && r[6]) v.push({ l: String(r[5]), o: parseIsi_(r[6]) });
    if (r[7] && r[8]) v.push({ l: String(r[7]), o: parseIsi_(r[8]) });
    menu.push({ k: String(r[0]), c: String(r[1] || 'Lainnya'), n: String(r[2]), h: Number(r[3]) || 0, v: v });
  });
  var kasir = ss.getSheetByName(SH.KASIR).getDataRange().getValues().slice(1)
    .filter(function (r) { return r[0] && String(r[2]).toLowerCase() !== 'tidak'; })
    .map(function (r) { return { n: String(r[0]), p: hash_(key + ':' + String(r[1]).trim()) }; });
  var cfg = {
    toko: String(set['Nama toko'] || 'Toko'), mode: String(set['Mode']).toLowerCase().indexOf('karyawan') === 0 ? 'karyawan' : 'sendiri',
    wa: String(set['WA owner'] || '').replace(/\D/g, ''), po: hash_(key + ':' + String(set['PIN owner']).trim()),
    menu: menu, kasir: kasir
  };
  cfg.ver = hash_(JSON.stringify(cfg)).slice(0, 12);
  return cfg;
}

function doGet(e) {
  var p = (e && e.parameter) || {};
  if (!p.k) return HtmlService.createHtmlOutput('<p style="font-family:sans-serif">Kasir Readyku tersambung ke Sheet ini.</p>');
  var set = setMap_().v, key = String(set['Kunci toko']);
  if (p.k !== key) return out_({ ok: false, err: 'kunci' });
  if (p.a === 'dash') {
    if (p.p !== hash_(key + ':' + String(set['PIN owner']).trim())) return out_({ ok: false, err: 'pin' });
    return out_({ ok: true, d: dashboard_(p.from, p.to) });
  }
  return out_({ ok: true, cfg: config_() });
}

function doPost(e) {
  var body;
  try { body = JSON.parse(e.postData.contents); } catch (x) { return out_({ ok: false, err: 'format' }); }
  if (!body || body.k !== String(setMap_().v['Kunci toko'])) return out_({ ok: false, err: 'kunci' });
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) return out_({ ok: false, err: 'sibuk' });
  try {
    var res = terima_(body.ev || []);
    res.ok = true;
    if (body.wantCfg) res.cfg = config_();
    return out_(res);
  } finally { lock.releaseLock(); }
}

function ids_(sh) {
  var n = sh.getLastRow() - 1, map = {};
  if (n < 1) return map;
  var v = sh.getRange(2, 1, n, 1).getValues();
  for (var i = 0; i < v.length; i++) map[String(v[i][0])] = i + 2;
  return map;
}
function tgl_(s) { var p = String(s).split('-'); return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); }

function terima_(events) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var tSh = ss.getSheetByName(SH.TRX), iSh = ss.getSheetByName(SH.ITEM), sSh = ss.getSheetByName(SH.SHIFT);
  var tIds = ids_(tSh), sIds = ids_(sSh), acked = [], dup = 0, now = new Date();
  var newT = [], newI = [], newS = [], voids = [];
  for (var i = 0; i < events.length; i++) {
    var ev = events[i];
    if (ev.kind === 'trx') {
      var t = ev.t;
      if (tIds[t.id] || newT.some(function (r) { return r[0] === t.id; })) { dup++; acked.push(ev.eid); continue; }
      newT.push([t.id, tgl_(t.tgl), t.jam, t.dev, t.kasir, t.ot, t.cust || '', t.m, t.total, t.bayar, t.st || 'OK', now]);
      (t.items || []).forEach(function (c) {
        newI.push([t.id, tgl_(t.tgl), c.k, c.n, (c.lbl || []).join(', '), c.note || '', c.q, c.h + (c.add || 0), (c.h + (c.add || 0)) * c.q, t.st || 'OK']);
      });
      acked.push(ev.eid);
    } else if (ev.kind === 'void') {
      voids.push(ev.id); acked.push(ev.eid);
    } else if (ev.kind === 'shift') {
      var s = ev.s;
      if (!sIds[s.id] && !newS.some(function (r) { return r[0] === s.id; })) newS.push([s.id, s.dev, s.kasir, s.buka, s.tutup, s.modal, s.tunai, s.qris, s.tf, s.laci, s.laci - (s.modal + s.tunai), s.n]);
      else dup++;
      acked.push(ev.eid);
    }
  }
  if (newT.length) tSh.getRange(tSh.getLastRow() + 1, 1, newT.length, newT[0].length).setValues(newT);
  if (newI.length) iSh.getRange(iSh.getLastRow() + 1, 1, newI.length, newI[0].length).setValues(newI);
  if (newS.length) sSh.getRange(sSh.getLastRow() + 1, 1, newS.length, newS[0].length).setValues(newS);
  if (voids.length) {
    tIds = ids_(tSh);
    var iv = iSh.getLastRow() > 1 ? iSh.getRange(2, 1, iSh.getLastRow() - 1, 1).getValues() : [];
    voids.forEach(function (id) {
      if (tIds[id]) tSh.getRange(tIds[id], 11).setValue('BATAL');
      for (var j = 0; j < iv.length; j++) if (String(iv[j][0]) === id) iSh.getRange(j + 2, 10).setValue('BATAL');
    });
  }
  return { acked: acked, dup: dup };
}


/* ================= Bantuan tanggal ================= */
function tz_() { try { return SpreadsheetApp.getActiveSpreadsheet().getSpreadsheetTimeZone() || 'Asia/Jakarta'; } catch (e) { return 'Asia/Jakarta'; } }
function ymd_(d) { return d instanceof Date ? Utilities.formatDate(d, tz_(), 'yyyy-MM-dd') : String(d || ''); }
function jamStr_(v) { return v instanceof Date ? Utilities.formatDate(v, tz_(), 'HH:mm') : String(v || ''); }
function dari_(s) { var p = String(s).split('-'); return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); }
function plusHari_(d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); }

function parsePeriode_(teks, sekarang) {
  var s = String(teks || '').replace(/\s+/g, ''), now = sekarang || new Date(), m;
  if (!s) return { a: new Date(now.getFullYear(), now.getMonth(), 1), b: new Date(now.getFullYear(), now.getMonth() + 1, 1) };
  if ((m = s.match(/^(\d{1,2})\/(\d{4})$/))) return { a: new Date(+m[2], +m[1] - 1, 1), b: new Date(+m[2], +m[1], 1) };
  if ((m = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})-(\d{1,2})\/(\d{1,2})\/(\d{4})$/))) {
    var a = new Date(+m[3], +m[2] - 1, +m[1]), b = new Date(+m[6], +m[5] - 1, +m[4] + 1);
    if (b > a) return { a: a, b: b };
  }
  return null;
}
function labelPeriode_(p) {
  var akhir = plusHari_(p.b, -1);
  return Utilities.formatDate(p.a, tz_(), 'dd/MM/yyyy') + ' - ' + Utilities.formatDate(akhir, tz_(), 'dd/MM/yyyy');
}
function mintaPeriode_(ui) {
  var r = ui.prompt('Periode ekspor', 'Ketik bulan (contoh 11/2026) atau rentang tanggal (contoh 01/11/2026-15/11/2026). Kosongkan untuk bulan ini.', ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return null;
  var p = parsePeriode_(r.getResponseText());
  if (!p) ui.alert('Periode belum benar', 'Contoh yang benar: 11/2026 atau 01/11/2026-15/11/2026.', ui.ButtonSet.OK);
  return p;
}

/* ================= Ambil data penjualan ================= */
function dataTrx_(a, b) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.TRX), n = sh.getLastRow() - 1;
  if (n < 1) return [];
  return sh.getRange(2, 1, n, 12).getValues().filter(function (r) {
    return r[0] && r[1] instanceof Date && r[1] >= a && r[1] < b;
  }).map(function (r) {
    return { id: String(r[0]), tgl: r[1], jam: jamStr_(r[2]), dev: String(r[3]), kasir: String(r[4]), m: String(r[7]), total: Number(r[8]) || 0, st: String(r[10]) };
  });
}
function dataItem_(a, b) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.ITEM), n = sh.getLastRow() - 1;
  if (n < 1) return [];
  return sh.getRange(2, 1, n, 10).getValues().filter(function (r) {
    return r[0] && r[1] instanceof Date && r[1] >= a && r[1] < b && String(r[9]) === 'OK';
  }).map(function (r) {
    return { id: String(r[0]), tgl: r[1], k: String(r[2]), n: String(r[3]), q: Number(r[6]) || 0, h: Number(r[7]) || 0, sub: Number(r[8]) || 0 };
  });
}

/* ================= Tulis sheet ekspor ================= */
function tulisEkspor_(nama, judul, petunjuk, header, rows, fmt) {
  var ss = SpreadsheetApp.getActiveSpreadsheet(), sh = ss.getSheetByName(nama) || ss.insertSheet(nama);
  sh.clear();
  sh.getRange(1, 1).setValue(judul).setFontWeight('bold');
  sh.getRange(2, 1).setValue(petunjuk);
  sh.getRange(4, 1, 1, header.length).setValues([header]).setFontWeight('bold').setBackground('#0E7C6E').setFontColor('#ffffff');
  if (rows.length) {
    var rg = sh.getRange(5, 1, rows.length, header.length);
    rg.setValues(rows);
    (fmt || []).forEach(function (f, i) { if (f) sh.getRange(5, i + 1, rows.length, 1).setNumberFormat(f); });
    sh.activate(); rg.activate();
  } else sh.activate();
  return sh;
}
function selesai_(ui, judul, teks) { if (ui) ui.alert(judul, teks, ui.ButtonSet.OK); }
function kunciNama_(s) { return String(s || '').toLowerCase().replace(/\s+/g, ' ').trim(); }

/* ---- 1. Manajer Stok Barang: barang keluar per hari ---- */
function resepStok_() {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.RESEP), map = {};
  if (!sh || sh.getLastRow() < 2) return map;
  sh.getRange(2, 1, sh.getLastRow() - 1, 5).getValues().forEach(function (r) {
    if (!r[0] || !r[1] || !(Number(r[3]) > 0)) return;
    (map[String(r[0]).trim()] = map[String(r[0]).trim()] || []).push({ sku: String(r[1]).trim(), nama: String(r[2] || '').trim(), q: Number(r[3]) });
  });
  return map;
}
function barisStok_(p) {
  var resep = resepStok_(), agg = {}, urut = [];
  dataItem_(p.a, p.b).forEach(function (it) {
    var bahan = resep[it.k] || [{ sku: it.k, nama: it.n, q: 1 }];
    bahan.forEach(function (bh) {
      var key = ymd_(it.tgl) + '|' + bh.sku;
      if (!agg[key]) { agg[key] = { tgl: it.tgl, sku: bh.sku, nama: bh.nama, q: 0 }; urut.push(key); }
      agg[key].q += it.q * bh.q;
    });
  });
  urut.sort();
  return urut.map(function (k) {
    var x = agg[k];
    return [x.tgl, 'Keluar / Out', x.nama ? x.sku + ' | ' + x.nama : x.sku, Math.round(x.q * 10000) / 10000, '', '', 'Kasir Readyku', 'Penjualan kasir'];
  });
}
function eksporStok() {
  var ui = SpreadsheetApp.getUi(), p = mintaPeriode_(ui); if (!p) return;
  var rows = barisStok_(p);
  tulisEkspor_('Ekspor Stok', 'Ekspor ke Manajer Stok Barang · ' + labelPeriode_(p),
    'Salin semua baris di bawah judul kolom (sudah terpilih), lalu di Manajer Stok Barang buka sheet Transaksi, klik sel kolom Tanggal pada baris kosong pertama, dan Tempel. SKU harus sama dengan kolom SKU di sheet Barang. Menu yang memakai bahan baku diatur di sheet Resep Stok.',
    ['Tanggal', 'Jenis', 'Barang (SKU | Nama)', 'Qty', 'Satuan', 'Harga / Satuan', 'Supplier / Pelanggan', 'Catatan'], rows,
    ['yyyy-mm-dd', '@', '@', '0.####', '@', '@', '@', '@']);
  selesai_(ui, 'Ekspor Stok siap', rows.length + ' baris barang keluar. Salin, lalu tempel di Manajer Stok Barang sheet Transaksi kolom Tanggal.');
}

/* ---- 2. Kalkulator HPP: terjual per bulan + harga jual ---- */
function barisHPP_(p, daftarNama) {
  // bulan kalender penuh = 1 bulan; periode berjalan dihitung sampai hari ini, lalu disetarakan ke 1 bulan
  var n0 = new Date(), besok = new Date(n0.getFullYear(), n0.getMonth(), n0.getDate() + 1), akhir = p.b > besok ? besok : p.b;
  var penuh = p.a.getDate() === 1 && akhir === p.b && p.b.getDate() === 1 && (p.b.getMonth() - p.a.getMonth() + 12 * (p.b.getFullYear() - p.a.getFullYear())) === 1;
  var bulan = penuh ? 1 : Math.max(Math.round((akhir - p.a) / 86400000) / 30.4375, 1 / 30.4375), agg = {}, urut = [];
  dataItem_(p.a, p.b).forEach(function (it) {
    var k = kunciNama_(it.n);
    if (!agg[k]) { agg[k] = { n: it.n, q: 0, sub: 0 }; urut.push(k); }
    agg[k].q += it.q; agg[k].sub += it.sub;
  });
  var nama = daftarNama && daftarNama.length ? daftarNama : urut.map(function (k) { return agg[k].n; });
  var cocok = {}, rows = nama.map(function (n) {
    var x = agg[kunciNama_(n)];
    if (x) cocok[kunciNama_(n)] = 1;
    return x ? [n, Math.round(x.q / bulan), Math.round(x.sub / x.q), x.q, 'Cocok'] : [n, '', '', 0, 'Tidak ada penjualan'];
  });
  var tanpa = urut.filter(function (k) { return !cocok[k]; }).map(function (k) { return agg[k].n; });
  return { rows: rows, tanpa: tanpa };
}
function eksporHPP() {
  var ui = SpreadsheetApp.getUi(), p = mintaPeriode_(ui); if (!p) return;
  var ss = SpreadsheetApp.getActiveSpreadsheet(), lama = ss.getSheetByName('Ekspor HPP'), daftar = [];
  if (lama && lama.getLastRow() >= 5) daftar = lama.getRange(5, 1, lama.getLastRow() - 4, 1).getValues().map(function (r) { return String(r[0]).trim(); }).filter(String);
  var res = barisHPP_(p, daftar);
  tulisEkspor_('Ekspor HPP', 'Ekspor ke Kalkulator HPP · ' + labelPeriode_(p),
    'Agar urutannya sama dengan Kalkulator HPP: salin kolom Nama Produk dari sheet Produk HPP, tempel di kolom A mulai baris 5 sheet ini, lalu jalankan ekspor lagi. Setelah itu salin kolom B ke kolom Target Terjual / Bulan, dan kolom C ke kolom Harga Jual Sekarang di sheet Produk HPP.',
    ['Nama Produk', 'Terjual / Bulan', 'Harga Jual Rata-rata', 'Terjual dalam periode', 'Status'], res.rows,
    ['@', '0', '0', '0', '@']);
  selesai_(ui, 'Ekspor HPP siap', res.rows.length + ' produk.' + (res.tanpa.length ? ' Menu kasir yang tidak ada di daftar: ' + res.tanpa.join(', ') + '.' : ''));
}

/* ---- 3. Buku Kas & Laba Rugi: pemasukan per hari per cara bayar ---- */
function barisKas_(p) {
  var set = setMap_().v, akun = { TUNAI: set['Akun tunai (Buku Kas)'] || 'Kas Tunai', QRIS: set['Akun QRIS (Buku Kas)'] || 'QRIS / E-wallet', TRANSFER: set['Akun transfer (Buku Kas)'] || 'Bank 1' };
  var agg = {}, urut = [];
  dataTrx_(p.a, p.b).filter(function (t) { return t.st === 'OK'; }).forEach(function (t) {
    var key = ymd_(t.tgl) + '|' + t.m;
    if (!agg[key]) { agg[key] = { tgl: t.tgl, m: t.m, n: 0, total: 0 }; urut.push(key); }
    agg[key].n++; agg[key].total += t.total;
  });
  urut.sort();
  return urut.map(function (k) {
    var x = agg[k];
    return [x.tgl, akun[x.m] || akun.TUNAI, set['Kategori penjualan (Buku Kas)'] || 'Penjualan Produk', 'Penjualan kasir ' + x.m + ' (' + x.n + ' pesanan)', x.total, '', set['Kanal (Buku Kas)'] || 'Offline / Toko', '', '', 'KSR-' + ymd_(x.tgl).replace(/-/g, '') + '-' + x.m.charAt(0)];
  });
}
function eksporKas() {
  var ui = SpreadsheetApp.getUi(), p = mintaPeriode_(ui); if (!p) return;
  var rows = barisKas_(p), tot = rows.reduce(function (a, r) { return a + r[4]; }, 0);
  tulisEkspor_('Ekspor Buku Kas', 'Ekspor ke Buku Kas & Laba Rugi · ' + labelPeriode_(p),
    'Salin semua baris di bawah judul kolom (sudah terpilih), lalu di Buku Kas & Laba Rugi buka sheet Buku Kas, klik sel kolom Tanggal pada baris kosong pertama, dan Tempel. Nama akun dan kanal mengikuti sheet Setelan di Google Sheet ini.',
    ['Tanggal', 'Akun', 'Kategori', 'Keterangan', 'Jumlah', 'Ke Akun', 'Kanal', 'Pihak', 'Ref', 'No. Nota'], rows,
    ['yyyy-mm-dd', '@', '@', '@', '0', '@', '@', '@', '@', '@']);
  selesai_(ui, 'Ekspor Buku Kas siap', rows.length + ' baris, total pemasukan Rp' + String(tot).replace(/\B(?=(\d{3})+(?!\d))/g, '.') + '. Salin, lalu tempel di Buku Kas kolom Tanggal.');
}

/* ---- 4. Profit Seller: satu baris per menu per hari (hemat baris: template muat 5.000 baris) ---- */
function barisProfit_(p) {
  var toko = setMap_().v['Nama toko (Profit Seller)'] || 'Toko Offline', agg = {}, urut = [];
  dataItem_(p.a, p.b).forEach(function (it) {
    var key = ymd_(it.tgl) + '|' + it.k + '|' + it.h;
    if (!agg[key]) { agg[key] = { tgl: it.tgl, k: it.k, h: it.h, q: 0 }; urut.push(key); }
    agg[key].q += it.q;
  });
  urut.sort();
  return urut.map(function (k) {
    var x = agg[k];
    return [x.tgl, toko, 'KSR-' + ymd_(x.tgl).replace(/-/g, ''), x.k, x.q, x.h, 0, 0, '', 0, 'Selesai', ''];
  });
}
function eksporProfit() {
  var ui = SpreadsheetApp.getUi(), p = mintaPeriode_(ui); if (!p) return;
  var rows = barisProfit_(p);
  tulisEkspor_('Ekspor Profit', 'Ekspor ke Profit Seller · ' + labelPeriode_(p),
    'Satu baris = satu menu per hari. Di Profit Seller, buat dulu profil toko dengan nama sama seperti Setelan (platform Lainnya) dan isi SKU produk sama dengan Kode menu. Lalu salin baris di bawah judul kolom dan tempel di sheet Pesanan, kolom Tanggal pada baris kosong pertama.',
    ['Tanggal', 'Toko', 'No. Pesanan', 'SKU', 'Qty', 'Harga Satuan', 'Diskon', 'Ongkir', 'Afiliasi', 'Biaya Lain', 'Status', 'Dana Aktual'], rows,
    ['yyyy-mm-dd', '@', '@', '@', '0', '0', '0', '0', '@', '0', '@', '@']);
  selesai_(ui, 'Ekspor Profit siap', rows.length + ' baris. Salin, lalu tempel di Profit Seller sheet Pesanan kolom Tanggal.');
}

/* ================= Dashboard owner (dibaca aplikasi) ================= */
function dashboard_(from, to) {
  var hariIni = ymd_(new Date());
  from = /^\d{4}-\d{2}-\d{2}$/.test(from || '') ? from : hariIni;
  to = /^\d{4}-\d{2}-\d{2}$/.test(to || '') ? to : from;
  var a = dari_(from), b = plusHari_(dari_(to), 1), trenA = plusHari_(b, -14);
  var semua = dataTrx_(new Date(Math.min(trenA, new Date(a.getFullYear(), a.getMonth(), 1))), b);
  var tr = semua.filter(function (t) { return t.tgl >= a; });
  var ok = tr.filter(function (t) { return t.st === 'OK'; });
  var sum = function (arr) { return arr.reduce(function (s, t) { return s + t.total; }, 0); };
  var grup = function (arr, f) {
    var g = {};
    arr.forEach(function (t) { var k = f(t); g[k] = g[k] || { nama: k, n: 0, omzet: 0, last: '' }; g[k].n++; g[k].omzet += t.total; var w = ymd_(t.tgl) + ' ' + t.jam; if (w > g[k].last) g[k].last = w; });
    return Object.keys(g).map(function (k) { return g[k]; }).sort(function (x, y) { return y.omzet - x.omzet; });
  };
  var perJam = []; for (var h = 0; h < 24; h++) perJam.push(0);
  ok.forEach(function (t) { var j = parseInt(t.jam, 10); if (j >= 0 && j < 24) perJam[j] += t.total; });
  var menu = {};
  dataItem_(a, b).forEach(function (it) { var k = it.n; menu[k] = menu[k] || { nama: k, qty: 0, omzet: 0 }; menu[k].qty += it.q; menu[k].omzet += it.sub; });
  var top = Object.keys(menu).map(function (k) { return menu[k]; }).sort(function (x, y) { return y.qty - x.qty || y.omzet - x.omzet; }).slice(0, 10);
  var tren = [];
  for (var i = 0; i < 14; i++) {
    var d = plusHari_(trenA, i), key = ymd_(d);
    tren.push({ tgl: key, omzet: sum(semua.filter(function (t) { return t.st === 'OK' && ymd_(t.tgl) === key; })) });
  }
  var akhir = plusHari_(b, -1), bulanA = new Date(akhir.getFullYear(), akhir.getMonth(), 1);
  var sSh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.SHIFT), shift = [];
  if (sSh.getLastRow() > 1) sSh.getRange(2, 1, sSh.getLastRow() - 1, 12).getValues().forEach(function (r) {
    var tutup = r[4] instanceof Date ? Utilities.formatDate(r[4], tz_(), 'dd/MM/yyyy HH:mm') : String(r[4]);
    var m = tutup.match(/(\d{2})\/(\d{2})\/(\d{4})/);
    if (!m) return;
    var k = m[3] + '-' + m[2] + '-' + m[1];
    if (k >= from && k <= to) shift.push({ kasir: String(r[2]), dev: String(r[1]), tutup: tutup, n: Number(r[11]) || 0, omzet: (Number(r[6]) || 0) + (Number(r[7]) || 0) + (Number(r[8]) || 0), selisih: Number(r[10]) || 0 });
  });
  return {
    from: from, to: to, omzet: sum(ok), n: ok.length, batal: tr.length - ok.length,
    metode: { TUNAI: sum(ok.filter(function (t) { return t.m === 'TUNAI'; })), QRIS: sum(ok.filter(function (t) { return t.m === 'QRIS'; })), TRANSFER: sum(ok.filter(function (t) { return t.m === 'TRANSFER'; })) },
    kasir: grup(ok, function (t) { return t.kasir; }), perangkat: grup(tr, function (t) { return t.dev; }),
    jam: perJam, top: top, shiftN: shift.length, selisih: shift.reduce(function (a, x) { return a + x.selisih; }, 0), shift: shift.reverse().slice(0, 20),
    terakhir: tr.slice(-15).reverse().map(function (t) { return { id: t.id, tgl: ymd_(t.tgl), jam: t.jam, kasir: t.kasir, dev: t.dev, m: t.m, total: t.total, st: t.st }; }),
    tren: tren, bulanIni: sum(semua.filter(function (t) { return t.st === 'OK' && t.tgl >= bulanA; })),
    diperbarui: Utilities.formatDate(new Date(), tz_(), 'HH:mm:ss')
  };
}
