"""Deskripsi Lynk (code view, satu baris) untuk #15 Kelola Kos & Kontrakan."""
import html, os
e = html.escape
TOSKA, NAVY, AMBER, MERAH = "#0E7C6E", "#12263A", "#C77700", "#C2412D"
LANDING = "https://readykuid.lynk.id"
GUIDE = "https://readyku.github.io/kasir/kos/"
IMG = "https://readyku.github.io/kasir/listing/kos/"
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
    h2("Tanggal muda, kamu masih nagih penghuni kos satu-satu?"),
    p("Tiap penghuni masuk di tanggal berbeda, ada yang bayar nyicil, ada yang telat terus, dan listrik kamar AC harus dihitung dari meteran. "
      "Catatannya tersebar di buku, chat transfer, dan ingatan. Ujungnya kamu tidak yakin siapa yang sebenarnya belum bayar, dan berapa untung kos bulan ini. "
      "<b>Kelola Kos &amp; Kontrakan</b> dari Readyku merapikan semuanya dalam satu file Excel / Google Sheets."),
    img(1, "Kelola Kos dan Kontrakan Readyku"),
    h3("Kerjamu tinggal tiga langkah", NAVY),
    steps(["Isi kamar dan penghuni sekali: harga sewa, jenis listrik, tanggal masuk, siklus bayar, deposit, No. WA.",
           "Setiap ada uang masuk, catat di Pembayaran (boleh nyicil). Akhir bulan, isi angka meteran listrik.",
           "Buka Tagihan Bulan Ini: status setiap penghuni, denda, dan tombol WA tagih sudah siap. Kirim kuitansi, pantau Dashboard."]),
    comp([("Tahu siapa yang belum bayar", "Cocokkan buku dengan chat transfer satu per satu", "Status per penghuni: LUNAS, jatuh tempo, telat, nunggak"),
          ("Jatuh tempo beda-beda", "Diingat-ingat, sering kelewat", "Jatuh tempo otomatis ikut tanggal masuk, atau tanggal tetap + prorata"),
          ("Penghuni bayar nyicil", "Sisa dicatat di kertas, gampang selisih", "Setiap bayar menutup tagihan terlama, sisanya terbawa"),
          ("Listrik meteran", "Kalkulator tiap akhir bulan", "Angka meter dicatat, kWh × tarif masuk tagihan bulan berikutnya"),
          ("Untung kos", "Tidak pernah benar-benar dihitung", "Uang masuk, pengeluaran, laba bersih per bulan dan per kamar")]),
    img(2, "Status bayar setiap penghuni bulan ini"),
    h3("Siapa yang belum bayar, langsung kelihatan"),
    p("Pilih bulan, semua penghuni tampil per kamar dengan status LUNAS, Jatuh tempo 18 Des, Telat 5 hari, atau Nunggak 2 tagihan. "
      "Tombol WA tagih membuka WhatsApp penghuni dengan pesan berisi sisa tagihan dan jatuh temponya. Tunggakan hari ini juga muncul di Dashboard."),
    img(3, "Denda telat otomatis dan bayar nyicil"),
    h3("Denda telat otomatis, bayar nyicil tetap rapi"),
    p("Atur toleransi hari dan nominal denda sekali di Pengaturan. Tagihan yang belum lunas setelah lewat toleransi otomatis kena denda, sekali per tagihan. "
      "Penghuni yang bayar sebagian cukup dicatat apa adanya; sisanya terbawa dan terlihat di Kartu Penghuni lengkap dengan saldo berjalan."),
    img(4, "Listrik per kWh dari angka meteran"),
    h3("Listrik per kWh dari meteran kamar"),
    p("Untuk kamar dengan meteran sendiri, catat angka meteran akhir bulan. Pemakaian dikali tarif per kWh dan masuk ke tagihan bulan berikutnya, "
      "termasuk penghuni yang masuk di tengah bulan (pakai angka meter saat masuk). Kamar dengan listrik termasuk sewa atau token tetap bisa dicampur."),
    img(5, "Kuitansi lunas dan pesan WhatsApp"),
    h3("Kuitansi + pesan WhatsApp"),
    p("Pilih penghuni dan bulan. Lembarnya berubah sendiri: TAGIHAN SEWA bila masih ada sisa, KUITANSI · LUNAS bila sudah lunas, lengkap dengan rincian sewa, listrik, "
      "tagihan lain, denda, pembayaran, dan nomor kuitansi. Cetak A4, simpan PDF, atau salin teks WhatsApp-nya."),
    img(6, "Deposit dan kamar kosong"),
    h3("Deposit dan kamar kosong terpantau"),
    p("Deposit yang kamu pegang selalu terlihat. Saat penghuni keluar, kerusakan dan tunggakan dipotong lewat cara bayar Potong deposit, "
      "lalu Deposit kembali (saran) dihitung otomatis. Kamar kosong muncul di Dashboard bersama sejak kapan kosong dan potensi sewa yang hilang per bulan."),
    img(7, "Laporan laba bersih per bulan dan per kamar"),
    h3("Untung kos kelihatan jelas"),
    p("Catat pengeluaran (listrik PLN, air, WiFi, penjaga, perbaikan, pajak). Laporan Tahunan menunjukkan tagihan, uang masuk, tunggakan, pengeluaran per kategori, "
      "laba bersih, margin, dan okupansi per bulan, plus hasil bersih per kamar."),
    h3("Cocok untuk", NAVY),
    ticks(["Pemilik kos putra, putri, atau campur (bulanan)", "Kontrakan, rumah petak, dan paviliun yang bayar 3, 6, atau 12 bulan sekali",
           "Ruko atau kios kecil yang disewakan", "Pengelola 5 sampai 60 unit di satu atau beberapa lokasi"]),
    h3("Supaya tidak salah harapan", AMBER),
    p("• Ini file Excel / Google Sheets, bukan aplikasi: penghuni tidak bisa login atau membayar lewat file ini. Uang tetap kamu terima lewat transfer, QRIS, atau tunai, lalu kamu catat.<br>"
      "• Pesan WhatsApp dibuka lewat tombol dan dikirim sendiri, bukan pengingat otomatis terjadwal.<br>"
      "• Satu file untuk 60 kamar, 80 penghuni, dan 36 bulan pencatatan. Lebih dari itu, pakai file kosong kedua."),
    h3("Yang kamu terima", NAVY),
    terima([("File", "4 file: Contoh ID, Kosong ID, Sample EN, Blank EN"),
            ("Panduan", f'PDF Mulai di Sini, panduan bergambar 11 halaman (ID &amp; EN), video tutorial, dan <a href="{GUIDE}">panduan online</a>'),
            ("Kapasitas", "60 kamar, 80 penghuni, 36 bulan, 2.000 pembayaran, 500 tagihan lain, 1.000 pengeluaran"),
            ("Kompatibel", "Excel 2016 ke atas (Windows &amp; Mac), Excel untuk web, Google Sheets. Tanpa makro, dua bahasa ID / EN")]),
    h3("Lebih hemat dengan All-Access", NAVY),
    p(f"Template ini juga masuk <b>All-Access Edisi 2027</b> (Rp149.000): semua template Readyku ditambah template baru yang rilis sampai 31 Desember 2027. "
      f'Lihat semua template di <a href="{LANDING}">readykuid.lynk.id</a>.'),
    h3("Pertanyaan umum", NAVY),
    faq([("Saya tidak jago Excel. Bisa memakainya?", "Bisa. Kamu hanya mengisi sel putih dan memilih dari daftar. Semua rumus sudah jadi dan terkunci, ada file contoh, panduan bergambar, dan video tutorial."),
         ("Bisa dipakai di Google Sheets?", "Bisa. Unggah file ke Google Drive, buka dengan Google Spreadsheet, lalu simpan sebagai Google Spreadsheet. Tidak ada makro, jadi semua hitungan tetap jalan."),
         ("Penghuni saya bayarnya di tanggal masuk masing-masing. Bisa?", "Bisa, itu pengaturan bawaannya. Kalau kamu ingin semua bayar di tanggal yang sama, pilih Tanggal tetap; bulan pertama dihitung prorata."),
         ("Kontrakan saya dibayar setahun sekali. Bisa dicampur dengan kos bulanan?", "Bisa. Siklus bayar dipilih per penghuni: Bulanan, 3 Bulan, 6 Bulan, atau Tahunan, dan tanggal tagihan berikutnya terlihat."),
         ("Kalau harga sewa naik?", "Isi harga baru dan tanggal mulainya di sheet Kamar. Tagihan sebelum tanggal itu tetap memakai harga lama."),
         ("Sudah punya catatan tunggakan di buku lama. Bagaimana memasukkannya?", "Catat di Tagihan Lain dengan jenis Saldo awal (buku lama). Tunggakan itu ikut ditagih dan bisa dicicil."),
         ("Apakah ada biaya bulanan?", "Tidak. Sekali beli, filenya milikmu. Lisensi untuk 1 usaha.")]),
    h3("Siap nagih kos tanpa buka buku catatan?", NAVY),
    p("Klik beli, unduh filenya, lalu buka file Contoh untuk melihat semuanya bekerja. Setelah itu isi kamar dan penghunimu di file Kosong."),
    p("<i>Lisensi untuk 1 usaha. Boleh dipakai dan diubah untuk usaha sendiri, tidak untuk dijual ulang atau dibagikan.</i>"),
]
out = "".join(parts)
assert "\n" not in out and "**" not in out
assert not any(ord(ch) >= 0x1F000 for ch in out)
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist", "3_Deskripsi_Lynk"); os.makedirs(root, exist_ok=True)
open(os.path.join(root, "Deskripsi_Lynk_Kelola-Kos-Kontrakan.html"), "w").write(out)
print(len(out), "karakter")
