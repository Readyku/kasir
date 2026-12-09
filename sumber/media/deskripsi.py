import html, re
e = html.escape
TOSKA, NAVY, AMBER, MERAH = "#0E7C6E", "#12263A", "#C77700", "#C2412D"
LANDING = "https://readykuid.lynk.id/"
IMG = "https://readyku.github.io/kasir/listing/"
PANDUAN = "https://readyku.github.io/kasir/panduan.html"
def h2(t, c=TOSKA): return f'<h2><font color="{c}">{e(t)}</font></h2>'
def h3(t, c=TOSKA): return f'<h3><font color="{c}">{e(t)}</font></h3>'
def p(t): return f"<p>{t}</p>"
def img(n, alt): return f'<p><img src="{IMG}ID_0{n}.jpg" alt="{e(alt)}"></p>'
BR = "<br>"
def table(head, rows):
    th = "".join(f'<th><font color="{c}">{e(t)}</font></th>' for t, c in head)
    tr = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows)
    return f"<table><tbody><tr>{th}</tr>{tr}</tbody></table>"
def comp(rows): return table([("Pekerjaan", NAVY), ("Cara manual", MERAH), ("Dengan Kasir Readyku", TOSKA)], [[f"<b>{a}</b>", b, c] for a, b, c in rows])
def terima(rows): return table([("Isi", NAVY), ("Keterangan", NAVY)], [[f"<b>{a}</b>", b] for a, b in rows])
def ticks(items): return p("<br>".join("✓ " + x for x in items))
def bullets(items): return p("<br>".join("• " + x for x in items))
def steps(items): return p("<br>".join(f"<b>{i}.</b> {x}" for i, x in enumerate(items, 1)))
def faq(items): return "".join(f"<details><summary><b>{e(q)}</b></summary>{e(a)}<br><br></details>" for q, a in items)
D = "".join([
  h2("Lagi di luar toko. Omzet hari ini sudah berapa?"),
  p("Pesanan dicatat di buku, nota dihitung ulang tiap tutup toko, dan kamu baru tahu omzet setelah pulang. Aplikasi kasir yang lengkap biasanya minta langganan tiap bulan. <b>Kasir Readyku</b> adalah aplikasi kasir di HP atau tablet, plus aplikasi Owner untuk memantau toko dari mana saja. Datanya tersimpan di Google Sheet milikmu sendiri, dan kamu cukup bayar sekali."),
  img(2, "Aplikasi kasir: tap menu, total dan struk otomatis"),
  h3("Coba dulu sebelum beli"),
  p('Buka <a href="https://readyku.github.io/kasir/#demo">readyku.github.io/kasir/#demo</a> di HP. Mode contoh aplikasi kasir langsung jalan tanpa daftar, dan pesanannya hanya tersimpan di HP-mu.'),
  h3("Kerjamu tinggal tiga langkah"),
  steps(["Salin Google Sheet Kasir Readyku dari link pembelian.", "Klik <b>MULAI PASANG</b>, isi nama toko dan PIN, lalu klik Deploy. Sekali saja dari laptop, sekitar 3 menit.", "Scan QR di HP. Atur menu dari HP, pasang aplikasi kasir, lalu mulai jualan."]),
  comp([("Catat pesanan", "Tulis di buku atau nota", "Tap menu, total dan kembalian keluar sendiri"),
        ("Rekap tutup toko", "Hitung ulang nota tiap malam", "Tutup shift, selisih uang laci langsung kelihatan"),
        ("Pantau omzet", "Tanya kasir lewat chat", "Buka aplikasi Owner, angka langsung terbaru"),
        ("Pesanan online", "Balas chat satu per satu", "Pembeli pesan sendiri lewat link atau QR meja"),
        ("Stok", "Cek manual ke dapur atau gudang", "Stok berkurang otomatis, ada notifikasi stok tipis")]),
  BR,
  img(3, "Tunai, QRIS, transfer, kasbon"),
  h3("Tunai, QRIS, transfer, sampai kasbon"),
  p("Pilih opsi seperti level pedas atau ukuran, tambah diskon, lalu bayar. Kembalian dihitung otomatis. Kasbon pelanggan tercatat lengkap dengan tombol pengingat WhatsApp. Struk bisa dikirim lewat WhatsApp atau dicetak ke printer thermal Bluetooth 58/80 mm."),
  img(4, "Pantau omzet dan notifikasi di HP owner"),
  h3("Pantau toko dari mana saja"),
  p("Aplikasi Owner menampilkan omzet, jumlah pesanan, menu terlaris, kasbon, dan stok tipis. Notifikasi masuk ke HP owner untuk pesanan baru, pembatalan, selisih laci, dan ringkasan harian. Kasir yang lupa tutup shift bisa dikeluarkan dari jauh."),
  img(5, "Pesan online dengan menu bergambar dan QR meja"),
  h3("Pembeli pesan sendiri lewat HP"),
  p("Bagikan link pesan online di bio Instagram atau status WhatsApp, atau cetak QR untuk tiap meja. Pembeli melihat menu bergambar, memilih tanggal ambil untuk PO, lalu bayar lewat QRIS, transfer, atau di tempat. Pesanan masuk ke aplikasi kasir dan Owner."),
  img(6, "Atur menu, foto, kasir, dan QRIS dari HP"),
  h3("Semua diatur dari HP"),
  p("Tambah menu dengan foto langsung dari kamera, atur harga, stok, dan barcode. Tambah kasir dengan PIN masing-masing, peran Manager, QRIS, dan rekening. Google Sheet tidak perlu dibuka lagi."),
  h3("Fitur lainnya"),
  ticks(["Banyak kasir, satu kasir satu perangkat, PIN dicek di server", "Diskon dan uang keluar dari laci di atas batas butuh PIN owner atau manager", "Tetap bisa jualan saat internet putus, terkirim otomatis saat online", "Scan barcode lewat scanner USB/Bluetooth atau kamera (Chrome Android)", "Ringkasan harian otomatis ke HP owner", "Data bisa diekspor ke template Excel Readyku: Manajer Stok Barang, Kalkulator HPP, Profit Seller"]),
  img(7, "Pasang sekitar 3 menit"),
  h3("Cocok untuk"),
  bullets(["Warung makan, kedai kopi, kantin, dan booth", "Usaha kue, hampers, dan katering yang menerima PO", "Toko kecil yang dijaga sendiri maupun dengan karyawan"]),
  h3("Supaya tidak salah harapan", AMBER),
  bullets(["Pemasangan pertama butuh laptop atau komputer dan akun Google (sekali saja).", "Satu lisensi untuk satu toko (satu Google Sheet, satu akun Google pemilik). Kode lisensi dikirim lewat email setelah kamu kirim email Google dan nomor pesanan Lynk.", "QRIS memakai gambar QRIS statis milik tokomu. Pembayaran tidak dicek otomatis: kasir menandai setelah uang masuk.", "Printer Bluetooth dan scan kamera hanya jalan di Chrome Android atau laptop. Di iPhone, struk dikirim lewat WhatsApp atau dicetak biasa.", "Belum ada dashboard banyak cabang dalam satu tampilan."]),
  h3("Yang kamu terima", NAVY),
  terima([("Aplikasi", "Aplikasi Kasir, aplikasi Owner, halaman Pesan Online, lembar QR meja. Jalan di browser dan bisa ditambahkan ke layar utama"),
          ("Google Sheet", "Link salinan Kasir Readyku, sudah berisi menu dan kasir contoh untuk dicoba"),
          ("Panduan", f'Panduan bergambar dan video cara pasang: <a href="{PANDUAN}">readyku.github.io/kasir/panduan.html</a>'),
          ("Lisensi", "1 toko, sekali bayar, tanpa biaya bulanan"),
          ("Kompatibel", "Android, iPhone, tablet, laptop (Chrome, Safari, Edge). Butuh akun Google")]),
  BR,
  p(f'Data kasir bisa diekspor ke template Excel Readyku. Manajer Stok Barang, Kalkulator HPP, dan Profit Seller ada di <b>Paket Jualan Online</b> (Rp59.000) dan <b>All-Access Edisi 2027</b> (Rp149.000). <a href="{LANDING}">Lihat paket</a>'),
  BR,
  h3("Pertanyaan umum"),
  faq([("Saya tidak paham teknologi. Bisa memasangnya?", "Bisa. Ikuti panduan bergambar dan videonya: salin Google Sheet, klik MULAI PASANG, isi tiga kotak, klik Deploy, lalu scan QR. Sekitar 3 menit dan cukup sekali."),
       ("Ada biaya bulanan?", "Tidak. Aplikasi berjalan di Google Sheet dan akun Google milikmu sendiri."),
       ("Bisa dipakai di HP dan tablet?", "Bisa, di Android, iPhone, tablet, dan laptop. Kasir dan owner memakai perangkat masing-masing."),
       ("Bisa untuk beberapa kasir?", "Bisa. Tiap kasir punya PIN. Peran Manager bisa menyetujui diskon dan uang keluar, dan mengatur menu."),
       ("Kalau internet mati?", "Kasir tetap bisa mencatat pesanan. Pesanan terkirim otomatis saat internet kembali."),
       ("Data saya disimpan di mana?", "Di Google Sheet milikmu di Google Drive. Readyku tidak menyimpan data tokomu."),
       ("Bagaimana cara aktivasi lisensi?", "Setelah pasang, ketuk Minta kode lisensi di aplikasi Owner. Email ke Readyku sudah berisi email Google dan nama tokomu; tambahkan nomor pesanan Lynk. Kode lisensi dibalas lewat email, lalu tempel di aplikasi."),
       ("Bisa pakai printer struk?", "Bisa, printer thermal Bluetooth 58/80 mm lewat Chrome di Android atau laptop. Struk juga bisa dikirim lewat WhatsApp.")]),
  h3("Mulai catat jualan lebih rapi hari ini", NAVY),
  p("Setelah pembayaran, buka link salinan di halaman unduhan, lalu ikuti panduan pasang 3 menit."),
  p("<i>Lisensi untuk satu toko. Link salinan dan kode lisensi tidak untuk dibagikan.</i>"),
])
assert "\n" not in D
assert not any(ord(ch) >= 0x1F000 for ch in D), 'ada emoji'
assert '**' not in D
open('/home/claude/media/out/lynk/Deskripsi_Lynk_Kasir-Readyku.html', 'w').write(D)
print(len(D), 'karakter')
