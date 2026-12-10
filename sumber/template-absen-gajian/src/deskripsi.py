"""Deskripsi Lynk (code view, satu baris) untuk #14 Absen & Gajian Karyawan UMKM."""
import html, os, re
e = html.escape
TOSKA, NAVY, AMBER, MERAH = "#0E7C6E", "#12263A", "#C77700", "#C2412D"
LANDING = "https://readykuid.lynk.id"
IMG = "https://readyku.github.io/kasir/listing/gajian/"
def h2(t, c=TOSKA): return f'<h2><font color="{c}">{e(t)}</font></h2>'
def h3(t, c=TOSKA): return f'<h3><font color="{c}">{e(t)}</font></h3>'
def p(t): return f"<p>{t}</p>"
def img(n, alt): return f'<p><img src="{IMG}ID_{n:02d}.jpg" alt="{e(alt)}"></p>'
BR = "<br>"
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
    h2("Gajian Sabtu, tapi absen dan kasbon karyawan masih di buku tulis?"),
    p("Tiap hari gajian kamu buka buku absen, hitung hari masuk satu per satu, tambah uang makan dan lembur, lalu ingat-ingat siapa yang masih punya kasbon. "
      "Sudah malam, amplop belum pas, dan besoknya ada karyawan yang bertanya kenapa gajinya segitu. "
      "<b>Absen &amp; Gajian Karyawan UMKM</b> dari Readyku mengerjakan semua hitungan itu dalam satu file Excel / Google Sheets."),
    img(1, "Absen dan Gajian Karyawan UMKM Readyku"),
    h3("Kerjamu tinggal tiga langkah", NAVY),
    steps(["Isi daftar karyawan sekali: skema upah (harian, tetap, borongan), upah, uang makan, lembur, No. WA.",
           "Setiap hari pilih kode absen (H, T, ½, I, S, C, A, L). Catat lembur, kasbon, atau bonus kalau ada.",
           "Hari gajian buka sheet Gajian dan pilih periode. Gaji, potongan kasbon, pecahan uang, dan slip WA keluar sendiri."]),
    comp([("Hitung gaji 8 karyawan", "Buku absen + kalkulator, 1 sampai 2 jam, rawan salah", "Pilih periode, semua angka keluar sendiri"),
          ("Kasbon karyawan", "Dicatat di kertas, sering lupa dipotong atau jadi ribut", "Dicicil otomatis tiap gajian sampai LUNAS, sisanya kelihatan"),
          ("Telat, izin, bolos", "Dihitung ulang tiap minggu", "Potongan keluar dari kode absen"),
          ("Uang untuk amplop", "Bolak-balik tukar uang karena kurang pas", "Tabel pecahan: berapa lembar 100rb, 50rb, 20rb yang perlu diambil"),
          ("Kabari karyawan", "Tidak ada slip, karyawan bertanya-tanya", "Slip gaji + pesan WhatsApp siap kirim")]),
    img(2, "Gajian semua karyawan keluar sendiri"),
    h3("Gajian semua karyawan, sekali pilih periode"),
    p("Upah pokok, uang makan per hadir, lembur, tunjangan, bonus, potongan telat dan alpa, potongan lain, cicilan kasbon, sampai jumlah DIBAYAR yang sudah dibulatkan. "
      "Kartu di atas langsung menunjukkan total yang harus disiapkan: berapa tunai untuk amplop dan berapa lewat transfer atau e-wallet."),
    img(3, "Kasbon dicicil otomatis sampai lunas"),
    h3("Kasbon dicicil otomatis sampai lunas"),
    p("Catat kasbon dan cicilannya, misalnya Rp500.000 dicicil Rp100.000 per gajian. Setiap gajian terpotong sendiri, tidak pernah melebihi gaji, dan sisanya terbawa. "
      "Kalau karyawan membayar tunai, cukup catat Bayar kasbon. Daftar sisa kasbon semua karyawan selalu terlihat."),
    img(4, "Tabel pecahan uang tunai untuk amplop"),
    h3("Uang amplop pas, tanpa kurang receh"),
    p("Untuk karyawan yang dibayar tunai, template menghitung berapa lembar setiap pecahan yang perlu diambil dari bank supaya semua amplop pas."),
    img(5, "Slip gaji dan pesan WhatsApp"),
    h3("Slip gaji + pesan WhatsApp"),
    p("Slip berisi rekap kehadiran, rincian pendapatan dengan hitungannya (misalnya 6 hari × 110.000), potongan, dan riwayat kasbon. "
      "Teks WhatsApp siap disalin, dan tombol Kirim WA membuka chat karyawan dengan ringkasan gajinya. Ada juga Daftar Tanda Terima untuk ditandatangani."),
    img(6, "Absen harian tinggal pilih kode"),
    h3("Absen tinggal pilih kode, aturannya bisa kamu ubah"),
    p("Satu baris satu tanggal, satu kolom satu karyawan. Setiap kode punya aturan sendiri: dibayar penuh, setengah, atau tidak; dapat uang makan atau tidak; potongan per kejadian. "
      "Karyawan harian, tetap (mingguan/bulanan), dan borongan per pcs bisa dicampur dalam satu file."),
    img(7, "THR Lebaran 2027 dihitung otomatis"),
    h3("THR Lebaran 2027 dihitung otomatis"),
    p("Masa kerja 12 bulan atau lebih dapat 1 bulan upah, kurang dari itu proporsional. Untuk karyawan harian dan borongan, upah 1 bulan diambil dari rata-rata upah per bulan. "
      "Rumusnya mengikuti Permenaker No. 6 Tahun 2016. Lebaran 2027 jatuh 10 Maret, THR paling lambat 3 Maret 2027."),
    h3("Cocok untuk", NAVY),
    ticks(["Warung makan, kedai kopi, katering, toko kue", "Toko, minimarket, laundry, bengkel, cuci motor", "Konveksi dan usaha produksi dengan upah borongan",
           "Usaha dengan 2 sampai 30 karyawan yang gajian harian, mingguan, 2 mingguan, atau bulanan"]),
    h3("Supaya tidak salah harapan", AMBER),
    p("• Template ini tidak menghitung PPh 21 dan BPJS. Untuk perusahaan yang memotong pajak dan BPJS, pakai template Payroll & Slip Gaji Readyku.<br>"
      "• Absen diisi manual di file (bukan mesin sidik jari atau absen GPS).<br>"
      "• Satu file untuk maksimal 30 karyawan dan sekitar 1 tahun pencatatan. Tahun berikutnya pakai file kosong baru."),
    h3("Yang kamu terima", NAVY),
    terima([("File", "4 file: Contoh ID, Kosong ID, Sample EN, Blank EN"),
            ("Panduan", "PDF Mulai di Sini, panduan bergambar 11 halaman (ID & EN), video tutorial"),
            ("Kapasitas", "30 karyawan, 371 hari absen, 500 catatan kasbon & bonus, siklus mingguan / 2 mingguan / bulanan"),
            ("Kompatibel", "Excel 2016 ke atas (Windows & Mac), Excel Online, Google Sheets. Tanpa makro, dua bahasa ID / EN")]),
    h3("Lebih hemat dengan All-Access", NAVY),
    p(f"Template ini juga masuk <b>All-Access Edisi 2027</b> (Rp149.000): semua template Readyku ditambah template baru yang rilis sampai 31 Desember 2027. "
      f'Lihat semua template di <a href="{LANDING}">readykuid.lynk.id</a>.'),
    h3("Pertanyaan umum", NAVY),
    faq([("Saya tidak jago Excel. Bisa memakainya?", "Bisa. Kamu hanya mengisi sel putih dan memilih dari daftar. Semua rumus sudah jadi dan terkunci, ada file contoh, panduan bergambar, dan video tutorial."),
         ("Bisa dipakai di Google Sheets?", "Bisa. Unggah file ke Google Drive lalu buka dengan Google Spreadsheet. Tidak ada makro, jadi semua fitur tetap jalan."),
         ("Bisa diisi dari HP?", "Bisa, lewat aplikasi Google Sheets atau Excel di HP untuk mengisi absen harian. Untuk hari gajian dan cetak lebih nyaman di laptop."),
         ("Karyawan saya ada yang harian, bulanan, dan borongan. Bisa dicampur?", "Bisa. Skema upah dipilih per karyawan: Harian (per hari), Tetap (per periode gajian), atau Borongan (per pcs)."),
         ("Kalau karyawan kasbon lagi sebelum lunas?", "Catat saja kasbon barunya. Sisa lama dan kasbon baru digabung, lalu dipotong dengan cicilan terbaru sampai lunas."),
         ("Kalau upah karyawan naik?", "Isi upah baru dan tanggal berlakunya. Gajian sebelum tanggal itu tetap memakai upah lama."),
         ("Apakah ada biaya bulanan?", "Tidak. Sekali beli, filenya milikmu. Lisensi untuk 1 usaha.")]),
    h3("Siap gajian tanpa lembur hitung-hitungan?", NAVY),
    p("Klik beli, unduh filenya, lalu buka file Contoh untuk melihat semuanya bekerja. Setelah itu isi daftar karyawanmu di file Kosong."),
    p("<i>Lisensi untuk 1 usaha. Boleh dipakai dan diubah untuk usaha sendiri, tidak untuk dijual ulang atau dibagikan.</i>"),
]
out = "".join(parts)
assert "\n" not in out and "**" not in out
assert not any(ord(ch) >= 0x1F000 for ch in out)
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dist", "3_Deskripsi_Lynk"); os.makedirs(root, exist_ok=True)
open(os.path.join(root, "Deskripsi_Lynk_Absen-Gajian-Karyawan.html"), "w").write(out)
print(len(out), "karakter")
