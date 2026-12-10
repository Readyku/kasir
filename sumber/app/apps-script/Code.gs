/**
 * Kasir Readyku - backend Google Sheet
 * Readyku - Ready to use templates (readyku.id)
 *
 * Cara pasang (pembeli):
 * 1. Buat salinan Sheet Kasir Readyku dari link pembelian.
 * 2. Di tab MULAI klik tombol MULAI PASANG (atau menu Readyku > Mulai pasang), izinkan, isi nama toko & PIN.
 * 3. Wizard membuka Apps Script: klik Deploy > New deployment > Deploy (setelan Web app / Me / Anyone sudah terisi
 *    dari appsscript.json), lalu klik link /exec. Wizard mendeteksi sendiri dan menampilkan QR aplikasi Owner.
 *    Setelah itu semua pengaturan dari aplikasi Owner di HP (tab Atur).
 */

var APP_URL = 'https://readyku.github.io/kasir/'; // alamat aplikasi Kasir
var VERSI = '1.5';
var SH = { SET: 'Setelan', MENU: 'Menu', KASIR: 'Kasir', TRX: 'Transaksi', ITEM: 'Item', SHIFT: 'Shift', RING: 'Ringkasan', RESEP: 'Resep Stok',
  SESI: 'Sesi', ONL: 'Pesanan Online', LOG: 'Log', NOTIF: 'Notifikasi', SUB: 'Langganan Notif',
  KELUAR: 'Uang Keluar', KASBON: 'Kasbon', LUNAS: 'Pelunasan Kasbon', IMG: 'Gambar' };
var H = {
  MENU: ['Kode', 'Kategori', 'Nama', 'Harga', 'Aktif', 'Pilihan 1', 'Isi pilihan 1', 'Pilihan 2', 'Isi pilihan 2', 'Stok', 'Stok minimum', 'Foto (link)', 'Tampil online', 'Deskripsi', 'Barcode'],
  KASIR: ['Nama', 'PIN', 'Aktif', 'Peran'],
  TRX: ['ID', 'Tanggal', 'Jam', 'Perangkat', 'Kasir', 'Jenis', 'Pelanggan', 'Metode', 'Total', 'Dibayar', 'Status', 'Diterima', 'Diskon', 'Diskon disetujui'],
  ITEM: ['ID transaksi', 'Tanggal', 'Kode', 'Nama', 'Pilihan', 'Catatan', 'Qty', 'Harga', 'Subtotal', 'Status', 'Bagian diskon'],
  SHIFT: ['ID', 'Perangkat', 'Kasir', 'Buka', 'Tutup', 'Modal', 'Tunai', 'QRIS', 'Transfer', 'Uang laci', 'Selisih', 'Jumlah pesanan', 'Uang keluar', 'Kasbon', 'Pelunasan tunai'],
  RESEP: ['Kode menu', 'SKU barang (Manajer Stok)', 'Nama barang', 'Qty per porsi', 'Satuan'],
  SESI: ['ID sesi', 'Kasir', 'Perangkat', 'Kode perangkat', 'Masuk', 'Terakhir aktif', 'Status', 'Keterangan'],
  ONL: ['No', 'Waktu', 'Nama', 'WA', 'Cara', 'Waktu ambil', 'Alamat / catatan', 'Pesanan', 'Total', 'Bayar', 'Status', 'Diproses oleh', 'Diperbarui', 'Data', 'Meja', 'Kode cek'],
  LOG: ['Waktu', 'Jenis', 'Oleh', 'Perangkat', 'Keterangan'],
  NOTIF: ['Waktu', 'Untuk', 'Jenis', 'Judul', 'Isi'],
  SUB: ['Endpoint', 'Untuk', 'Nama', 'Perangkat', 'Dibuat'],
  KELUAR: ['ID', 'Tanggal', 'Jam', 'Perangkat', 'Kasir', 'Keterangan', 'Jumlah', 'Disetujui', 'Diterima'],
  KASBON: ['ID transaksi', 'Tanggal', 'Pelanggan', 'WA', 'Total', 'Dibayar', 'Sisa', 'Status', 'Terakhir bayar', 'Kasir'],
  LUNAS: ['Waktu', 'ID transaksi', 'Pelanggan', 'Jumlah', 'Metode', 'Oleh', 'Perangkat'],
  IMG: ['ID', 'Versi', 'Data 1', 'Data 2', 'Data 3']
};
var SET_ROWS = [
  ['Nama toko', 'Warung Makan Contoh', 'Tampil di struk dan halaman pesan online'],
  ['Mode', 'Sendiri', 'Sendiri = owner jadi kasir. Karyawan = kasir masuk pakai nama + PIN'],
  ['WA owner', '6281200000000', 'Format 62xxx, untuk ringkasan tutup shift'],
  ['PIN owner', '1234', 'Untuk aplikasi Owner dan persetujuan di Kasir. Jangan sama dengan PIN kasir'],
  ['Kunci toko', '', 'Dibuat otomatis. Jangan dibagikan selain lewat Link Kasir'],
  ['URL web app', '', 'Diisi otomatis. Isi manual hanya bila diminta'],
  ['Link Kasir', '', 'Buka link ini di HP/tablet kasir'],
  ['Akun tunai (Buku Kas)', 'Kas Tunai', 'Nama akun di template Buku Kas & Laba Rugi untuk uang tunai'],
  ['Akun QRIS (Buku Kas)', 'QRIS / E-wallet', 'Nama akun di Buku Kas untuk pembayaran QRIS'],
  ['Akun transfer (Buku Kas)', 'Bank 1', 'Nama akun di Buku Kas untuk transfer bank'],
  ['Kategori penjualan (Buku Kas)', 'Penjualan Produk', 'Kategori pemasukan di Buku Kas'],
  ['Kanal (Buku Kas)', 'Offline / Toko', 'Kanal penjualan di Buku Kas'],
  ['Nama toko (Profit Seller)', 'Toko Offline', 'Profil toko di template Profit Seller (platform Lainnya)'],
  ['Kunci owner', '', 'Dibuat otomatis. Hanya untuk Link Owner'],
  ['Link Owner', '', 'Buka di HP owner/manager untuk Pantau, pesanan online, dan notifikasi'],
  ['Kode lisensi', '', 'Dari Readyku setelah pembelian. Terikat ke email Google pemilik Sheet ini'],
  ['Pesan online', 'Tidak', 'Ya = halaman pesan online untuk pembeli aktif'],
  ['Kunci pesan', '', 'Dibuat otomatis untuk Link Pesan Online'],
  ['Link Pesan Online', '', 'Bagikan ke pembeli (WA, Instagram, QR di meja)'],
  ['WA toko', '6281200000000', 'Format 62xxx. Pembeli mengirim pesanan dan bukti bayar ke nomor ini'],
  ['Rekening (pesan online)', 'BCA 1234567890 a.n. Warung Makan Contoh', 'Kosongkan bila tidak menerima transfer'],
  ['Link gambar QRIS', '', 'Link Google Drive gambar QRIS (dibagikan: siapa saja yang memiliki link)'],
  ['Bayar di tempat (pesan online)', 'Ya', 'Ya = pembeli boleh bayar saat mengambil'],
  ['Diantar (pesan online)', 'Tidak', 'Ya = pembeli boleh minta diantar (isi alamat)'],
  ['Pesan paling cepat (hari)', '0', '0 = bisa untuk hari ini. 1 atau lebih = sistem PO (pesan H-1 dst.)'],
  ['Notif pesanan masuk', 'Ya', 'Notifikasi ke aplikasi Owner setiap ada pesanan dari kasir'],
  ['Notif pesanan online', 'Ya', 'Notifikasi ke Owner dan perangkat kasir'],
  ['Notif stok menipis', 'Ya', 'Saat stok mencapai Stok minimum atau habis'],
  ['Notif pembatalan', 'Ya', 'Setiap pesanan dibatalkan'],
  ['Notif selisih laci', 'Ya', 'Saat tutup shift / kasir ada selisih uang, dan saat uang diambil dari laci'],
  ['Notif keamanan', 'Ya', 'PIN salah berkali-kali, kasir dikeluarkan, masuk ganda'],
  ['Diskon tanpa persetujuan (maks %)', '10', 'Kasir boleh memberi diskon sampai persen ini. Lebih besar butuh PIN owner/manager'],
  ['Uang keluar tanpa persetujuan (maks Rp)', '50000', 'Kasir boleh mengambil uang laci untuk belanja kecil sampai jumlah ini. Lebih besar butuh PIN owner/manager'],
  ['Kategori uang keluar (Buku Kas)', 'Beban Operasional Lain', 'Kategori pengeluaran di Buku Kas untuk uang keluar dari laci'],
  ['Kasbon', 'Ya', 'Ya = kasir boleh mencatat penjualan kasbon (pelanggan bayar nanti)'],
  ['Notif kasbon', 'Ya', 'Kasbon baru dan pelunasan kasbon'],
  ['Notif ringkasan harian', 'Ya', 'Ringkasan hari ini dikirim ke HP owner setiap hari'],
  ['Jam ringkasan harian', '21', 'Jam (0-23) ringkasan harian dikirim. Aktif setelah menu Readyku > Siapkan Kasir atau Izinkan & tes notifikasi'],
  ['Pembaruan otomatis', 'Ya', 'Ya = perbaikan dari Readyku terpasang sendiri, tanpa pasang ulang. Tidak = jangan ambil pembaruan']
];
var NOTIF_SET = { pesanan: 'Notif pesanan masuk', online: 'Notif pesanan online', stok: 'Notif stok menipis', batal: 'Notif pembatalan', selisih: 'Notif selisih laci', keamanan: 'Notif keamanan',
  kasbon: 'Notif kasbon', ringkasan: 'Notif ringkasan harian' };
var NOTIF_Q = {};   // peran yang perlu dikirimi push di akhir permintaan
var CTX = {};       // cache per permintaan

/* ================= Menu di Google Sheet ================= */
// Sengaja ditaruh paling atas: di editor Apps Script, fungsi pertama langsung terpilih, jadi owner cukup klik Run
// untuk memberi semua izin Google (termasuk notifikasi) dan mengirim tes notifikasi.
function IZINKAN_DAN_TES_NOTIFIKASI() { return tesNotifikasi(); }
function onOpen() {
  SpreadsheetApp.getUi().createMenu('Readyku')
    .addItem('Mulai pasang / tampilkan link aplikasi', 'mulai')
    .addItem('Tempel alamat aplikasi', 'tempelAlamat')
    .addSeparator()
    .addItem('Siapkan Kasir', 'siapkanKasir')
    .addItem('Link Owner (Pantau & notifikasi)', 'tampilLinkOwner')
    .addItem('Link Pesan Online', 'tampilLinkPesan')
    .addItem('Izinkan & tes notifikasi', 'tesNotifikasi')
    .addItem('Kirim ringkasan hari ini', 'ringkasanSekarang')
    .addSeparator()
    .addItem('Ekspor ke Manajer Stok Barang', 'eksporStok')
    .addItem('Ekspor ke Kalkulator HPP', 'eksporHPP')
    .addItem('Ekspor ke Buku Kas & Laba Rugi', 'eksporKas')
    .addItem('Ekspor ke Profit Seller', 'eksporProfit')
    .addSeparator()
    .addItem('Cek lisensi', 'cekLisensi')
    .addItem('Periksa pembaruan', 'periksaPembaruan')
    .addItem('Buat struktur sheet', 'buatStruktur')
    .addToUi();
}

function buatStruktur() {
  CTX = {};
  emailPemilik_(); // simpan email owner selagi dijalankan dari menu Sheet
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var s = ensureSheet_(ss, SH.SET, ['Setelan', 'Isi', 'Keterangan']);
  if (s.getLastRow() < 2) s.getRange(2, 1, SET_ROWS.length, 3).setValues(SET_ROWS);
  else {
    var ada = setMap_().row;
    SET_ROWS.forEach(function (r) { if (!ada[r[0]]) s.getRange(s.getLastRow() + 1, 1, 1, 3).setValues([r]); });
    var pin = setMap_(); if (pin.row['PIN owner']) s.getRange(pin.row['PIN owner'], 3).setValue(SET_ROWS[3][2]);
  }
  var m = ensureSheet_(ss, SH.MENU, H.MENU);
  // Data contoh hanya diisi sekali, di Sheet yang benar-benar baru. Kalau owner sudah menghapusnya, jangan muncul lagi.
  var pp = PropertiesService.getScriptProperties(), contohBaru = !pp.getProperty('contoh_diisi');
  if (contohBaru && m.getLastRow() < 2) m.getRange(2, 1, CONTOH_MENU.length, CONTOH_MENU[0].length).setValues(CONTOH_MENU);
  var k = ensureSheet_(ss, SH.KASIR, H.KASIR);
  if (contohBaru && k.getLastRow() < 2) k.getRange(2, 1, 3, 4).setValues(CONTOH_KASIR.map(function (c) { return [c[0], c[1], 'Ya', c[2]]; }));
  else if (k.getLastRow() >= 2) {
    var kv = k.getRange(2, 4, k.getLastRow() - 1, 1).getValues();
    for (var i = 0; i < kv.length; i++) if (!kv[i][0]) k.getRange(i + 2, 4).setValue('Kasir');
  }
  pp.setProperty('contoh_diisi', '1');
  ensureSheet_(ss, SH.TRX, H.TRX);
  ensureSheet_(ss, SH.ITEM, H.ITEM);
  ensureSheet_(ss, SH.SHIFT, H.SHIFT);
  ensureSheet_(ss, SH.RESEP, H.RESEP);
  ensureSheet_(ss, SH.SESI, H.SESI);
  ensureSheet_(ss, SH.ONL, H.ONL);
  ensureSheet_(ss, SH.LOG, H.LOG);
  ensureSheet_(ss, SH.NOTIF, H.NOTIF);
  ensureSheet_(ss, SH.SUB, H.SUB);
  ensureSheet_(ss, SH.KELUAR, H.KELUAR);
  ensureSheet_(ss, SH.KASBON, H.KASBON);
  ensureSheet_(ss, SH.LUNAS, H.LUNAS);
  ensureSheet_(ss, SH.IMG, H.IMG);
  buatRingkasan_(ss);
  formatKolom_(ss);
  kunciToko_(); kunciLain_('Kunci owner'); kunciLain_('Kunci pesan');
  props_().setProperty('struktur', VERSI);
  return 'ok';
}

// Tanggal tampil hari/bulan/tahun dan angka pakai pemisah ribuan, apa pun pengaturan wilayah Sheet.
function fmt_() {
  return [[SH.TRX, 3, '@'], [SH.SHIFT, 4, '@'], [SH.SHIFT, 5, '@'], [SH.TRX, 2, 'dd/mm/yyyy'], [SH.TRX, 12, 'dd/mm/yyyy hh:mm'], [SH.TRX, 9, '#,##0'], [SH.TRX, 10, '#,##0'],
    [SH.ITEM, 2, 'dd/mm/yyyy'], [SH.ITEM, 8, '#,##0'], [SH.ITEM, 9, '#,##0'], [SH.MENU, 4, '#,##0'], [SH.KASIR, 2, '@'],
    [SH.SHIFT, 6, '#,##0'], [SH.SHIFT, 7, '#,##0'], [SH.SHIFT, 8, '#,##0'], [SH.SHIFT, 9, '#,##0'], [SH.SHIFT, 10, '#,##0'], [SH.SHIFT, 11, '#,##0'],
    [SH.SESI, 5, 'dd/mm/yyyy hh:mm'], [SH.SESI, 6, 'dd/mm/yyyy hh:mm'], [SH.ONL, 2, 'dd/mm/yyyy hh:mm'], [SH.ONL, 4, '@'], [SH.ONL, 9, '#,##0'], [SH.ONL, 13, 'dd/mm/yyyy hh:mm'],
    [SH.LOG, 1, 'dd/mm/yyyy hh:mm:ss'], [SH.NOTIF, 1, 'dd/mm/yyyy hh:mm:ss'], [SH.SUB, 5, 'dd/mm/yyyy hh:mm'], [SH.RING, 2, '#,##0'],
    [SH.MENU, 15, '@'], [SH.TRX, 13, '#,##0'], [SH.ITEM, 11, '#,##0'], [SH.SHIFT, 13, '#,##0'], [SH.SHIFT, 14, '#,##0'], [SH.SHIFT, 15, '#,##0'], [SH.ONL, 15, '@'], [SH.ONL, 16, '@'],
    [SH.KELUAR, 2, 'dd/mm/yyyy'], [SH.KELUAR, 3, '@'], [SH.KELUAR, 7, '#,##0'], [SH.KELUAR, 9, 'dd/mm/yyyy hh:mm'],
    [SH.KASBON, 2, 'dd/mm/yyyy'], [SH.KASBON, 4, '@'], [SH.KASBON, 5, '#,##0'], [SH.KASBON, 6, '#,##0'], [SH.KASBON, 7, '#,##0'], [SH.KASBON, 9, 'dd/mm/yyyy hh:mm'],
    [SH.LUNAS, 1, 'dd/mm/yyyy hh:mm'], [SH.LUNAS, 4, '#,##0']];
}
function formatBaris_(sh, r0, n) {
  var nm = sh.getName();
  fmt_().forEach(function (x) { if (x[0] === nm) sh.getRange(r0, x[1], n, 1).setNumberFormat(x[2]); });
}
// Tambah baris di bawah data. Bila Sheet penuh, sediakan 500+ baris baru yang sudah berformat
// (baris yang ditambah Google sendiri tidak membawa format kolom: jam jadi nilai waktu, tanggal ikut wilayah Sheet).
function tulis_(sh, rows) {
  if (!rows.length) return;
  var r0 = sh.getLastRow() + 1, butuh = r0 + rows.length - 1, maks = sh.getMaxRows();
  if (butuh > maks) { var n = Math.max(butuh - maks, 500); sh.insertRowsAfter(maks, n); formatBaris_(sh, maks + 1, n); }
  sh.getRange(r0, 1, rows.length, rows[0].length).setValues(rows);
}
function formatKolom_(ss) {
  try { ss.setSpreadsheetTimeZone('Asia/Jakarta'); } catch (e) {}
  // Rapikan isi lama yang terlanjur jadi nilai waktu/tanggal di kolom teks (jam transaksi, buka/tutup shift).
  [[SH.TRX, 3, 'HH:mm'], [SH.SHIFT, 4, 'dd/MM/yyyy HH:mm'], [SH.SHIFT, 5, 'dd/MM/yyyy HH:mm']].forEach(function (x) {
    var sh = ss.getSheetByName(x[0]), n = sh ? sh.getLastRow() - 1 : 0;
    if (n < 1) return;
    var rg = sh.getRange(2, x[1], n, 1), v = rg.getValues(), ubah = false;
    v.forEach(function (row) { if (row[0] instanceof Date) { row[0] = Utilities.formatDate(row[0], tz_(), x[2]); ubah = true; } });
    if (ubah) { rg.setNumberFormat('@'); rg.setValues(v); }
  });
  fmt_().forEach(function (x) {
    var sh = ss.getSheetByName(x[0]);
    if (sh) sh.getRange(2, x[1], Math.max(sh.getMaxRows() - 1, 1), 1).setNumberFormat(x[2]);
  });
  var r = ss.getSheetByName(SH.RING);
  if (r) r.getRange(2, 2).setNumberFormat('dd/mm/yyyy');
}

var CONTOH_MENU = [
  ['AYG', 'Makanan', 'Ayam geprek', 18000, 'Ya', 'Level pedas', '0, 1, 2, 3, 5', '', '', '', '', '', 'Ya', 'Ayam goreng tepung, sambal bawang'],
  ['NSG', 'Makanan', 'Nasi goreng', 17000, 'Ya', 'Porsi', 'Biasa, Spesial +5000', '', '', '', '', '', 'Ya', ''],
  ['MIG', 'Makanan', 'Mie goreng', 15000, 'Ya', 'Porsi', 'Biasa, Spesial +5000', '', '', '', '', '', 'Ya', ''],
  ['SOT', 'Makanan', 'Soto ayam', 16000, 'Ya', '', '', '', '', '', '', '', 'Ya', ''],
  ['ETH', 'Minuman', 'Es teh', 5000, 'Ya', 'Rasa', 'Manis, Tawar', '', '', '', '', '', 'Ya', ''],
  ['EJR', 'Minuman', 'Es jeruk', 7000, 'Ya', '', '', '', '', '', '', '', 'Ya', ''],
  ['KSU', 'Minuman', 'Kopi susu', 12000, 'Ya', 'Sajian', 'Panas, Es +2000', '', '', '', '', '', 'Ya', ''],
  ['TLR', 'Tambahan', 'Telur ceplok', 4000, 'Ya', '', '', '', '', 30, 5, '', 'Ya', ''],
  ['NSP', 'Tambahan', 'Nasi putih', 5000, 'Ya', '', '', '', '', '', '', '', 'Ya', ''],
  ['KRP', 'Tambahan', 'Kerupuk', 2000, 'Ya', '', '', '', '', '', '', '', 'Ya', '']
];

// Setelah kode diganti versi baru, permintaan pertama dari Kasir/Owner melengkapi sheet, kolom, dan Setelan baru
// sekali saja, sehingga pemilik tidak perlu menjalankan menu apa pun agar fitur baru langsung jalan.
function perbarui_() {
  try {
    var p = props_();
    if (p.getProperty('struktur') === VERSI + '.' + REV) {
      // jadwal ringkasan gagal karena izin: coba lagi paling sering sejam sekali (siapa tahu owner sudah memberi izin)
      if (p.getProperty('jadwal_err')) { var c = CacheService.getScriptCache(); if (!c.get('jadwal_coba')) { c.put('jadwal_coba', '1', 3600); pasangJadwal_(); } }
      return;
    }
    var lock = LockService.getScriptLock();
    if (!lock.tryLock(25000)) return;
    try {
      if (p.getProperty('struktur') !== VERSI + '.' + REV) {
        var c = CacheService.getScriptCache();
        if (c.get('migrasi_tunda')) return;
        buatStruktur(); CTX = {};
        pasangJadwal_(); c.put('jadwal_coba', '1', 3600);
        if (migrasi_()) p.setProperty('struktur', VERSI + '.' + REV); else c.put('migrasi_tunda', '1', 600);
      }
    } finally { lock.releaseLock(); }
  } catch (x) { try { log_('Perbarui struktur gagal', 'Sistem', '', String(x)); } catch (y) {} }
}

function ensureSheet_(ss, name, header) {
  var sh = ss.getSheetByName(name);
  if (!sh) sh = ss.insertSheet(name);
  var ada = sh.getLastRow() < 1 ? 0 : sh.getRange(1, 1, 1, header.length).getValues()[0].filter(function (x) { return x !== ''; }).length;
  if (ada < header.length) {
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
  if (CTX.set) return CTX.set;
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.SET);
  var v = sh.getRange(2, 1, Math.max(sh.getLastRow() - 1, 1), 2).getValues();
  var map = {}, row = {};
  for (var i = 0; i < v.length; i++) { map[String(v[i][0]).trim()] = v[i][1]; row[String(v[i][0]).trim()] = i + 2; }
  return (CTX.set = { v: map, row: row, sh: sh });
}
function setSet_(name, value) {
  var m = setMap_();
  if (m.row[name]) { m.sh.getRange(m.row[name], 2).setValue(value); m.v[name] = value; }
}
function ya_(name) { return /^(ya|y|yes|on|aktif|1)$/i.test(String(setMap_().v[name] || '').trim()); }
function kunciToko_() { return kunciLain_('Kunci toko'); }
function kunciLain_(nama) {
  var m = setMap_();
  var k = String(m.v[nama] || '');
  if (!k) { k = Utilities.getUuid().replace(/-/g, '').slice(0, 20); setSet_(nama, k); }
  return k;
}
function linkDari_(path, frag, isi) { return APP_URL + path + '#' + frag + '=' + Utilities.base64EncodeWebSafe(JSON.stringify(isi)).replace(/=+$/, ''); }

function siapkanKasir() {
  mintaIzin_();
  buatStruktur(); pasangJadwal_();
  var ui = SpreadsheetApp.getUi();
  var url = urlWebApp_(ui);
  if (!url) return;
  var link = buatLink_(url).kasir;
  var lic = statusLisensi_();
  dialogLink_(ui, 'Link Kasir Readyku', link, 'Buka link ini di HP atau tablet kasir, lalu pilih <b>Tambahkan ke layar utama</b>.',
    'Link ini berisi kunci toko. Bagikan hanya ke perangkat kasir toko kamu.' + (lic.ok ? '' : '<br><b style="color:#c0392b">' + lic.pesan + '</b>'));
}
function buatLink_(url) {
  var L = { kasir: linkDari_('', 's', { u: url, k: kunciToko_() }), owner: linkDari_('owner.html', 'o', { u: url, o: kunciLain_('Kunci owner') }),
    pesan: linkDari_('pesan.html', 'p', { u: url, p: kunciLain_('Kunci pesan') }) };
  setSet_('URL web app', url); setSet_('Link Kasir', L.kasir); setSet_('Link Owner', L.owner); setSet_('Link Pesan Online', L.pesan);
  return L;
}

/* ================= Pasang dengan wizard ================= */
// Pembeli klik MULAI PASANG: isi nama toko & PIN (sekali layar izin Google), lalu 3 klik di Apps Script
// (Deploy > New deployment > Deploy; setelannya sudah terisi dari appsscript.json) dan klik link /exec.
// Saat link /exec dibuka pertama kali, alamatnya dicatat dan link aplikasi dibuat; wizard di Sheet mendeteksinya sendiri.
// Catatan: penerbitan lewat Apps Script API tidak bisa untuk proyek Cloud bawaan, jadi tidak dipakai.
var POLA_URL = /^https:\/\/script\.google\.com\/(?:(?:a\/[\w.-]+\/)?macros\/s|a\/macros\/[\w.-]+\/s)\/[\w-]+\/exec$/;
// Sheet master Readyku (sumber link salinan pembeli). Panduan pasang tidak boleh dijalankan di sini.
var MASTER_ID = '178RVm2qtBFZqn8ZHIGp0GqLlP85n_i-s41nlwgetlns';
function diMaster_() { try { return SpreadsheetApp.getActiveSpreadsheet().getId() === MASTER_ID; } catch (e) { return false; } }
var PESAN_MASTER = 'Ini file master Readyku, bukan salinan toko. Buat salinan dulu (menu File > Buat salinan), lalu klik MULAI PASANG di salinan itu.';
// Terima alamat /exec dalam bentuk apa pun (ada /dev, ?..., /u/0/) atau Deployment ID (AKfycb...) yang tersalin dari tombol Copy pertama.
function rapikanUrl_(t) {
  t = String(t || '').trim();
  var m = t.match(/script\.google\.com\/a\/macros\/([\w.-]+)\/s\/([\w-]{5,})/); // Google Workspace
  if (m) return 'https://script.google.com/a/macros/' + m[1] + '/s/' + m[2] + '/exec';
  m = t.match(/script\.google\.com\/(?:a\/([\w.-]+)\/)?(?:u\/\d+\/)?macros\/s\/([\w-]{5,})/);
  if (m) return 'https://script.google.com/' + (m[1] ? 'a/' + m[1] + '/' : '') + 'macros/s/' + m[2] + '/exec';
  m = t.match(/^(AKfyc[\w-]{5,})$/);
  return m ? 'https://script.google.com/macros/s/' + m[1] + '/exec' : '';
}
// Panduan pasang memakai kotak isian bawaan Google (ui.prompt) dan dialog tanpa google.script.run:
// google.script.run gagal (PERMISSION_DENIED) bila browser masuk ke lebih dari satu akun Google.
function mulai() {
  var ui = SpreadsheetApp.getUi();
  if (diMaster_()) { ui.alert('Buat salinan dulu', PESAN_MASTER, ui.ButtonSet.OK); return; }
  mintaIzin_();
  buatStruktur(); CTX = {}; catatHead_();
  var L = wzStatus().selesai;
  if (L) return dialogSelesai_(L);
  var pp = props_();
  if (!pp.getProperty('data_toko')) { if (!tanyaData_(ui)) return; }
  else if (pp.getProperty('terbit_dilihat')) {
    // Kali kedua: mungkin halaman Berhasil tidak muncul. Tawarkan tempel alamat, Cancel = lihat langkahnya lagi.
    var r = ui.prompt('Sudah klik Deploy?', 'Tempel alamat aplikasi di sini: di kotak New deployment, klik Copy di bawah link biru Web app, lalu tempel (Ctrl+V) dan klik OK.\n\nBelum Deploy? Klik Cancel untuk melihat langkahnya.', ui.ButtonSet.OK_CANCEL);
    if (r.getSelectedButton() === ui.Button.OK && String(r.getResponseText()).trim()) {
      var h = wzUrl(r.getResponseText());
      if (h.ok) return dialogSelesai_(h.l);
      ui.alert('Alamat belum benar', h.err, ui.ButtonSet.OK);
    }
  }
  pp.setProperty('terbit_dilihat', '1');
  dialogTerbit_();
}
function tanyaData_(ui) {
  var B = ui.ButtonSet.OK_CANCEL, ok = function (r) { return r.getSelectedButton() === ui.Button.OK; }, r, i, nama = '', wa = '', pin = '';
  for (i = 0; i < 3 && !nama; i++) {
    r = ui.prompt('Pasang Kasir Readyku (1/3): nama toko', 'Ketik nama toko Anda. Tampil di struk dan halaman pesan online. Bisa diubah nanti di aplikasi Owner.', B);
    if (!ok(r)) return false;
    nama = String(r.getResponseText() || '').trim().slice(0, 40);
  }
  if (!nama) return false;
  for (i = 0; i < 3; i++) {
    r = ui.prompt('Pasang Kasir Readyku (2/3): nomor WhatsApp toko', 'Contoh: 081234567890. Pembeli mengirim pesanan ke nomor ini.\nBoleh dikosongkan dulu: langsung klik OK.', B);
    if (!ok(r)) return false;
    wa = String(r.getResponseText() || '').replace(/\D/g, '');
    if (!wa || (wa.length >= 9 && wa.length <= 15)) break;
    ui.alert('Nomor WA belum benar', 'Contoh yang benar: 081234567890.', ui.ButtonSet.OK); wa = '';
  }
  for (i = 0; i < 4; i++) {
    r = ui.prompt('Pasang Kasir Readyku (3/3): PIN owner', 'Buat PIN 4 sampai 8 angka untuk masuk aplikasi Owner di HP.\nCatat PIN ini, jangan sampai lupa.', B);
    if (!ok(r)) return false;
    pin = String(r.getResponseText() || '').trim();
    var h = wzSimpan({ toko: nama, wa: wa, mode: String(setMap_().v['Mode'] || 'Sendiri'), pin: pin, contoh: 'pakai' });
    if (h.ok) return true;
    ui.alert('Belum bisa disimpan', h.err, ui.ButtonSet.OK);
    if (!/PIN/.test(h.err)) return false;
  }
  return false;
}
// ScriptApp.getService().getUrl() di luar aplikasi web memberi alamat /exec palsu (milik HEAD, belum terbit).
// Alamat itu dicatat supaya halaman /exec bisa membedakan alamat asli dari yang palsu.
function catatHead_() { try { var u = ScriptApp.getService().getUrl() || ''; if (u) props_().setProperty('url_head', u); } catch (e) {} }
function wzSimpan(f) {
  f = f || {}; CTX = {};
  if (diMaster_()) return { ok: false, err: PESAN_MASTER };
  var nama = String(f.toko || '').trim().slice(0, 40), wa = String(f.wa || '').replace(/\D/g, '').replace(/^0/, '62'), pin = String(f.pin || '').trim();
  if (!nama) return { ok: false, err: 'Nama toko wajib diisi.' };
  if (wa && (wa.length < 9 || wa.length > 15)) return { ok: false, err: 'Nomor WA belum benar. Contoh: 081234567890.' };
  if (!pinValid_(pin)) return { ok: false, err: 'PIN owner harus 4 sampai 8 angka.' };
  if (f.contoh !== 'hapus' && CONTOH_KASIR.some(function (c) { return c[1] === pin; })) return { ok: false, err: 'PIN ini dipakai kasir contoh. Pilih PIN lain.' };
  setSet_('Nama toko', nama); setSet_('Mode', f.mode === 'Karyawan' ? 'Karyawan' : 'Sendiri'); setSet_('PIN owner', pin);
  if (wa) { setSet_('WA toko', wa); setSet_('WA owner', wa); }
  else ['WA toko', 'WA owner'].forEach(function (k) { if (/^62812000000/.test(String(setMap_().v[k] || ''))) setSet_(k, ''); });
  props_().setProperty('data_toko', '1');
  if (String(f.lic || '').trim()) setSet_('Kode lisensi', String(f.lic).trim());
  if (f.contoh === 'hapus') hapusContoh_({ r: 'owner', n: 'Owner' }, 'Pasang');
  log_('Pasang: data toko', 'Owner', 'Google Sheet', nama + ', mode ' + (f.mode === 'Karyawan' ? 'Karyawan' : 'Sendiri'));
  return { ok: true, selesai: wzStatus().selesai };
}
// Dipanggil wizard tiap beberapa detik: sudah terbit (alamat /exec dicatat dari halaman /exec atau ditempel)?
function wzStatus() {
  CTX = {};
  var url = String(setMap_().v['URL web app'] || '').trim();
  if (!POLA_URL.test(url) || !props_().getProperty('terpasang')) return { selesai: null };
  return { selesai: linkWizard_() };
}
function wzUrl(url) {
  CTX = {};
  if (diMaster_()) return { ok: false, err: PESAN_MASTER };
  url = rapikanUrl_(url);
  if (!url) return { ok: false, err: 'Ini belum alamat aplikasi. Di kotak New deployment, klik link biru di bawah tulisan Web app (berakhiran /exec), atau klik Copy di bawahnya lalu tempel di sini.' };
  if (url === props_().getProperty('url_head')) return { ok: false, err: 'Aplikasi belum diterbitkan. Klik Deploy > New deployment > Deploy dulu.' };
  catatTerbit_(url);
  return { ok: true, l: linkWizard_() };
}
function catatTerbit_(url) {
  var L = buatLink_(url); pasangJadwal_(); selesaiPasang_(L);
  log_('Pasang: aplikasi terbit', 'Owner', 'Google Sheet', url);
}
function linkWizard_() {
  var set = setMap_().v;
  return { owner: String(set['Link Owner'] || ''), kasir: String(set['Link Kasir'] || ''), toko: String(set['Nama toko'] || ''), lic: statusLisensi_() };
}
// Halaman saat alamat /exec dibuka tanpa kunci. Pertama kali (baru terbit) alamatnya dicatat. Tidak pernah menampilkan link berkunci.
function halamanTerbit_() {
  var baru = false;
  try {
    var lock = LockService.getScriptLock();
    if (lock.tryLock(15000)) {
      try {
        CTX = {};
        var url = ''; try { url = ScriptApp.getService().getUrl() || ''; } catch (e) {}
        if (POLA_URL.test(url) && url !== props_().getProperty('url_head') && !POLA_URL.test(String(setMap_().v['URL web app'] || '').trim())) { catatTerbit_(url); baru = true; }
      } finally { lock.releaseLock(); }
    }
  } catch (e) { try { log_('Catat alamat gagal', 'Sistem', '', String(e)); } catch (x) {} }
  // Pertama kali terbit: QR aplikasi Owner langsung tampil di sini (alamat /exec baru saja dibuat dan hanya diketahui owner).
  if (baru) return HtmlService.createHtmlOutput(htmlSelesai_(linkWizard_(), false)).setTitle('Kasir Readyku').addMetaTag('viewport', 'width=device-width, initial-scale=1');
  var isi = !POLA_URL.test(String(setMap_().v['URL web app'] || '').trim()) ? '<h1>Aplikasi sudah terbit</h1><p>Kembali ke tab <b>Google Sheet</b>, lalu tempel alamat halaman ini (yang berakhiran /exec) di kotak yang tersedia.</p>'
    : '<h1>Kasir Readyku aktif</h1><p>Aplikasi ini tersambung ke Google Sheet toko. Buka aplikasi lewat link atau QR dari owner toko.</p>';
  return HtmlService.createHtmlOutput('<div style="font-family:system-ui,sans-serif;max-width:520px;margin:40px auto;padding:0 18px;color:#12263A">' + isi + '</div>')
    .setTitle('Kasir Readyku').addMetaTag('viewport', 'width=device-width, initial-scale=1');
}
// Setelah terpasang, tab MULAI berisi link aplikasi Owner supaya mudah ditemukan lagi.
function selesaiPasang_(L) {
  props_().setProperty('terpasang', new Date().toISOString());
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('MULAI');
  if (!sh) return;
  try {
    var col = sh.getRange(1, 2, Math.max(sh.getLastRow(), 1), 1).getValues(), r = 0;
    for (var i = 0; i < col.length; i++) if (/^STATUS:/.test(String(col[i][0]))) { r = i + 1; break; }
    if (!r) return;
    sh.getRange(r, 2, 5, 1).setValues([['STATUS: SUDAH TERPASANG'], ['Klik tombol MULAI PASANG kapan saja untuk menampilkan QR aplikasi Owner lagi. Semua pengaturan toko ada di aplikasi Owner, tab Atur.'],
      ['Link aplikasi Owner (untuk HP owner):'], [L.owner], ['Link aplikasi kasir ada di aplikasi Owner > Atur > Kasir & PIN > Pasang aplikasi kasir.']]);
    sh.getRange(r, 2).setFontColor('#0E7C6E'); sh.getRange(r + 3, 2).setWrap(true).setFontSize(10);
  } catch (e) {}
}
// Dijalankan Readyku sekali di Sheet master sebelum dibagikan: tab MULAI + tombol, sembunyikan sheet teknis,
// kosongkan kunci, link, lisensi, dan Script Properties supaya setiap salinan pembeli membuat kuncinya sendiri.
function siapkanMasterReadyku() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  PropertiesService.getScriptProperties().deleteProperty('contoh_diisi'); // menu & kasir contoh kembali bila sudah dihapus
  buatStruktur(); CTX = {};
  SET_ROWS.forEach(function (r) { setSet_(r[0], r[1]); }); // nama toko, WA, PIN, mode, rekening, dst. kembali ke bawaan
  ['Kunci toko', 'Kunci owner', 'Kunci pesan', 'URL web app', 'Link Kasir', 'Link Owner', 'Link Pesan Online', 'Kode lisensi'].forEach(function (k) { setSet_(k, ''); });
  var sh = ss.getSheetByName('MULAI') || ss.insertSheet('MULAI', 0);
  sh.clear(); sh.getImages().forEach(function (i) { i.remove(); });
  ss.setActiveSheet(sh); ss.moveActiveSheet(1);
  sh.setHiddenGridlines(true); sh.setColumnWidth(1, 28); sh.setColumnWidth(2, 760);
  var teks = [['KASIR READYKU'], ['Aplikasi kasir di HP, data tersimpan di Google Sheet milik Anda sendiri.'], [''], [''], [''], [''], [''], [''],
    ['Cara pasang (sekali saja, pakai laptop/komputer, sekitar 3 menit):'],
    ['1. Klik tombol hijau MULAI PASANG di atas (atau menu Readyku > Mulai pasang di bagian atas layar).'],
    ['2. Google meminta izin: klik Lanjutkan > pilih akun Anda > Lanjutan (Advanced) > Buka Kasir Readyku > centang Pilih semua > Lanjutkan.'],
    ['    Tulisan "Google belum memverifikasi aplikasi ini" itu wajar: aplikasinya ada di Sheet milik Anda sendiri, bukan pihak lain.'],
    ['3. Isi nama toko, nomor WA, dan PIN owner di kotak yang muncul (kalau kotaknya belum muncul, klik MULAI PASANG sekali lagi).'],
    ['4. Ikuti layar berikutnya: Buka Apps Script, klik Deploy (Terapkan) > New deployment (Deployment baru) > Deploy, lalu klik link biru yang berakhiran /exec.'],
    ['5. Halaman Berhasil menampilkan QR. Scan pakai HP: aplikasi Owner terbuka. Menu, harga, kasir, QRIS: semua diatur dari HP (tab Atur).'],
    ['Panduan bergambar dan video: ' + APP_URL + 'panduan.html'], ['Sheet lain (Transaksi, Menu, Shift, dan seterusnya) diisi otomatis oleh aplikasi. Tidak perlu diubah manual.'], [''],
    ['STATUS: BELUM TERPASANG'], ['Klik MULAI PASANG.']];
  sh.getRange(2, 2, teks.length, 1).setValues(teks).setFontSize(13).setFontColor('#12263A').setWrap(true).setVerticalAlignment('middle');
  sh.getRange('B2').setFontSize(26).setFontWeight('bold').setFontColor('#0E7C6E');
  sh.getRange('B10').setFontWeight('bold'); sh.getRange(1 + teks.length - 1, 2).setFontWeight('bold').setFontColor('#c0392b');
  for (var r = 4; r <= 9; r++) sh.setRowHeight(r, 22);
  var img = sh.insertImage(APP_URL + 'tombol-mulai.png', 2, 4);
  img.setWidth(560).setHeight(93).assignScript('mulai').setAltTextTitle('MULAI PASANG').setAltTextDescription('Klik untuk memasang Kasir Readyku');
  ['Sesi', 'Log', 'Notifikasi', 'Langganan Notif', 'Gambar'].forEach(function (n) { var x = ss.getSheetByName(n); if (x) x.hideSheet(); });
  ss.getSheets().forEach(function (x) { if (/^(Sheet|Lembar|Sheet )1$/i.test(x.getName()) && x.getLastRow() === 0 && x.getLastColumn() === 0) ss.deleteSheet(x); });
  var log = ss.getSheetByName(SH.LOG); if (log && log.getLastRow() > 1) log.deleteRows(2, log.getLastRow() - 1);
  ScriptApp.getProjectTriggers().forEach(function (t) { ScriptApp.deleteTrigger(t); });
  PropertiesService.getScriptProperties().deleteAllProperties();
  return 'Master siap';
}

var GAYA_PASANG = '<style>*{box-sizing:border-box}body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#12263A;margin:0 auto;padding:6px 8px;font-size:15px;line-height:1.45;max-width:560px}' +
  'h2{font-size:21px;margin:6px 0}p{margin:6px 0}.box{background:#f4f7f6;border-radius:12px;padding:10px 14px;margin:8px 0}ol{padding-left:20px;margin:6px 0}li{margin:5px 0}' +
  '.go{display:block;width:100%;min-height:50px;line-height:50px;margin-top:12px;border:0;border-radius:12px;background:#0E7C6E;color:#fff;font-size:17px;font-weight:800;text-align:center;text-decoration:none;cursor:pointer}' +
  '.alt{background:#fff;color:#12263A;border:1px solid #cfdad7;font-size:15px;min-height:44px;line-height:44px}.note{color:#5b6b74;font-size:13px}.err{color:#c0392b;font-weight:700}.c{text-align:center}' +
  '.qr{width:230px;margin:8px auto;background:#fff;padding:8px;border:1px solid #e3ebe9;border-radius:12px}.qr svg{display:block;width:100%;height:auto}</style>';
function dialogTerbit_() {
  var editor = 'https://script.google.com/d/' + ScriptApp.getScriptId() + '/edit';
  var html = '<!DOCTYPE html><html><head><meta charset="utf-8">' + GAYA_PASANG + '</head><body>' +
    '<h2>Terbitkan aplikasi (sekali saja)</h2><div class="box"><ol>' +
    '<li>Klik tombol hijau <b>Buka Apps Script</b> di bawah. Tab baru terbuka.</li>' +
    '<li>Di kanan atas tab itu, klik tombol biru <b>Deploy</b> (Terapkan), lalu <b>New deployment</b> (Deployment baru).</li>' +
    '<li>Setelannya sudah benar, jangan diubah. Langsung klik <b>Deploy</b> (Terapkan). Kalau Google minta izin, izinkan seperti tadi.</li>' +
    '<li>Muncul tulisan <b>Deployment successfully</b> (berhasil). Di bawah tulisan <b>Web app</b> (Aplikasi web), klik <b>link biru</b> yang berakhiran <b>/exec</b>.</li>' +
    '<li>Halaman <b>Berhasil</b> terbuka dan menampilkan <b>QR</b>. Scan QR itu pakai kamera HP. Selesai.</li></ol></div>' +
    '<a class="go" href="' + editor + '" target="_blank" rel="noopener">Buka Apps Script</a>' +
    '<p class="note">Halaman Berhasil tidak muncul? Klik <b>Copy</b> di bawah link biru tadi, lalu klik tombol <b>MULAI PASANG</b> lagi dan tempel alamatnya.</p>' +
    '<p class="note">Bingung? <a href="' + APP_URL + 'panduan.html" target="_blank" rel="noopener">Lihat panduan bergambar dan video</a>.</p>' +
    '<button class="go alt" onclick="google.script.host.close()">Tutup</button></body></html>';
  SpreadsheetApp.getUi().showModalDialog(HtmlService.createHtmlOutput(html).setWidth(560).setHeight(560), 'Pasang Kasir Readyku');
}
function dialogSelesai_(L) {
  SpreadsheetApp.getUi().showModalDialog(HtmlService.createHtmlOutput(htmlSelesai_(L, true)).setWidth(560).setHeight(640), 'Kasir Readyku siap');
}
// Halaman/dialog "Selesai": QR aplikasi Owner. Dipakai di dialog Sheet dan di halaman /exec saat pertama terbit.
function htmlSelesai_(L, dialog) {
  var esc = function (t) { return String(t || '').replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  var lic = L.lic && !L.lic.ok ? '<p class="err">Lisensi belum aktif: ' + esc(L.lic.pesan) + '</p>' : '';
  return '<!DOCTYPE html><html><head><meta charset="utf-8">' + GAYA_PASANG + '</head><body>' +
    '<h2 class="c">' + (dialog ? 'Aplikasi siap' : 'Berhasil, aplikasi sudah terbit') + '</h2>' +
    '<p class="c">Scan QR ini pakai kamera HP untuk membuka <b>aplikasi Owner</b>, lalu masuk dengan PIN owner.</p>' +
    '<div class="qr" id="qr"></div>' +
    '<div class="box"><b>Langkah berikutnya di HP (tab Atur):</b><ol><li>Isi menu & harga (bisa dengan foto).</li><li>Tambah kasir & PIN bila ada karyawan.</li><li>Pasang aplikasi kasir di HP/tablet kasir lewat QR di sana.</li></ol></div>' + lic +
    '<a class="go" href="' + esc(L.owner) + '" target="_blank" rel="noopener">Buka aplikasi Owner di laptop ini</a>' +
    (dialog ? '<button class="go alt" onclick="google.script.host.close()">Tutup</button><p class="note c">Alamat aplikasi salah? Menu Readyku &gt; Tempel alamat aplikasi.</p>'
      : '<p class="note c">QR ini juga bisa dibuka lagi kapan saja: di Google Sheet toko, klik tombol MULAI PASANG.</p>') +
    '<script src="' + APP_URL + 'vendor/qrcode.js"></script><script>try{var q=qrcode(0,"M");q.addData(' + JSON.stringify(L.owner) + ');q.make();' +
    'document.getElementById("qr").innerHTML=q.createSvgTag({cellSize:4,margin:2,scalable:true});}catch(e){document.getElementById("qr").textContent="QR gagal dibuat. Pakai tombol hijau di bawah.";}</script></body></html>';
}
// Menu cadangan: tempel alamat /exec (atau Deployment ID) secara manual.
function tempelAlamat() {
  var ui = SpreadsheetApp.getUi();
  if (diMaster_()) { ui.alert('Buat salinan dulu', PESAN_MASTER, ui.ButtonSet.OK); return; }
  buatStruktur(); CTX = {}; catatHead_();
  var r = ui.prompt('Tempel alamat aplikasi', 'Di Apps Script: Deploy > Manage deployments, klik Copy di bawah Web app URL, lalu tempel di sini.', ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return;
  var h = wzUrl(r.getResponseText());
  if (!h.ok) { ui.alert('Alamat belum benar', h.err, ui.ButtonSet.OK); return; }
  dialogSelesai_(h.l);
}

function urlWebApp_(ui) {
  var url = String(setMap_().v['URL web app'] || '').trim();
  if (!POLA_URL.test(url)) {
    var r = ui.prompt('Tempel URL aplikasi web',
      'Di Apps Script: Terapkan > Kelola deployment > salin URL Aplikasi web (berakhiran /exec), lalu tempel di sini.', ui.ButtonSet.OK_CANCEL);
    if (r.getSelectedButton() !== ui.Button.OK) return '';
    url = rapikanUrl_(r.getResponseText());
    if (!url) {
      ui.alert('URL belum benar', 'URL harus diawali https://script.google.com/macros/s/ dan berakhiran /exec. Kalau belum ada, buat dulu: Terapkan > Deployment baru > Aplikasi web (akses: Siapa saja).', ui.ButtonSet.OK);
      return '';
    }
  }
  setSet_('URL web app', url);
  return url;
}
function tampilLinkOwner() {
  var ui = SpreadsheetApp.getUi(); buatStruktur();
  var url = urlWebApp_(ui); if (!url) return;
  var link = linkDari_('owner.html', 'o', { u: url, o: kunciLain_('Kunci owner') });
  setSet_('Link Owner', link);
  dialogLink_(ui, 'Link Owner', link, 'Buka di HP owner atau manager, masuk dengan PIN, lalu <b>Tambahkan ke layar utama</b> dan nyalakan notifikasi.',
    'Jangan dipasang di perangkat kasir. Manager masuk dengan PIN Manager dari sheet Kasir.');
}
function tampilLinkPesan() {
  var ui = SpreadsheetApp.getUi(); buatStruktur();
  var url = urlWebApp_(ui); if (!url) return;
  var link = linkDari_('pesan.html', 'p', { u: url, p: kunciLain_('Kunci pesan') });
  setSet_('Link Pesan Online', link);
  dialogLink_(ui, 'Link Pesan Online', link, 'Bagikan link ini ke pembeli: bio Instagram, status WA, atau QR di meja.',
    ya_('Pesan online') ? 'Pesan online sedang <b>aktif</b>.' : 'Pesan online masih <b>mati</b>. Ubah Setelan "Pesan online" menjadi Ya untuk membukanya.');
}
function dialogLink_(ui, judul, link, atas, bawah) {
  var html = HtmlService.createHtmlOutput(
    '<div style="font-family:sans-serif;font-size:14px"><p>' + atas + '</p>' +
    '<textarea id="l" style="width:100%;height:90px" readonly>' + link + '</textarea>' +
    '<p><button onclick="var t=document.getElementById(\'l\');t.select();document.execCommand(\'copy\');this.textContent=\'Tersalin\'">Salin link</button> ' +
    '<a target="_blank" href="https://wa.me/?text=' + encodeURIComponent(judul + ': ' + link) + '">Kirim lewat WhatsApp</a></p>' +
    '<p style="color:#666">' + bawah + '</p></div>'
  ).setWidth(460).setHeight(320);
  ui.showModalDialog(html, judul);
}

/* ================= Izin Google & tes notifikasi ================= */
// Layar izin Google sekarang bisa dicentang satu per satu. Notifikasi butuh izin "terhubung ke layanan eksternal".
function mintaIzin_() {
  if (typeof ScriptApp.requireAllScopes === 'function') ScriptApp.requireAllScopes(ScriptApp.AuthMode.FULL);   // memunculkan layar izin bila ada yang belum dicentang
}
function tesNotifikasi() {
  mintaIzin_(); buatStruktur();
  var jadwal = pasangJadwal_() ? '' : ' Ringkasan harian otomatis belum terpasang: jalankan lagi dan centang izin "berjalan saat Anda tidak ada".';
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.SUB), n = sh ? Math.max(0, sh.getLastRow() - 1) : 0;
  if (!n) return kabar_(jadwal ? 'Izin belum lengkap' : 'Izin sudah lengkap', (jadwal ? jadwal.trim() + ' ' : '') + 'Belum ada HP yang menyalakan notifikasi. Di HP owner buka aplikasi Owner > tab Notifikasi > Nyalakan notifikasi, lalu jalankan menu ini lagi untuk tes.');
  props_().deleteProperty('push_err');
  notif_('owner,kasir', 'tes', 'Tes notifikasi', 'Kalau pesan ini muncul, notifikasi ' + String(setMap_().v['Nama toko'] || 'toko') + ' sudah jalan.');
  var ok = kirimPush_(), err = props_().getProperty('push_err');
  return kabar_(err ? 'Notifikasi belum terkirim' : 'Tes notifikasi dikirim',
    err ? 'Google masih menolak mengirim. Jalankan lagi dan centang SEMUA izin, termasuk "terhubung ke layanan eksternal".'
        : 'Dikirim ke ' + ok + ' dari ' + n + ' perangkat. Kalau dalam 1 menit tidak muncul di HP, buka aplikasi Owner > Notifikasi dan nyalakan ulang.' + jadwal);
}
// Pesan untuk owner: kotak dialog bila dijalankan dari menu Sheet, catatan eksekusi bila dijalankan dari editor Apps Script.
function kabar_(judul, isi) {
  try { var ui = SpreadsheetApp.getUi(); ui.alert(judul, isi, ui.ButtonSet.OK); } catch (e) { console.log(judul + ': ' + isi); }
  return judul + ': ' + isi;
}

/* ================= Ringkasan harian ================= */
function jamRingkas_() { var j = parseInt(String(setMap_().v['Jam ringkasan harian']), 10); return isNaN(j) ? 21 : Math.min(23, Math.max(0, j)); }
// Satu pemicu per jam; ringkasan dikirim sekali sehari pada Jam ringkasan harian (bisa diubah di Setelan tanpa memasang ulang).
function pasangJadwal_() {
  try {
    if (!ScriptApp.getProjectTriggers().some(function (t) { return t.getHandlerFunction() === 'jadwalPerJam'; }))
      ScriptApp.newTrigger('jadwalPerJam').timeBased().everyHours(1).create();
    props_().deleteProperty('jadwal_err');
    return true;
  } catch (e) {
    if (!props_().getProperty('jadwal_err')) log_('Jadwal ringkasan gagal dipasang', '', '', String(e) + ' -> Jalankan menu Readyku > Izinkan & tes notifikasi dan centang semua izin, termasuk "berjalan saat Anda tidak ada".');
    props_().setProperty('jadwal_err', '1'); return false;
  }
}
// Masalah izin untuk aplikasi Owner: isi push_err ('izin'/'kirim') bila notifikasi gagal, 'jadwal' bila ringkasan harian belum terpasang.
function izinErr_() { var p = props_(); return p.getProperty('push_err') || (p.getProperty('jadwal_err') ? 'jadwal' : ''); }
function jadwalPerJam() {
  CTX = {}; NOTIF_Q = {};
  try { cekPembaruan_(); } catch (x) {}
  var now = new Date(), hari = ymd_(now);
  if (Number(Utilities.formatDate(now, tz_(), 'H')) !== jamRingkas_() || props_().getProperty('ringkas_terakhir') === hari) return 'lewat';
  var lock = LockService.getScriptLock(); if (!lock.tryLock(30000)) return 'sibuk';
  try { props_().setProperty('ringkas_terakhir', hari); return kirimRingkasan_(); } finally { lock.releaseLock(); }
}
function ringkasanSekarang() { CTX = {}; NOTIF_Q = {}; var r = kirimRingkasan_(true); return kabar_(r.judul, r.isi + (r.kirim ? '' : ' (notifikasi ringkasan sedang dimatikan, jadi hanya tampil di sini)')); }
function kirimRingkasan_(paksa) {
  var d = dashboard_(), kb = kasbonTerbuka_(), tipis = stokTipis_(), tgl = Utilities.formatDate(new Date(), tz_(), 'dd/MM');
  var judul = 'Ringkasan ' + tgl + ': ' + rupiah_(d.omzet) + ' · ' + d.n + ' pesanan', isi = [];
  if (d.top.length) isi.push('Terlaris: ' + d.top.slice(0, 3).map(function (x) { return x.nama + ' ' + x.qty; }).join(', '));
  if (d.metode.KASBON) isi.push('Kasbon baru ' + rupiah_(d.metode.KASBON));
  if (d.diskon) isi.push('Diskon ' + rupiah_(d.diskon));
  if (d.keluar) isi.push('Uang keluar laci ' + rupiah_(d.keluar));
  if (d.selisih) isi.push('Selisih laci ' + (d.selisih > 0 ? '+' : '−') + rupiah_(Math.abs(d.selisih)));
  if (d.batal) isi.push(d.batal + ' dibatalkan');
  if (kb.length) isi.push('Kasbon belum lunas ' + rupiah_(kb.reduce(function (a, x) { return a + x.sisa; }, 0)) + ' (' + kb.length + ')');
  if (tipis.length) isi.push(tipis.length + ' menu stok tipis');
  var teks = isi.join(' · ') || 'Belum ada penjualan hari ini.', kirim = ya_(NOTIF_SET.ringkasan);
  notif_('owner', 'ringkasan', judul, teks);
  kirimPush_();
  return { judul: judul, isi: teks, kirim: kirim };
}

/* ================= Lisensi ================= */
function emailPemilik_() {
  if (CTX.email !== undefined) return CTX.email;
  // Di aplikasi web Session kadang kosong, jadi coba pemilik Sheet, lalu email yang tersimpan saat owner membuka menu.
  var e = '', p = PropertiesService.getScriptProperties();
  try { e = Session.getEffectiveUser().getEmail() || ''; } catch (x) {}
  if (!e) try { var o = SpreadsheetApp.getActive().getOwner(); e = (o && o.getEmail()) || ''; } catch (x) {}
  e = String(e).trim().toLowerCase();
  if (e) { if (p.getProperty('email_pemilik') !== e) p.setProperty('email_pemilik', e); }
  else e = p.getProperty('email_pemilik') || '';
  return (CTX.email = e);
}
function lisensi_() { return { e: emailPemilik_(), c: String(setMap_().v['Kode lisensi'] || '').trim() }; }
// Pemeriksaan sederhana di Sheet (tanda tangan diperiksa oleh aplikasi).
function statusLisensi_() {
  var l = lisensi_();
  if (!l.c) return { ok: false, pesan: 'Kode lisensi belum diisi. Kirim email ' + (l.e || 'Google kamu') + ' dan nomor pesanan Lynk ke readyku.id@gmail.com (atau tombol Minta kode lisensi di aplikasi Owner). Kodenya dibalas lewat email.' };
  try {
    var isi = JSON.parse(Utilities.newBlob(Utilities.base64DecodeWebSafe(l.c.split('.')[0])).getDataAsString());
    if (String(isi.e).toLowerCase() !== l.e) return { ok: false, pesan: 'Kode lisensi ini untuk ' + isi.e + ', bukan untuk ' + l.e + '.' };
    return { ok: true, pesan: 'Lisensi aktif untuk ' + isi.e + (isi.n ? ' (' + isi.n + ')' : '') + '.' };
  } catch (x) { return { ok: false, pesan: 'Kode lisensi tidak dikenali. Salin ulang kode dari Readyku.' }; }
}
function cekLisensi() {
  CTX = {};
  var ui = SpreadsheetApp.getUi(), s = statusLisensi_();
  ui.alert(s.ok ? 'Lisensi aktif' : 'Lisensi belum aktif', s.pesan, ui.ButtonSet.OK);
}

/* ================= Bantuan umum ================= */
function out_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
function hash_(s) {
  var b = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, s, Utilities.Charset.UTF_8);
  return hexB_(b);
}
function hexB_(b) { return b.map(function (x) { return ('0' + (x & 255).toString(16)).slice(-2); }).join(''); }
function parseIsi_(s) {
  return String(s || '').split(',').map(function (x) { return x.trim(); }).filter(String).map(function (x) {
    var m = x.match(/^(.*?)\s*\+\s*([\d.]+)$/);
    return m ? [m[1].trim(), Number(m[2].replace(/\./g, ''))] : [x, 0];
  });
}
// Link Google Drive -> alamat gambar yang bisa ditampilkan di aplikasi.
function foto_(s) {
  s = String(s || '').trim();
  if (/^img:[\w:-]+$/.test(s)) return s;   // gambar yang diunggah dari aplikasi Owner, diambil lewat a=img
  var m = s.match(/drive\.google\.com\/(?:file\/d\/|open\?id=|uc\?(?:export=\w+&)?id=)([\w-]{20,})/) || s.match(/^([\w-]{25,})$/);
  if (m) return 'https://drive.google.com/thumbnail?id=' + m[1] + '&sz=w800';
  return /^https:\/\//.test(s) ? s : '';
}
function menuRows_() {
  if (CTX.menu) return CTX.menu;
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.MENU), n = sh.getLastRow() - 1;
  var v = n > 0 ? sh.getRange(2, 1, n, H.MENU.length).getValues() : [];
  var rows = [];
  v.forEach(function (r, i) {
    if (!r[0] || !r[2]) return;
    var vv = [];
    if (r[5] && r[6]) vv.push({ l: String(r[5]), o: parseIsi_(r[6]) });
    if (r[7] && r[8]) vv.push({ l: String(r[7]), o: parseIsi_(r[8]) });
    var stok = r[9] === '' || r[9] === null ? null : Number(r[9]);
    rows.push({ row: i + 2, k: String(r[0]), c: String(r[1] || 'Lainnya'), n: String(r[2]), h: Number(r[3]) || 0, aktif: String(r[4]).toLowerCase() !== 'tidak', v: vv,
      s: stok === null || isNaN(stok) ? null : stok, mn: Number(r[10]) || 0, f: foto_(r[11]), ol: String(r[12]).toLowerCase() !== 'tidak', d: String(r[13] || ''),
      b: String(r[14] || '').replace(/\s+/g, '') });
  });
  return (CTX.menu = rows);
}
function kasirRows_() {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.KASIR), n = sh.getLastRow() - 1;
  return (n > 0 ? sh.getRange(2, 1, n, 4).getValues() : []).filter(function (r) { return r[0] && String(r[2]).toLowerCase() !== 'tidak'; })
    .map(function (r) { return { n: String(r[0]).trim(), pin: String(r[1]).trim(), mgr: /manager|manajer/i.test(String(r[3])) }; });
}
function stokMap_() {
  var o = {}; menuRows_().forEach(function (m) { if (m.s !== null) o[m.k] = m.s; }); return o;
}
function config_() {
  var set = setMap_().v, key = String(set['Kunci toko']);
  var menu = menuRows_().filter(function (m) { return m.aktif; }).map(function (m) { var x = { k: m.k, c: m.c, n: m.n, h: m.h, v: m.v, s: m.s, mn: m.mn }; if (m.b) x.b = m.b; return x; });
  var kasir = kasirRows_().map(function (r) { return { n: r.n, p: hash_(key + ':' + r.pin), m: r.mgr ? 1 : 0 }; });
  var cfg = {
    toko: String(set['Nama toko'] || 'Toko'), mode: String(set['Mode']).toLowerCase().indexOf('karyawan') === 0 ? 'karyawan' : 'sendiri',
    wa: String(set['WA owner'] || '').replace(/\D/g, ''), menu: menu.map(function (m) { var x = JSON.parse(JSON.stringify(m)); delete x.s; return x; }), kasir: kasir,
    onl: ya_('Pesan online') ? 1 : 0, vp: vapidPub_(), lic: lisensi_(), be: VERSI, rev: REV,
    dmax: batasDiskon_(), kmax: batasKeluar_(), kasbon: ya_('Kasbon') ? 1 : 0
  };
  cfg.ver = hash_(JSON.stringify(cfg)).slice(0, 12);
  cfg.stok = stokMap_();
  return cfg;
}
function log_(jenis, oleh, dev, ket) {
  try { tulis_(SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.LOG), [[new Date(), jenis, oleh || '', dev || '', ket || '']]); } catch (e) {}
}

/* ================= PIN & sesi ================= */
// PIN owner atau manager. Dicek di sini, tidak pernah dikirim ke perangkat.
function orangPin_(pin) {
  pin = String(pin || '').trim();
  if (!pin) return null;
  if (pin === String(setMap_().v['PIN owner']).trim()) return { r: 'owner', n: 'Owner' };
  var k = kasirRows_();
  for (var i = 0; i < k.length; i++) if (k[i].mgr && k[i].pin === pin) return { r: 'manager', n: k[i].n };
  return null;
}
function gagalPin_(scope, oleh, dev, untuk) {
  var c = CacheService.getScriptCache(), n = Number(c.get('gagal_' + scope) || 0) + 1;
  c.put('gagal_' + scope, String(n), 900);
  log_('PIN salah', oleh, dev, untuk + ' (percobaan ' + n + ')');
  if (n >= 5) {
    c.put('kunci_' + scope, '1', 900); c.remove('gagal_' + scope);
    notif_('owner', 'keamanan', 'PIN dikunci 15 menit', (dev || 'Perangkat') + ': 5 kali PIN salah saat ' + untuk + '.');
    return { ok: false, err: 'terkunci' };
  }
  if (n === 3) notif_('owner', 'keamanan', 'PIN salah 3 kali', (dev || 'Perangkat') + ' saat ' + untuk + '.');
  return { ok: false, err: 'pin', sisa: 5 - n };
}
function cekPin_(pin, scope, oleh, dev, untuk) {
  if (CacheService.getScriptCache().get('kunci_' + scope)) return { ok: false, err: 'terkunci' };
  var o = orangPin_(pin);
  if (!o) return gagalPin_(scope, oleh, dev, untuk);
  CacheService.getScriptCache().remove('gagal_' + scope);
  return { ok: true, r: o.r, n: o.n };
}
function sesiSh_() { return SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.SESI); }
function sesiRows_() {
  var sh = sesiSh_(), n = sh.getLastRow() - 1;
  return n > 0 ? sh.getRange(2, 1, n, 8).getValues().map(function (r, i) { r.row = i + 2; return r; }) : [];
}
function cariSesi_(id) { var s = sesiRows_(); for (var i = s.length - 1; i >= 0; i--) if (String(s[i][0]) === String(id)) return s[i]; return null; }
var SESI_HIDUP = 5 * 60 * 1000;   // dianggap masih aktif bila ada kabar dalam 5 menit

function login_(b) {
  var dev = b.dev || {}, nama = String(b.nama || '').trim(), scope = 'login_' + (dev.code || 'x');
  if (CacheService.getScriptCache().get('kunci_' + scope)) return { ok: false, err: 'terkunci' };
  var k = kasirRows_().filter(function (r) { return r.n === nama; })[0];
  if (!k || k.pin !== String(b.pin || '').trim()) return gagalPin_(scope, nama, dev.name, 'masuk kasir');
  CacheService.getScriptCache().remove('gagal_' + scope);
  var now = new Date(), sh = sesiSh_();
  var aktif = sesiRows_().filter(function (r) { return r[6] === 'Aktif' && (r[1] === nama || r[3] === dev.code); });
  for (var i = 0; i < aktif.length; i++) {
    var last = aktif[i][5] instanceof Date ? aktif[i][5].getTime() : 0;
    if (aktif[i][1] === nama && aktif[i][3] !== dev.code && now.getTime() - last < SESI_HIDUP) {
      log_('Masuk ganda ditolak', nama, dev.name, 'masih aktif di ' + aktif[i][2]);
      notif_('owner', 'keamanan', 'Masuk ganda ditolak', nama + ' mencoba masuk di ' + dev.name + ' padahal masih aktif di ' + aktif[i][2] + '.');
      return { ok: false, err: 'aktif', di: String(aktif[i][2]) };
    }
  }
  aktif.forEach(function (r) { sh.getRange(r.row, 7, 1, 2).setValues([['Selesai', 'Digantikan sesi baru di ' + dev.name]]); });
  var id = (dev.code || 'X') + '-' + now.getTime().toString(36);
  tulis_(sh, [[id, nama, dev.name || '', dev.code || '', now, now, 'Aktif', b.offline ? 'Masuk saat offline' : '']]);
  log_('Masuk kasir', nama, dev.name, 'sesi ' + id);
  return { ok: true, sesi: id };
}
// Dipanggil setiap sinkron: perbarui "terakhir aktif", beri tahu bila dikeluarkan owner.
function denyut_(b, res) {
  if (!b.sesi) return;
  var s = cariSesi_(b.sesi), now = new Date();
  if (!s) {
    if (b.sesiInfo) {
      tulis_(sesiSh_(), [[b.sesi, b.sesiInfo.kasir || '', (b.dev || {}).name || '', (b.dev || {}).code || '', now, now, 'Aktif', b.sesiInfo.lama ? 'Sesi lama (sebelum v1.3), PIN tidak dicek Sheet' : 'Masuk saat offline']]);
      log_(b.sesiInfo.lama ? 'Sesi kasir lama didaftarkan' : 'Masuk kasir (offline)', b.sesiInfo.kasir || '', (b.dev || {}).name || '', 'sesi ' + b.sesi);
      notif_('owner', 'keamanan', (b.sesiInfo.kasir || 'Kasir') + (b.sesiInfo.lama ? ' masih memakai sesi lama' : ' masuk saat offline'),
        'Di ' + ((b.dev || {}).name || 'perangkat') + '. PIN dicek di perangkat, bukan di Sheet. Keluarkan dari aplikasi Owner bila perlu.');
    }
    return;
  }
  if (s[6] === 'Dikeluarkan') { res.kick = { oleh: String(s[7] || '') }; return; }
  if (s[6] === 'Aktif') sesiSh_().getRange(s.row, 6).setValue(now);
}

/* ================= Token aplikasi Owner ================= */
function props_() { return PropertiesService.getScriptProperties(); }
function tokenBaru_(o, dev) {
  var t = Utilities.getUuid().replace(/-/g, '') + Utilities.getUuid().replace(/-/g, '').slice(0, 8);
  props_().setProperty('tok_' + t, JSON.stringify({ r: o.r, n: o.n, d: dev || '', c: Date.now() }));
  return t;
}
function cekToken_(t) {
  if (!t || !/^[a-f0-9]{40}$/.test(t)) return null;
  var raw = props_().getProperty('tok_' + t);
  if (!raw) return null;
  var o = JSON.parse(raw);
  // Manager yang sudah dinonaktifkan atau dihapus dari sheet Kasir otomatis keluar.
  if (o.r === 'manager' && !kasirRows_().some(function (k) { return k.mgr && k.n === o.n; })) { props_().deleteProperty('tok_' + t); return null; }
  return o;
}

/* ================= Notifikasi ================= */
function notif_(untuk, jenis, judul, isi) {
  if (NOTIF_SET[jenis] && !ya_(NOTIF_SET[jenis])) return;
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.NOTIF);
  if (!sh) return;
  tulis_(sh, [[new Date(), untuk, jenis, judul, isi]]);
  if (sh.getLastRow() > 600) sh.deleteRows(2, 200);
  String(untuk).split(',').forEach(function (r) { NOTIF_Q[r] = true; });
}
function notifUntuk_(peran, sejak) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.NOTIF), n = sh.getLastRow() - 1;
  if (n < 1) return [];
  var mulai = Math.max(2, sh.getLastRow() - 60), v = sh.getRange(mulai, 1, sh.getLastRow() - mulai + 1, 5).getValues();
  return v.filter(function (r) { return r[0] instanceof Date && r[0].getTime() > (Number(sejak) || 0) && String(r[1]).split(',').indexOf(peran) >= 0; })
    .map(function (r) { return { w: r[0].getTime(), j: String(r[2]), t: String(r[3]), i: String(r[4]) }; }).slice(-20);
}
function langganan_(b, peran, nama) {
  var sub = b.sub || {};
  if (!/^https:\/\/[\w.-]+\//.test(sub.endpoint || '')) return { ok: false, err: 'format' };
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.SUB), n = sh.getLastRow() - 1;
  if (n > 0) {
    var v = sh.getRange(2, 1, n, 1).getValues();
    for (var i = v.length - 1; i >= 0; i--) if (v[i][0] === sub.endpoint) sh.deleteRow(i + 2);
  }
  if (!b.hapus) tulis_(sh, [[sub.endpoint, peran, nama || '', (b.dev || {}).name || '', new Date()]]);
  return { ok: true };
}
// Kirim "colekan" web push tanpa isi; aplikasi lalu mengambil isi notifikasi sendiri.
function kirimPush_() {
  var roles = Object.keys(NOTIF_Q); NOTIF_Q = {};
  if (!roles.length) return 0;
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.SUB), n = sh ? sh.getLastRow() - 1 : 0;
  if (n < 1) return 0;
  var v = sh.getRange(2, 1, n, 2).getValues(), target = [];
  v.forEach(function (r, i) { if (r[0] && roles.indexOf(String(r[1])) >= 0) target.push({ url: String(r[0]), row: i + 2 }); });
  if (!target.length) return 0;
  var kunci;
  try { kunci = vapid_(); } catch (e) { log_('Push gagal', '', '', String(e)); return 0; }
  var req = target.map(function (t) {
    var aud = t.url.match(/^https:\/\/[^\/]+/)[0];
    return { url: t.url, method: 'post', payload: '', muteHttpExceptions: true,
      headers: { TTL: '86400', Urgency: 'high', Authorization: 'vapid t=' + jwtVapid_(aud, kunci) + ', k=' + kunci.pub } };
  });
  var res, hapus = [];
  try { res = UrlFetchApp.fetchAll(req); }
  catch (e) {
    var izin = /izin|permission|authoriz|script\.external_request/i.test(String(e)), lama = props_().getProperty('push_err');
    props_().setProperty('push_err', izin ? 'izin' : 'kirim');
    if (!lama) log_('Push gagal', '', '', izin ? 'Izin "terhubung ke layanan eksternal" belum diberikan. Buka menu Readyku > Izinkan & tes notifikasi.' : String(e));
    return 0;
  }
  if (props_().getProperty('push_err')) props_().deleteProperty('push_err');
  res.forEach(function (r, i) { var c = r.getResponseCode(); if (c === 404 || c === 410) hapus.push(target[i].row); });
  hapus.sort(function (a, b) { return b - a; }).forEach(function (row) { sh.deleteRow(row); });
  return target.length - hapus.length;
}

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
function vapid_() {
  var raw = props_().getProperty('vapid');
  if (raw) return JSON.parse(raw);
  var c = ec_(), seed = hash_(Utilities.getUuid() + Utilities.getUuid() + Date.now() + Math.random());
  var d = emod_(BigInt('0x' + seed), c.n - c.I) + c.I, Q = emul_(d, c.G);
  var k = { d: hex64_(d), pub: b64u_(bytesHex_('04' + hex64_(Q[0]) + hex64_(Q[1]))) };
  props_().setProperty('vapid', JSON.stringify(k));
  return k;
}
function vapidPub_() { try { return vapid_().pub; } catch (e) { return ''; } }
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
function jwtVapid_(aud, kunci) {
  var cache = CacheService.getScriptCache(), ck = 'jwt_' + hash_(aud + kunci.pub).slice(0, 20), ada = cache.get(ck);
  if (ada) return ada;
  var enc = function (o) { return b64u_(Utilities.newBlob(JSON.stringify(o)).getBytes()); };
  var body = enc({ typ: 'JWT', alg: 'ES256' }) + '.' + enc({ aud: aud, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: 'mailto:readyku.id@gmail.com' });
  var jwt = body + '.' + es256_(body, kunci.d);
  cache.put(ck, jwt, 6 * 3600);
  return jwt;
}

/* ================= API ================= */
function doGet(e) {
  CTX = {}; NOTIF_Q = {}; perbarui_();
  var p = (e && e.parameter) || {};
  try {
    if (p.v) return out_({ ok: true, be: VERSI, rev: REV });
    if (p.p) return out_(publikGet_(p));
    if (p.o) return out_(ownerGet_(p));
    if (!p.k) return halamanTerbit_();
    if (p.k !== String(setMap_().v['Kunci toko'])) return out_({ ok: false, err: 'kunci' });
    if (p.a === 'notif') return out_({ ok: true, n: notifUntuk_('kasir', p.since) });
    if (p.a === 'onl') return out_({ ok: true, d: daftarOnline_(false) });
    if (p.a === 'kasbon') return out_({ ok: true, d: kasbonTerbuka_() });
    return out_({ ok: true, cfg: config_() });
  } finally {
    try { kirimPush_(); } catch (x) {}
    if (p.k || p.o) try { cekPembaruan_(); } catch (x) {}   // paling sering tiap 3 jam, hanya saat aplikasi dipakai
  }
}

function doPost(e) {
  CTX = {}; NOTIF_Q = {}; perbarui_();
  var body;
  try { body = JSON.parse(e.postData.contents); } catch (x) { return out_({ ok: false, err: 'format' }); }
  if (!body) return out_({ ok: false, err: 'format' });
  var set = setMap_().v, jalur = body.p ? 'p' : body.o ? 'o' : 'k';
  if (jalur === 'p' && body.p !== String(set['Kunci pesan'])) return out_({ ok: false, err: 'kunci' });
  if (jalur === 'o' && body.o !== String(set['Kunci owner'])) return out_({ ok: false, err: 'kunci' });
  if (jalur === 'k' && body.k !== String(set['Kunci toko'])) return out_({ ok: false, err: 'kunci' });
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) return out_({ ok: false, err: 'sibuk' });
  var res;
  try {
    res = jalur === 'p' ? publikPost_(body) : jalur === 'o' ? ownerPost_(body) : kasirPost_(body);
  } finally { lock.releaseLock(); }
  try { kirimPush_(); } catch (x) { log_('Push gagal', '', '', String(x)); }
  return out_(res);
}

function kasirPost_(b) {
  var dev = b.dev || {};
  if (b.act === 'login') return login_(b);
  if (b.act === 'cek') {
    var c = cekPin_(b.pin, 'cek_' + (dev.code || 'x'), '', dev.name, b.untuk || 'persetujuan');
    if (c.ok) {
      log_('Disetujui ' + c.r, c.n, dev.name, b.untuk || '');
      if (b.izin) c.tok = izinBaru_(c.n, b.izin);   // diskon / uang keluar di atas batas: bukti persetujuan sekali pakai
    }
    return c;
  }
  if (b.act === 'lunas') {
    var oleh = b.kasir || dev.name || 'Kasir';
    if (modeKaryawan_()) { var sk = b.sesi ? cariSesi_(b.sesi) : null; if (!sk || sk[6] !== 'Aktif') return { ok: false, err: 'sesi' }; oleh = String(sk[1]); }
    return lunasKasbon_(b, oleh, dev.name);
  }
  if (b.act === 'void') {
    var v = cekPin_(b.pin, 'cek_' + (dev.code || 'x'), b.kasir, dev.name, 'membatalkan ' + b.id);
    if (!v.ok) return v;
    var r = batalkan_(b.id, v.n, dev.name);
    return r.ok ? { ok: true, oleh: v.n } : r;
  }
  if (b.act === 'sub') return langganan_(b, 'kasir', dev.name);
  if (b.act === 'onl') {
    // Mode Karyawan: hanya kasir yang sesinya masih aktif (tidak dikeluarkan owner) boleh memproses pesanan online.
    if (modeKaryawan_()) {
      var se = b.sesi ? cariSesi_(b.sesi) : null;
      if (!se || se[6] !== 'Aktif') return { ok: false, err: 'sesi' };
      b.kasir = String(se[1]);
    }
    return ubahOnline_(b, b.kasir || dev.name || 'Kasir', dev.name);
  }
  if (b.act) return { ok: false, err: 'aksi' };
  var res = terima_(b.ev || [], dev);
  res.ok = true;
  denyut_(b, res);
  if (b.wantCfg) res.cfg = config_();
  res.stok = stokMap_();
  if (ya_('Pesan online')) res.onl = jumlahOnlineBaru_();
  return res;
}

// batas = hanya baris terakhir (cek kiriman ulang cukup melihat pesanan beberapa minggu terakhir).
function ids_(sh, batas) {
  var last = sh.getLastRow(), mulai = batas ? Math.max(2, last - batas + 1) : 2, map = {};
  if (last < mulai) return map;
  var v = sh.getRange(mulai, 1, last - mulai + 1, 1).getValues();
  for (var i = 0; i < v.length; i++) map[String(v[i][0])] = i + mulai;
  return map;
}
// Cari baris berdasarkan ID di kolom A tanpa membaca seluruh sheet.
function barisId_(sh, id) {
  var r = sh.createTextFinder(String(id)).matchEntireCell(true).findAll();
  return r.filter(function (x) { return x.getColumn() === 1; }).map(function (x) { return x.getRow(); });
}
function tgl_(s) { var p = String(s).split('-'); return new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); }
function rupiah_(n) { return 'Rp' + String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }

// Ubah stok menu (delta per kode). Kirim notifikasi saat melewati batas minimum atau habis.
function ubahStok_(delta) {
  var kode = Object.keys(delta); if (!kode.length) return;
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.MENU), rows = menuRows_();
  rows.forEach(function (m) {
    if (m.s === null || !delta[m.k]) return;
    var lama = m.s, baru = lama - delta[m.k];
    sh.getRange(m.row, 10).setValue(baru); m.s = baru;
    if (delta[m.k] > 0) {
      if (baru <= 0 && lama > 0) notif_('owner,kasir', 'stok', 'Stok habis: ' + m.n, m.n + ' habis. Isi stok di sheet Menu.');
      else if (m.mn && baru <= m.mn && lama > m.mn) notif_('owner,kasir', 'stok', 'Stok menipis: ' + m.n, 'Sisa ' + baru + ' (batas ' + m.mn + ').');
    }
  });
}

function terima_(events, dev) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var tSh = ss.getSheetByName(SH.TRX), iSh = ss.getSheetByName(SH.ITEM), sSh = ss.getSheetByName(SH.SHIFT), kSh = ss.getSheetByName(SH.KELUAR);
  var tIds = ids_(tSh, 15000), sIds = ids_(sSh, 3000), kIds = ids_(kSh, 3000), acked = [], dup = 0, now = new Date();
  var newT = [], newI = [], newS = [], newK = [], newB = [], delta = {}, omzet = 0, sendiri = !modeKaryawan_();
  for (var i = 0; i < events.length; i++) {
    var ev = events[i];
    if (ev.kind === 'trx') {
      var t = ev.t;
      if (tIds[t.id] || newT.some(function (r) { return r[0] === t.id; })) { dup++; acked.push(ev.eid); continue; }
      var st = t.st === 'BATAL' ? 'BATAL' : 'OK', disc = Math.max(0, Math.round(Number(t.disc) || 0)), setuju = '';
      if (disc) {
        var sub = Number(t.sub) || (Number(t.total) + disc);
        if (sendiri || disc <= Math.floor(sub * batasDiskon_() / 100)) setuju = t.kasir;
        else {
          var iz = pakaiIzin_(t.discTok, 'diskon', disc);
          setuju = iz || 'TIDAK DISETUJUI';
          if (!iz) notif_('owner', 'keamanan', 'Diskon tanpa persetujuan ' + rupiah_(disc), t.id + ' oleh ' + t.kasir + ' di ' + t.dev + ' melewati batas ' + batasDiskon_() + '%.');
        }
      }
      newT.push([t.id, tgl_(t.tgl), t.jam, t.dev, t.kasir, t.ot, t.cust || '', t.m, t.total, t.bayar, st, now, disc || '', setuju]);
      var kotor = (t.items || []).reduce(function (a, c) { return a + (c.h + (c.add || 0)) * c.q; }, 0), sisaDisc = disc;
      (t.items || []).forEach(function (c, j, arr) {
        var subI = (c.h + (c.add || 0)) * c.q, bag = !disc ? 0 : j === arr.length - 1 ? sisaDisc : Math.round(disc * subI / (kotor || 1));
        sisaDisc -= bag;
        newI.push([t.id, tgl_(t.tgl), c.k, c.n, (c.lbl || []).join(', '), c.note || '', c.q, c.h + (c.add || 0), subI, st, bag || '']);
        if (st === 'OK') delta[c.k] = (delta[c.k] || 0) + c.q;
      });
      if (st === 'OK') omzet += Number(t.total) || 0;
      if (t.m === 'KASBON' && st === 'OK') {
        newB.push([t.id, tgl_(t.tgl), t.cust || 'Tanpa nama', String(t.wa || '').replace(/\D/g, '').replace(/^0/, '62'), t.total, 0, t.total, 'Belum lunas', '', t.kasir]);
        notif_('owner', 'kasbon', 'Kasbon ' + rupiah_(t.total) + ' · ' + (t.cust || 'Tanpa nama'), t.kasir + ' di ' + t.dev + ' · ' + t.id);
      }
      acked.push(ev.eid);
    } else if (ev.kind === 'kas') {
      var k = ev.x;
      if (!kIds[k.id] && !newK.some(function (r) { return r[0] === k.id; })) {
        var rp = Math.max(0, Math.round(Number(k.rp) || 0)), oke = sendiri || rp <= batasKeluar_() ? k.kasir : (pakaiIzin_(k.tok, 'keluar', rp) || 'TIDAK DISETUJUI');
        newK.push([k.id, tgl_(k.tgl), k.jam, k.dev, k.kasir, String(k.ket || '').slice(0, 120), rp, oke, now]);
        notif_('owner', oke === 'TIDAK DISETUJUI' ? 'keamanan' : 'selisih', 'Uang keluar dari laci ' + rupiah_(rp) + (oke === 'TIDAK DISETUJUI' ? ' tanpa persetujuan' : ''),
          String(k.ket || '-') + ' · ' + k.kasir + ' di ' + k.dev + (oke !== k.kasir && oke !== 'TIDAK DISETUJUI' ? ' · disetujui ' + oke : ''));
      } else dup++;
      acked.push(ev.eid);
    } else if (ev.kind === 'shift') {
      var s = ev.s;
      if (!sIds[s.id] && !newS.some(function (r) { return r[0] === s.id; })) {
        var paksa = s.laci === null || s.laci === undefined, kel = Number(s.keluar) || 0, lun = Number(s.lunas) || 0;
        var harus = (Number(s.modal) || 0) + (Number(s.tunai) || 0) + lun - kel, sel = paksa ? 0 : s.laci - harus;
        newS.push([s.id, s.dev, s.kasir, s.buka, s.tutup, s.modal, s.tunai, s.qris, s.tf, paksa ? 'Dikeluarkan' : s.laci, paksa ? '' : sel, s.n, kel, Number(s.kasbon) || 0, lun]);
        if (s.sesi) { var se = cariSesi_(s.sesi); if (se && se[6] === 'Aktif') sesiSh_().getRange(se.row, 6, 1, 2).setValues([[now, 'Selesai']]); }
        if (sel) notif_('owner', 'selisih', 'Selisih laci ' + (sel > 0 ? '+' : '−') + rupiah_(Math.abs(sel)), s.kasir + ' di ' + s.dev + ' menutup ' + (s.kasir === 'Owner' ? 'kasir' : 'shift') + ' dengan selisih.');
      } else dup++;
      acked.push(ev.eid);
    } else if (ev.kind === 'void') {
      acked.push(ev.eid);   // versi lama: batal sekarang lewat PIN di server
    }
  }
  tulis_(tSh, newT); tulis_(iSh, newI); tulis_(sSh, newS); tulis_(kSh, newK); tulis_(ss.getSheetByName(SH.KASBON), newB);
  ubahStok_(delta);
  var nOk = newT.filter(function (r) { return r[10] === 'OK'; }).length;
  if (nOk) notif_('owner', 'pesanan', nOk + ' pesanan masuk · ' + rupiah_(omzet), (dev && dev.name ? dev.name : 'Kasir') + (nOk === 1 ? ' · ' + newT.filter(function (r) { return r[10] === 'OK'; })[0][4] : ''));
  return { acked: acked, dup: dup };
}

/* ================= Diskon, uang keluar, kasbon ================= */
function modeKaryawan_() { return String(setMap_().v['Mode']).toLowerCase().indexOf('karyawan') === 0; }
function batasDiskon_() { var v = Number(String(setMap_().v['Diskon tanpa persetujuan (maks %)']).replace(/[^\d.]/g, '')); return isNaN(v) ? 10 : Math.min(100, Math.max(0, v)); }
function batasKeluar_() { var v = Number(String(setMap_().v['Uang keluar tanpa persetujuan (maks Rp)']).replace(/\D/g, '')); return isNaN(v) ? 50000 : v; }
// Bukti persetujuan PIN owner/manager untuk satu diskon / satu uang keluar, berlaku 6 jam, dipakai sekali.
function izinBaru_(nama, izin) {
  var tok = Utilities.getUuid().replace(/-/g, '').slice(0, 20);
  CacheService.getScriptCache().put('izin_' + tok, JSON.stringify({ n: nama, j: String(izin.jenis || ''), rp: Number(izin.rp) || 0 }), 21600);
  return tok;
}
function pakaiIzin_(tok, jenis, rp) {
  if (!tok) return '';
  var c = CacheService.getScriptCache(), v = c.get('izin_' + tok);
  if (!v) return '';
  var o = JSON.parse(v);
  if (o.j !== jenis || o.rp < rp) return '';
  c.remove('izin_' + tok);
  return o.n;
}
function kasbonSh_() { return SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.KASBON); }
function kasbonRows_() {
  var sh = kasbonSh_(), n = sh ? sh.getLastRow() - 1 : 0;
  return n > 0 ? sh.getRange(2, 1, n, 10).getValues().map(function (r, i) { r.row = i + 2; return r; }) : [];
}
function kasbonTerbuka_() {
  return kasbonRows_().filter(function (r) { return r[0] && Number(r[6]) > 0 && r[7] !== 'Batal'; }).map(function (r) {
    return { id: String(r[0]), tgl: r[1] instanceof Date ? Utilities.formatDate(r[1], tz_(), 'dd/MM/yyyy') : String(r[1]), nama: String(r[2]), wa: String(r[3]),
      total: Number(r[4]) || 0, dibayar: Number(r[5]) || 0, sisa: Number(r[6]) || 0, kasir: String(r[9]) };
  }).reverse();
}
function lunasKasbon_(b, oleh, devName) {
  var r = kasbonRows_().filter(function (x) { return String(x[0]) === String(b.id); })[0];
  if (!r) return { ok: false, err: 'tidak' };
  var sisa = Number(r[6]) || 0, rp = Math.round(Number(b.rp) || 0), m = { TUNAI: 'TUNAI', QRIS: 'QRIS', TRANSFER: 'TRANSFER' }[b.m];
  if (r[7] === 'Batal' || sisa <= 0) return { ok: false, err: 'lunas' };
  if (!m || rp <= 0 || rp > sisa) return { ok: false, err: 'jumlah', sisa: sisa };
  var now = new Date(), baru = sisa - rp, st = baru <= 0 ? 'Lunas' : 'Dicicil';
  kasbonSh_().getRange(r.row, 6, 1, 4).setValues([[(Number(r[5]) || 0) + rp, baru, st, now]]);
  tulis_(SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.LUNAS), [[now, String(r[0]), String(r[2]), rp, m, oleh, devName || '']]);
  log_('Kasbon dibayar', oleh, devName, String(r[0]) + ' ' + rupiah_(rp) + ' ' + m);
  notif_('owner', 'kasbon', 'Kasbon dibayar ' + rupiah_(rp) + ' · ' + r[2], (st === 'Lunas' ? 'Lunas' : 'Sisa ' + rupiah_(baru)) + ' · ' + m + ' · diterima ' + oleh);
  return { ok: true, sisa: baru, st: st };
}

function batalkan_(id, oleh, devName) {
  var ss = SpreadsheetApp.getActiveSpreadsheet(), tSh = ss.getSheetByName(SH.TRX), iSh = ss.getSheetByName(SH.ITEM);
  var row = barisId_(tSh, id)[0];
  if (!row) return { ok: false, err: 'belum' };
  var r = tSh.getRange(row, 1, 1, 12).getValues()[0];
  if (r[10] === 'BATAL') return { ok: true };
  tSh.getRange(row, 11).setValue('BATAL');
  var delta = {};
  barisId_(iSh, id).forEach(function (j) {
    var it = iSh.getRange(j, 1, 1, 10).getValues()[0];
    iSh.getRange(j, 10).setValue('BATAL'); delta[it[2]] = (delta[it[2]] || 0) - Number(it[6]);
  });
  ubahStok_(delta);
  kasbonRows_().forEach(function (k) { if (String(k[0]) === String(id) && k[7] !== 'Batal') kasbonSh_().getRange(k.row, 7, 1, 2).setValues([[0, 'Batal']]); });
  log_('Batal', oleh, devName, id + ' ' + rupiah_(r[8]));
  notif_('owner', 'batal', 'Pesanan dibatalkan ' + rupiah_(r[8]), id + ' (' + r[4] + ', ' + r[3] + ') dibatalkan oleh ' + oleh + '.');
  return { ok: true };
}

/* ================= Aplikasi Owner ================= */
function ownerGet_(p) {
  if (p.o !== String(setMap_().v['Kunci owner'])) return { ok: false, err: 'kunci' };
  var who = cekToken_(p.t);
  if (!who) return { ok: false, err: 'masuk' };
  if (p.a === 'dash') {
    var d = dashboard_(p.from, p.to);
    d.sesi = sesiAktif_(); d.onlBaru = ya_('Pesan online') ? jumlahOnlineBaru_() : 0; d.stokTipis = stokTipis_();
    var kb = kasbonTerbuka_(); d.kasbon = { n: kb.length, sisa: kb.reduce(function (a, x) { return a + x.sisa; }, 0) };
    d.pushErr = izinErr_();
    return { ok: true, d: d };
  }
  if (p.a === 'notif') return { ok: true, n: notifUntuk_('owner', p.since) };
  if (p.a === 'onl') return { ok: true, d: daftarOnline_(p.semua === '1') };
  if (p.a === 'kasbon') return { ok: true, d: kasbonTerbuka_() };
  if (p.a === 'cfg') return { ok: true, cfg: ownerCfg_(who) };
  if (p.a === 'atur') return { ok: true, d: aturData_(who) };
  if (p.a === 'img') return { ok: true, d: gambarBanyak_(p.ids, true) };
  return { ok: false, err: 'aksi' };
}
function ownerCfg_(who) {
  var set = setMap_().v, nset = {};
  Object.keys(NOTIF_SET).forEach(function (k) { nset[k] = ya_(NOTIF_SET[k]); });
  return { toko: String(set['Nama toko'] || 'Toko'), r: who.r, n: who.n, vp: vapidPub_(), notif: nset, onl: ya_('Pesan online') ? 1 : 0,
    linkPesan: String(set['Link Pesan Online'] || ''), lic: lisensi_(), be: VERSI, rev: REV, pushErr: izinErr_(),
    jamRingkas: jamRingkas_(), kasbon: ya_('Kasbon') ? 1 : 0, mode: String(set['Mode']).toLowerCase().indexOf('karyawan') === 0 ? 'karyawan' : 'sendiri' };
}
function ownerPost_(b) {
  var dev = b.dev || {};
  if (b.act === 'masuk') {
    var c = cekPin_(b.pin, 'owner_' + (dev.code || 'x'), '', dev.name, 'masuk aplikasi Owner');
    if (!c.ok) return c;
    log_('Masuk aplikasi Owner', c.n, dev.name, c.r);
    return { ok: true, t: tokenBaru_(c, dev.name), cfg: ownerCfg_(c) };
  }
  var who = cekToken_(b.t);
  if (!who) return { ok: false, err: 'masuk' };
  if (b.act === 'keluar') { props_().deleteProperty('tok_' + b.t); langganan_({ sub: b.sub, hapus: true }, 'owner'); return { ok: true }; }
  if (b.act === 'sub') return langganan_(b, 'owner', who.n);
  if (b.act === 'kick') {
    var s = cariSesi_(b.sesi);
    if (!s) return { ok: false, err: 'sesi' };
    sesiSh_().getRange(s.row, 7, 1, 2).setValues([['Dikeluarkan', 'Oleh ' + who.n + ' ' + Utilities.formatDate(new Date(), tz_(), 'dd/MM HH:mm')]]);
    log_('Kasir dikeluarkan', who.n, String(s[2]), String(s[1]) + ' sesi ' + s[0]);
    notif_('owner', 'keamanan', String(s[1]) + ' dikeluarkan', 'Dari ' + s[2] + ' oleh ' + who.n + '.');
    return { ok: true };
  }
  if (b.act === 'notifset') {
    if (who.r !== 'owner') return { ok: false, err: 'hak' };
    if (!NOTIF_SET[b.key]) return { ok: false, err: 'format' };
    setSet_(NOTIF_SET[b.key], b.val ? 'Ya' : 'Tidak');
    return { ok: true, cfg: ownerCfg_(who) };
  }
  if (b.act === 'onl') return ubahOnline_(b, who.n, dev.name || 'Aplikasi Owner');
  if (b.act === 'lunas') return lunasKasbon_(b, who.n, dev.name || 'Aplikasi Owner');
  if (b.act === 'pemb') { if (who.r !== 'owner') return { ok: false, err: 'hak' }; return { ok: true, pemb: cekPembaruan_(true) }; }
  if (/^(atur|pinowner|menu|menuhapus|kasir|kasirhapus|qris|contohhapus)$/.test(b.act)) return aturPost_(b, who, dev.name || 'Aplikasi Owner');
  return { ok: false, err: 'aksi' };
}
function sesiAktif_() {
  var now = Date.now();
  return sesiRows_().filter(function (r) { return r[6] === 'Aktif'; }).map(function (r) {
    var last = r[5] instanceof Date ? r[5].getTime() : 0;
    return { id: String(r[0]), kasir: String(r[1]), dev: String(r[2]), masuk: r[4] instanceof Date ? Utilities.formatDate(r[4], tz_(), 'dd/MM HH:mm') : '',
      last: last ? Utilities.formatDate(r[5], tz_(), 'HH:mm') : '', hidup: now - last < SESI_HIDUP };
  }).reverse();
}
function stokTipis_() {
  return menuRows_().filter(function (m) { return m.aktif && m.s !== null && (m.s <= 0 || (m.mn && m.s <= m.mn)); }).map(function (m) { return { n: m.n, s: m.s, mn: m.mn }; });
}

/* ================= Atur toko dari aplikasi Owner ================= */
// Semua yang dulu diisi di Google Sheet bisa diubah dari HP. Sheet tetap jadi tempat data, tapi owner tidak perlu membukanya.
var ATUR = {
  'Nama toko': { t: 'teks', max: 40 }, 'WA owner': { t: 'wa' }, 'WA toko': { t: 'wa' }, 'Mode': { t: 'pilih', o: ['Sendiri', 'Karyawan'] },
  'Pesan online': { t: 'ya' }, 'Rekening (pesan online)': { t: 'teks', max: 120, kosong: 1 }, 'Bayar di tempat (pesan online)': { t: 'ya' },
  'Diantar (pesan online)': { t: 'ya' }, 'Pesan paling cepat (hari)': { t: 'angka', min: 0, max: 60 }, 'Kasbon': { t: 'ya' },
  'Diskon tanpa persetujuan (maks %)': { t: 'angka', min: 0, max: 100 }, 'Uang keluar tanpa persetujuan (maks Rp)': { t: 'angka', min: 0, max: 100000000 },
  'Jam ringkasan harian': { t: 'angka', min: 0, max: 23 }, 'Kode lisensi': { t: 'teks', max: 3000, kosong: 1 },
  'Akun tunai (Buku Kas)': { t: 'teks', max: 40 }, 'Akun QRIS (Buku Kas)': { t: 'teks', max: 40 }, 'Akun transfer (Buku Kas)': { t: 'teks', max: 40 },
  'Kategori penjualan (Buku Kas)': { t: 'teks', max: 40 }, 'Kanal (Buku Kas)': { t: 'teks', max: 40 }, 'Kategori uang keluar (Buku Kas)': { t: 'teks', max: 40 },
  'Nama toko (Profit Seller)': { t: 'teks', max: 40 }, 'Pembaruan otomatis': { t: 'pemb' }
};
var CONTOH_KASIR = [['Dina', '1111', 'Kasir'], ['Rudi', '2222', 'Kasir'], ['Sari', '5555', 'Manager']];
function aturNilai_(nama, v) {
  var a = ATUR[nama]; if (!a) return { err: 'format' };
  if (a.t === 'ya') return { v: v === true || /^(ya|1|true)$/i.test(String(v)) ? 'Ya' : 'Tidak' };
  if (a.t === 'pemb') return { v: v === true || /^(ya|1|true)$/i.test(String(v)) ? (/^uji$/i.test(String(setMap_().v[nama] || '').trim()) ? 'Uji' : 'Ya') : 'Tidak' };
  if (a.t === 'pilih') return a.o.indexOf(String(v)) < 0 ? { err: 'format' } : { v: String(v) };
  if (a.t === 'angka') { var n = Number(String(v).replace(/[^\d]/g, '')); return String(v).trim() === '' || isNaN(n) || n < a.min || n > a.max ? { err: 'angka' } : { v: n }; }
  if (a.t === 'wa') { var w = String(v || '').replace(/\D/g, '').replace(/^0/, '62'); return w && (w.length < 9 || w.length > 15) ? { err: 'wa' } : { v: w }; }
  var t = String(v == null ? '' : v).trim();
  if (!t && !a.kosong) return { err: 'kosong' };
  return t.length > a.max ? { err: 'panjang' } : { v: t };
}
function menuSh_() { return SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.MENU); }
function kasirSh_() { return SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.KASIR); }
function menuMentah_() {
  var sh = menuSh_(), n = sh.getLastRow() - 1;
  return (n > 0 ? sh.getRange(2, 1, n, H.MENU.length).getValues() : []).map(function (r, i) { r.row = i + 2; return r; }).filter(function (r) { return r[0] && r[2]; });
}
function kasirMentah_() {
  var sh = kasirSh_(), n = sh.getLastRow() - 1;
  return (n > 0 ? sh.getRange(2, 1, n, 4).getValues() : []).map(function (r, i) { r.row = i + 2; return r; }).filter(function (r) { return String(r[0]).trim(); });
}
// Data contoh = menu/kasir bawaan yang belum diubah (kode, nama, harga / nama, PIN sama persis).
function adaContoh_() {
  var m = menuMentah_().some(function (r) { return CONTOH_MENU.some(function (c) { return c[0] === String(r[0]) && c[2] === String(r[2]) && c[3] === Number(r[3]); }); });
  var k = kasirMentah_().some(function (r) { return CONTOH_KASIR.some(function (c) { return c[0] === String(r[0]).trim() && c[1] === String(r[1]).trim() && c[2] === String(r[3]).trim() && String(r[2]).toLowerCase() !== 'tidak'; }); });
  return m || k;
}
function aturData_(who) {
  var set = setMap_().v, owner = who.r === 'owner', vals = {};
  if (owner) Object.keys(ATUR).forEach(function (k) { vals[k] = set[k] === undefined ? '' : set[k] instanceof Date ? '' : set[k]; });
  var menu = menuMentah_().map(function (r) {
    return { k: String(r[0]), c: String(r[1] || ''), n: String(r[2]), h: Number(r[3]) || 0, aktif: String(r[4]).toLowerCase() !== 'tidak', p1: String(r[5] || ''), i1: String(r[6] || ''),
      p2: String(r[7] || ''), i2: String(r[8] || ''), s: r[9] === '' || r[9] === null ? '' : Number(r[9]), mn: r[10] === '' ? '' : Number(r[10]) || 0, f: foto_(r[11]),
      ol: String(r[12]).toLowerCase() !== 'tidak', d: String(r[13] || ''), b: String(r[14] || '') };
  });
  var kat = []; menu.forEach(function (m) { if (m.c && kat.indexOf(m.c) < 0) kat.push(m.c); });
  var d = { menu: menu, kategori: kat, r: who.r };
  if (owner) {
    d.set = vals; d.qris = foto_(set['Link gambar QRIS']);
    d.kasir = kasirMentah_().map(function (r) { return { n: String(r[0]).trim(), aktif: String(r[2]).toLowerCase() !== 'tidak', mgr: /manager|manajer/i.test(String(r[3])) }; });
    d.pemb = statusPembaruan_();
    d.contoh = adaContoh_(); d.linkKasir = String(set['Link Kasir'] || ''); d.linkPesan = String(set['Link Pesan Online'] || '');
  }
  return d;
}
function aturPost_(b, who, devName) {
  var owner = who.r === 'owner';
  if (!owner && !/^(menu|menuhapus)$/.test(b.act)) return { ok: false, err: 'hak' };   // manager hanya boleh mengubah menu, harga, dan stok
  CTX = {};   // doPost sudah memegang kunci skrip, jadi perubahan tidak bertabrakan dengan sinkron kasir
  if (b.act === 'atur') return simpanAtur_(b.vals || {}, who, devName);
  if (b.act === 'pinowner') return gantiPinOwner_(b, who, devName);
  if (b.act === 'menu') return simpanMenu_(b.m || {}, b.foto, who, devName);
  if (b.act === 'menuhapus') return hapusMenu_(String(b.k || ''), who, devName);
  if (b.act === 'kasir') return simpanKasir_(b, who, devName);
  if (b.act === 'kasirhapus') return hapusKasir_(String(b.n || ''), who, devName);
  if (b.act === 'qris') return simpanQris_(b.foto, who, devName);
  if (b.act === 'contohhapus') return hapusContoh_(who, devName);
  return { ok: false, err: 'aksi' };
}
function simpanAtur_(vals, who, devName) {
  var ubah = [], salah = {};
  Object.keys(vals).forEach(function (k) {
    var r = aturNilai_(k, vals[k]);
    if (r.err) { salah[k] = r.err; return; }
    if (String(setMap_().v[k]) !== String(r.v)) { setSet_(k, r.v); ubah.push(k); }
  });
  if (Object.keys(salah).length) return { ok: false, err: 'isian', salah: salah };
  if (ubah.indexOf('Pesan online') >= 0 && ya_('Pesan online') && !setMap_().v['Link Pesan Online']) {
    var url = String(setMap_().v['URL web app'] || '');
    if (url) setSet_('Link Pesan Online', linkDari_('pesan.html', 'p', { u: url, p: kunciLain_('Kunci pesan') }));
  }
  if (ubah.length) log_('Setelan diubah', who.n, devName, ubah.join(', ').replace('Kode lisensi', 'Kode lisensi (diisi)'));
  return { ok: true, ubah: ubah, cfg: ownerCfg_(who), d: aturData_(who) };
}
function pinValid_(p) { return /^\d{4,8}$/.test(String(p || '')); }
function gantiPinOwner_(b, who, devName) {
  var c = cekPin_(b.lama, 'pinowner', who.n, devName, 'ganti PIN owner');
  if (!c.ok) return c;
  if (c.r !== 'owner') return gagalPin_('pinowner', who.n, devName, 'ganti PIN owner');
  var baru = String(b.baru || '').trim();
  if (!pinValid_(baru)) return { ok: false, err: 'pinformat' };
  if (kasirRows_().some(function (k) { return k.pin === baru; })) return { ok: false, err: 'pinsama' };
  setSet_('PIN owner', baru);
  log_('PIN owner diganti', who.n, devName, '');
  notif_('owner', 'keamanan', 'PIN owner diganti', 'Diganti dari ' + (devName || 'aplikasi Owner') + '. Kalau bukan Anda, segera ganti lagi.');
  return { ok: true };
}
function kodeBaru_(nama) {
  var ada = {}; menuMentah_().forEach(function (r) { ada[String(r[0]).toUpperCase()] = 1; });
  var dasar = String(nama).toUpperCase().replace(/[^A-Z0-9 ]/g, '').split(/\s+/).filter(String).map(function (w) { return w[0]; }).join('').slice(0, 3);
  if (dasar.length < 2) dasar = (String(nama).toUpperCase().replace(/[^A-Z0-9]/g, '') + 'MNU').slice(0, 3);
  if (!ada[dasar]) return dasar;
  for (var i = 2; i < 1000; i++) if (!ada[dasar + i]) return dasar + i;
  return 'M' + Date.now().toString(36).toUpperCase();
}
function isiPilihan_(s) {   // "Biasa, Spesial +5000" -> dirapikan; tanda + diikuti angka = tambahan harga
  return parseIsi_(s).map(function (x) { return x[1] ? x[0] + ' +' + x[1] : x[0]; }).join(', ').slice(0, 300);
}
function simpanMenu_(m, foto, who, devName) {
  var n = String(m.n || '').trim().slice(0, 40), h = Math.round(Number(String(m.h).replace(/[^\d]/g, '')));
  if (!n) return { ok: false, err: 'nama' };
  if (isNaN(h) || h < 0 || h > 100000000) return { ok: false, err: 'harga' };
  var rows = menuMentah_(), lama = m.k ? rows.filter(function (r) { return String(r[0]) === String(m.k); })[0] : null;
  if (m.k && !lama) return { ok: false, err: 'hilang' };
  if (rows.some(function (r) { return r !== lama && String(r[2]).trim().toLowerCase() === n.toLowerCase(); })) return { ok: false, err: 'namasama' };
  var bc = String(m.b || '').replace(/\s+/g, '').slice(0, 30);
  if (bc && rows.some(function (r) { return r !== lama && String(r[14]).replace(/\s+/g, '') === bc; })) return { ok: false, err: 'barcodesama' };
  var stok = String(m.s === null || m.s === undefined ? '' : m.s).trim(), mn = String(m.mn === null || m.mn === undefined ? '' : m.mn).trim();
  stok = stok === '' ? '' : Math.round(Number(stok.replace(/[^\d-]/g, '')) || 0);
  mn = mn === '' ? '' : Math.max(0, Math.round(Number(mn.replace(/[^\d]/g, '')) || 0));
  var kode = lama ? String(lama[0]) : kodeBaru_(n), f = lama ? String(lama[11] || '') : '';
  if (foto === '') { hapusGambar_('m:' + kode); f = ''; }
  else if (foto) { var g = simpanGambar_('m:' + kode, foto); if (g.err) return { ok: false, err: g.err }; f = g.ref; }
  var p1 = String(m.p1 || '').trim().slice(0, 30), i1 = p1 ? isiPilihan_(m.i1) : '', p2 = String(m.p2 || '').trim().slice(0, 30), i2 = p2 ? isiPilihan_(m.i2) : '';
  var row = [kode, String(m.c || '').trim().slice(0, 24) || 'Lainnya', n, h, m.aktif === false ? 'Tidak' : 'Ya', i1 ? p1 : '', i1, i2 ? p2 : '', i2, stok, mn, f,
    m.ol === false ? 'Tidak' : 'Ya', String(m.d || '').trim().slice(0, 200), bc];
  var sh = menuSh_();
  if (lama) sh.getRange(lama.row, 1, 1, row.length).setValues([row]);
  else { tulis_(sh, [row]); }
  if (stok !== '' && (!lama || String(lama[9]) !== String(stok))) log_('Stok diubah', who.n, devName, n + ': ' + (lama ? lama[9] + ' -> ' : '') + stok);
  log_(lama ? 'Menu diubah' : 'Menu ditambah', who.n, devName, n + ' ' + rupiah_(h) + (lama && Number(lama[3]) !== h ? ' (sebelumnya ' + rupiah_(lama[3]) + ')' : ''));
  CTX = {};
  return { ok: true, k: kode, d: aturData_(who) };
}
function hapusMenu_(k, who, devName) {
  var r = menuMentah_().filter(function (x) { return String(x[0]) === k; })[0];
  if (!r) return { ok: false, err: 'hilang' };
  menuSh_().deleteRow(r.row); hapusGambar_('m:' + k);
  log_('Menu dihapus', who.n, devName, String(r[2]));
  CTX = {};
  return { ok: true, d: aturData_(who) };
}
function simpanKasir_(b, who, devName) {
  var n = String(b.n || '').trim().replace(/\s+/g, ' ').slice(0, 20), lamaN = String(b.lama || '').trim(), pin = String(b.pin || '').trim();
  if (!n) return { ok: false, err: 'nama' };
  var rows = kasirMentah_(), lama = lamaN ? rows.filter(function (r) { return String(r[0]).trim() === lamaN; })[0] : null;
  if (lamaN && !lama) return { ok: false, err: 'hilang' };
  if (rows.some(function (r) { return r !== lama && String(r[0]).trim().toLowerCase() === n.toLowerCase(); })) return { ok: false, err: 'namasama' };
  if (!lama && !pin) return { ok: false, err: 'pinformat' };
  if (pin) {
    if (!pinValid_(pin)) return { ok: false, err: 'pinformat' };
    if (pin === String(setMap_().v['PIN owner']).trim() || rows.some(function (r) { return r !== lama && String(r[1]).trim() === pin; })) return { ok: false, err: 'pinsama' };
  }
  var row = [n, pin || String(lama[1]).trim(), b.aktif === false ? 'Tidak' : 'Ya', b.mgr ? 'Manager' : 'Kasir'], sh = kasirSh_();
  if (lama) sh.getRange(lama.row, 1, 1, 4).setValues([row]); else tulis_(sh, [row]);
  sh.getRange(2, 2, Math.max(sh.getLastRow() - 1, 1), 1).setNumberFormat('@');
  log_(lama ? 'Kasir diubah' : 'Kasir ditambah', who.n, devName, n + (lama && lamaN !== n ? ' (sebelumnya ' + lamaN + ')' : '') + (pin && lama ? ', PIN diganti' : '') + ', ' + row[3] + (row[2] === 'Tidak' ? ', nonaktif' : ''));
  CTX = {};
  return { ok: true, d: aturData_(who) };
}
function hapusKasir_(n, who, devName) {
  var r = kasirMentah_().filter(function (x) { return String(x[0]).trim() === n; })[0];
  if (!r) return { ok: false, err: 'hilang' };
  kasirSh_().deleteRow(r.row);
  log_('Kasir dihapus', who.n, devName, n);
  CTX = {};
  return { ok: true, d: aturData_(who) };
}
function simpanQris_(foto, who, devName) {
  if (foto === '') { hapusGambar_('qris'); setSet_('Link gambar QRIS', ''); }
  else { var g = simpanGambar_('qris', foto); if (g.err) return { ok: false, err: g.err }; setSet_('Link gambar QRIS', g.ref); }
  log_('QRIS ' + (foto === '' ? 'dihapus' : 'diganti'), who.n, devName, '');
  return { ok: true, d: aturData_(who) };
}
function hapusContoh_(who, devName) {
  var mh = menuMentah_().filter(function (r) { return CONTOH_MENU.some(function (c) { return c[0] === String(r[0]) && c[2] === String(r[2]) && c[3] === Number(r[3]); }); });
  var kh = kasirMentah_().filter(function (r) { return CONTOH_KASIR.some(function (c) { return c[0] === String(r[0]).trim() && c[1] === String(r[1]).trim() && c[2] === String(r[3]).trim() && String(r[2]).toLowerCase() !== 'tidak'; }); });
  mh.reverse().forEach(function (r) { menuSh_().deleteRow(r.row); });
  kh.reverse().forEach(function (r) { kasirSh_().deleteRow(r.row); });
  log_('Data contoh dihapus', who.n, devName, mh.length + ' menu, ' + kh.length + ' kasir');
  CTX = {};
  return { ok: true, d: aturData_(who) };
}
// Gambar dari HP (sudah diperkecil di aplikasi) disimpan sebagai teks di sheet Gambar, dipotong per 45.000 karakter.
function gambarSh_() { var ss = SpreadsheetApp.getActiveSpreadsheet(); return ss.getSheetByName(SH.IMG) || ensureSheet_(ss, SH.IMG, H.IMG); }
function simpanGambar_(id, data) {
  data = String(data || '');
  if (!/^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+\/=]+$/.test(data)) return { err: 'gambar' };
  if (data.length > 135000) return { err: 'besar' };
  var potong = [data.slice(0, 45000), data.slice(45000, 90000), data.slice(90000)], versi = hash_(data).slice(0, 8), sh = gambarSh_();
  var row = [id, versi].concat(potong), ada = barisGambar_(id);
  if (ada) sh.getRange(ada, 1, 1, 5).setValues([row]); else tulis_(sh, [row]);
  return { ref: 'img:' + id + ':' + versi };
}
function barisGambar_(id) {
  var sh = gambarSh_(), n = sh.getLastRow() - 1; if (n < 1) return 0;
  var v = sh.getRange(2, 1, n, 1).getValues();
  for (var i = 0; i < v.length; i++) if (String(v[i][0]) === id) return i + 2;
  return 0;
}
function hapusGambar_(id) { var r = barisGambar_(id); if (r) gambarSh_().deleteRow(r); }
// ids: "m:AYG:ab12cd34,qris:..." (ref tanpa awalan img:). Halaman pesan hanya boleh mengambil gambar yang tampil untuknya.
function gambarBanyak_(ids, owner) {
  var minta = String(ids || '').split(',').map(function (x) { return x.replace(/^img:/, '').split(':').slice(0, -1).join(':'); }).filter(function (x) { return /^(m:[\w-]{1,24}|qris)$/.test(x); }).slice(0, 12);
  if (!owner) {
    var boleh = { qris: !!String(setMap_().v['Link gambar QRIS'] || '') };
    menuRows_().forEach(function (m) { if (m.aktif && m.ol) boleh['m:' + m.k] = true; });
    minta = minta.filter(function (x) { return boleh[x]; });
  }
  var sh = gambarSh_(), n = sh.getLastRow() - 1, out = {};
  if (n < 1 || !minta.length) return out;
  sh.getRange(2, 1, n, 5).getValues().forEach(function (r) {
    var id = String(r[0]); if (minta.indexOf(id) >= 0) out['img:' + id + ':' + r[1]] = String(r[2]) + String(r[3]) + String(r[4]);
  });
  return out;
}

/* ================= Pesan online (pembeli) ================= */
function publikGet_(p) {
  var set = setMap_().v;
  if (p.p !== String(set['Kunci pesan'])) return { ok: false, err: 'kunci' };
  if (p.a === 'status') {
    var c = CacheService.getScriptCache(), kc = 'stat_' + String(p.no).slice(0, 40), salah = Number(c.get(kc)) || 0;
    if (salah >= 8) return { ok: false, err: 'sibuk' };   // cegah menebak 4 digit WA orang lain
    var r = cariOnline_(p.no);
    var kunciCek = String(r ? (String(r[3]) ? String(r[3]).slice(-4) : r[15]) : '');   // pesanan meja tanpa WA memakai kode cek 4 angka
    if (!r || !kunciCek || kunciCek !== String(p.wa4 || '')) { c.put(kc, String(salah + 1), 1800); return { ok: false, err: 'tidak' }; }
    return { ok: true, d: { no: String(r[0]), st: String(r[10]), total: Number(r[8]), pesanan: String(r[7]), ambil: String(r[5]) } };
  }
  if (p.a === 'img') return { ok: true, d: gambarBanyak_(p.ids, false) };
  return { ok: true, toko: tokoPublik_() };
}
function tokoPublik_() {
  var set = setMap_().v;
  return {
    nama: String(set['Nama toko'] || 'Toko'), buka: ya_('Pesan online'), wa: String(set['WA toko'] || set['WA owner'] || '').replace(/\D/g, ''),
    rek: String(set['Rekening (pesan online)'] || ''), qris: foto_(set['Link gambar QRIS']), cod: ya_('Bayar di tempat (pesan online)'), antar: ya_('Diantar (pesan online)'),
    po: Math.max(0, Number(set['Pesan paling cepat (hari)']) || 0), lic: lisensi_(),
    menu: menuRows_().filter(function (m) { return m.aktif && m.ol; }).map(function (m) { return { k: m.k, c: m.c, n: m.n, h: m.h, v: m.v, f: m.f, d: m.d, habis: m.s !== null && m.s <= 0 ? 1 : 0, sisa: m.s }; })
  };
}
function onlSh_() { return SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.ONL); }
function cariOnline_(no) {
  var sh = onlSh_(), n = sh.getLastRow() - 1; if (n < 1 || !no) return null;
  var v = sh.getRange(2, 1, n, 16).getValues();
  for (var i = v.length - 1; i >= 0; i--) if (String(v[i][0]) === String(no)) { v[i].row = i + 2; return v[i]; }
  return null;
}
function publikPost_(b) {
  if (b.act !== 'pesan') return { ok: false, err: 'aksi' };
  var toko = tokoPublik_(), o = b.o || {};
  if (!toko.buka) return { ok: false, err: 'tutup' };
  // Pesan dari meja (QR di meja): makan di tempat sekarang, nomor WA boleh kosong, bayar di kasir selalu boleh.
  var meja = String(o.meja || '').replace(/[^\w -]/g, '').trim().slice(0, 10), now = new Date();
  var nama = String(o.nama || '').trim().slice(0, 60) || (meja ? 'Meja ' + meja : ''), wa = String(o.wa || '').replace(/\D/g, '').replace(/^0/, '62');
  if (meja && (wa.length < 9 || wa.length > 15)) wa = '';
  if (!nama || (!meja && (wa.length < 9 || wa.length > 15))) return { ok: false, err: 'data' };
  var cara = meja ? 'Meja ' + meja : o.cara === 'Antar' && toko.antar ? 'Antar' : 'Ambil';
  if (cara === 'Antar' && String(o.alamat || '').trim().length < 8) return { ok: false, err: 'alamat' };
  var bayar = { QRIS: toko.qris ? 'QRIS' : '', TRANSFER: toko.rek ? 'TRANSFER' : '', TUNAI: toko.cod || meja ? 'TUNAI' : '' }[o.bayar] || '';
  if (!bayar) return { ok: false, err: 'bayar' };
  var hari = meja ? ymd_(now) : String(o.tgl || ''), min = plusHari_(new Date(now.getFullYear(), now.getMonth(), now.getDate()), meja ? 0 : toko.po);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(hari) || dari_(hari) < min || dari_(hari) > plusHari_(min, 60)) return { ok: false, err: 'tanggal' };
  // Hitung ulang harga dari sheet Menu, bukan dari perangkat pembeli.
  var byK = {}; toko.menu.forEach(function (m) { byK[m.k] = m; });
  var items = [], total = 0, delta = {};
  (o.items || []).slice(0, 40).forEach(function (it) {
    var m = byK[it.k], q = Math.min(99, Math.max(1, Math.floor(Number(it.q) || 0)));
    if (!m) return;
    var add = 0, lbl = [];
    m.v.forEach(function (v, i) { var pil = v.o[Math.max(0, Math.min(v.o.length - 1, Number((it.sel || [])[i]) || 0))]; add += pil[1]; lbl.push((/pedas/i.test(v.l) ? 'Lv ' : '') + pil[0]); });
    items.push({ k: m.k, n: m.n, h: m.h, add: add, lbl: lbl, note: String(it.note || '').slice(0, 80), q: q });
    total += (m.h + add) * q; delta[m.k] = (delta[m.k] || 0) + q;
  });
  if (!items.length) return { ok: false, err: 'kosong' };
  var stok = stokMap_(), habis = Object.keys(delta).filter(function (k) { return stok[k] !== undefined && stok[k] < delta[k]; });
  if (habis.length) return { ok: false, err: 'stok', habis: habis.map(function (k) { return { k: k, n: byK[k].n, sisa: Math.max(0, stok[k]) }; }) };
  var sh = onlSh_(), terbuka = 0, nHari = 0, kode = Utilities.formatDate(now, tz_(), 'yyMMdd');
  if (sh.getLastRow() > 1) sh.getRange(2, 1, sh.getLastRow() - 1, 11).getValues().forEach(function (r) {
    if (r[10] === 'Baru' && (meja ? String(r[4]) === cara : String(r[3]) === wa)) terbuka++;
    if (String(r[0]).indexOf('ONL-' + kode) === 0) nHari++;
  });
  if (terbuka >= (meja ? 5 : 3)) return { ok: false, err: 'banyak' };
  var no = 'ONL-' + kode + '-' + ('00' + (nHari + 1)).slice(-3);
  var teks = items.map(function (c) { return c.q + 'x ' + c.n + (c.lbl.length ? ' (' + c.lbl.join(', ') + ')' : '') + (c.note ? ' [' + c.note + ']' : ''); }).join('; ');
  var ambil = meja ? Utilities.formatDate(now, tz_(), 'dd/MM/yyyy HH:mm') : Utilities.formatDate(dari_(hari), tz_(), 'dd/MM/yyyy') + (o.jam ? ' ' + String(o.jam).slice(0, 5) : '');
  var kodeCek = wa ? '' : String(1000 + Math.floor(Math.random() * 9000));
  tulis_(sh, [[no, now, nama, wa, cara, ambil, String(cara === 'Antar' ? o.alamat : '').slice(0, 200) + (o.catatan ? (cara === 'Antar' ? ' · ' : '') + String(o.catatan).slice(0, 200) : ''), teks, total, bayar, 'Baru', '', now, JSON.stringify(items), meja, kodeCek]]);
  ubahStok_(delta);
  if (meja) notif_('owner,kasir', 'online', 'Pesanan Meja ' + meja + ' ' + rupiah_(total), nama + ' · ' + teks.slice(0, 80) + ' · ' + (bayar === 'TUNAI' ? 'bayar di kasir' : bayar));
  else notif_('owner,kasir', 'online', 'Pesanan online ' + rupiah_(total), nama + ' · ' + (cara === 'Antar' ? 'diantar' : 'diambil') + ' ' + ambil + ' · ' + bayar);
  return { ok: true, no: no, total: total, pesanan: teks, ambil: ambil, meja: meja, kode: kodeCek };
}
function daftarOnline_(semua) {
  var sh = onlSh_(), n = sh.getLastRow() - 1; if (n < 1) return [];
  var mulai = Math.max(2, sh.getLastRow() - 300);
  return sh.getRange(mulai, 1, sh.getLastRow() - mulai + 1, 15).getValues()
    .filter(function (r) { return r[0] && (semua || ['Selesai', 'Batal'].indexOf(String(r[10])) < 0); })
    .map(function (r) { return { no: String(r[0]), w: r[1] instanceof Date ? Utilities.formatDate(r[1], tz_(), 'dd/MM HH:mm') : '', nama: String(r[2]), wa: String(r[3]), cara: String(r[4]), ambil: String(r[5]),
      cat: String(r[6]), pesanan: String(r[7]), total: Number(r[8]), bayar: String(r[9]), st: String(r[10]), oleh: String(r[11]), meja: String(r[14] || '') }; }).reverse().slice(0, 100);
}
function jumlahOnlineBaru_() {
  var sh = onlSh_(), n = sh.getLastRow() - 1; if (n < 1) return 0;
  var mulai = Math.max(2, sh.getLastRow() - 300);
  return sh.getRange(mulai, 11, sh.getLastRow() - mulai + 1, 1).getValues().filter(function (r) { return r[0] === 'Baru'; }).length;
}
// Baru -> Dibayar (jadi transaksi) -> Siap -> Selesai. Batal mengembalikan stok; batal setelah dibayar butuh PIN.
function ubahOnline_(b, oleh, devName) {
  var r = cariOnline_(b.no);
  if (!r) return { ok: false, err: 'tidak' };
  var st = String(r[10]), ke = String(b.st || ''), sh = onlSh_(), now = new Date(), res = { ok: true };
  var boleh = { Baru: ['Dibayar', 'Batal'], Dibayar: ['Siap', 'Selesai', 'Batal'], Siap: ['Selesai', 'Batal'] };
  if (!boleh[st] || boleh[st].indexOf(ke) < 0) return { ok: false, err: 'status', st: st };
  if (ke === 'Batal' && st !== 'Baru') {
    var c = cekPin_(b.pin, 'cek_' + ((b.dev || {}).code || devName), oleh, devName, 'membatalkan ' + b.no);
    if (!c.ok) return c;
    oleh = c.n;
    batalkan_(String(r[0]), oleh, devName);
  } else if (ke === 'Batal') {
    var it = JSON.parse(String(r[13] || '[]')), delta = {};
    it.forEach(function (x) { delta[x.k] = (delta[x.k] || 0) - x.q; });
    ubahStok_(delta);
  }
  if (ke === 'Dibayar') {
    var m = { QRIS: 'QRIS', TRANSFER: 'TRANSFER', TUNAI: 'TUNAI' }[b.m] || String(r[9]);
    var items = JSON.parse(String(r[13] || '[]')), tgl = Utilities.formatDate(now, tz_(), 'yyyy-MM-dd'), jam = Utilities.formatDate(now, tz_(), 'HH:mm');
    var t = { id: String(r[0]), tgl: tgl, jam: jam, dev: 'Pesan Online', kasir: oleh, ot: 'Online ' + r[4], cust: String(r[2]), m: m, total: Number(r[8]), bayar: Number(r[8]), items: items, st: 'OK' };
    var ss = SpreadsheetApp.getActiveSpreadsheet(), tSh = ss.getSheetByName(SH.TRX), iSh = ss.getSheetByName(SH.ITEM);
    if (!barisId_(tSh, t.id).length) {
      tulis_(tSh, [[t.id, tgl_(tgl), jam, t.dev, oleh, t.ot, t.cust, m, t.total, t.total, 'OK', now]]);
      var ri = items.map(function (c) { return [t.id, tgl_(tgl), c.k, c.n, (c.lbl || []).join(', '), c.note || '', c.q, c.h + (c.add || 0), (c.h + (c.add || 0)) * c.q, 'OK']; });
      tulis_(iSh, ri);
    }
    sh.getRange(r.row, 10).setValue(m);
    res.t = t;
  }
  sh.getRange(r.row, 11, 1, 3).setValues([[ke, oleh, now]]);
  log_('Pesanan online ' + ke, oleh, devName, String(r[0]));
  return res;
}


/* ================= Bantuan tanggal ================= */
var TZ = null, YMD = {};
function tz_() { if (TZ) return TZ; try { TZ = SpreadsheetApp.getActiveSpreadsheet().getSpreadsheetTimeZone() || 'Asia/Jakarta'; } catch (e) { TZ = 'Asia/Jakarta'; } return TZ; }
// Tanggal yang sama sering muncul ribuan kali: simpan hasil format supaya Pantau tetap cepat.
function ymd_(d) { if (!(d instanceof Date)) return String(d || ''); var k = d.getTime(); return YMD[k] || (YMD[k] = Utilities.formatDate(d, tz_(), 'yyyy-MM-dd')); }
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
  CTX = {};
  var r = ui.prompt('Periode ekspor', 'Ketik bulan (contoh 11/2026) atau rentang tanggal (contoh 01/11/2026-15/11/2026). Kosongkan untuk bulan ini.', ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return null;
  var p = parsePeriode_(r.getResponseText());
  if (!p) ui.alert('Periode belum benar', 'Contoh yang benar: 11/2026 atau 01/11/2026-15/11/2026.', ui.ButtonSet.OK);
  return p;
}

/* ================= Ambil data penjualan ================= */
// Baris ditambahkan hampir berurutan tanggal: baca kolom tanggal dulu, lalu ambil mulai baris pertama yang masuk periode.
function barisMulai_(sh, a) {
  var n = sh.getLastRow() - 1;
  if (n < 1) return 0;
  var d = sh.getRange(2, 2, n, 1).getValues();
  for (var i = 0; i < d.length; i++) if (d[i][0] instanceof Date && d[i][0] >= a) return i + 2;
  return 0;
}
function dataTrx_(a, b) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.TRX), r0 = barisMulai_(sh, a);
  if (!r0) return [];
  return sh.getRange(r0, 1, sh.getLastRow() - r0 + 1, 14).getValues().filter(function (r) {
    return r[0] && r[1] instanceof Date && r[1] >= a && r[1] < b;
  }).map(function (r) {
    return { id: String(r[0]), tgl: r[1], jam: jamStr_(r[2]), dev: String(r[3]), kasir: String(r[4]), cust: String(r[6]), m: String(r[7]), total: Number(r[8]) || 0, st: String(r[10]), disc: Number(r[12]) || 0, setuju: String(r[13] || '') };
  });
}
function dataKeluar_(a, b) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.KELUAR); if (!sh) return [];
  var r0 = barisMulai_(sh, a); if (!r0) return [];
  return sh.getRange(r0, 1, sh.getLastRow() - r0 + 1, 8).getValues().filter(function (r) { return r[0] && r[1] instanceof Date && r[1] >= a && r[1] < b; })
    .map(function (r) { return { id: String(r[0]), tgl: r[1], jam: jamStr_(r[2]), dev: String(r[3]), kasir: String(r[4]), ket: String(r[5]), rp: Number(r[6]) || 0, ok: String(r[7]) }; });
}
function dataLunas_(a, b) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.LUNAS), n = sh ? sh.getLastRow() - 1 : 0; if (n < 1) return [];
  return sh.getRange(2, 1, n, 7).getValues().filter(function (r) { return r[0] instanceof Date && r[0] >= a && r[0] < b; })
    .map(function (r) { return { w: r[0], id: String(r[1]), nama: String(r[2]), rp: Number(r[3]) || 0, m: String(r[4]), oleh: String(r[5]) }; });
}
function dataItem_(a, b) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.ITEM), r0 = barisMulai_(sh, a);
  if (!r0) return [];
  return sh.getRange(r0, 1, sh.getLastRow() - r0 + 1, 11).getValues().filter(function (r) {
    return r[0] && r[1] instanceof Date && r[1] >= a && r[1] < b && String(r[9]) === 'OK';
  }).map(function (r) {
    return { id: String(r[0]), tgl: r[1], k: String(r[2]), n: String(r[3]), q: Number(r[6]) || 0, h: Number(r[7]) || 0, sub: Number(r[8]) || 0, disc: Number(r[10]) || 0 };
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
// Buku Kas mencatat uang yang benar-benar masuk/keluar: penjualan kasbon baru masuk saat dilunasi, uang keluar laci jadi pengeluaran.
function barisKas_(p) {
  var set = setMap_().v, akun = { TUNAI: set['Akun tunai (Buku Kas)'] || 'Kas Tunai', QRIS: set['Akun QRIS (Buku Kas)'] || 'QRIS / E-wallet', TRANSFER: set['Akun transfer (Buku Kas)'] || 'Bank 1' };
  var kode = { TUNAI: 'TN', QRIS: 'QR', TRANSFER: 'TF' }, kat = set['Kategori penjualan (Buku Kas)'] || 'Penjualan Produk', kanal = set['Kanal (Buku Kas)'] || 'Offline / Toko';
  var agg = {}, urut = [], tambah = function (tgl, m, jenis, rp) {
    var key = ymd_(tgl) + '|' + jenis + '|' + m;
    if (!agg[key]) { agg[key] = { tgl: tgl, m: m, jenis: jenis, n: 0, total: 0 }; urut.push(key); }
    agg[key].n++; agg[key].total += rp;
  };
  dataTrx_(p.a, p.b).filter(function (t) { return t.st === 'OK' && akun[t.m]; }).forEach(function (t) { tambah(t.tgl, t.m, 'jual', t.total); });
  dataLunas_(p.a, p.b).filter(function (x) { return akun[x.m]; }).forEach(function (x) { tambah(new Date(x.w.getFullYear(), x.w.getMonth(), x.w.getDate()), x.m, 'kasbon', x.rp); });
  urut.sort();
  var rows = urut.map(function (k) {
    var x = agg[k], tgl8 = ymd_(x.tgl).replace(/-/g, '');
    return x.jenis === 'jual'
      ? [x.tgl, akun[x.m], kat, 'Penjualan kasir ' + x.m + ' (' + x.n + ' pesanan)', x.total, '', kanal, '', '', 'KSR-' + tgl8 + '-' + kode[x.m]]
      : [x.tgl, akun[x.m], kat, 'Pelunasan kasbon ' + x.m + ' (' + x.n + ' pembayaran)', x.total, '', kanal, '', '', 'KSB-' + tgl8 + '-' + kode[x.m]];
  });
  dataKeluar_(p.a, p.b).forEach(function (x) {
    rows.push([x.tgl, akun.TUNAI, set['Kategori uang keluar (Buku Kas)'] || 'Beban Operasional Lain', 'Uang keluar laci: ' + x.ket + ' (' + x.kasir + ')', x.rp, '', '', '', '', 'KLR-' + x.id]);
  });
  rows.sort(function (x, y) { return x[0] - y[0]; });
  return rows;
}
function eksporKas() {
  var ui = SpreadsheetApp.getUi(), p = mintaPeriode_(ui); if (!p) return;
  var rows = barisKas_(p), tot = rows.filter(function (r) { return r[9].indexOf('KLR-') !== 0; }).reduce(function (a, r) { return a + r[4]; }, 0);
  tulisEkspor_('Ekspor Buku Kas', 'Ekspor ke Buku Kas & Laba Rugi · ' + labelPeriode_(p),
    'Salin semua baris di bawah judul kolom (sudah terpilih), lalu di Buku Kas & Laba Rugi buka sheet Buku Kas, klik sel kolom Tanggal pada baris kosong pertama, dan Tempel. Nama akun dan kanal mengikuti sheet Setelan di Google Sheet ini.',
    ['Tanggal', 'Akun', 'Kategori', 'Keterangan', 'Jumlah', 'Ke Akun', 'Kanal', 'Pihak', 'Ref', 'No. Nota'], rows,
    ['yyyy-mm-dd', '@', '@', '@', '0', '@', '@', '@', '@', '@']);
  selesai_(ui, 'Ekspor Buku Kas siap', rows.length + ' baris, total pemasukan Rp' + String(tot).replace(/\B(?=(\d{3})+(?!\d))/g, '.') + '. Penjualan kasbon masuk saat dilunasi; uang keluar laci tercatat sebagai pengeluaran. Salin, lalu tempel di Buku Kas kolom Tanggal.');
}

/* ---- 4. Profit Seller: satu baris per menu per hari (hemat baris: template muat 5.000 baris) ---- */
function barisProfit_(p) {
  var toko = setMap_().v['Nama toko (Profit Seller)'] || 'Toko Offline', agg = {}, urut = [];
  dataItem_(p.a, p.b).forEach(function (it) {
    var key = ymd_(it.tgl) + '|' + it.k + '|' + it.h;
    if (!agg[key]) { agg[key] = { tgl: it.tgl, k: it.k, h: it.h, q: 0, disc: 0 }; urut.push(key); }
    agg[key].q += it.q; agg[key].disc += it.disc;
  });
  urut.sort();
  return urut.map(function (k) {
    var x = agg[k];
    return [x.tgl, toko, 'KSR-' + ymd_(x.tgl).replace(/-/g, ''), x.k, x.q, x.h, x.disc, 0, '', 0, 'Selesai', ''];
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
  var sSh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SH.SHIFT), shift = [], keluar = dataKeluar_(a, b);
  if (sSh.getLastRow() > 1) sSh.getRange(2, 1, sSh.getLastRow() - 1, 12).getValues().forEach(function (r) {
    var tutup = r[4] instanceof Date ? Utilities.formatDate(r[4], tz_(), 'dd/MM/yyyy HH:mm') : String(r[4]);
    var m = tutup.match(/(\d{2})\/(\d{2})\/(\d{4})/);
    if (!m) return;
    var k = m[3] + '-' + m[2] + '-' + m[1];
    if (k >= from && k <= to) shift.push({ kasir: String(r[2]), dev: String(r[1]), tutup: tutup, n: Number(r[11]) || 0, omzet: (Number(r[6]) || 0) + (Number(r[7]) || 0) + (Number(r[8]) || 0), selisih: Number(r[10]) || 0, paksa: r[9] === 'Dikeluarkan' ? 1 : 0 });
  });
  return {
    from: from, to: to, omzet: sum(ok), n: ok.length, batal: tr.length - ok.length,
    metode: { TUNAI: sum(ok.filter(function (t) { return t.m === 'TUNAI'; })), QRIS: sum(ok.filter(function (t) { return t.m === 'QRIS'; })), TRANSFER: sum(ok.filter(function (t) { return t.m === 'TRANSFER'; })), KASBON: sum(ok.filter(function (t) { return t.m === 'KASBON'; })) },
    diskon: ok.reduce(function (s2, t) { return s2 + t.disc; }, 0), diskonTanpaIzin: ok.filter(function (t) { return t.setuju === 'TIDAK DISETUJUI'; }).length,
    keluar: keluar.reduce(function (s2, x) { return s2 + x.rp; }, 0), keluarList: keluar.slice(-10).reverse().map(function (x) { return { tgl: ymd_(x.tgl), jam: x.jam, kasir: x.kasir, ket: x.ket, rp: x.rp, ok: x.ok }; }),
    kasir: grup(ok, function (t) { return t.kasir; }), perangkat: grup(tr, function (t) { return t.dev; }),
    jam: perJam, top: top, shiftN: shift.length, selisih: shift.reduce(function (a, x) { return a + x.selisih; }, 0), shift: shift.reverse().slice(0, 20),
    terakhir: tr.slice(-15).reverse().map(function (t) { return { id: t.id, tgl: ymd_(t.tgl), jam: t.jam, kasir: t.kasir, dev: t.dev, m: t.m, total: t.total, st: t.st }; }),
    tren: tren, bulanIni: sum(semua.filter(function (t) { return t.st === 'OK' && t.tgl >= bulanA; })),
    diperbarui: Utilities.formatDate(new Date(), tz_(), 'HH:mm:ss')
  };
}

/* ================= Pembaruan otomatis =================
 * Perbaikan dari Readyku sampai ke Sheet pembeli tanpa pasang ulang dan tanpa Deploy ulang.
 * Readyku menerbitkan kode baru di APP_URL + 'pembaruan/kasir.json' (nomor rilis, SHA-256, tanda tangan ECDSA P-256 dari
 * Sheet Lisensi Readyku; kunci rahasianya tidak pernah keluar dari sana). Sheet pembeli memeriksa paling sering tiap 3 jam
 * (saat aplikasi Kasir/Owner dipakai dan lewat pemicu jam-an), mengunduh, mencocokkan SHA-256 + tanda tangan, menguji
 * kodenya bisa jalan, lalu menyimpannya di Script Properties. Baris paling bawah file ini menjalankan kode tersimpan yang
 * lebih baru setiap kali skrip berjalan, sehingga fungsi di atas tergantikan tanpa Deploy ulang.
 * Yang TIDAK bisa diperbarui otomatis: izin Google baru (appsscript.json). Rilis yang butuh izin baru perlu langkah owner.
 * Bagian ini harus tetap paling bawah, dan perintah muatPembaruan_() harus tetap baris terakhir.
 */
var REV = 1;                                   // nomor rilis kode ini, naik setiap rilis
var PEMB_URL = APP_URL + 'pembaruan/kasir.json';
var PEMB_PUB = 'BFnvN8yoSukg7n1yAkTb6B3GESs19hOsfSpxmS9YYeDaSInT4OybdHsWDAtFVsThYQeDgUsuznHMQwjt0Qtqktk';   // kunci publik Readyku
var PEMB_JEDA = 3 * 3600;                      // detik antar pemeriksaan otomatis
var PEMB_POTONG = 8000;                        // panjang potongan di Script Properties (batas 9 KB per nilai)
// Pekerjaan sekali jalan saat sebuah rilis pertama kali dipakai di Sheet pembeli (sheet/kolom/Setelan baru sudah otomatis
// lewat buatStruktur). Contoh: MIGRASI[3] = function () { ... }; dijalankan berurutan, sekali, dengan kunci skrip.
var MIGRASI = {};

function revBawaan_() { return (typeof globalThis !== 'undefined' && globalThis.__rkMuat) || REV; }
function modePemb_() {
  var v = 'ya'; try { v = String(setMap_().v['Pembaruan otomatis'] || 'Ya').trim().toLowerCase(); } catch (x) {}
  return v === 'tidak' ? 'mati' : v === 'uji' ? 'uji' : 'ya';
}
// Dijalankan di baris terakhir file: pakai kode tersimpan bila nomornya lebih baru dari kode bawaan.
function muatPembaruan_() {
  var g = globalThis;
  if (g.__rkMuat) return;
  g.__rkMuat = REV;
  var p, rev, kode;
  try {
    p = PropertiesService.getScriptProperties();
    rev = Number(p.getProperty('pb_rev')) || 0;
    if (rev <= REV || p.getProperty('pb_buruk') === String(rev)) return;
    kode = kodeTersimpan_(p, rev);
  } catch (e) { return; }   // mis. pemicu sederhana tanpa izin: tetap pakai kode bawaan
  if (!kode) return;
  try { (0, eval)(kode); }
  catch (e) {
    try { p.setProperty('pb_buruk', String(rev)); p.setProperty('pb_err', 'Rilis ' + rev + ' gagal dijalankan: ' + String(e && e.message || e).slice(0, 150)); } catch (x) {}
  }
}
function kodeTersimpan_(p, rev) {
  var c = CacheService.getScriptCache(), z = null;
  try { z = c.get('pb_kode_' + rev); } catch (x) {}
  if (!z) {
    var semua = p.getProperties(), n = Number(semua.pb_n) || 0, a = [];
    for (var i = 0; i < n; i++) a.push(semua['pb_' + i] || '');
    z = a.join('');
    if (!z || hash_(z) !== semua.pb_zsha) return null;
    try { c.put('pb_kode_' + rev, z, 21600); } catch (x) {}
  }
  return bukaKode_(z);
}
function bukaKode_(z) { return Utilities.ungzip(Utilities.newBlob(Utilities.base64Decode(z), 'application/x-gzip')).getDataAsString('UTF-8'); }
function hapusPembaruan_(p) {
  var n = Number(p.getProperty('pb_n')) || 0;
  ['pb_rev', 'pb_n', 'pb_zsha', 'pb_sig', 'pb_catatan'].forEach(function (k) { p.deleteProperty(k); });
  for (var i = 0; i < n + 2; i++) p.deleteProperty('pb_' + i);
}
function simpanPembaruan_(p, rev, kode, t) {
  var z = Utilities.base64Encode(Utilities.gzip(Utilities.newBlob(kode, 'text/plain')).getBytes());
  if (hash_(bukaKode_(z)) !== hash_(kode)) throw new Error('kode tidak bisa disimpan utuh');
  var lama = Number(p.getProperty('pb_n')) || 0, n = Math.ceil(z.length / PEMB_POTONG), o = {};
  p.deleteProperty('pb_rev');   // tanda "belum lengkap" selama menulis
  for (var i = 0; i < n; i++) o['pb_' + i] = z.substr(i * PEMB_POTONG, PEMB_POTONG);
  o.pb_n = String(n); o.pb_zsha = hash_(z); o.pb_sig = String(t.sig); o.pb_catatan = String(t.catatan || '').slice(0, 300);
  p.setProperties(o);
  for (var j = n; j < lama; j++) p.deleteProperty('pb_' + j);
  try { CacheService.getScriptCache().put('pb_kode_' + rev, z, 21600); } catch (x) {}
  p.setProperty('pb_rev', String(rev));
}
// Tanda tangan rilis dibuat di Sheet Lisensi Readyku atas pesan "RILIS-KASIR|<rev>|<sha256>" (ECDSA P-256, SHA-256).
function verifRilis_(rev, sha, sig) { return verifEs256_('RILIS-KASIR|' + rev + '|' + sha, sig, PEMB_PUB); }
function verifEs256_(msg, sigB64, pubB64) {
  try {
    var c = ec_(), pad = function (s) { s = String(s).replace(/=+$/, ''); while (s.length % 4) s += '='; return s; };
    var sh = hexB_(Utilities.base64DecodeWebSafe(pad(sigB64))), qh = hexB_(Utilities.base64DecodeWebSafe(pad(pubB64)));
    if (sh.length !== 128 || qh.length !== 130 || qh.slice(0, 2) !== '04') return false;
    var r = BigInt('0x' + sh.slice(0, 64)), s = BigInt('0x' + sh.slice(64)), Q = [BigInt('0x' + qh.slice(2, 66)), BigInt('0x' + qh.slice(66))];
    if (r <= c.Z || r >= c.n || s <= c.Z || s >= c.n) return false;
    var z = BigInt('0x' + hash_(msg)), w = einv_(s, c.n);
    var P = eadd_(emul_(emod_(z * w, c.n), c.G), emul_(emod_(r * w, c.n), Q));
    return !!P && emod_(P[0], c.n) === r;
  } catch (e) { return false; }
}
// Periksa & unduh rilis baru. paksa = abaikan jeda 3 jam dan setelan mati (dipanggil owner).
function cekPembaruan_(paksa) {
  var p = props_(), c = CacheService.getScriptCache();
  if (!paksa && c.get('pb_cek')) return null;
  c.put('pb_cek', '1', PEMB_JEDA);
  var mode = modePemb_();
  if (!paksa && mode === 'mati') return null;
  p.setProperty('pb_cek_wkt', Utilities.formatDate(new Date(), tz_(), 'dd/MM/yyyy HH:mm'));
  try {
    var r = UrlFetchApp.fetch(PEMB_URL + '?t=' + Date.now(), { muteHttpExceptions: true });
    if (r.getResponseCode() !== 200) throw new Error('daftar rilis tidak terbaca (kode ' + r.getResponseCode() + ')');
    var m = JSON.parse(r.getContentText('UTF-8')), st = m.stabil, t = mode === 'uji' && m.uji && st && Number(m.uji.rev) >= Number(st.rev) ? m.uji : st;
    if (!t || !(Number(t.rev) > 0) || !/^kasir-\d+\.js$/.test(String(t.file))) throw new Error('daftar rilis tidak dikenali');
    var rev = Number(t.rev), punya = Number(p.getProperty('pb_rev')) || 0;
    p.setProperty('pb_terbaru', String(rev));
    if (rev <= revBawaan_()) { if (punya) hapusPembaruan_(p); p.deleteProperty('pb_err'); return statusPembaruan_(); }
    if (rev === punya) { if (p.getProperty('pb_buruk') !== String(rev)) p.deleteProperty('pb_err'); return statusPembaruan_(); }
    if (p.getProperty('pb_buruk') === String(rev)) throw new Error('rilis ' + rev + ' gagal dijalankan di Sheet ini, menunggu perbaikan dari Readyku');
    var f = UrlFetchApp.fetch(APP_URL + 'pembaruan/' + t.file + '?t=' + Date.now(), { muteHttpExceptions: true });
    if (f.getResponseCode() !== 200) throw new Error('kode rilis ' + rev + ' tidak terbaca (kode ' + f.getResponseCode() + ')');
    var kode = f.getContentText('UTF-8'), sha = hash_(kode);
    if (sha !== String(t.sha)) throw new Error('isi kode rilis ' + rev + ' tidak cocok dengan daftar rilis');
    if (!verifRilis_(rev, sha, t.sig)) throw new Error('tanda tangan rilis ' + rev + ' tidak sah, tidak dipasang');
    var u = new Function(kode + '\n;return { rev: REV, ok: typeof doGet === "function" && typeof doPost === "function" && typeof jadwalPerJam === "function" && typeof muatPembaruan_ === "function" };')();
    if (!u || u.rev !== rev || !u.ok) throw new Error('uji jalan rilis ' + rev + ' gagal');
    simpanPembaruan_(p, rev, kode, t);
    p.deleteProperty('pb_err');
    log_('Pembaruan diunduh', 'Readyku', '', 'Rilis ' + rev + (t.catatan ? ': ' + String(t.catatan).slice(0, 200) : ''));
  } catch (e) { p.setProperty('pb_err', String(e && e.message || e).slice(0, 200)); }
  return statusPembaruan_();
}
function statusPembaruan_() {
  var p = props_(), unduh = Number(p.getProperty('pb_rev')) || 0;
  return { versi: VERSI, rev: REV, bawaan: revBawaan_(), unduh: unduh, terbaru: Number(p.getProperty('pb_terbaru')) || 0, cek: p.getProperty('pb_cek_wkt') || '',
    err: p.getProperty('pb_err') || '', mode: modePemb_(), catatan: unduh ? p.getProperty('pb_catatan') || '' : '' };
}
function teksPembaruan_(s) {
  var t = 'Kasir Readyku versi ' + s.versi + ', rilis ' + s.rev + '.';
  if (s.unduh > s.rev) t += ' Rilis ' + s.unduh + ' sudah diunduh dan dipakai mulai sekarang, tanpa pasang ulang.' + (s.catatan ? ' Isi: ' + s.catatan : '');
  else if (!s.err) t += ' Sudah versi terbaru.';
  if (s.err) t += ' Kendala: ' + s.err + '.';
  if (s.mode === 'mati') t += ' Pembaruan otomatis sedang dimatikan (Setelan "Pembaruan otomatis").';
  return t;
}
function periksaPembaruan() { CTX = {}; return kabar_('Pembaruan Kasir Readyku', teksPembaruan_(cekPembaruan_(true))); }
// Pekerjaan sekali jalan per rilis (lihat MIGRASI). Mengembalikan false bila ada yang gagal (dicoba lagi nanti).
function migrasi_() {
  var p = props_(), akhir = Number(p.getProperty('migrasi_rev'));
  if (!akhir) { p.setProperty('migrasi_rev', String(REV)); return true; }   // pasang baru: struktur sudah terbaru
  for (var r = akhir + 1; r <= REV; r++) {
    if (typeof MIGRASI[r] === 'function') {
      try { MIGRASI[r](); log_('Pembaruan rilis ' + r + ' dijalankan', 'Readyku', '', ''); }
      catch (e) { log_('Pembaruan rilis ' + r + ' gagal', 'Readyku', '', String(e).slice(0, 200)); return false; }
    }
    p.setProperty('migrasi_rev', String(r));
  }
  return true;
}

muatPembaruan_();
