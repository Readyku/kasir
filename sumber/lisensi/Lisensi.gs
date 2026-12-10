/**
 * Lisensi Readyku - alat membuat kode lisensi Kasir Readyku (khusus pemilik Readyku).
 * Kunci rahasia dibuat dan disimpan di Script Properties proyek ini, tidak pernah ditulis di Sheet.
 */
var H_LIS = ['Tanggal', 'Email Google pembeli', 'Nama toko', 'No pesanan Lynk', 'No WA pembeli', 'Kode lisensi', 'Catatan'];

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Lisensi Readyku')
    .addItem('Buat lisensi baru', 'buatLisensi')
    .addItem('Periksa kode lisensi', 'periksaLisensi')
    .addItem('Tanda tangani pembaruan Kasir', 'tandaTanganiPembaruan')
    .addSeparator()
    .addItem('Lihat kunci publik (untuk aplikasi)', 'lihatPublik')
    .addItem('Cadangkan kunci rahasia', 'cadangkanKunci')
    .addToUi();
}
function sheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet(), sh = ss.getSheetByName('Lisensi') || ss.insertSheet('Lisensi', 0);
  if (sh.getLastRow() < 1) {
    sh.getRange(1, 1, 1, H_LIS.length).setValues([H_LIS]).setFontWeight('bold').setBackground('#12263A').setFontColor('#ffffff');
    sh.setFrozenRows(1); sh.setColumnWidth(6, 420); sh.getRange('A:A').setNumberFormat('dd/mm/yyyy hh:mm');
  }
  return sh;
}
function hash_(s) { return hexB_(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, s, Utilities.Charset.UTF_8)); }
function hexB_(b) { return b.map(function (x) { return ('0' + (x & 255).toString(16)).slice(-2); }).join(''); }
/* ---- VAPID (ES256, kurva P-256) ditulis tanpa pustaka luar ---- */
var EC = null;
function ec_() {
  if (EC) return EC;
  var B = function (h) { return BigInt('0x' + h); };
  EC = { p: B('ffffffff00000001000000000000000000000000ffffffffffffffffffffffff'), n: B('ffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551'),
    G: [B('6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296'), B('4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5')],
    Z: BigInt(0), I: BigInt(1), T: BigInt(2), H: BigInt(3) };
  return EC;
}
function emod_(x, m) { var r = x % m; return r < ec_().Z ? r + m : r; }
function einv_(a, m) {
  var c = ec_(), lm = c.I, hm = c.Z, low = emod_(a, m), high = m;
  while (low > c.I) { var q = high / low, nm = hm - lm * q, nw = high - low * q; hm = lm; high = low; lm = nm; low = nw; }
  return emod_(lm, m);
}
function eadd_(P, Q) {
  if (!P) return Q; if (!Q) return P;
  var c = ec_(), p = c.p, l;
  if (P[0] === Q[0]) {
    if (emod_(P[1] + Q[1], p) === c.Z) return null;
    l = emod_((c.H * P[0] * P[0] - c.H) * einv_(c.T * P[1], p), p);
  } else l = emod_((Q[1] - P[1]) * einv_(Q[0] - P[0], p), p);
  var x = emod_(l * l - P[0] - Q[0], p);
  return [x, emod_(l * (P[0] - x) - P[1], p)];
}
function emul_(k, P) { var c = ec_(), R = null; while (k > c.Z) { if ((k & c.I) === c.I) R = eadd_(R, P); P = eadd_(P, P); k = k >> c.I; } return R; }
function hex64_(x) { var h = x.toString(16); while (h.length < 64) h = '0' + h; return h; }
function bytesHex_(h) { var o = []; for (var i = 0; i < h.length; i += 2) { var v = parseInt(h.substr(i, 2), 16); o.push(v > 127 ? v - 256 : v); } return o; }
function b64u_(bytes) { return Utilities.base64EncodeWebSafe(bytes).replace(/=+$/, ''); }
function es256_(msg, dHex) {
  var c = ec_(), z = BigInt('0x' + hash_(msg)), d = BigInt('0x' + dHex);
  for (var i = 0; i < 8; i++) {
    var k = emod_(BigInt('0x' + hexB_(Utilities.computeHmacSha256Signature(msg + Utilities.getUuid(), dHex))), c.n - c.I) + c.I;
    var R = emul_(k, c.G), r = emod_(R[0], c.n);
    if (r === c.Z) continue;
    var s = emod_(einv_(k, c.n) * (z + r * d), c.n);
    if (s === c.Z) continue;
    return b64u_(bytesHex_(hex64_(r) + hex64_(s)));
  }
  throw new Error('tanda tangan gagal');
}

// Kunci dibuat sekali di sini. Kunci publik ditanam di aplikasi Kasir (lib.js).
function kunci_() {
  var p = PropertiesService.getScriptProperties(), raw = p.getProperty('kunci_lisensi');
  if (raw) return JSON.parse(raw);
  var c = ec_(), seed = hash_(Utilities.getUuid() + Utilities.getUuid() + Utilities.getUuid() + Date.now() + Math.random());
  var d = emod_(BigInt('0x' + seed), c.n - c.I) + c.I, Q = emul_(d, c.G);
  var k = { d: hex64_(d), pub: b64u_(bytesHex_('04' + hex64_(Q[0]) + hex64_(Q[1]))) };
  p.setProperty('kunci_lisensi', JSON.stringify(k));
  return k;
}
function kode_(email, nama, id) {
  var tz = SpreadsheetApp.getActiveSpreadsheet().getSpreadsheetTimeZone() || 'Asia/Jakarta';
  var isi = b64u_(Utilities.newBlob(JSON.stringify({ e: String(email).trim().toLowerCase(), n: String(nama || '').trim(), i: String(id || '').trim(), t: Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd') })).getBytes());
  return isi + '.' + es256_(isi, kunci_().d);
}
function buatLisensi() {
  sheet_(); kunci_();
  var html = HtmlService.createHtmlOutput(
    '<div style="font-family:sans-serif;font-size:14px">' +
    '<label>Email Google pembeli (pemilik Sheet Kasir)<br><input id="e" type="email" style="width:100%;padding:6px;margin:4px 0 10px"></label>' +
    '<label>Nama toko<br><input id="n" style="width:100%;padding:6px;margin:4px 0 10px"></label>' +
    '<label>No pesanan Lynk<br><input id="i" style="width:100%;padding:6px;margin:4px 0 10px"></label>' +
    '<label>No WA pembeli (opsional, 62xxx)<br><input id="w" style="width:100%;padding:6px;margin:4px 0 10px"></label>' +
    '<button id="b" onclick="this.disabled=true;google.script.run.withSuccessHandler(tampil).withFailureHandler(function(e){document.getElementById(\'o\').textContent=e.message;document.getElementById(\'b\').disabled=false}).simpanLisensi({e:e.value,n:n.value,i:i.value,w:w.value})">Buat kode</button>' +
    '<div id="o" style="margin-top:12px"></div>' +
    '<script>var e=document.getElementById("e"),n=document.getElementById("n"),i=document.getElementById("i"),w=document.getElementById("w");' +
    'function tampil(r){var o=document.getElementById("o");o.innerHTML="<p>Kode lisensi untuk <b>"+r.e+"</b>:</p><textarea id=k style=width:100%;height:110px readonly>"+r.kode+"</textarea>' +
    '<p><button onclick=\\"k.select();document.execCommand(\'copy\');this.textContent=\'Tersalin\'\\">Salin kode</button> "+(r.wa?"<a target=_blank href=\\""+r.wa+"\\">Kirim ke WA pembeli</a>":"")+"</p><p style=color:#666>Sudah dicatat di sheet Lisensi.</p>";}</script></div>'
  ).setWidth(480).setHeight(560);
  SpreadsheetApp.getUi().showModalDialog(html, 'Buat lisensi Kasir Readyku');
}
function simpanLisensi(f) {
  var email = String(f.e || '').trim().toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) throw new Error('Email belum benar.');
  var kode = kode_(email, f.n, f.i), wa = String(f.w || '').replace(/\D/g, '').replace(/^0/, '62');
  sheet_().appendRow([new Date(), email, String(f.n || ''), String(f.i || ''), wa, kode, '']);
  var pesan = 'Terima kasih sudah membeli Kasir Readyku. Kode lisensi untuk ' + email + ':\n\n' + kode + '\n\nTempel kode ini di Google Sheet Kasir kamu: sheet Setelan, baris "Kode lisensi", kolom Isi.';
  return { e: email, kode: kode, wa: wa ? 'https://wa.me/' + wa + '?text=' + encodeURIComponent(pesan) : '' };
}
function periksaLisensi() {
  var ui = SpreadsheetApp.getUi(), r = ui.prompt('Periksa kode lisensi', 'Tempel kode lisensi:', ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return;
  try {
    var bag = String(r.getResponseText()).trim().split('.'), isi = JSON.parse(Utilities.newBlob(Utilities.base64DecodeWebSafe(bag[0])).getDataAsString());
    var ada = sheet_().getDataRange().getValues().some(function (x) { return String(x[5]) === bag.join('.'); });
    ui.alert('Isi kode', 'Email: ' + isi.e + '\nToko: ' + isi.n + '\nPesanan: ' + isi.i + '\nDibuat: ' + isi.t + '\n' + (ada ? 'Tercatat di sheet Lisensi.' : 'TIDAK ditemukan di sheet Lisensi.'), ui.ButtonSet.OK);
  } catch (e) { ui.alert('Kode tidak dikenali.'); }
}
function lihatPublik() {
  var k = kunci_();
  var ss = SpreadsheetApp.getActiveSpreadsheet(), sh = ss.getSheetByName('Kunci publik') || ss.insertSheet('Kunci publik');
  sh.getRange(1, 1, 2, 1).setValues([['Kunci publik lisensi (aman dibagikan, ditanam di aplikasi Kasir)'], [k.pub]]);
  SpreadsheetApp.getUi().showModalDialog(HtmlService.createHtmlOutput('<p style="font-family:sans-serif">Kunci publik (aman dibagikan):</p><textarea id="pub" style="width:100%;height:80px" readonly>' + k.pub + '</textarea>').setWidth(460).setHeight(200), 'Kunci publik lisensi');
}
function cadangkanKunci() {
  var ui = SpreadsheetApp.getUi();
  if (ui.alert('Kunci rahasia', 'Kunci ini bisa membuat lisensi. Simpan di tempat aman (mis. pengelola kata sandi) dan jangan dibagikan. Tampilkan sekarang?', ui.ButtonSet.YES_NO) !== ui.Button.YES) return;
  ui.showModalDialog(HtmlService.createHtmlOutput('<textarea style="width:100%;height:100px" readonly>' + PropertiesService.getScriptProperties().getProperty('kunci_lisensi') + '</textarea>').setWidth(460).setHeight(180), 'Cadangan kunci rahasia');
}

/* ---- Pembaruan otomatis Kasir Readyku ----
 * Setiap rilis kode Kasir (pembaruan/kasir-<rev>.js) harus ditandatangani di sini sebelum Sheet pembeli mau memasangnya.
 * Isi kotak dengan baris dari Claude/alat rilis: "<nomor rilis>|<SHA-256 kode>". Pesan yang ditandatangani
 * diawali "RILIS-KASIR|" sehingga tidak bisa dipakai sebagai kode lisensi. Kunci yang dipakai = kunci lisensi.
 */
var H_RILIS = ['Tanggal', 'Rilis', 'SHA-256 kode', 'Tanda tangan'];
function sahkanRilis_(baris) {
  var m = String(baris || '').trim().match(/^(\d{1,5})\|([0-9a-f]{64})$/);
  if (!m) throw new Error('Isi belum sesuai format: nomor|sha256 (contoh 2|3fa9...)');
  var sig = es256_('RILIS-KASIR|' + Number(m[1]) + '|' + m[2], kunci_().d);
  var ss = SpreadsheetApp.getActiveSpreadsheet(), sh = ss.getSheetByName('Rilis Kasir') || ss.insertSheet('Rilis Kasir');
  if (sh.getLastRow() < 1) sh.getRange(1, 1, 1, H_RILIS.length).setValues([H_RILIS]).setFontWeight('bold');
  sh.appendRow([new Date(), Number(m[1]), m[2], sig]);
  return { rev: Number(m[1]), sha: m[2], sig: sig };
}
function tandaTanganiPembaruan() {
  var ui = SpreadsheetApp.getUi(), r = ui.prompt('Tanda tangani pembaruan Kasir', 'Tempel baris rilis (nomor|sha256):', ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return;
  try {
    var h = sahkanRilis_(r.getResponseText());
    ui.showModalDialog(HtmlService.createHtmlOutput('<p style="font-family:sans-serif">Tanda tangan rilis ' + h.rev + ' (juga tercatat di sheet Rilis Kasir):</p><textarea id="sig" style="width:100%;height:70px" readonly>' + h.sig + '</textarea>').setWidth(460).setHeight(190), 'Rilis ' + h.rev + ' ditandatangani');
  } catch (e) { ui.alert(e.message); }
}
