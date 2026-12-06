/**
 * Uji beban sementara (dihapus setelah dipakai). Menambah 10.000 pesanan + 25.000 baris item bertanggal Oktober 2025,
 * mengukur waktu proses di Google, lalu menghapus semua baris uji.
 */
function ujiBeban() {
  CTX = {};
  var ss = SpreadsheetApp.getActiveSpreadsheet(), tSh = ss.getSheetByName(SH.TRX), iSh = ss.getSheetByName(SH.ITEM), nSh = ss.getSheetByName(SH.NOTIF);
  var awalT = tSh.getLastRow(), awalI = iSh.getLastRow(), awalN = nSh.getLastRow(), hasil = [], ms = function (f) { var t = Date.now(); f(); return Date.now() - t; };
  try {
    hasil.push('config_ (menu): ' + ms(function () { config_(); }) + ' ms');
    var menu = menuRows_(), T = [], I = [], now = new Date();
    for (var i = 0; i < 10000; i++) {
      var d = new Date(2025, 9, 1 + (i % 30)), id = 'UJI-' + i, m = menu[i % menu.length];
      T.push([id, d, ('0' + (7 + i % 14)).slice(-2) + ':00', 'UJI BEBAN ' + (i % 5), 'Uji', 'Bungkus', '', ['TUNAI', 'QRIS', 'TRANSFER'][i % 3], m.h * 2, m.h * 2, 'OK', now]);
      I.push([id, d, m.k, m.n, '', '', 1, m.h, m.h, 'OK']); I.push([id, d, m.k, m.n, '', '', 1, m.h, m.h, 'OK']);
      if (i % 2) I.push([id, d, menu[(i + 1) % menu.length].k, menu[(i + 1) % menu.length].n, '', '', 1, 0, 0, 'OK']);
    }
    hasil.push('tulis 10.000 pesanan: ' + ms(function () { for (var a = 0; a < T.length; a += 2500) tSh.getRange(tSh.getLastRow() + 1, 1, Math.min(2500, T.length - a), 12).setValues(T.slice(a, a + 2500)); }) + ' ms');
    hasil.push('tulis ' + I.length + ' baris item: ' + ms(function () { for (var a = 0; a < I.length; a += 5000) iSh.getRange(iSh.getLastRow() + 1, 1, Math.min(5000, I.length - a), 10).setValues(I.slice(a, a + 5000)); }) + ' ms');
    SpreadsheetApp.flush();
    for (var r = 0; r < 3; r++) {
      var ev = [];
      for (var j = 0; j < 40; j++) ev.push({ kind: 'trx', eid: 'UJX-' + r + '-' + j, t: { id: 'UJX-' + r + '-' + j, tgl: '2025-10-15', jam: '12:00', dev: 'UJI BEBAN', kasir: 'Uji', ot: 'Bungkus', m: 'QRIS', total: 10000, bayar: 10000, st: 'OK',
        items: [{ k: menu[j % menu.length].k, n: menu[j % menu.length].n, h: 10000, add: 0, lbl: [], note: '', q: 1 }] } });
      CTX = {};
      hasil.push('sinkron 40 pesanan (sheet ' + (tSh.getLastRow() - 1) + ' baris): ' + ms(function () { terima_(ev, { name: 'UJI' }); SpreadsheetApp.flush(); }) + ' ms');
    }
    CTX = {}; hasil.push('Pantau 1 hari (hari ini): ' + ms(function () { dashboard_(); }) + ' ms');
    CTX = {}; hasil.push('Pantau 1 bulan (Okt 2025, 10.120 pesanan): ' + ms(function () { var d = dashboard_('2025-10-01', '2025-10-31'); hasil.push('  omzet dibaca: ' + d.n + ' pesanan'); }) + ' ms');
    CTX = {}; hasil.push('ekspor Buku Kas 1 bulan: ' + ms(function () { barisKas_({ a: new Date(2025, 9, 1), b: new Date(2025, 10, 1) }); }) + ' ms');
    CTX = {}; hasil.push('ekspor Stok 1 bulan: ' + ms(function () { barisStok_({ a: new Date(2025, 9, 1), b: new Date(2025, 10, 1) }); }) + ' ms');
  } finally {
    var hapus = function (sh, awal) { var n = sh.getLastRow() - awal; if (n > 0) sh.deleteRows(awal + 1, n); };
    hapus(tSh, awalT); hapus(iSh, awalI); hapus(nSh, awalN);
    SpreadsheetApp.flush();
    hasil.push('baris uji dihapus: Transaksi ' + tSh.getLastRow() + ', Item ' + iSh.getLastRow() + ' baris tersisa (sama seperti sebelum uji)');
    Logger.log(hasil.join('\n'));
  }
  return hasil;
}
