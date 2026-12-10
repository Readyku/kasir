"""Panduan PDF (ID/EN) + Mulai di Sini PDF (ID/EN) dari HTML lewat Chrome."""
import os, sys, base64, io
from PIL import Image
import qrcode
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(ROOT, "assets"); OUT = os.path.join(ROOT, "dist", "docs"); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(ROOT, "tmp", "docs"); os.makedirs(TMP, exist_ok=True)
LINKS = dict(yt=os.environ.get("TUTORIAL_URL", "https://readyku.github.io/kasir/gajian/"), lynk="https://readykuid.lynk.id",
             mail="readyku.id@gmail.com", ig="https://instagram.com/readyku.id")

def img(pfx, n, box=None, w=1800):
    im = Image.open(os.path.join(A, "trim", f"{pfx}-{n:02d}.png")).convert("RGB")
    if box:
        W, H = im.size; im = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    if im.width > w: im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    p = os.path.join(TMP, f"{pfx}-{n:02d}-{abs(hash(box)) % 99999}.jpg"); im.save(p, quality=88)
    return "file://" + p

def qr(url, name):
    q = qrcode.QRCode(border=1, box_size=12); q.add_data(url); q.make(fit=True)
    p = os.path.join(TMP, name + ".png"); q.make_image(fill_color="#12263A", back_color="white").save(p); return "file://" + p

CSS = f"""
@font-face{{font-family:PJ;src:url(file://{A}/PJS-800.ttf);font-weight:800}}
@font-face{{font-family:PJ;src:url(file://{A}/PJS-700.ttf);font-weight:700}}
@font-face{{font-family:PJ;src:url(file://{A}/PJS-500.ttf);font-weight:500}}
@font-face{{font-family:PJ;src:url(file://{A}/PJS-400.ttf);font-weight:400}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:PJ,sans-serif;color:#1F2933;font-size:10.5pt;line-height:1.5}}
.pg{{width:210mm;height:297mm;padding:16mm 15mm 14mm;position:relative;page-break-after:always;overflow:hidden}}
.pg:last-child{{page-break-after:auto}}
.hd{{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #283593;padding-bottom:6px;margin-bottom:12px;font-size:8.5pt;color:#5F6478}}
.hd img{{height:20px}}
.ft{{position:absolute;bottom:8mm;left:15mm;right:15mm;font-size:7.5pt;color:#8a90a6;display:flex;justify-content:space-between}}
h1{{font-size:24pt;font-weight:800;color:#283593;line-height:1.15;margin-bottom:6px}}
h2{{font-size:16pt;font-weight:800;color:#283593;margin:4px 0 8px}}
h3{{font-size:11.5pt;font-weight:800;color:#E8862A;margin:10px 0 4px}}
p{{margin:0 0 6px}}
ul,ol{{margin:2px 0 8px 18px}} li{{margin:2px 0}}
.shot{{width:100%;border:1px solid #D9DCEA;border-radius:6px;box-shadow:0 4px 14px rgba(18,38,58,.10);margin:6px 0 8px}}
.note{{background:#EEF0FA;border-left:4px solid #283593;padding:8px 10px;border-radius:4px;font-size:9.5pt;margin:6px 0}}
.warn{{background:#FFF3E6;border-left:4px solid #E8862A;padding:8px 10px;border-radius:4px;font-size:9.5pt;margin:6px 0}}
table.t{{border-collapse:collapse;width:100%;font-size:9pt;margin:4px 0 8px}}
table.t th{{background:#283593;color:#fff;text-align:left;padding:4px 6px}} table.t td{{border-bottom:1px solid #E4E8F8;padding:4px 6px;vertical-align:top}}
.k{{display:inline-block;min-width:22px;text-align:center;font-weight:800;border-radius:4px;padding:0 4px}}
.cover{{background:linear-gradient(160deg,#283593 0%,#1b2466 70%);color:#fff;padding:22mm 18mm}}
.cover h1{{color:#fff;font-size:34pt}} .cover .sub{{font-size:13pt;color:#D6DAF5;margin:8px 0 14px;max-width:150mm}}
.pills span{{display:inline-block;background:#F5A524;color:#12263A;font-weight:800;border-radius:20px;padding:3px 12px;margin:0 6px 6px 0;font-size:10pt}}
.cover .shot{{border:3px solid #fff;margin-top:14px}}
.steps{{counter-reset:s}} .steps li{{list-style:none;position:relative;padding-left:34px;margin:8px 0}}
.steps li:before{{counter-increment:s;content:counter(s);position:absolute;left:0;top:0;width:24px;height:24px;border-radius:7px;background:#F5A524;color:#12263A;font-weight:800;text-align:center;line-height:24px}}
.two{{display:flex;gap:12px}} .two>div{{flex:1}}
.qr{{display:flex;gap:16px;align-items:center;background:#F6F7FC;border:1px solid #D9DCEA;border-radius:10px;padding:10px 12px;margin:8px 0}}
.qr img{{width:30mm;height:30mm}} .qr b{{font-size:11pt;color:#283593}} .qr a{{color:#0E7C6E;font-weight:700;text-decoration:none;word-break:break-all}}
"""

T = {
"ID": dict(
    file="Panduan_Absen-Gajian-Karyawan_ID.pdf", start="Mulai_di_Sini_Absen-Gajian-Karyawan_ID.pdf", px="c",
    title="Absen & Gajian Karyawan UMKM", hd="Panduan Pemakaian · v1.0",
    sub="Absen harian, lembur, kasbon dicicil otomatis, gajian harian/mingguan/bulanan/borongan, slip + pesan WhatsApp, tanda terima, dan THR Lebaran dalam satu file.",
    pills=["Excel 2016+", "Google Sheets", "Excel Online & Mac", "Tanpa makro", "ID / EN"],
    pages=[
     ("Isi paket & cara mulai", """
<h3>Isi paket</h3><table class="t"><tr><th>File</th><th>Untuk apa</th></tr>
<tr><td>Readyku_Absen-Gajian-Karyawan_Contoh_ID.xlsx</td><td>Berisi data contoh Warung Makan Bu Sri. Buka dulu untuk melihat semua fitur bekerja.</td></tr>
<tr><td>Readyku_Absen-Gajian-Karyawan_Kosong_ID.xlsx</td><td>File kosong untuk usahamu sendiri.</td></tr>
<tr><td>…_Sample_EN.xlsx / …_Blank_EN.xlsx</td><td>Versi bahasa Inggris (semua label juga bisa diganti ID/EN dari Home).</td></tr>
<tr><td>Panduan PDF + video tutorial</td><td>Panduan ini dan video cara pakai.</td></tr></table>
<h3>Bisa dibuka di</h3><p>Microsoft Excel 2016 ke atas (Windows & Mac), Excel Online, dan Google Sheets. Tidak ada makro, jadi tidak muncul peringatan keamanan.</p>
<p><b>Google Sheets:</b> unggah file ke Google Drive, klik kanan › Buka dengan › Google Spreadsheet, lalu File › Simpan sebagai Google Spreadsheet.</p>
<h3>Mulai dalam 4 langkah</h3><ol class="steps">
<li><b>Pengaturan:</b> pilih siklus gajian (Mingguan, 2 Mingguan, Bulanan) dan tanggal mulai pencatatan. Cek kode absen dan potongan telat.</li>
<li><b>Karyawan:</b> isi nama, skema upah (Harian, Tetap, Borongan), upah, uang makan, lembur per jam, No. WA, dan cara bayar.</li>
<li><b>Setiap hari:</b> isi kode di Absen, jam lembur atau pcs borongan di Lembur, dan catat kasbon/bonus di Kasbon & Bonus.</li>
<li><b>Hari gajian:</b> buka Gajian, pilih periode. Semua gaji, potongan kasbon, dan pecahan uang tunai keluar sendiri. Kirim slip lewat WA, cetak Tanda Terima.</li></ol>
<div class="note"><b>Warna sel:</b> putih = isi sendiri, abu-abu = otomatis (rumus terkunci tanpa password). Kolom <b>Cek</b> memberi tanda ✓ atau ⚠ dengan penjelasan.</div>
{IMG1}"""),
     ("Pengaturan", """
<p>Diisi sekali di awal. Yang paling penting:</p><ul>
<li><b>Siklus gajian</b> – Mingguan (tiap 7 hari), 2 Mingguan (14 hari), atau Bulanan.</li>
<li><b>Tanggal mulai pencatatan</b> – hari pertama periode ke-1. Contoh gajian tiap Sabtu: pilih hari Minggu. File mencatat 371 hari (± 1 tahun); tahun berikutnya pakai file Kosong baru. Untuk bulanan pilih tanggal 1–28.</li>
<li><b>Hari kerja per periode</b> – dipakai untuk karyawan Tetap: potongan 1 hari tidak masuk = gaji per periode ÷ angka ini (mingguan 6, bulanan 26).</li>
<li><b>Pembulatan</b> – gaji dibayar dibulatkan ke 0/100/500/1.000 agar mudah dibayar tunai.</li>
<li><b>Tanggal Lebaran</b> – untuk sheet THR. Idulfitri 1448 H = 10 Maret 2027.</li></ul>
{IMG}
<h3>Kode absen bisa kamu atur</h3><p>Setiap kode punya aturan: <b>faktor upah</b> (1 dibayar penuh, 0,5 setengah, 0 tidak dibayar), <b>hari kerja?</b> (Tidak = libur, karyawan Tetap tidak dipotong), <b>dapat uang makan?</b>, <b>potongan per kejadian</b> (misalnya telat Rp10.000), dan <b>dihitung hadir?</b>. Kode bisa diubah atau ditambah di baris kosong.</p>
<table class="t"><tr><th>Kode</th><th>Arti bawaan</th><th>Upah</th><th>Uang makan</th></tr>
<tr><td><span class="k" style="background:#DDF3E8">H</span></td><td>Hadir</td><td>Penuh</td><td>Ya</td></tr>
<tr><td><span class="k" style="background:#FFF1D6">T</span></td><td>Telat (potong Rp10.000)</td><td>Penuh</td><td>Ya</td></tr>
<tr><td><span class="k" style="background:#FFF7CC">½</span></td><td>Setengah hari</td><td>Setengah</td><td>Ya</td></tr>
<tr><td><span class="k" style="background:#E3EEFF">I / S / C</span></td><td>Izin tidak dibayar / Sakit dibayar / Cuti dibayar</td><td>0 / Penuh / Penuh</td><td>Tidak</td></tr>
<tr><td><span class="k" style="background:#FDE2E1">A</span></td><td>Alpa (bolos)</td><td>0</td><td>Tidak</td></tr>
<tr><td><span class="k" style="background:#ECEDF2">L</span></td><td>Libur / jadwal off</td><td>0 (bukan hari kerja)</td><td>Tidak</td></tr></table>"""),
     ("Karyawan", """
<p>Satu baris satu karyawan, maksimal 30. <b>Urutan baris = urutan kolom di Absen dan Lembur</b>, jadi jangan menghapus atau memindah baris. Karyawan yang berhenti cukup diberi status <b>Keluar</b> dan tanggal keluarnya.</p>
{IMG}
<table class="t"><tr><th>Skema upah</th><th>Cara hitung</th><th>Contoh</th></tr>
<tr><td><b>Harian</b></td><td>Upah per hari × hari dibayar (sesuai faktor kode absen)</td><td>Dina: 6 hari × Rp110.000 = Rp660.000</td></tr>
<tr><td><b>Tetap</b></td><td>Gaji tetap per periode gajian, dipotong bila izin/alpa. Karyawan masuk/keluar di tengah periode dihitung proporsional.</td><td>Sari: Rp850.000 per minggu</td></tr>
<tr><td><b>Borongan</b></td><td>Upah per pcs × jumlah pcs (diisi di sheet Lembur)</td><td>Darto: 85 antar × Rp8.000 = Rp680.000</td></tr></table>
<ul><li><b>Uang makan per hadir</b> dibayar untuk kode yang berhak uang makan.</li>
<li><b>Tunjangan tetap per gajian</b> dibayar tiap periode (proporsional bila masuk/keluar di tengah periode).</li>
<li><b>Naik upah:</b> isi Upah baru dan tanggal berlaku. Periode sebelum tanggal itu tetap memakai upah lama, jadi rekap lama tidak berubah.</li>
<li><b>No. WA</b> boleh ditulis 0812…, +62… atau memakai tanda strip; tombol Kirim WA merapikannya sendiri.</li></ul>"""),
     ("Absen harian & lembur", """
<p>Satu baris satu tanggal, satu kolom satu karyawan. Klik sel lalu pilih kode dari daftar. Baris kuning = hari ini, tanggal merah = Minggu. Kolom paling kanan menghitung jumlah yang hadir hari itu.</p>
{IMG}
<div class="note"><b>Tips cepat:</b> isi satu sel, lalu salin (Ctrl+C) dan tempel ke sel lain untuk banyak karyawan sekaligus. Untuk lompat ke tanggal tertentu tekan Ctrl+F lalu ketik tanggalnya.</div>
<h3>Lembur & borongan</h3><p>Sheet Lembur berbentuk sama. Isi <b>jam lembur</b> (boleh desimal, mis. 1,5). Kolom berlabel <b>pcs</b> adalah karyawan borongan: isi jumlah hasil kerja hari itu (potong, antar, jahitan, dan sebagainya).</p>
{IMG2}
<div class="warn">Sel yang belum diisi dianggap belum tercatat: karyawan Harian tidak dibayar untuk hari itu, karyawan Tetap tidak dipotong. Sheet Gajian memberi peringatan bila masih ada hari kosong di periode yang dipilih.</div>"""),
     ("Kasbon & bonus", """
<p>Catat semua uang di luar upah di sini. Pilih <b>Jenis</b>:</p><ul>
<li><b>Kasbon</b> – karyawan meminjam. Isi <b>Cicilan per gajian</b>; kosongkan bila dipotong penuh di gajian berikutnya.</li>
<li><b>Bayar kasbon</b> – karyawan mengembalikan kasbon secara tunai (mengurangi sisa).</li>
<li><b>Bonus</b> – tambahan di gajian periode tanggal itu.</li><li><b>Potongan</b> – potongan lain (barang rusak, dan sebagainya).</li></ul>
{IMG}
<h3>Cara kasbon dipotong</h3><p>Setiap gajian, sisa kasbon dipotong sebesar cicilan kasbon terakhir yang disepakati, sampai lunas. Potongan <b>tidak pernah lebih besar dari gaji</b>; bila gaji kurang, sisanya terbawa ke gajian berikutnya. Contoh Dina: kasbon Rp500.000 tanggal 2 Des, cicilan Rp100.000 → dipotong 3 kali (P48, P49, P50), sisa Rp200.000. Kotak oranye di kanan menunjukkan sisa kasbon semua karyawan setelah gajian periode berjalan.</p>"""),
     ("Gajian", """
<p>Inilah layar hari gajian. Pilih periode di kotak kuning (kosong = periode berjalan). Semua kolom terisi otomatis: upah pokok, uang makan, lembur, tunjangan, bonus, potongan absen/telat, potongan lain, cicilan kasbon, gaji bersih, dan <b>DIBAYAR</b> (sudah dibulatkan).</p>
{IMG}
<ul><li><b>Kartu atas:</b> total dibayar, berapa yang tunai (amplop) dan transfer/e-wallet, kasbon yang dipotong, dan sisa kasbon.</li>
<li><b>Siapkan uang tunai:</b> tabel pecahan menghitung berapa lembar Rp100.000, Rp50.000, dan seterusnya yang perlu diambil dari bank agar setiap amplop pas.</li>
<li><b>Kirim WA:</b> klik untuk membuka WhatsApp karyawan dengan ringkasan gajinya (di Excel Mac tombol hanya membuka chat).</li>
<li><b>Cek:</b> ⚠ bila ada hari absen kosong, potongan lebih besar dari gaji, upah belum diisi, atau kasbon hanya terpotong sebagian.</li></ul>"""),
     ("Slip gaji & tanda terima", """
<div class="two"><div>{IMG}</div><div>
<p>Pilih periode dan nama. Slip menampilkan rekap kehadiran per kode, rincian pendapatan (dengan hitungan, mis. 6 hari × 110.000), potongan, jumlah dibayar, dan riwayat kasbon (sisa sebelum, kasbon baru, dibayar tunai, dipotong, sisa sesudah).</p>
<p>Di sebelah kanan ada <b>pesan WhatsApp</b> siap salin: blok sel I11:I24, Ctrl+C, lalu tempel di chat karyawan. Tombol hijau membuka WhatsApp dengan ringkasan singkat.</p>
<p>Slip bisa dicetak (A4 tegak) atau di-screenshot.</p>
<h3>Tanda Terima</h3><p>Daftar siap cetak untuk ditandatangani saat amplop diserahkan, mengikuti periode di sheet Gajian. Berguna kalau ada karyawan yang lupa sudah menerima gaji.</p>
</div></div>{IMG2}"""),
     ("THR Lebaran", """
<p>Sheet THR menghitung tunjangan hari raya setiap karyawan sesuai Permenaker 6/2016:</p><ul>
<li>Masa kerja <b>12 bulan atau lebih</b> = 1 bulan upah; <b>1–12 bulan</b> = masa kerja ÷ 12 × 1 bulan upah; <b>kurang dari 1 bulan</b> = belum berhak.</li>
<li><b>Upah 1 bulan:</b> karyawan Tetap = gaji + tunjangan tetap per bulan. Karyawan Harian & Borongan = rata-rata upah per bulan selama 12 bulan sebelum Lebaran (hanya bulan yang sudah lewat dan ada datanya).</li>
<li>Kalau file baru dipakai dan datanya belum cukup, isi kolom oranye <b>Upah 1 bulan (isi manual)</b>.</li></ul>
{IMG}
<div class="note">Lebaran 2027 jatuh 10 Maret 2027; THR paling lambat dibayar H-7 (3 Maret 2027). Total THR di bagian atas membantu menyiapkan dana sejak jauh hari. Untuk kasus khusus tanyakan ke Disnaker setempat.</div>"""),
     ("Dashboard & rekap", """
<p><b>Dashboard</b> merangkum satu bulan: biaya gaji, total dibayar, karyawan aktif, persentase kehadiran, jam lembur, jumlah telat dan alpa, kasbon baru, dan sisa kasbon. Grafik menunjukkan tren 12 bulan. Isi omzet bulanan di Pengaturan untuk melihat <b>biaya gaji dibanding omzet</b> (SEHAT / WASPADA / TERLALU TINGGI).</p>
{IMG}
<p><b>Rekap</b> menampilkan per karyawan per bulan: dibayar, gaji kotor, hari hadir, lembur/pcs, atau potongan kasbon (pilih di kotak kuning). Gajian dihitung di bulan tanggal akhir periodenya.</p>{IMG2}"""),
     ("Tanya jawab & lisensi", """
<h3>Bisa di Google Sheets?</h3><p>Bisa. Unggah ke Google Drive, buka dengan Google Spreadsheet, lalu simpan sebagai Google Spreadsheet. Semua rumus jalan tanpa makro.</p>
<h3>Bisa dipakai di HP?</h3><p>Bisa lewat aplikasi Google Sheets atau Excel di HP untuk mengisi absen harian. Untuk hari gajian dan cetak, lebih nyaman di laptop.</p>
<h3>Karyawan lebih dari 30?</h3><p>File ini untuk maksimal 30 karyawan. Untuk lebih banyak, pakai file kedua (misalnya per cabang atau per bagian).</p>
<h3>Ganti tahun?</h3><p>Satu file mencatat 371 hari dari tanggal mulai. Tahun berikutnya pakai file Kosong baru: salin daftar karyawan, lalu catat sisa kasbon sebagai baris Kasbon (keterangan "saldo kasbon tahun lalu").</p>
<h3>Salah isi absen atau kasbon?</h3><p>Perbaiki saja selnya. Semua gaji, kasbon, dan rekap ikut terhitung ulang.</p>
<h3>Gaji karyawan Tetap terpotong karena libur?</h3><p>Pastikan hari libur memakai kode yang <b>Hari kerja = Tidak</b> (bawaan: L).</p>
<h3>Tombol Kirim WA tidak membawa teks?</h3><p>Di Excel untuk Mac tombol hanya membuka chat. Salin teks dari sheet Slip.</p>
<h3>PPh 21 dan BPJS?</h3><p>Template ini untuk usaha kecil yang membayar harian, mingguan, atau borongan. Untuk perusahaan yang memotong PPh 21 dan BPJS, pakai template <b>Payroll & Slip Gaji</b> Readyku.</p>
<h3>Lisensi</h3><p>Lisensi untuk 1 usaha. Boleh dipakai dan diubah untuk usaha sendiri; tidak boleh dijual ulang, dibagikan, atau diunggah ulang. Pertanyaan: <b>readyku.id@gmail.com</b> · Instagram <b>@readyku.id</b> · template lain di <b>readykuid.lynk.id</b>.</p>"""),
    ],
    start_t=dict(h="Mulai di Sini", sub="Terima kasih sudah membeli Absen & Gajian Karyawan UMKM dari Readyku.",
        steps=["Buka file <b>Contoh</b> dulu untuk melihat semua fitur bekerja dengan data Warung Makan Bu Sri.",
               "Untuk usahamu, pakai file <b>Kosong</b>. Isi nama usaha di Home, lalu buka <b>Pengaturan</b>: siklus gajian dan tanggal mulai.",
               "Isi sheet <b>Karyawan</b> (nama, skema upah, upah, uang makan, No. WA).",
               "Setiap hari isi <b>Absen</b> (dan Lembur / Kasbon bila ada).",
               "Hari gajian: buka <b>Gajian</b>, siapkan uang sesuai tabel pecahan, kirim slip lewat WA, cetak Tanda Terima."],
        gs="<b>Pakai Google Sheets?</b> Unggah file ke Google Drive › klik kanan › Buka dengan › Google Spreadsheet › File › Simpan sebagai Google Spreadsheet.",
        q1="Video tutorial & panduan online", q1d="Tonton video cara pakai dan unduh panduan PDF (file video juga ada di paket ini).",
        q2="Template Readyku lainnya", q2d="Paket hemat All-Access: semua template + template baru sampai akhir 2027.",
        help="Butuh bantuan? Email <b>readyku.id@gmail.com</b> atau DM Instagram <b>@readyku.id</b>. Sertakan nomor pesanan Lynk.",
        lic="Lisensi 1 usaha · tidak untuk dijual ulang atau dibagikan."),
),
"EN": dict(
    file="Guide_Staff-Attendance-Payday_EN.pdf", start="Start_Here_Staff-Attendance-Payday_EN.pdf", px="e",
    title="Staff Attendance & Payday", hd="User Guide · v1.0",
    sub="Daily attendance, overtime, auto-instalment staff advances, daily/weekly/monthly/piece-rate pay, payslips + WhatsApp message, receipt list and holiday allowance (THR) in one file.",
    pills=["Excel 2016+", "Google Sheets", "Excel Online & Mac", "No macros", "EN / ID"],
    pages=[
     ("Package & getting started", """
<h3>What's inside</h3><table class="t"><tr><th>File</th><th>Use</th></tr>
<tr><td>…_Sample_EN.xlsx</td><td>Sample data (Bu Sri's Eatery). Open it first to see every feature working.</td></tr>
<tr><td>…_Blank_EN.xlsx</td><td>Empty file for your own business.</td></tr>
<tr><td>…_Contoh_ID.xlsx / …_Kosong_ID.xlsx</td><td>Indonesian versions (labels switch ID/EN from Home in every file).</td></tr>
<tr><td>Guide PDF + tutorial video</td><td>This guide and a how-to video.</td></tr></table>
<h3>Works in</h3><p>Microsoft Excel 2016 or later (Windows & Mac), Excel Online and Google Sheets. No macros, so no security warnings.</p>
<p><b>Google Sheets:</b> upload to Google Drive, right-click › Open with › Google Sheets, then File › Save as Google Sheets.</p>
<h3>Start in 4 steps</h3><ol class="steps">
<li><b>Settings:</b> choose the pay cycle (Weekly, Biweekly, Monthly) and the start date. Check attendance codes and the late deduction.</li>
<li><b>Staff:</b> fill in names, pay type (Daily, Fixed, Piece rate), rate, meal allowance, overtime rate, WhatsApp number and payment method.</li>
<li><b>Every day:</b> enter codes in Attendance, overtime hours or pieces in Overtime, and advances/bonuses in Advances.</li>
<li><b>Payday:</b> open Payday and choose the period. Pay, advance deductions and cash notes are calculated. Send payslips via WhatsApp and print the Receipt list.</li></ol>
<div class="note"><b>Cell colours:</b> white = your input, grey = automatic (locked formulas, no password). The <b>Check</b> columns show ✓ or ⚠ with an explanation.</div>
{IMG1}"""),
     ("Settings", """
<p>Set once at the start:</p><ul>
<li><b>Pay cycle</b> – Weekly (every 7 days), Biweekly (14 days) or Monthly.</li>
<li><b>Start date</b> – first day of period 1. Paying every Saturday? Choose a Sunday. The file covers 371 days (about a year); use a new Blank file next year. Monthly: pick day 1–28.</li>
<li><b>Working days per period</b> – for Fixed staff: one unpaid day = pay per period ÷ this number (weekly 6, monthly 26).</li>
<li><b>Rounding</b> – take-home pay rounded to 0/100/500/1,000 for easy cash pay.</li>
<li><b>Lebaran date</b> – for the THR sheet. Eid al-Fitr 1448 H = 10 March 2027.</li></ul>
{IMG}
<h3>Attendance codes are yours to define</h3><p>Each code has a <b>pay factor</b> (1 full, 0.5 half, 0 unpaid), <b>working day?</b> (No = day off, Fixed staff are not deducted), <b>meal allowance?</b>, <b>deduction per occurrence</b> (e.g. late Rp10,000) and <b>counts as present?</b>. Edit codes or add new ones in empty rows.</p>
<table class="t"><tr><th>Code</th><th>Default meaning</th><th>Pay</th><th>Meal</th></tr>
<tr><td><span class="k" style="background:#DDF3E8">P</span></td><td>Present</td><td>Full</td><td>Yes</td></tr>
<tr><td><span class="k" style="background:#FFF1D6">L</span></td><td>Late (deduct Rp10,000)</td><td>Full</td><td>Yes</td></tr>
<tr><td><span class="k" style="background:#FFF7CC">½</span></td><td>Half day</td><td>Half</td><td>Yes</td></tr>
<tr><td><span class="k" style="background:#E3EEFF">U / S / PL</span></td><td>Unpaid leave / Sick (paid) / Paid leave</td><td>0 / Full / Full</td><td>No</td></tr>
<tr><td><span class="k" style="background:#FDE2E1">A</span></td><td>Absent (no notice)</td><td>0</td><td>No</td></tr>
<tr><td><span class="k" style="background:#ECEDF2">O</span></td><td>Day off</td><td>0 (not a working day)</td><td>No</td></tr></table>"""),
     ("Staff", """
<p>One row per person, up to 30. <b>Row order = column order in Attendance and Overtime</b>, so never delete or move rows. Mark leavers as <b>Left</b> with their leave date.</p>
{IMG}
<table class="t"><tr><th>Pay type</th><th>How it is calculated</th><th>Example</th></tr>
<tr><td><b>Daily</b></td><td>Rate per day × paid days (by code pay factor)</td><td>Dina: 6 days × Rp110,000 = Rp660,000</td></tr>
<tr><td><b>Fixed</b></td><td>Fixed pay per pay period, reduced for unpaid leave/absence; pro rata when joining/leaving mid-period</td><td>Sari: Rp850,000 per week</td></tr>
<tr><td><b>Piece rate</b></td><td>Rate per piece × pieces (entered in Overtime)</td><td>Darto: 85 deliveries × Rp8,000 = Rp680,000</td></tr></table>
<ul><li><b>Meal per day present</b> is paid for codes with meal allowance.</li>
<li><b>Fixed allowance per period</b> is paid every period (pro rata mid-period).</li>
<li><b>Raises:</b> fill New rate and its start date. Earlier periods keep the old rate, so past summaries do not change.</li>
<li><b>WhatsApp numbers</b> may be typed as 0812…, +62… or with dashes; Send WA tidies them.</li></ul>"""),
     ("Daily attendance & overtime", """
<p>One row per date, one column per person. Click a cell and pick a code. Yellow row = today, red date = Sunday. The right column counts who was present that day.</p>
{IMG}
<div class="note"><b>Quick tip:</b> fill one cell, copy (Ctrl+C) and paste into other cells for many people at once. Jump to a date with Ctrl+F.</div>
<h3>Overtime & piece work</h3><p>The Overtime sheet has the same layout. Enter <b>overtime hours</b> (decimals allowed, e.g. 1.5). Columns labelled <b>pcs</b> are piece-rate staff: enter that day's output.</p>
{IMG2}
<div class="warn">Empty cells mean "not recorded": Daily staff are not paid for that day and Fixed staff are not deducted. Payday warns you when the chosen period still has empty days.</div>"""),
     ("Advances & bonus", """
<p>Record every amount outside the regular rate here. Choose the <b>Type</b>:</p><ul>
<li><b>Advance</b> – staff borrows. Fill <b>Instalment per payday</b>; leave it blank to deduct in full next payday.</li>
<li><b>Advance repaid</b> – staff pays back in cash (reduces the balance).</li>
<li><b>Bonus</b> – added to that period's pay.</li><li><b>Deduction</b> – other deductions (breakage, etc.).</li></ul>
{IMG}
<h3>How advances are deducted</h3><p>Every payday the balance is reduced by the latest agreed instalment until paid off. The deduction <b>never exceeds the pay</b>; any shortfall carries to the next payday. Example Dina: advance Rp500,000 on 2 Dec, instalment Rp100,000 → deducted 3 times (P48, P49, P50), Rp200,000 left. The orange box on the right shows everyone's balance after the current payday.</p>"""),
     ("Payday", """
<p>Your payday screen. Choose the period in the yellow box (blank = current period). Everything fills in: base pay, meals, overtime, allowance, bonus, late/absence deduction, other deductions, advance instalment, net pay and <b>PAY OUT</b> (rounded).</p>
{IMG}
<ul><li><b>Top cards:</b> total pay out, cash (envelopes) vs transfer/e-wallet, advances deducted and balance left.</li>
<li><b>Cash to prepare:</b> how many Rp100,000, Rp50,000… notes to withdraw so every envelope is exact.</li>
<li><b>Send WA:</b> opens the person's WhatsApp with a pay summary (Excel for Mac only opens the chat).</li>
<li><b>Check:</b> ⚠ for empty attendance days, deductions larger than pay, missing rates, or advances only partly deducted.</li></ul>"""),
     ("Payslip & receipt list", """
<div class="two"><div>{IMG}</div><div>
<p>Choose a period and a name. The payslip shows attendance per code, earnings with the calculation (e.g. 6 days × 110,000), deductions, pay out and the advance history (balance before, new, repaid, deducted, balance after).</p>
<p>On the right is a <b>WhatsApp message</b> ready to copy: select cells I11:I24, Ctrl+C, paste into the chat. The green button opens WhatsApp with a short summary.</p>
<p>Print it (A4 portrait) or take a screenshot.</p>
<h3>Receipt list</h3><p>Print-ready list to sign when envelopes are handed over, following the Payday period.</p>
</div></div>{IMG2}"""),
     ("THR (holiday allowance)", """
<p>The THR sheet calculates the Indonesian religious holiday allowance per person (Manpower Regulation 6/2016):</p><ul>
<li><b>12 months or more</b> service = 1 month's pay; <b>1–12 months</b> = months ÷ 12 × 1 month's pay; <b>under 1 month</b> = not yet eligible.</li>
<li><b>One month's pay:</b> Fixed = pay + fixed allowance per month. Daily & Piece rate = average monthly pay over the 12 months before Lebaran (completed months with data only).</li>
<li>If this file has too little data, fill the orange <b>manual</b> column.</li></ul>
{IMG}
<div class="note">Lebaran 2027 is on 10 March 2027; THR is due 7 days before (3 March 2027). The total at the top helps you save in advance.</div>"""),
     ("Dashboard & summary", """
<p>The <b>Dashboard</b> summarises a month: payroll cost, pay out, active staff, attendance rate, overtime hours, late and absent counts, new advances and balance. The chart shows a 12-month trend. Fill monthly revenue in Settings to compare <b>payroll vs revenue</b> (HEALTHY / WATCH / TOO HIGH).</p>
{IMG}
<p><b>Summary</b> shows each person per month: pay out, gross pay, days present, overtime/pieces or advance deducted (choose in the yellow box). Pay counts in the month its period ends.</p>{IMG2}"""),
     ("FAQ & licence", """
<h3>Google Sheets?</h3><p>Yes. Upload to Google Drive, open with Google Sheets, then save as Google Sheets. All formulas work without macros.</p>
<h3>On a phone?</h3><p>Yes, with the Google Sheets or Excel app for daily attendance. Payday and printing are easier on a laptop.</p>
<h3>More than 30 staff?</h3><p>Use a second file (per branch or department).</p>
<h3>New year?</h3><p>One file covers 371 days from the start date. Next year use a new Blank file: copy the staff list and record remaining advances as an Advance row ("balance from last year").</p>
<h3>Entered something wrong?</h3><p>Just fix the cell. Pay, advances and summaries recalculate.</p>
<h3>Fixed staff deducted for a day off?</h3><p>Make sure days off use a code with <b>Working day = No</b> (default: O).</p>
<h3>Income tax & social security?</h3><p>This template is for small businesses paying daily, weekly or by piece. For companies withholding PPh 21 and BPJS, use Readyku's <b>Payroll & Payslip</b> template.</p>
<h3>Licence</h3><p>Licensed for 1 business. Use and edit for your own business; do not resell, share or re-upload. Questions: <b>readyku.id@gmail.com</b> · Instagram <b>@readyku.id</b> · more templates at <b>readykuid.lynk.id</b>.</p>"""),
    ],
    start_t=dict(h="Start Here", sub="Thank you for buying Staff Attendance & Payday from Readyku.",
        steps=["Open the <b>Sample</b> file first to see every feature working with Bu Sri's Eatery data.",
               "For your business, use the <b>Blank</b> file. Type your business name on Home, then open <b>Settings</b>: pay cycle and start date.",
               "Fill in the <b>Staff</b> sheet (name, pay type, rate, meal allowance, WhatsApp).",
               "Every day fill in <b>Attendance</b> (and Overtime / Advances when needed).",
               "On payday open <b>Payday</b>, prepare cash using the notes table, send payslips via WhatsApp and print the Receipt list."],
        gs="<b>Using Google Sheets?</b> Upload to Google Drive › right-click › Open with › Google Sheets › File › Save as Google Sheets.",
        q1="Video tutorial & online guide", q1d="Watch the how-to video and download the PDF guide (the video file is also in this package).",
        q2="More Readyku templates", q2d="All-Access bundle: every template + new ones until the end of 2027.",
        help="Need help? Email <b>readyku.id@gmail.com</b> or DM Instagram <b>@readyku.id</b> with your Lynk order number.",
        lic="Licensed for 1 business · do not resell or share."),
),
}
# images per page: (sheet number, crop box) for IMG and IMG2
PIMG = [((1, (0, 0, 1, 0.36)), None), ((12, (0, 0, 1, 0.56)), None), ((3, None), None), ((4, (0, 0, 0.55, 0.78)), (5, (0, 0, 0.55, 0.55))),
        ((6, None), None), ((7, None), None), ((8, None), (9, (0, 0, 1, 0.42))), ((10, None), None), ((2, (0, 0, 1, 0.74)), (11, None)), (None, None)]

def page(inner, hd, n, total):
    return (f'<div class="pg"><div class="hd"><img src="file://{A}/readyku_logo.png"><span>{hd}</span></div>{inner}'
            f'<div class="ft"><span>Readyku · readyku.id · readykuid.lynk.id</span><span>{n} / {total}</span></div></div>')

def guide(lang):
    t = T[lang]; px = t["px"]
    pages = [f"""<div class="pg cover"><img src="file://{A}/readyku_logo_dark.png" style="height:34px">
<div style="margin-top:26mm;font-size:11pt;color:#F5A524;font-weight:800;letter-spacing:2px">READYKU TEMPLATE #14</div>
<h1>{t['title']}</h1><div class="sub">{t['sub']}</div><div class="pills">{''.join(f'<span>{p}</span>' for p in t['pills'])}</div>
<img class="shot" src="{img(px, 7)}"><div style="position:absolute;bottom:14mm;left:18mm;font-size:9pt;color:#D6DAF5">{t['hd']} · readyku.id</div></div>"""]
    total = len(t["pages"]) + 1
    for i, ((h, body), (i1, i2)) in enumerate(zip(t["pages"], PIMG)):
        s1 = f'<img class="shot" src="{img(px, i1[0], i1[1])}">' if i1 else ""
        s2 = f'<img class="shot" src="{img(px, i2[0], i2[1])}">' if i2 else ""
        body = body.replace("{IMG1}", s1).replace("{IMG2}", s2).replace("{IMG}", s1)
        pages.append(page(f"<h2>{h}</h2>{body}", t["hd"], i + 2, total))
    return f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"

def start(lang):
    t = T[lang]; s = t["start_t"]
    q1, q2 = qr(LINKS["yt"], f"qr_yt"), qr(LINKS["lynk"], "qr_lynk")
    inner = f"""<div class="pg"><div style="display:flex;justify-content:space-between;align-items:center"><img src="file://{A}/readyku_logo.png" style="height:30px">
<span style="font-size:9pt;color:#5F6478">{t['title']} · v1.0</span></div>
<div style="margin-top:12mm;font-size:11pt;color:#E8862A;font-weight:800;letter-spacing:2px">{t['title'].upper()}</div>
<h1 style="font-size:32pt">{s['h']}</h1><p style="font-size:12pt;color:#5F6478">{s['sub']}</p>
<ol class="steps" style="font-size:11.5pt;margin-top:8mm">{''.join(f'<li>{x}</li>' for x in s['steps'])}</ol>
<div class="note" style="font-size:10.5pt">{s['gs']}</div>
<div class="qr"><img src="{q1}"><div><b>{s['q1']}</b><br>{s['q1d']}<br><a href="{LINKS['yt']}">{LINKS['yt']}</a></div></div>
<div class="qr"><img src="{q2}"><div><b>{s['q2']}</b><br>{s['q2d']}<br><a href="{LINKS['lynk']}">{LINKS['lynk']}</a></div></div>
<p style="margin-top:6mm;font-size:10.5pt">{s['help']}</p>
<div class="ft"><span>{s['lic']}</span><span>Readyku · readyku.id</span></div></div>"""
    return f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{inner}</body></html>"

if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page()
        for lang in ("ID", "EN"):
            for kind, html_ in (("file", guide(lang)), ("start", start(lang))):
                hp = os.path.join(TMP, f"{kind}_{lang}.html"); open(hp, "w").write(html_)
                pg.goto("file://" + hp); pg.wait_for_timeout(600); pg.evaluate("document.fonts.ready")
                out = os.path.join(OUT, T[lang][kind]); pg.pdf(path=out, format="A4", print_background=True)
                print("saved", out)
        b.close()
