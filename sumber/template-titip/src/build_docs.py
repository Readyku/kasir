"""Panduan PDF (ID/EN) + Mulai di Sini PDF (ID/EN) dari HTML lewat Chrome."""
import os, sys, io
from PIL import Image
import qrcode
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(ROOT, "assets"); OUT = os.path.join(ROOT, "dist", "docs"); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(ROOT, "tmp", "docs"); os.makedirs(TMP, exist_ok=True)
LINKS = dict(guide=os.environ.get("GUIDE_URL", "https://readyku.github.io/kasir/titip/"), lynk="https://readykuid.lynk.id",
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
.hd{{display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #7B3F1E;padding-bottom:6px;margin-bottom:12px;font-size:8.5pt;color:#56656E}}
.hd img{{height:20px}}
.ft{{position:absolute;bottom:8mm;left:15mm;right:15mm;font-size:7.5pt;color:#8a90a6;display:flex;justify-content:space-between}}
h1{{font-size:24pt;font-weight:800;color:#7B3F1E;line-height:1.15;margin-bottom:6px}}
h2{{font-size:16pt;font-weight:800;color:#7B3F1E;margin:4px 0 8px}}
h3{{font-size:11.5pt;font-weight:800;color:#D9822B;margin:10px 0 4px}}
p{{margin:0 0 6px}}
ul,ol{{margin:2px 0 8px 18px}} li{{margin:2px 0}}
.shot{{width:100%;border:1px solid #E2D7CB;border-radius:6px;box-shadow:0 4px 14px rgba(18,38,58,.10);margin:6px 0 8px}}
.note{{background:#F6EEE4;border-left:4px solid #7B3F1E;padding:8px 10px;border-radius:4px;font-size:9.5pt;margin:6px 0}}
.warn{{background:#FFF1EA;border-left:4px solid #D9822B;padding:8px 10px;border-radius:4px;font-size:9.5pt;margin:6px 0}}
table.t{{border-collapse:collapse;width:100%;font-size:9pt;margin:4px 0 8px}}
table.t th{{background:#7B3F1E;color:#fff;text-align:left;padding:4px 6px}} table.t td{{border-bottom:1px solid #EFE4D8;padding:4px 6px;vertical-align:top}}
.k{{display:inline-block;min-width:22px;text-align:center;font-weight:800;border-radius:4px;padding:0 4px}}
.cover{{background:linear-gradient(160deg,#7B3F1E 0%,#4a2410 70%);color:#fff;padding:22mm 18mm}}
.cover h1{{color:#fff;font-size:34pt}} .cover .sub{{font-size:13pt;color:#F1DCCB;margin:8px 0 14px;max-width:150mm}}
.pills span{{display:inline-block;background:#F5A524;color:#12263A;font-weight:800;border-radius:20px;padding:3px 12px;margin:0 6px 6px 0;font-size:10pt}}
.cover .shot{{border:3px solid #fff;margin-top:14px}}
.steps{{counter-reset:s}} .steps li{{list-style:none;position:relative;padding-left:34px;margin:8px 0}}
.steps li:before{{counter-increment:s;content:counter(s);position:absolute;left:0;top:0;width:24px;height:24px;border-radius:7px;background:#F5A524;color:#12263A;font-weight:800;text-align:center;line-height:24px}}
.two{{display:flex;gap:12px}} .two>div{{flex:1}}
.qr{{display:flex;gap:16px;align-items:center;background:#FBF5EE;border:1px solid #E2D7CB;border-radius:10px;padding:10px 12px;margin:8px 0}}
.qr img{{width:30mm;height:30mm}} .qr b{{font-size:11pt;color:#7B3F1E}} .qr a{{color:#0E7C6E;font-weight:700;text-decoration:none;word-break:break-all}}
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
    file="Panduan_Titip-Jual_ID.pdf", start="Mulai_di_Sini_Titip-Jual_ID.pdf",
    title="Titip Jual ke Warung & Toko", hd="Panduan Pemakaian · v1.0",
    sub="Catat titipan di banyak warung, kantin, dan toko: barang laku dan setoran keluar sendiri, barang basi jadi rugi yang kelihatan, jadwal keliling, nota + pesan WhatsApp, dan laba per toko.",
    pills=["Excel 2016+", "Google Sheets", "Excel Online & Mac", "Tanpa makro", "ID / EN"],
    pages=[
     ("Isi paket & cara mulai", ["""
<h3>Isi paket</h3><table class="t"><tr><th>File</th><th>Untuk apa</th></tr>
<tr><td>Readyku_Titip-Jual_Contoh_ID.xlsx</td><td>Data contoh Dapur Mbak Lia: 10 mitra, 6 produk, Jan–Des 2026. Buka dulu untuk melihat semua fitur bekerja.</td></tr>
<tr><td>Readyku_Titip-Jual_Kosong_ID.xlsx</td><td>File kosong untuk usahamu sendiri.</td></tr>
<tr><td>…_Sample_EN.xlsx / …_Blank_EN.xlsx</td><td>Versi bahasa Inggris (semua label juga bisa diganti ID/EN dari Home).</td></tr>
<tr><td>Panduan PDF + video tutorial</td><td>Panduan ini dan video cara pakai.</td></tr></table>
<h3>Bisa dibuka di</h3><p>Microsoft Excel 2016 ke atas (Windows & Mac), Excel Online, dan Google Sheets. Tidak ada makro, jadi tidak muncul peringatan keamanan. <b>Google Sheets:</b> unggah ke Google Drive, klik kanan › Buka dengan › Google Spreadsheet, lalu File › Simpan sebagai Google Spreadsheet.</p>
<h3>Mulai dalam 4 langkah</h3><ol class="steps">
<li><b>Pengaturan & Produk:</b> isi WA usaha dan rekening. Produk: nama, HPP per pcs, harga titip (yang disetor toko ke kamu), harga jual eceran, umur simpan (hari).</li>
<li><b>Mitra:</b> daftar warung, kantin, toko tempat titip: no. WA, skema setoran, kunjungi tiap berapa hari.</li>
<li><b>Tiap kunjungan:</b> di Kunjungan isi satu baris per produk: sisa di rak, yang ditarik, kiriman baru. Uang yang diterima dicatat di Setoran.</li>
<li><b>Lihat hasilnya:</b> Nota + WA, Jadwal Keliling, Kartu Mitra, Dashboard, Laporan.</li></ol>
<p>Arti warna: <span class="k" style="background:#fff;border:1px solid #C9A988">putih</span> = isi sendiri, <span class="k" style="background:#F2F1EF">abu-abu</span> = otomatis (rumus terkunci, tanpa password). Kolom <b>Cek</b> memberi ✓ atau ⚠ dengan penjelasan di tiap baris.</p>""",
        I("home", (0, 0.27, 1, 0.56))]),
     ("Pengaturan, Produk & Harga Khusus", ["""<h3>Pengaturan</h3><ul>
<li><b>Tanggal hari ini</b> – kosongkan supaya otomatis memakai tanggal komputer. Isi tanggal tertentu bila ingin melihat posisi di tanggal itu.</li>
<li><b>Kunjungi tiap (hari), bawaan</b> – dipakai bila kolom Kunjungi tiap di Mitra kosong.</li>
<li><b>Ingatkan setoran setelah (hari)</b> – di Jadwal, hari sejak setoran terakhir jadi merah bila lewat batas ini dan masih ada yang belum disetor.</li>
<li><b>Rekening / QRIS</b> – tampil di nota dan teks WA. Daftar pilihan (jenis mitra, cara bayar, kategori biaya, satuan) boleh diubah. Skema setoran dan status tetap karena dipakai rumus.</li></ul>""",
        I("set_top"), """<h3>Produk</h3><p>Satu baris per produk (maks 30). <b>HPP / pcs</b> = modal per pcs (bahan + kemasan; boleh ambil dari template Kalkulator HPP). <b>Harga titip</b> = uang yang disetor toko ke kamu per pcs. <b>Harga jual eceran</b> = harga di rak (dipakai untuk mitra skema komisi). <b>Umur simpan</b> menentukan kapan kamu harus mampir lagi sebelum basi.</p>""",
        I("pr"), """<h3>Harga Khusus</h3><p>Kantin sekolah minta harga lebih murah, atau satu toko ambil banyak? Isi mitra + produk + harga setor khusus. Harga ini mengalahkan harga titip atau komisi biasa untuk pasangan itu saja.</p>""",
        I("hk")]),
     ("Mitra (warung, kantin, toko)", ["""<p>Satu baris per tempat titip (maks 60). <b>Jangan hapus</b> mitra yang berhenti; ubah <b>Status</b> jadi Berhenti supaya riwayat dan laporan tetap benar.</p>
<h3>Dua skema setoran</h3><table class="t"><tr><th>Skema</th><th>Cara hitung</th><th>Contoh</th></tr>
<tr><td><b>Harga titip</b></td><td>Toko setor harga tetap per pcs. Selisih ke harga jual = untung toko.</td><td>Donat dijual Rp3.000, disetor Rp2.500. Laku 12 = setor Rp30.000.</td></tr>
<tr><td><b>Komisi %</b></td><td>Toko mengambil persen dari harga jual, sisanya disetor.</td><td>Keripik Rp12.000, komisi 20% = setor Rp9.600 per bungkus.</td></tr></table>
<p><b>Kunjungi tiap (hari)</b> = jadwal rutin. Template otomatis mempercepat jadwal bila ada produk dengan umur simpan lebih pendek yang masih ada di toko (roti 3 hari, donat 2 hari).</p>""",
        I("mi_left"), """<p>Kolom abu-abu di kanan terisi sendiri: kunjungan terakhir, kunjungi lagi (merah bila lewat), stok di toko, nilai stok, <b>belum disetor</b>, dan setoran terakhir.</p>""",
        I("mi_auto")]),
     ("Kunjungan: catat titipan", ["""<p>Inilah satu-satunya sheet yang diisi tiap kali datang ke toko. <b>Satu baris per produk per kunjungan</b>, urut tanggal (baris baru di bawah).</p>
<table class="t"><tr><th>Kolom</th><th>Isi</th></tr>
<tr><td>Sisa di rak (dihitung)</td><td>Jumlah yang masih ada di rak saat kamu datang, termasuk yang basi. Habis semua? Isi <b>0</b>.</td></tr>
<tr><td>Tarik basi / rusak</td><td>Yang kamu tarik karena basi, kedaluwarsa, atau rusak. Dihitung sebagai rugi (HPP).</td></tr>
<tr><td>Tarik bagus</td><td>Yang masih bagus tapi dibawa pulang (misal toko libur atau berhenti titip). Tidak dihitung rugi.</td></tr>
<tr><td>Kirim baru</td><td>Tambahan stok yang kamu taruh hari ini.</td></tr></table>
<div class="note"><b>Otomatis:</b> stok sebelum (dari kunjungan sebelumnya), <b>laku = stok sebelum − sisa</b>, harga setor per pcs, nilai setoran, dan stok sekarang = sisa − ditarik + kirim.</div>""",
        I("vi_one"), """<ul><li><b>Titip pertama</b> di satu toko: sisa dikosongkan, isi kiriman saja. Kolom Cek menulis ✓ titip pertama.</li>
<li><b>Mulai pakai padahal sudah ada barang di toko:</b> catat jumlah yang sekarang ada di rak sebagai Kirim baru di baris pertama.</li>
<li>Lupa menghitung sisa? Kosongkan sisa: template menganggap belum ada yang laku dan kolom Cek mengingatkan. Sisa lebih banyak dari stok sebelumnya, tarik lebih dari sisa, atau tanggal mundur juga diberi tanda ⚠.</li>
<li>Barisnya boleh difilter. Jangan diurutkan ulang (urutan baris = urutan kunjungan).</li></ul>"""]),
     ("Setoran & biaya lain", ["""<h3>Setoran</h3><p>Catat setiap uang dari mitra: tanggal, mitra, jumlah, cara bayar. Boleh sebagian. Kolom <b>Belum disetor setelah ini</b> menunjukkan sisa yang masih di tangan mitra setelah pembayaran itu (hijau = beres).</p>""",
        I("st", (0, 0, 1, 0.75)), """<div class="note">Belum disetor = total nilai barang laku sampai hari ini − total setoran. Ada toko yang bayar sebulan sekali (contoh: Minimarket Barokah tiap tanggal 10)? Biarkan saja, angkanya terus terlihat di Mitra, Jadwal, dan Dashboard sampai dibayar.</div>
<h3>Biaya lain</h3><p>Bensin, parkir, plastik, rak display. Isi kolom <b>Mitra</b> bila biaya itu khusus untuk satu toko (misal rak baru untuk Warkop Mang Ujang), supaya laba per toko di Kartu Mitra benar.</p>""",
        I("ex", (0, 0, 1, 0.6))]),
     ("Jadwal Keliling", ["""<p>Daftar mitra urut dari yang paling mendesak. <b>Kunjungi lagi</b> = kunjungan terakhir + MIN(kunjungi tiap, umur simpan produk yang masih ada di toko). Jadi kalau di toko masih ada donat (umur 2 hari), jadwal maju walau kunjungan rutin tiap 4 hari.</p>""",
        I("jd_full"), """<ul><li><b style="color:#B42318">Lewat n hari</b> = sudah lewat jadwal; datangi dulu. <b style="color:#9A5B00">Hari ini</b>, <b style="color:#1D4ED8">Besok</b>, lalu tanggal berikutnya.</li>
<li><b>Umur simpan</b> = produk paling cepat basi yang masih ada di toko itu.</li>
<li><b>Hari sejak setoran terakhir</b> merah bila lewat batas di Pengaturan dan masih ada yang belum disetor.</li>
<li><b>Kirim WA</b> membuka WhatsApp dengan pesan siap kirim: kamu mampir hari ini / besok untuk cek titipan, plus jumlah yang belum disetor bila ada.</li>
<li>Mitra yang berhenti tetap muncul selama masih ada stok atau setoran yang belum masuk.</li></ul>"""]),
     ("Nota + pesan WhatsApp", ["<div class='two'><div>", I("nt_doc"), """</div><div>
<p>Pilih <b>mitra</b>. Kosongkan <b>tanggal</b> untuk nota kunjungan terakhir, atau isi tanggal lain untuk nota lama.</p>
<p>Nota berisi per produk: stok sebelum, sisa, laku, harga setor, subtotal, yang ditarik, kiriman, dan stok sekarang. Di bawahnya: setoran kunjungan ini, belum disetor sebelumnya, dibayar hari ini, dan sisa belum disetor.</p>
<p>Cetak (A4 tegak) atau kirim lewat WA. Di bawah nota ada <b>teks nota untuk WhatsApp</b>: blok, salin, tempel di chat. Tombol hijau mengirim ringkasan satu kalimat.</p></div></div>""",
        I("nt_wa", (0, 0, 1, 1), "width:72%")]),
     ("Kartu Mitra: toko mana yang benar-benar untung", ["""<p>Pilih mitra dan tahun. Kartu menunjukkan laku, nilai setoran, basi (dan rugi HPP-nya), <b>tingkat laku</b> = laku ÷ (laku + basi + ditarik), laba, stok di toko, belum disetor, dan jadwal berikutnya. Tabel per bulan dan per produk menunjukkan di mana untung hilang.</p>""",
        I("kp_full", (0, 0, 1, 1), "width:88%"), """<div class="warn">Contoh di file: Warung Pak Darmo laku 2.732 pcs setahun (terbanyak ke-2) tapi 1.425 pcs basi, tingkat laku 65,7%, laba hanya Rp637.600. Kurangi kiriman atau datang lebih sering, bukan menambah stok.</div>"""]),
     ("Dashboard & Laporan", ["""<p><b>Dashboard</b>: pilih bulan & tahun (kosong = bulan ini). Kartu angka: barang laku, nilai setoran, uang diterima, belum disetor, stok di toko, basi/rusak, laba bersih, tingkat laku. Grafik 12 bulan nilai setoran vs laba bersih. Daftar: jadwal terdekat, belum setor terbesar, mitra paling untung, untung paling tipis, produk terlaris.</p>""",
        I("dash_full", (0, 0.1, 1, 0.97), "width:86%"), """<p><b>Laporan Tahunan</b>: per bulan (kirim, laku, basi, tingkat laku, nilai setoran, uang diterima, HPP, rugi basi, biaya, laba, margin), per mitra, dan per produk.</p>"""]),
     ("Tanya jawab", ["""
<h3>Laba dihitung bagaimana?</h3><p>Laba bersih = nilai setoran barang laku − HPP barang laku − HPP barang basi/rusak − biaya lain. Nilai setoran dihitung saat barang laku, walau uangnya belum disetor (belum disetor terlihat terpisah).</p>
<h3>Toko pakai komisi dan harganya pecahan?</h3><p>Nilai setoran tiap baris dibulatkan ke rupiah terdekat. Harga per pcs ditampilkan apa adanya.</p>
<h3>Harga titip naik?</h3><p>Ubah harga di Produk berlaku untuk perhitungan baris lama juga. Supaya riwayat lama tidak berubah, buat produk baru (misal "Donat Kentang Gula 2027") atau pakai Harga Khusus untuk mitra tertentu.</p>
<h3>Kapasitas</h3><p>60 mitra, 30 produk, 300 harga khusus, 8.000 baris kunjungan (±1 tahun untuk 7 toko × 3 produk tiap 2 hari), 2.000 setoran, 1.000 biaya. Penuh? Mulai file Kosong baru dan catat stok yang masih ada di toko sebagai kiriman pertama.</p>
<h3>Google Sheets & HP</h3><p>Semua rumus jalan di Google Sheets. Di HP, isi Kunjungan lewat aplikasi Google Sheets; dropdown mitra & produk ikut muncul. Tombol WA membuka WhatsApp langsung.</p>
<h3>Saya yang menerima titipan (kantin/toko)?</h3><p>Template ini dibuat untuk pihak penitip (yang membuat dan menaruh barang). Kalau kamu pemilik toko, kamu tetap bisa memakainya untuk mencatat titipan per penitip; nilai setoran berarti uang yang harus kamu bayar ke penitip.</p>
<h3>Lisensi</h3><p>Lisensi untuk 1 usaha. Boleh dipakai dan diubah untuk usaha sendiri, tidak untuk dijual ulang, dibagikan, atau diunggah ulang. Pertanyaan: <b>readyku.id@gmail.com</b> · Instagram <b>@readyku.id</b> · template lain di <b>readykuid.lynk.id</b>.</p>"""]),
    ],
    start_t=dict(h="Mulai di Sini", sub="Terima kasih sudah membeli Titip Jual ke Warung & Toko dari Readyku.",
        steps=["Buka file <b>Contoh</b> dulu untuk melihat semua fitur bekerja dengan data Dapur Mbak Lia.",
               "Untuk usahamu, pakai file <b>Kosong</b>. Isi nama usaha di Home, lalu <b>Pengaturan</b> (WA, rekening) dan <b>Produk</b> (HPP, harga titip, harga jual, umur simpan).",
               "Isi <b>Mitra</b>: warung, kantin, toko tempat titip, skema setoran, dan kunjungi tiap berapa hari.",
               "Tiap kunjungan, catat di <b>Kunjungan</b> (sisa, tarik, kirim). Uang yang diterima catat di <b>Setoran</b>.",
               "Kirim <b>Nota</b> lewat WA, cek <b>Jadwal Keliling</b>, <b>Kartu Mitra</b>, dan <b>Dashboard</b>."],
        gs="<b>Pakai Google Sheets?</b> Unggah file ke Google Drive › klik kanan › Buka dengan › Google Spreadsheet › File › Simpan sebagai Google Spreadsheet.",
        q1="Video tutorial & panduan online", q1d="Tonton video cara pakai dan unduh panduan PDF (file video juga ada di paket ini).",
        q2="Template Readyku lainnya", q2d="Paket hemat All-Access: semua template + template baru sampai akhir 2027.",
        help="Butuh bantuan? Email <b>readyku.id@gmail.com</b> atau DM Instagram <b>@readyku.id</b>. Sertakan nomor pesanan Lynk.",
        lic="Lisensi 1 usaha · tidak untuk dijual ulang atau dibagikan."),
),
"EN": dict(
    file="Guide_Consignment-Tracker_EN.pdf", start="Start_Here_Consignment-Tracker_EN.pdf",
    title="Consignment Tracker for Small Producers", hd="User Guide · v1.0",
    sub="Track goods you place at many shops, canteens and cafes: sales and payouts calculate themselves, stale goods show up as real losses, visit route, notes + WhatsApp messages and profit per shop.",
    pills=["Excel 2016+", "Google Sheets", "Excel Online & Mac", "No macros", "EN / ID"],
    pages=[
     ("Package & getting started", ["""
<h3>What's inside</h3><table class="t"><tr><th>File</th><th>Use</th></tr>
<tr><td>…_Sample_EN.xlsx</td><td>Sample data (Lia's Kitchen: 10 partners, 6 products, Jan–Dec 2026). Open it first to see every feature working.</td></tr>
<tr><td>…_Blank_EN.xlsx</td><td>Empty file for your own business.</td></tr>
<tr><td>…_Contoh_ID.xlsx / …_Kosong_ID.xlsx</td><td>Indonesian version (labels can also be switched ID/EN on Home).</td></tr>
<tr><td>PDF guide + video tutorial</td><td>This guide and the how-to video.</td></tr></table>
<h3>Works in</h3><p>Microsoft Excel 2016 or newer (Windows & Mac), Excel Online and Google Sheets. No macros, so no security warning. <b>Google Sheets:</b> upload to Google Drive, right-click › Open with › Google Sheets, then File › Save as Google Sheets.</p>
<h3>Start in 4 steps</h3><ol class="steps">
<li><b>Settings & Products:</b> your WhatsApp and bank account. Products: name, cost per pcs, consignment price (what the shop pays you), retail price, shelf life (days).</li>
<li><b>Partners:</b> list the shops where you place goods: WhatsApp, payout scheme, how often you visit.</li>
<li><b>Every visit:</b> in Visits add one row per product: what is left on the shelf, what you pull, the new drop. Money received goes to Payments.</li>
<li><b>See the results:</b> Note + WA, Visit Route, Partner Card, Dashboard, Report.</li></ol>
<p>Colours: <span class="k" style="background:#fff;border:1px solid #C9A988">white</span> = your input, <span class="k" style="background:#F2F1EF">grey</span> = automatic (locked formulas, no password). The <b>Check</b> column shows ✓ or ⚠ with an explanation on every row.</p>""",
        I("home", (0, 0.27, 1, 0.56))]),
     ("Settings, Products & Special Prices", ["""<h3>Settings</h3><ul>
<li><b>Today's date</b> – leave blank to use the computer date. Enter a date to see the position on that day.</li>
<li><b>Visit every (days), default</b> – used when Visit every is blank in Partners.</li>
<li><b>Payment reminder after (days)</b> – in Visit Route, days since the last payment turn red past this limit while something is unpaid.</li>
<li><b>Bank account / QRIS</b> – shown on the note and WhatsApp text. Lists (partner type, method, cost category, unit) can be edited. Payout scheme and status are fixed because formulas use them.</li></ul>""",
        I("set_top"), """<h3>Products</h3><p>One row per product (up to 30). <b>Cost / pcs</b> = ingredients + packaging. <b>Consignment price</b> = what the shop pays you per pcs. <b>Retail price</b> = shelf price (used for commission partners). <b>Shelf life</b> decides when you must come back before goods go stale.</p>""",
        I("pr"), """<h3>Special Prices</h3><p>A school canteen pays less, or one shop takes a lot? Enter partner + product + special price. It overrides the normal price or commission for that pair only.</p>""",
        I("hk")]),
     ("Partners (shops, canteens, cafes)", ["""<p>One row per place (up to 60). <b>Do not delete</b> a partner who stops; set <b>Status</b> to Stopped so history and reports stay correct.</p>
<h3>Two payout schemes</h3><table class="t"><tr><th>Scheme</th><th>How it works</th><th>Example</th></tr>
<tr><td><b>Fixed price</b></td><td>The shop pays a fixed price per pcs. The gap to the retail price is the shop's margin.</td><td>Donut sells at Rp3,000, shop pays Rp2,500. 12 sold = Rp30,000.</td></tr>
<tr><td><b>Commission %</b></td><td>The shop keeps a % of the retail price and pays the rest.</td><td>Chips Rp12,000, 20% commission = Rp9,600 per pack.</td></tr></table>
<p><b>Visit every (days)</b> = your routine. The template moves the schedule earlier when a product with a shorter shelf life is still at the shop (bread 3 days, donuts 2 days).</p>""",
        I("mi_left"), """<p>The grey columns fill in by themselves: last visit, next visit (red when overdue), stock at the shop, stock value, <b>unpaid</b> and last payment.</p>""",
        I("mi_auto")]),
     ("Visits: the consignment log", ["""<p>The only sheet you fill on every visit. <b>One row per product per visit</b>, in date order (new rows at the bottom).</p>
<table class="t"><tr><th>Column</th><th>What to enter</th></tr>
<tr><td>Left on shelf (counted)</td><td>How many are still on the shelf when you arrive, stale ones included. All sold? Enter <b>0</b>.</td></tr>
<tr><td>Pulled: stale / damaged</td><td>Items you take away because they are stale, expired or damaged. Counted as a loss (cost).</td></tr>
<tr><td>Pulled: good</td><td>Good items you take back (shop closed, partner stops). Not a loss.</td></tr>
<tr><td>New drop</td><td>Extra stock you leave today.</td></tr></table>
<div class="note"><b>Automatic:</b> stock before (from the previous visit), <b>sold = stock before − left</b>, price per pcs, amount due and stock now = left − pulled + drop.</div>""",
        I("vi_one"), """<ul><li><b>First drop</b> at a shop: leave Left blank and enter the drop. Check shows ✓ first drop.</li>
<li><b>Starting with goods already at the shop:</b> enter what is on the shelf now as New drop in the first row.</li>
<li>Forgot to count? Leave Left blank: the template assumes nothing sold yet and the Check column reminds you. Left above the previous stock, pulling more than what is left, or a date going backwards are flagged ⚠ too.</li>
<li>You can filter the rows. Do not re-sort them (row order = visit order).</li></ul>"""]),
     ("Payments & other costs", ["""<h3>Payments</h3><p>Log every amount a partner pays you: date, partner, amount, method. Partial is fine. <b>Unpaid after this</b> shows what the partner still holds after that payment (green = settled).</p>""",
        I("st", (0, 0, 1, 0.75)), """<div class="note">Unpaid = total value of items sold up to today − total payments. A shop that pays monthly (e.g. Barokah Minimarket on the 10th)? Leave it: the amount stays visible in Partners, Visit Route and Dashboard until it is paid.</div>
<h3>Other costs</h3><p>Fuel, parking, bags, display racks. Fill the <b>Partner</b> column when a cost belongs to one shop (e.g. a new rack for Mang Ujang Coffee Stall) so profit per shop on the Partner Card is right.</p>""",
        I("ex", (0, 0, 1, 0.6))]),
     ("Visit Route", ["""<p>Partners sorted by urgency. <b>Next visit</b> = last visit + MIN(visit every, shelf life of products still at the shop). If donuts (2-day shelf life) are at the shop, the date moves earlier even with a 4-day routine.</p>""",
        I("jd_full"), """<ul><li><b style="color:#B42318">Overdue n days</b> = visit first. Then <b style="color:#9A5B00">Today</b>, <b style="color:#1D4ED8">Tomorrow</b> and later dates.</li>
<li><b>Shelf life</b> = the product that goes stale first at that shop.</li>
<li><b>Days since last payment</b> turns red past the limit in Settings while something is unpaid.</li>
<li><b>Send WA</b> opens WhatsApp with a ready message: you will stop by today / tomorrow to check the stock, plus the unpaid amount if any.</li>
<li>Stopped partners stay listed while they still hold stock or unpaid money.</li></ul>"""]),
     ("Note + WhatsApp message", ["<div class='two'><div>", I("nt_doc"), """</div><div>
<p>Choose the <b>partner</b>. Leave the <b>date</b> blank for the last visit, or enter another date for an older note.</p>
<p>Per product: stock before, left, sold, price, subtotal, pulled, drop and stock now. Below: this visit, unpaid before, paid today and still unpaid.</p>
<p>Print it (A4 portrait) or send it by WhatsApp. Under the note is the <b>note text for WhatsApp</b>: select, copy, paste into the chat. The green button sends a one-line summary.</p></div></div>""",
        I("nt_wa", (0, 0, 1, 1), "width:72%")]),
     ("Partner Card: which shop really makes money", ["""<p>Choose a partner and year. The card shows sold, amount due, stale items (and their cost), <b>sell-through</b> = sold ÷ (sold + stale + pulled), profit, stock at the shop, unpaid and the next visit. Monthly and per-product tables show where profit leaks.</p>""",
        I("kp_full", (0, 0, 1, 1), "width:88%"), """<div class="warn">In the sample: Pak Darmo Stall sold 2,732 pcs in a year (2nd highest) but 1,425 pcs went stale, sell-through 65.7%, profit only Rp637,600. Send less or visit more often instead of adding stock.</div>"""]),
     ("Dashboard & Report", ["""<p><b>Dashboard</b>: choose month & year (blank = this month). Cards: items sold, amount due, cash received, unpaid, stock at shops, stale/damaged, net profit, sell-through. 12-month chart of amount due vs net profit. Lists: next visits, largest unpaid, most profitable partners, thinnest profit, best-selling products.</p>""",
        I("dash_full", (0, 0.1, 1, 0.97), "width:86%"), """<p><b>Annual Report</b>: by month (drop, sold, stale, sell-through, amount due, received, cost, waste loss, other costs, profit, margin), by partner and by product.</p>"""]),
     ("FAQ", ["""
<h3>How is profit calculated?</h3><p>Net profit = amount due for items sold − cost of items sold − cost of stale/damaged items − other costs. The amount is counted when items sell, even before the shop pays (unpaid is shown separately).</p>
<h3>Commission gives a fractional price?</h3><p>Each row's amount due is rounded to the nearest rupiah. The price per pcs is shown as is.</p>
<h3>Price went up?</h3><p>Changing a price in Products also changes old rows. To keep history, add a new product (e.g. "Potato Sugar Donut 2027") or use a Special Price for a partner.</p>
<h3>Capacity</h3><p>60 partners, 30 products, 300 special prices, 8,000 visit rows (about 1 year for 7 shops × 3 products every 2 days), 2,000 payments, 1,000 costs. Full? Start a new Blank file and log the stock still at each shop as the first drop.</p>
<h3>Google Sheets & phone</h3><p>All formulas work in Google Sheets. On a phone, fill Visits in the Google Sheets app; the partner & product dropdowns appear. The WA buttons open WhatsApp directly.</p>
<h3>I am the shop that receives goods?</h3><p>This template is built for the supplier (who makes and places the goods). As a shop you can still log goods per supplier; the amount due then means what you owe each supplier.</p>
<h3>Licence</h3><p>Licensed for 1 business. Use and edit for your own business; do not resell, share or re-upload. Questions: <b>readyku.id@gmail.com</b> · Instagram <b>@readyku.id</b> · more templates at <b>readykuid.lynk.id</b>.</p>"""]),
    ],
    start_t=dict(h="Start Here", sub="Thank you for buying the Consignment Tracker from Readyku.",
        steps=["Open the <b>Sample</b> file first to see every feature working with Lia's Kitchen data.",
               "For your business, use the <b>Blank</b> file. Type your business name on Home, then fill <b>Settings</b> (WhatsApp, account) and <b>Products</b> (cost, consignment price, retail price, shelf life).",
               "Fill <b>Partners</b>: the shops where you place goods, payout scheme and how often you visit.",
               "On every visit, log <b>Visits</b> (left, pulled, drop). Log money received in <b>Payments</b>.",
               "Send the <b>Note</b> by WhatsApp, check <b>Visit Route</b>, <b>Partner Card</b> and <b>Dashboard</b>."],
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
<div style="margin-top:22mm;font-size:11pt;color:#F5A524;font-weight:800;letter-spacing:2px">READYKU TEMPLATE #16</div>
<h1>{t['title']}</h1><div class="sub">{t['sub']}</div><div class="pills">{''.join(f'<span>{p}</span>' for p in t['pills'])}</div>
<img class="shot" src="{img('dash_full', lang, (0, 0.06, 1, 0.62))}"><div style="position:absolute;bottom:14mm;left:18mm;font-size:9pt;color:#F1DCCB">{t['hd']} · readyku.id</div></div>"""]
    total = len(t["pages"]) + 1
    for i, (h, parts) in enumerate(t["pages"]):
        pages.append(page(f"<h2>{h}</h2>{render_parts(parts, lang)}", t["hd"], i + 2, total))
    return f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"

def start(lang):
    t = T[lang]; s = t["start_t"]
    q1, q2 = qr(LINKS["guide"], "qr_guide"), qr(LINKS["lynk"], "qr_lynk")
    inner = f"""<div class="pg"><div style="display:flex;justify-content:space-between;align-items:center"><img src="file://{A}/readyku_logo.png" style="height:30px">
<span style="font-size:9pt;color:#56656E">{t['title']} · v1.0</span></div>
<div style="margin-top:12mm;font-size:11pt;color:#D9822B;font-weight:800;letter-spacing:2px">{t['title'].upper()}</div>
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
