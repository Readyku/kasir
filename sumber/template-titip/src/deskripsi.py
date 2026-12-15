"""Deskripsi Lynk (code view, satu baris) untuk #16 Titip Jual ke Warung & Toko."""
import html, os
e = html.escape
TOSKA, NAVY, AMBER, MERAH = "#0E7C6E", "#12263A", "#C77700", "#C2412D"
LANDING = "https://readykuid.lynk.id"
GUIDE = "https://readyku.github.io/kasir/titip/"
IMG = "https://readyku.github.io/kasir/listing/titip/"
def h2(t, c=TOSKA): return f'<h2><font color="{c}">{e(t)}</font></h2>'
def h3(t, c=TOSKA): return f'<h3><font color="{c}">{e(t)}</font></h3>'
def p(t): return f"<p>{t}</p>"
def img(n, alt): return f'<p><img src="{IMG}ID_{n:02d}.jpg" alt="{e(alt)}"></p>'
def table(head, rows):
    th = "".join(f'<th><font color="{c}">{e(t)}</font></th>' for t, c in head)
    tr = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows)
    return f"<table><tbody><tr>{th}</tr>{tr}</tbody></table>"
def comp(rows): return table([("Pekerjaan", NAVY), ("Cara manual", MERAH), ("Dengan template", TOSKA)], [[f"<b>{a}</b>", b, c] for a, b, c in rows])
def terima(rows): return table([("Isi", NAVY), ("Keterangan", NAVY)], [[f"<b>{a}</b>", b] for a, b in rows])
def ticks(items): return p("<br>".join("✓ " + x for x in items))
def steps(items): return p("<br>".join(f"<b>{i}.</b> {x}" for i, x in enumerate(items, 1)))
def faq(items): return "".join(f"<details><summary><b>{e(q)}</b></summary>{e(a)}<br><br></details>" for q, a in items)

parts = [
    h2("Titip kue di 8 warung, tapi tidak tahu berapa yang sebenarnya laku?"),
    p("Tiap hari kamu keliling: hitung sisa di rak, tarik yang basi, taruh stok baru, ambil uang setoran. "
      "Catatannya di buku kecil atau ingatan. Ujungnya setoran tidak cocok, ada warung yang belum bayar dua minggu, dan kamu tidak tahu toko mana yang benar-benar untung. "
      "<b>Titip Jual ke Warung &amp; Toko</b> dari Readyku merapikan semuanya dalam satu file Excel / Google Sheets."),
    img(1, "Titip Jual ke Warung dan Toko Readyku"),
    h3("Kerjamu tinggal tiga langkah", NAVY),
    steps(["Isi produk dan mitra sekali: HPP, harga titip, harga jual, umur simpan; warung, kantin, toko, skema setoran, kunjungi tiap berapa hari.",
           "Setiap datang ke toko, catat sisa di rak, yang ditarik, dan kiriman baru. Uang yang diterima dicatat di Setoran.",
           "Barang laku, nilai setoran, belum disetor, stok di toko, jadwal keliling, nota WA, dan laba per toko keluar sendiri."]),
    comp([("Tahu berapa yang laku", "Hitung manual stok lama dikurangi sisa", "Laku = stok sebelum − sisa, otomatis per produk"),
          ("Setoran warung", "Ingat-ingat siapa yang belum bayar", "Belum disetor per mitra selalu terlihat, boleh bayar sebagian"),
          ("Barang basi", "Dibuang begitu saja, ruginya tidak tercatat", "Basi dicatat, rugi HPP dan tingkat laku per toko kelihatan"),
          ("Jadwal keliling", "Datang kalau ingat", "Daftar mitra urut paling mendesak, maju sendiri kalau ada kue cepat basi"),
          ("Toko yang untung", "Kira-kira dari ramainya", "Laba per toko setelah HPP, basi, dan biaya")]),
    img(2, "Barang laku dan nilai setoran otomatis dari catatan kunjungan"),
    h3("Cukup catat sisa di rak"),
    p("Satu baris per produk tiap kunjungan: sisa di rak, tarik basi atau rusak, tarik bagus, kirim baru. Stok sebelum diambil dari kunjungan sebelumnya, "
      "jadi laku, harga setor, nilai setoran, dan stok sekarang terhitung sendiri. Contoh: donat stok sebelum 13, sisa 1, berarti laku 12 × Rp2.500 = Rp30.000."),
    p("Dua skema setoran bisa dicampur: <b>harga titip</b> tetap per pcs, atau <b>komisi %</b> dari harga jual (toko oleh-oleh, kafe, minimarket). "
      "Ada toko yang minta harga khusus? Isi di Harga Khusus untuk mitra dan produk itu saja."),
    img(3, "Jadwal keliling urut dari yang paling mendesak"),
    h3("Jadwal keliling sebelum kue basi"),
    p("Jadwal Keliling mengurutkan mitra: lewat jadwal, hari ini, besok, lalu tanggal berikutnya. Kunjungan berikutnya mengikuti jadwal rutin, "
      "tapi maju sendiri bila di toko masih ada produk yang umur simpannya lebih pendek. Tombol Kirim WA membuka WhatsApp mitra dengan pesan siap kirim, "
      "termasuk jumlah yang belum disetor."),
    img(4, "Nota kunjungan dan pesan WhatsApp"),
    h3("Nota + pesan WhatsApp"),
    p("Pilih mitra, nota kunjungan terakhir langsung jadi: laku per produk, subtotal, yang ditarik dan dikirim, belum disetor sebelumnya, dibayar hari ini, dan sisanya. "
      "Cetak A4, simpan PDF, atau salin teks WhatsApp di bawahnya. Tidak ada lagi selisih paham soal setoran."),
    img(5, "Laku, basi, tingkat laku, dan laba per toko"),
    h3("Ramai belum tentu untung"),
    p("Kartu Mitra dan Laporan Tahunan menunjukkan laku, basi, tingkat laku, nilai setoran, uang diterima, dan laba tiap toko. "
      "Di file contoh, Warung Pak Darmo laku 2.732 pcs setahun (terbanyak ketiga), tapi 1.425 pcs basi, sehingga labanya hanya Rp637.600: paling tipis dibanding nilai setorannya. "
      "Dashboard per bulan merangkum laku, setoran, uang diterima, belum disetor, stok di toko, basi, laba bersih, dan tingkat laku."),
    h3("Cocok untuk", NAVY),
    ticks(["Pembuat kue, roti, donat, gorengan, dan jajanan pasar yang dititip ke warung dan kantin",
           "Produsen keripik, kacang, sambal, frozen food, atau minuman kemasan yang dititip ke toko oleh-oleh, koperasi, kafe, dan minimarket lokal",
           "Pengrajin dan reseller yang menitipkan barang ke beberapa toko",
           "Titip di 3 sampai 60 tempat, 1 sampai 30 produk"]),
    h3("Supaya tidak salah harapan", AMBER),
    p("• Ini file Excel / Google Sheets untuk pihak yang menitipkan barang, bukan aplikasi kasir toko. Toko mitra tidak perlu memakai apa-apa.<br>"
      "• Pesan WhatsApp dibuka lewat tombol dan dikirim sendiri, bukan pengingat otomatis terjadwal.<br>"
      "• Satu file menampung 60 mitra, 30 produk, dan 8.000 baris kunjungan (sekitar setahun untuk 7 toko × 3 produk tiap 2 hari). Penuh? Lanjut di file kosong baru."),
    h3("Yang kamu terima", NAVY),
    terima([("File", "4 file: Contoh ID, Kosong ID, Sample EN, Blank EN"),
            ("Panduan", f'PDF Mulai di Sini, panduan bergambar 11 halaman (ID &amp; EN), video tutorial, dan <a href="{GUIDE}">panduan online</a>'),
            ("Kapasitas", "60 mitra, 30 produk, 300 harga khusus, 8.000 kunjungan, 2.000 setoran, 1.000 biaya"),
            ("Kompatibel", "Excel 2016 ke atas (Windows &amp; Mac), Excel untuk web, Google Sheets. Tanpa makro, dua bahasa ID / EN")]),
    h3("Lebih hemat dengan All-Access", NAVY),
    p(f"Template ini juga masuk <b>All-Access Edisi 2027</b> (Rp149.000): semua template Readyku ditambah template baru yang rilis sampai 31 Desember 2027, "
      f"termasuk Kalkulator HPP untuk menghitung modal per pcs. "
      f'Lihat semua template di <a href="{LANDING}">readykuid.lynk.id</a>.'),
    h3("Pertanyaan umum", NAVY),
    faq([("Saya tidak jago Excel. Bisa memakainya?", "Bisa. Kamu hanya mengisi sel putih dan memilih mitra serta produk dari daftar. Semua rumus sudah jadi dan terkunci, ada file contoh, panduan bergambar, dan video tutorial."),
         ("Bisa dipakai di Google Sheets dan HP?", "Bisa. Unggah file ke Google Drive, buka dengan Google Spreadsheet, lalu simpan sebagai Google Spreadsheet. Di HP, catat kunjungan lewat aplikasi Google Sheets langsung di toko."),
         ("Warung bayarnya nanti, atau sebulan sekali. Bisa?", "Bisa. Setoran dicatat saat uangnya diterima, boleh sebagian. Sampai lunas, angka belum disetor terus terlihat di Mitra, Jadwal, Kartu Mitra, dan Dashboard."),
         ("Toko oleh-oleh saya pakai komisi, warung pakai harga titip. Bisa dicampur?", "Bisa. Skema dipilih per mitra: Harga titip atau Komisi %. Harga khusus per mitra dan produk juga bisa."),
         ("Sudah ada barang di toko saat mulai memakai template?", "Catat jumlah yang sekarang ada di rak sebagai kiriman pertama di toko itu. Kunjungan berikutnya dihitung dari situ."),
         ("Laba dihitung bagaimana?", "Nilai setoran barang laku dikurangi HPP barang laku, HPP barang basi atau rusak, dan biaya lain seperti bensin, parkir, plastik, atau rak display."),
         ("Apakah ada biaya bulanan?", "Tidak. Sekali beli, filenya milikmu. Lisensi untuk 1 usaha.")]),
    h3("Siap keliling tanpa buku catatan?", NAVY),
    p("Klik beli, unduh filenya, lalu buka file Contoh untuk melihat semuanya bekerja. Setelah itu isi produk dan mitramu di file Kosong."),
    p("<i>Lisensi untuk 1 usaha. Boleh dipakai dan diubah untuk usaha sendiri, tidak untuk dijual ulang atau dibagikan.</i>"),
]
out = "".join(parts)
assert "\n" not in out and "**" not in out
assert not any(ord(ch) >= 0x1F000 for ch in out)
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist", "3_Deskripsi_Lynk"); os.makedirs(root, exist_ok=True)
open(os.path.join(root, "Deskripsi_Lynk_Titip-Jual.html"), "w").write(out)
print(len(out), "karakter")
