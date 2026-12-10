"""Panduan PDF (ID/EN) + Mulai di Sini PDF (ID/EN) dari HTML lewat Chrome."""
import os, sys, io
from PIL import Image
import qrcode
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(ROOT, "assets"); OUT = os.path.join(ROOT, "dist", "docs"); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(ROOT, "tmp", "docs"); os.makedirs(TMP, exist_ok=True)
LINKS = dict(guide=os.environ.get("GUIDE_URL", "https://readyku.github.io/kasir/kos/"), lynk="https://readykuid.lynk.id",
             mail="readyku.id@gmail.com", ig="https://instagram.com/readyku.id")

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
.hd{{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #1F5E78;padding-bottom:6px;margin-bottom:12px;font-size:8.5pt;color:#56656E}}
.hd img{{height:20px}}
.ft{{position:absolute;bottom:8mm;left:15mm;right:15mm;font-size:7.5pt;color:#8a90a6;display:flex;justify-content:space-between}}
h1{{font-size:24pt;font-weight:800;color:#1F5E78;line-height:1.15;margin-bottom:6px}}
h2{{font-size:16pt;font-weight:800;color:#1F5E78;margin:4px 0 8px}}
h3{{font-size:11.5pt;font-weight:800;color:#D9683A;margin:10px 0 4px}}
p{{margin:0 0 6px}}
ul,ol{{margin:2px 0 8px 18px}} li{{margin:2px 0}}
.shot{{width:100%;border:1px solid #D3DEE4;border-radius:6px;box-shadow:0 4px 14px rgba(18,38,58,.10);margin:6px 0 8px}}
.note{{background:#E9F2F6;border-left:4px solid #1F5E78;padding:8px 10px;border-radius:4px;font-size:9.5pt;margin:6px 0}}
.warn{{background:#FFF1EA;border-left:4px solid #D9683A;padding:8px 10px;border-radius:4px;font-size:9.5pt;margin:6px 0}}
table.t{{border-collapse:collapse;width:100%;font-size:9pt;margin:4px 0 8px}}
table.t th{{background:#1F5E78;color:#fff;text-align:left;padding:4px 6px}} table.t td{{border-bottom:1px solid #E1ECF1;padding:4px 6px;vertical-align:top}}
.k{{display:inline-block;min-width:22px;text-align:center;font-weight:800;border-radius:4px;padding:0 4px}}
.cover{{background:linear-gradient(160deg,#1F5E78 0%,#123a4c 70%);color:#fff;padding:22mm 18mm}}
.cover h1{{color:#fff;font-size:34pt}} .cover .sub{{font-size:13pt;color:#CFE3EC;margin:8px 0 14px;max-width:150mm}}
.pills span{{display:inline-block;background:#F5A524;color:#12263A;font-weight:800;border-radius:20px;padding:3px 12px;margin:0 6px 6px 0;font-size:10pt}}
.cover .shot{{border:3px solid #fff;margin-top:14px}}
.steps{{counter-reset:s}} .steps li{{list-style:none;position:relative;padding-left:34px;margin:8px 0}}
.steps li:before{{counter-increment:s;content:counter(s);position:absolute;left:0;top:0;width:24px;height:24px;border-radius:7px;background:#F5A524;color:#12263A;font-weight:800;text-align:center;line-height:24px}}
.two{{display:flex;gap:12px}} .two>div{{flex:1}}
.qr{{display:flex;gap:16px;align-items:center;background:#F4F8FA;border:1px solid #D3DEE4;border-radius:10px;padding:10px 12px;margin:8px 0}}
.qr img{{width:30mm;height:30mm}} .qr b{{font-size:11pt;color:#1F5E78}} .qr a{{color:#0E7C6E;font-weight:700;text-decoration:none;word-break:break-all}}
"""

def img(name, lang, box=None, w=1800):
    im = Image.open(os.path.join(A, "crops", lang, name + ".png")).convert("RGB")
    if box:
        W, H = im.size; im = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    if im.width > w: im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    p = os.path.join(TMP, f"{lang}_{name}_{abs(hash(box)) % 99999}.jpg"); im.save(p, quality=88)
    return "file://" + p

def qr(url, name):
    q = qrcode.QRCode(border=1, box_size=12); q.add_data(url); q.make(fit=True)
    p = os.path.join(TMP, name + ".png"); q.make_image(fill_color="#12263A", back_color="white").save(p); return "file://" + p

def I(name, box=None, style=""): return ("IMG", name, box, style)

T = {
"ID": dict(
    file="Panduan_Kelola-Kos-Kontrakan_ID.pdf", start="Mulai_di_Sini_Kelola-Kos-Kontrakan_ID.pdf",
    title="Kelola Kos & Kontrakan", hd="Panduan Pemakaian · v1.0",
    sub="Tagihan sewa otomatis per penghuni, bayar nyicil, denda telat, listrik per kWh dari meteran, deposit, kuitansi + pesan WhatsApp, pengeluaran, dan laba bersih dalam satu file.",
    pills=["Excel 2016+", "Google Sheets", "Excel Online & Mac", "Tanpa makro", "ID / EN"],
    pages=[
     ("Isi paket & cara mulai", ["""
<h3>Isi paket</h3><table class="t"><tr><th>File</th><th>Untuk apa</th></tr>
<tr><td>Readyku_Kelola-Kos-Kontrakan_Contoh_ID.xlsx</td><td>Berisi data contoh Kos Putri Melati (14 unit, 17 penghuni, Jan–Des 2026). Buka dulu untuk melihat semua fitur bekerja.</td></tr>
<tr><td>Readyku_Kelola-Kos-Kontrakan_Kosong_ID.xlsx</td><td>File kosong untuk kos / kontrakanmu sendiri.</td></tr>
<tr><td>…_Sample_EN.xlsx / …_Blank_EN.xlsx</td><td>Versi bahasa Inggris (semua label juga bisa diganti ID/EN dari Home).</td></tr>
<tr><td>Panduan PDF + video tutorial</td><td>Panduan ini dan video cara pakai.</td></tr></table>
<h3>Bisa dibuka di</h3><p>Microsoft Excel 2016 ke atas (Windows & Mac), Excel Online, dan Google Sheets. Tidak ada makro, jadi tidak muncul peringatan keamanan. <b>Google Sheets:</b> unggah file ke Google Drive, klik kanan › Buka dengan › Google Spreadsheet, lalu File › Simpan sebagai Google Spreadsheet.</p>
<h3>Mulai dalam 4 langkah</h3><ol class="steps">
<li><b>Pengaturan:</b> isi bulan mulai pembukuan, aturan jatuh tempo, toleransi & denda telat, tarif listrik, dan rekening untuk pembayaran.</li>
<li><b>Kamar & Penghuni:</b> isi kode kamar, harga sewa, jenis listrik. Lalu penghuni: nama, WA, kamar, tanggal masuk, siklus bayar, deposit.</li>
<li><b>Setiap ada uang masuk:</b> catat di Pembayaran (boleh nyicil). Akhir bulan isi angka meteran. Galon, laundry, kerusakan masuk Tagihan Lain.</li>
<li><b>Tagihan Bulan Ini:</b> lihat siapa yang lunas, belum jatuh tempo, atau telat, lalu klik WA tagih. Kirim Kuitansi, pantau Dashboard.</li></ol>
<div class="note"><b>Warna sel:</b> putih = isi sendiri, abu-abu = otomatis (rumus terkunci tanpa password). Kolom <b>Cek</b> memberi tanda ✓ atau ⚠ dengan penjelasan.</div>""",
        I("home", (0, 0.27, 1, 0.56))]),
     ("Pengaturan", ["""<p>Diisi sekali di awal. Semua tagihan mengikuti aturan di sini.</p><ul>
<li><b>Mulai pembukuan</b> – bulan pertama yang dicatat. Satu file menampung 36 bulan. Tunggakan dari buku lama: catat di Tagihan Lain jenis <b>Saldo awal (buku lama)</b>.</li>
<li><b>Tanggal hari ini</b> – kosongkan supaya otomatis memakai tanggal komputer. Isi hanya untuk melihat keadaan di tanggal lain.</li>
<li><b>Jatuh tempo</b> – <b>Tanggal masuk</b>: tiap penghuni bayar di tanggal masuknya (masuk tgl 18 → bayar tiap tgl 18). <b>Tanggal tetap</b>: semua bayar di tanggal yang sama (misal tgl 5); bulan pertama dihitung <b>prorata</b> dan dibulatkan ke ribuan. Contoh: masuk 20 Mar, sewa Rp900.000, tanggal tetap 5 → tagihan 20 Mar = 900.000 × 16/31 = Rp465.000, lalu Rp900.000 tiap tgl 5.</li>
<li><b>Toleransi & denda</b> – denda dikenakan sekali per tagihan sewa bila tagihan itu belum lunas setelah jatuh tempo + toleransi. Isi 0 bila tidak memakai denda.</li>
<li><b>Tarif listrik per kWh & biaya admin</b> – untuk kamar dengan listrik Meteran.</li>
<li><b>Rekening / QRIS</b> – tampil di Kuitansi dan teks WhatsApp.</li></ul>""",
        I("set_top"), """<h3>Daftar pilihan</h3><p>Siklus bayar (nama bebas, angka bulan menentukan tagihan), lokasi, tipe kamar, jenis tagihan lain (Potongan = Ya mengurangi tagihan), kategori pengeluaran, dan cara bayar. Cara bayar terakhir <b>Potong deposit</b> tetap ada untuk penghuni yang tunggakannya diambil dari deposit.</p>""",
        I("set_lists", (0, 0, 1, 0.75))]),
     ("Kamar & Penghuni", ["""<h3>Kamar</h3><p>Satu baris per kamar / unit (maks 60). Isi <b>harga sewa per bulan</b>. Mau naik harga? Isi <b>harga baru</b> dan <b>tanggal mulai</b>: tagihan yang jatuh tempo mulai tanggal itu memakai harga baru, tagihan lama tidak berubah. <b>Listrik</b>: Meteran (ditagih per kWh), Termasuk (sudah di sewa), atau Token (penghuni beli sendiri). Status, penghuni sekarang, jatuh tempo, dan tunggakan terisi otomatis.</p>""",
        I("km"), """<h3>Penghuni</h3><p>Satu baris per penghuni per kamar (maks 80, termasuk yang sudah keluar). <b>Jangan hapus</b> penghuni yang keluar; isi <b>tanggal keluar</b> saja supaya riwayat dan laporan tetap benar.</p><ul>
<li><b>Siklus bayar</b>: Bulanan, 3 Bulan, 6 Bulan, Tahunan (kosong = Bulanan). Kontrakan bayar setahun? Pilih Tahunan; tagihan 12 × harga muncul di tanggal masuknya.</li>
<li><b>Harga khusus / bulan</b> menggantikan harga kamar (misal diskon bayar setahun). <b>Tambahan / bulan</b> ikut ditagih bersama sewa (AC, parkir mobil, orang kedua).</li>
<li><b>Deposit</b>, <b>Meter saat masuk</b> (kamar Meteran), <b>Kontrak sampai</b> (muncul di Dashboard 30 hari sebelum habis).</li>
<li>Kolom otomatis: Status (LUNAS / Telat 5 hari / Nunggak 2 tagihan / Keluar), jatuh tempo & tagihan berikutnya, sisa tunggakan, dan deposit kembali (saran).</li></ul>"""]),
     ("Meteran listrik", ["""<p>Untuk kamar dengan listrik <b>Meteran</b>. Satu baris per kamar, satu kolom per bulan. Di akhir bulan (atau tanggal 1), catat angka di meteran kamar. Isi <b>Meter awal</b> sekali saat mulai memakai file.</p>""",
        I("mt", (0, 0, 1, 1)), """
<h3>Cara hitungnya</h3><p>Pemakaian bulan ini = angka bulan ini − angka terakhir sebelumnya. Pemakaian ini ditagih bersama sewa <b>bulan berikutnya</b>. Contoh A07 (Anisa): akhir Nov 4.308 − akhir Okt 4.200 = <b>108 kWh × Rp1.500 = Rp162.000</b>, masuk tagihan Desember.</p>
<ul><li><b>Penghuni baru di tengah bulan:</b> isi <b>Meter saat masuk</b> di sheet Penghuni. Intan masuk 25 Nov dengan meter 5.167 → pemakaian Nov = 5.186 − 5.167 = 19 kWh.</li>
<li><b>Penghuni keluar:</b> pemakaian bulan terakhirnya tetap ditagih bila ia masih menempati kamar di akhir bulan sebelumnya. Bila keluar di tengah bulan, catat sisa listriknya di Tagihan Lain jenis <b>Listrik akhir</b>.</li>
<li>Kotak <b>merah</b> = angka lebih kecil dari bulan sebelumnya (meteran diganti atau salah ketik). Bulan yang lupa dicatat tidak ditagih; pemakaiannya ikut di bulan berikutnya yang dicatat.</li></ul>"""]),
     ("Pembayaran & tagihan lain", ["""<p>Catat <b>setiap</b> uang masuk dari penghuni: tanggal, nama (pilih dari daftar), jumlah, cara bayar. Boleh <b>nyicil</b> berkali-kali; pembayaran otomatis menutup tagihan paling lama dulu. Nomor kuitansi dan <b>sisa setelah bayar</b> keluar sendiri.</p>""",
        I("py", (0, 0, 1, 0.7)), """<ul><li><b>Bayar di muka</b> (misal 31 Jan untuk tagihan 3 Feb) dicatat apa adanya; tanda ✓ menjelaskan bahwa uang itu masuk ke tagihan berikutnya.</li>
<li><b>Potong deposit:</b> penghuni keluar dan masih kurang? Catat Pembayaran dengan cara bayar <b>Potong deposit</b>. Tunggakan lunas dan Deposit kembali langsung berkurang.</li></ul>
<h3>Tagihan Lain</h3><p>Galon, laundry, kerusakan, saldo awal buku lama, atau <b>potongan</b> (misal AC rusak 3 hari). Masuk ke tagihan bulan sesuai tanggalnya. Jenis dengan Potongan = Ya otomatis mengurangi tagihan.</p>""",
        I("tl")]),
     ("Tagihan Bulan Ini", ["""<p>Layar utama untuk menagih. Pilih bulan di kotak kuning (kosong = bulan ini). Semua penghuni yang ditagih tampil berurutan per kamar.</p>""",
        I("bl_full"), """
<table class="t"><tr><th>Status</th><th>Artinya</th></tr>
<tr><td><b style="color:#146C43">LUNAS</b></td><td>Tidak ada sisa (termasuk yang sudah bayar di muka).</td></tr>
<tr><td><b style="color:#1D4ED8">Jatuh tempo 18 Des</b></td><td>Tagihan bulan ini belum waktunya dibayar.</td></tr>
<tr><td><b style="color:#B42318">Telat 5 hari</b></td><td>Lewat jatuh tempo dan belum lunas. Setelah toleransi, denda ditambahkan sekali.</td></tr>
<tr><td><b style="color:#B42318">Nunggak 2 tagihan</b></td><td>Dua tagihan sewa atau lebih belum lunas.</td></tr></table>
<p>Contoh Dewi (A02): jatuh tempo 10 Des, toleransi 3 hari, belum bayar sampai 15 Des → sewa 800.000 + denda 50.000 = <b>Rp850.000, Telat 5 hari</b>. <b>WA tagih</b> membuka WhatsApp dengan pesan ringkas berisi sisa tagihan dan jatuh tempo.</p>"""]),
     ("Kuitansi", ["<div class='two'><div>", I("kw_doc"), """</div><div>
<p>Pilih penghuni dan bulan. Lembar ini berubah sendiri: <b>TAGIHAN SEWA</b> bila masih ada sisa, <b>KUITANSI · LUNAS</b> bila sudah lunas.</p>
<p>Isinya: sisa bulan sebelumnya, sewa dengan periodenya, prorata, listrik (kWh × tarif), sampai 5 tagihan lain, denda, total, sampai 5 pembayaran (tanggal, cara bayar, nomor kuitansi), sisa, dan cara bayar (rekening/QRIS dari Pengaturan).</p>
<p>Cetak A4 portrait, simpan PDF, atau screenshot.</p>
<h3>Teks WhatsApp</h3><p>Di sebelah kanan ada teks rapi siap salin (pilih sel I10:I23, Ctrl+C, tempel ke chat). Tombol hijau membuka WhatsApp penghuni dengan ringkasan satu kalimat.</p>""",
        I("kw_wa", (0, 0, 1, 0.82)), "</div></div>"]),
     ("Kartu Penghuni & deposit", ["""<p>Riwayat lengkap satu penghuni: tiap bulan tagihan, pembayaran, dan <b>saldo berjalan</b>. Pakai saat ada selisih paham ("perasaan sudah bayar"). Saldo positif = masih kurang bayar; negatif = lebih bayar dan otomatis menjadi potongan bulan berikutnya.</p>""",
        I("kp_full"), """<h3>Deposit</h3><ul><li><b>Deposit dipegang</b> (Dashboard) = deposit semua penghuni yang belum dikembalikan.</li>
<li><b>Deposit kembali (saran)</b> = deposit − yang sudah dipotong − tunggakan.</li>
<li>Saat penghuni keluar: isi tanggal keluar, catat kerusakan di Tagihan Lain, catat Pembayaran <b>Potong deposit</b> sebesar tunggakan, kembalikan sisanya, lalu isi <b>Deposit dikembalikan tgl</b>. Contoh Novi (A04): deposit 750.000 − kerusakan 150.000 − galon 20.000 = Rp580.000 dikembalikan.</li></ul>"""]),
     ("Dashboard & laporan", ["""<p><b>Dashboard</b> per bulan: okupansi, tagihan terbit, uang masuk, tunggakan hari ini, pengeluaran, laba bersih, deposit dipegang, dan kamar kosong + potensi sewa yang hilang. Daftar perhatian: belum bayar / telat, jatuh tempo 7 hari ke depan, kontrak habis 30 hari, kamar kosong.</p>""",
        I("dash_full", (0, 0.1, 1, 0.82)), """<p><b>Laporan Tahunan</b>: per bulan (tagihan, pembayaran, tunggakan, pengeluaran per kategori, laba bersih, margin, okupansi, deposit) dan per kamar (bulan terisi, tagihan, pembayaran, biaya kamar, bersih). Pengeluaran dicatat di sheet Pengeluaran; isi kolom Kamar bila biaya khusus satu kamar.</p>"""]),
     ("Tanya jawab & lisensi", ["""
<h3>Bisa di Google Sheets dan HP?</h3><p>Bisa. Semua rumus jalan tanpa makro. Di HP pakai aplikasi Google Sheets atau Excel untuk mencatat pembayaran; untuk cetak kuitansi lebih nyaman di laptop.</p>
<h3>Lebih dari 60 kamar atau 80 penghuni?</h3><p>Pakai file kedua per lokasi / gedung.</p>
<h3>Sudah lewat 36 bulan?</h3><p>Mulai file Kosong baru: salin daftar kamar & penghuni aktif, lalu catat sisa tunggakan masing-masing sebagai Tagihan Lain jenis Saldo awal.</p>
<h3>Penghuni pindah kamar?</h3><p>Isi tanggal keluar di baris lama, buat baris baru dengan kamar baru dan nama yang dibedakan (misal Rina 2). Lunasi atau pindahkan sisanya lewat Tagihan Lain.</p>
<h3>Salah catat pembayaran?</h3><p>Perbaiki saja selnya. Tagihan, denda, status, dan laporan ikut terhitung ulang.</p>
<h3>Denda tidak mau dipakai?</h3><p>Isi Denda = 0 di Pengaturan. Denda manual tetap bisa lewat Tagihan Lain.</p>
<h3>Tombol WA hanya membuka chat?</h3><p>Biasanya karena nama kos atau nama penghuni sangat panjang (link WhatsApp di Excel dibatasi 255 karakter). Salin teks dari sheet Kuitansi.</p>
<h3>Lisensi</h3><p>Lisensi untuk 1 usaha (boleh beberapa lokasi milik sendiri). Boleh dipakai dan diubah untuk usaha sendiri; tidak boleh dijual ulang, dibagikan, atau diunggah ulang. Pertanyaan: <b>readyku.id@gmail.com</b> · Instagram <b>@readyku.id</b> · template lain di <b>readykuid.lynk.id</b>.</p>"""]),
    ],
    start_t=dict(h="Mulai di Sini", sub="Terima kasih sudah membeli Kelola Kos & Kontrakan dari Readyku.",
        steps=["Buka file <b>Contoh</b> dulu untuk melihat semua fitur bekerja dengan data Kos Putri Melati.",
               "Untuk kos / kontrakanmu, pakai file <b>Kosong</b>. Isi nama di Home, lalu buka <b>Pengaturan</b>: bulan mulai, aturan jatuh tempo, denda, tarif listrik, rekening.",
               "Isi sheet <b>Kamar</b> (kode, harga, jenis listrik) lalu <b>Penghuni</b> (nama, WA, kamar, tanggal masuk, siklus, deposit).",
               "Setiap ada uang masuk catat di <b>Pembayaran</b>. Akhir bulan isi <b>Meteran</b>.",
               "Buka <b>Tagihan Bulan Ini</b>: tagih lewat WA, kirim <b>Kuitansi</b>, pantau <b>Dashboard</b>."],
        gs="<b>Pakai Google Sheets?</b> Unggah file ke Google Drive › klik kanan › Buka dengan › Google Spreadsheet › File › Simpan sebagai Google Spreadsheet.",
        q1="Video tutorial & panduan online", q1d="Tonton video cara pakai dan unduh panduan PDF (file video juga ada di paket ini).",
        q2="Template Readyku lainnya", q2d="Paket hemat All-Access: semua template + template baru sampai akhir 2027.",
        help="Butuh bantuan? Email <b>readyku.id@gmail.com</b> atau DM Instagram <b>@readyku.id</b>. Sertakan nomor pesanan Lynk.",
        lic="Lisensi 1 usaha · tidak untuk dijual ulang atau dibagikan."),
),
"EN": dict(
    file="Guide_Boarding-House-Rental-Manager_EN.pdf", start="Start_Here_Boarding-House-Rental-Manager_EN.pdf",
    title="Boarding House & Rental Manager", hd="User Guide · v1.0",
    sub="Automatic rent bills per tenant, part payments, late fees, electricity per kWh from meter readings, deposits, receipts + WhatsApp messages, expenses and net profit in one file.",
    pills=["Excel 2016+", "Google Sheets", "Excel Online & Mac", "No macros", "EN / ID"],
    pages=[
     ("Package & getting started", ["""
<h3>What's inside</h3><table class="t"><tr><th>File</th><th>Use</th></tr>
<tr><td>…_Sample_EN.xlsx</td><td>Sample data (Melati Boarding House: 14 units, 17 tenants, Jan–Dec 2026). Open it first to see every feature working.</td></tr>
<tr><td>…_Blank_EN.xlsx</td><td>Empty file for your own property.</td></tr>
<tr><td>…_Contoh_ID.xlsx / …_Kosong_ID.xlsx</td><td>Indonesian versions (labels switch ID/EN from Home in every file).</td></tr>
<tr><td>Guide PDF + tutorial video</td><td>This guide and a how-to video.</td></tr></table>
<h3>Works in</h3><p>Microsoft Excel 2016 or later (Windows & Mac), Excel Online and Google Sheets. No macros, so no security warnings. <b>Google Sheets:</b> upload to Google Drive, right-click › Open with › Google Sheets, then File › Save as Google Sheets.</p>
<h3>Start in 4 steps</h3><ol class="steps">
<li><b>Settings:</b> book start month, due-date rule, grace days & late fee, electricity rate and your payment account.</li>
<li><b>Rooms & Tenants:</b> room codes, rent, electricity type. Then tenants: name, WhatsApp, room, move-in date, pay cycle, deposit.</li>
<li><b>Whenever money comes in:</b> log it in Payments (part payments are fine). Enter meter readings at month end. Water, laundry, damage go to Extra Charges.</li>
<li><b>Monthly Bills:</b> see who is paid, not yet due or late, then click WhatsApp. Send Receipts and watch the Dashboard.</li></ol>
<div class="note"><b>Cell colours:</b> white = your input, grey = automatic (locked formulas, no password). The <b>Check</b> columns show ✓ or ⚠ with an explanation.</div>""",
        I("home", (0, 0.27, 1, 0.56))]),
     ("Settings", ["""<p>Set once. Every bill follows these rules.</p><ul>
<li><b>Book start</b> – first month recorded. One file holds 36 months. Arrears from an old notebook: log them as Extra Charges type <b>Opening balance</b>.</li>
<li><b>Today's date</b> – leave blank to use the computer date. Fill only to view the state on another date.</li>
<li><b>Due date rule</b> – <b>Move-in date</b>: each tenant pays on their move-in day (moved in on the 18th → pays every 18th). <b>Fixed day</b>: everyone pays on the same day (e.g. the 5th); the first month is <b>prorated</b> and rounded to thousands. Example: moved in 20 Mar, rent Rp900,000, fixed day 5 → bill on 20 Mar = 900,000 × 16/31 = Rp465,000, then Rp900,000 every 5th.</li>
<li><b>Grace & late fee</b> – charged once per rent bill that is still unpaid after the due date + grace days. Enter 0 for no late fee.</li>
<li><b>Electricity rate per kWh & admin fee</b> – for Meter rooms.</li>
<li><b>Bank account / QRIS</b> – shown on Receipts and WhatsApp text.</li></ul>""",
        I("set_top"), """<h3>Dropdown lists</h3><p>Pay cycles (any name; the month number drives the bill), locations, room types, extra charge types (Discount = Yes reduces the bill), expense categories and payment methods. The last method <b>From deposit</b> is kept for arrears taken from a deposit.</p>""",
        I("set_lists", (0, 0, 1, 0.75))]),
     ("Rooms & tenants", ["""<h3>Rooms</h3><p>One row per room / unit (up to 60). Enter the <b>monthly rent</b>. Raising the rent? Fill <b>New rent</b> and its <b>start date</b>: bills due from that date use the new rent, older bills stay. <b>Electricity</b>: Meter (billed per kWh), Included (in the rent) or Token (tenant buys prepaid). Status, current tenant, next due date and arrears fill in automatically.</p>""",
        I("km"), """<h3>Tenants</h3><p>One row per tenant per room (up to 80 including those who left). <b>Do not delete</b> tenants who leave; just fill the <b>move-out date</b> so history and reports stay correct.</p><ul>
<li><b>Pay cycle</b>: Monthly, 3 months, 6 months, Yearly (blank = Monthly). A yearly rental bills 12 × rent on its move-in day.</li>
<li><b>Special rent</b> replaces the room rent (e.g. a yearly discount). <b>Add-on / month</b> is billed with the rent (AC, car parking, second person).</li>
<li><b>Deposit</b>, <b>Meter at move-in</b> (Meter rooms), <b>Contract until</b> (shown on the Dashboard 30 days before it ends).</li>
<li>Automatic columns: Status (PAID / Late 5 days / Overdue 2 bills / Moved out), next due date & bill, balance owed and deposit to return.</li></ul>"""]),
     ("Meter readings", ["""<p>For rooms with <b>Meter</b> electricity. One row per room, one column per month. At month end (or on the 1st) write down each room's meter reading. Enter the <b>Opening reading</b> once when you start the file.</p>""",
        I("mt"), """
<h3>How it is calculated</h3><p>Usage this month = this month's reading − the previous reading. It is billed with <b>next month's</b> rent. Example A07 (Anisa): end Nov 4,308 − end Oct 4,200 = <b>108 kWh × Rp1,500 = Rp162,000</b>, added to the December bill.</p>
<ul><li><b>New tenant mid-month:</b> fill <b>Meter at move-in</b> in Tenants. Intan moved in on 25 Nov at 5,167 → November usage = 5,186 − 5,167 = 19 kWh.</li>
<li><b>Tenant leaving:</b> the last month's usage is billed when they still occupied the room at the end of the previous month. Leaving mid-month? Log the final usage in Extra Charges as <b>Final electricity</b>.</li>
<li>A <b>red</b> box = reading lower than last month (meter replaced or typo). A forgotten month is not billed; its usage is included in the next recorded month.</li></ul>"""]),
     ("Payments & extra charges", ["""<p>Log <b>every</b> payment: date, tenant (from the list), amount, method. <b>Part payments</b> are fine; each payment clears the oldest bill first. Receipt number and <b>balance after</b> appear automatically.</p>""",
        I("py", (0, 0, 1, 0.7)), """<ul><li><b>Paid in advance</b> (e.g. 31 Jan for a bill due 3 Feb) is logged as is; the ✓ note explains it goes to the next bill.</li>
<li><b>From deposit:</b> tenant leaving with arrears? Log a Payment with method <b>From deposit</b>. The arrears clear and Deposit to return drops.</li></ul>
<h3>Extra Charges</h3><p>Water refills, laundry, damage, opening balance from the old book, or a <b>discount</b> (e.g. AC broken for 3 days). Added to the bill of that month. Types with Discount = Yes reduce the bill.</p>""",
        I("tl")]),
     ("Monthly Bills", ["""<p>Your billing screen. Choose a month in the yellow box (blank = this month). Every billed tenant appears by room.</p>""",
        I("bl_full"), """
<table class="t"><tr><th>Status</th><th>Meaning</th></tr>
<tr><td><b style="color:#146C43">PAID</b></td><td>Nothing left (including tenants who paid in advance).</td></tr>
<tr><td><b style="color:#1D4ED8">Due 18 Dec</b></td><td>This month's bill is not due yet.</td></tr>
<tr><td><b style="color:#B42318">Late 5 days</b></td><td>Past due and unpaid. After the grace period the late fee is added once.</td></tr>
<tr><td><b style="color:#B42318">Overdue 2 bills</b></td><td>Two or more rent bills are unpaid.</td></tr></table>
<p>Example Dewi (A02): due 10 Dec, 3 grace days, unpaid on 15 Dec → rent 800,000 + late fee 50,000 = <b>Rp850,000, Late 5 days</b>. <b>WhatsApp</b> opens a chat with a short message showing the balance and due date.</p>"""]),
     ("Receipt", ["<div class='two'><div>", I("kw_doc"), """</div><div>
<p>Choose a tenant and month. The sheet switches itself: <b>RENT BILL</b> while something is owed, <b>RECEIPT · PAID</b> when settled.</p>
<p>It shows the previous balance, rent with its period, prorated rent, electricity (kWh × rate), up to 5 extra charges, late fee, total, up to 5 payments (date, method, receipt no.), balance and how to pay (account/QRIS from Settings).</p>
<p>Print A4 portrait, save as PDF or take a screenshot.</p>
<h3>WhatsApp text</h3><p>On the right is tidy text ready to copy (select I10:I23, Ctrl+C, paste into the chat). The green button opens the tenant's WhatsApp with a one-line summary.</p>""",
        I("kw_wa", (0, 0, 1, 0.82)), "</div></div>"]),
     ("Tenant ledger & deposit", ["""<p>One tenant's full history: bills, payments and the <b>running balance</b> per month. Handy when there is a dispute. Positive balance = still owes; negative = overpaid and credited to the next bill.</p>""",
        I("kp_full"), """<h3>Deposit</h3><ul><li><b>Deposits held</b> (Dashboard) = deposits not yet returned.</li>
<li><b>Deposit to return</b> = deposit − amount already taken − arrears.</li>
<li>At move-out: fill the move-out date, log damage in Extra Charges, log a Payment <b>From deposit</b> for the arrears, return the rest and fill <b>Deposit returned on</b>. Example Novi (A04): deposit 750,000 − damage 150,000 − water 20,000 = Rp580,000 returned.</li></ul>"""]),
     ("Dashboard & report", ["""<p>The <b>Dashboard</b> per month: occupancy, billed, money received, owed today, expenses, net profit, deposits held, vacant rooms + rent lost. Watch lists: unpaid / late, due in the next 7 days, contracts ending within 30 days, vacant rooms.</p>""",
        I("dash_full", (0, 0.1, 1, 0.82)), """<p><b>Annual Report</b>: by month (billed, payments, arrears, expenses by category, net profit, margin, occupancy, deposits) and by room (months occupied, billed, payments, room costs, net). Log costs in Expenses; fill the Room column when a cost belongs to one room.</p>"""]),
     ("FAQ & licence", ["""
<h3>Google Sheets and phones?</h3><p>Yes. All formulas work without macros. Use the Google Sheets or Excel app on a phone to log payments; printing receipts is easier on a laptop.</p>
<h3>More than 60 rooms or 80 tenants?</h3><p>Use a second file per location / building.</p>
<h3>Past 36 months?</h3><p>Start a new Blank file: copy rooms and active tenants, then log each tenant's balance as an Opening balance extra charge.</p>
<h3>Tenant moves rooms?</h3><p>Fill the move-out date on the old row and add a new row with the new room and a distinct name (e.g. Rina 2). Settle or carry the balance with an extra charge.</p>
<h3>Logged a payment wrongly?</h3><p>Just fix the cell. Bills, late fees, status and reports recalculate.</p>
<h3>No late fees?</h3><p>Set Late fee = 0 in Settings. Manual fees can still go to Extra Charges.</p>
<h3>WhatsApp button only opens the chat?</h3><p>Usually the property or tenant name is very long (Excel limits WhatsApp links to 255 characters). Copy the text from the Receipt sheet.</p>
<h3>Licence</h3><p>Licensed for 1 business (several of your own locations are fine). Use and edit for your own business; do not resell, share or re-upload. Questions: <b>readyku.id@gmail.com</b> · Instagram <b>@readyku.id</b> · more templates at <b>readykuid.lynk.id</b>.</p>"""]),
    ],
    start_t=dict(h="Start Here", sub="Thank you for buying Boarding House & Rental Manager from Readyku.",
        steps=["Open the <b>Sample</b> file first to see every feature working with Melati Boarding House data.",
               "For your property, use the <b>Blank</b> file. Type its name on Home, then open <b>Settings</b>: start month, due-date rule, late fee, power rate, payment account.",
               "Fill in <b>Rooms</b> (code, rent, electricity type), then <b>Tenants</b> (name, WhatsApp, room, move-in date, cycle, deposit).",
               "Log every payment in <b>Payments</b>. Enter <b>Meter</b> readings at month end.",
               "Open <b>Monthly Bills</b>: send WhatsApp reminders, send <b>Receipts</b>, watch the <b>Dashboard</b>."],
        gs="<b>Using Google Sheets?</b> Upload to Google Drive › right-click › Open with › Google Sheets › File › Save as Google Sheets.",
        q1="Video tutorial & online guide", q1d="Watch the how-to video and download the PDF guide (the video file is also in this package).",
        q2="More Readyku templates", q2d="All-Access bundle: every template + new ones until the end of 2027.",
        help="Need help? Email <b>readyku.id@gmail.com</b> or DM Instagram <b>@readyku.id</b> with your Lynk order number.",
        lic="Licensed for 1 business · do not resell or share."),
),
}

def page(inner, hd, n, total):
    return (f'<div class="pg"><div class="hd"><img src="file://{A}/readyku_logo.png"><span>{hd}</span></div>{inner}'
            f'<div class="ft"><span>Readyku · readyku.id · readykuid.lynk.id</span><span>{n} / {total}</span></div></div>')

def render_parts(parts, lang):
    out = ""
    for p in parts:
        if isinstance(p, tuple): out += f'<img class="shot" src="{img(p[1], lang, p[2])}" style="{p[3]}">'
        else: out += p
    return out

def guide(lang):
    t = T[lang]
    pages = [f"""<div class="pg cover"><img src="file://{A}/readyku_logo_dark.png" style="height:34px">
<div style="margin-top:22mm;font-size:11pt;color:#F5A524;font-weight:800;letter-spacing:2px">READYKU TEMPLATE #15</div>
<h1>{t['title']}</h1><div class="sub">{t['sub']}</div><div class="pills">{''.join(f'<span>{p}</span>' for p in t['pills'])}</div>
<img class="shot" src="{img('bl_full', lang)}"><div style="position:absolute;bottom:14mm;left:18mm;font-size:9pt;color:#CFE3EC">{t['hd']} · readyku.id</div></div>"""]
    total = len(t["pages"]) + 1
    for i, (h, parts) in enumerate(t["pages"]):
        pages.append(page(f"<h2>{h}</h2>{render_parts(parts, lang)}", t["hd"], i + 2, total))
    return f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"

def start(lang):
    t = T[lang]; s = t["start_t"]
    q1, q2 = qr(LINKS["guide"], "qr_guide"), qr(LINKS["lynk"], "qr_lynk")
    inner = f"""<div class="pg"><div style="display:flex;justify-content:space-between;align-items:center"><img src="file://{A}/readyku_logo.png" style="height:30px">
<span style="font-size:9pt;color:#56656E">{t['title']} · v1.0</span></div>
<div style="margin-top:12mm;font-size:11pt;color:#D9683A;font-weight:800;letter-spacing:2px">{t['title'].upper()}</div>
<h1 style="font-size:32pt">{s['h']}</h1><p style="font-size:12pt;color:#56656E">{s['sub']}</p>
<ol class="steps" style="font-size:11.5pt;margin-top:8mm">{''.join(f'<li>{x}</li>' for x in s['steps'])}</ol>
<div class="note" style="font-size:10.5pt">{s['gs']}</div>
<div class="qr"><img src="{q1}"><div><b>{s['q1']}</b><br>{s['q1d']}<br><a href="{LINKS['guide']}">{LINKS['guide']}</a></div></div>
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
