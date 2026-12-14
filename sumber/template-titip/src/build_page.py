"""Halaman panduan publik readyku.github.io/kasir/titip/ -> dist/page/titip/"""
import os, shutil, subprocess
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CR = os.path.join(ROOT, "assets", "crops", "ID")
OUT = os.path.join(ROOT, "dist", "page", "titip"); os.makedirs(OUT, exist_ok=True)
DOCS = os.path.join(ROOT, "dist", "docs")
VID = os.path.join(ROOT, "media", "out", "tutorial.mp4")

IMGS = ["home", "set_top", "pr", "hk", "mi_left", "mi_auto", "vi_one", "st", "jd_full", "nt_doc", "nt_wa", "kp_full", "dash_full"]
for n in IMGS:
    im = Image.open(os.path.join(CR, n + ".png")).convert("RGB")
    w = min(1600, im.width) if n not in ("nt_wa",) else min(900, im.width)
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, n + ".jpg"), quality=82)
for f in ("Panduan_Titip-Jual_ID.pdf", "Guide_Consignment-Tracker_EN.pdf"):
    shutil.copy(os.path.join(DOCS, f), OUT)
if not os.path.exists(os.path.join(OUT, "tutorial.mp4")) or os.environ.get("REVID"):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", VID, "-c:v", "libx264", "-preset", "veryfast", "-crf", "27",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", os.path.join(OUT, "tutorial.mp4")], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "3", "-i", VID, "-frames:v", "1", "-vf", "scale=1280:-2", "-q:v", "3",
                os.path.join(OUT, "poster.jpg")], check=True)

HTML = r'''<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Panduan Titip Jual ke Warung &amp; Toko (Readyku)</title>
<meta name="description" content="Video tutorial dan panduan bergambar template Titip Jual ke Warung & Toko dari Readyku: catat titipan (konsinyasi) di banyak warung, kantin, dan toko. Barang laku dan setoran otomatis, barang basi, jadwal keliling, nota WhatsApp, laba per toko. Excel dan Google Sheets.">
<link rel="icon" href="../icon-192.png">
<style>
:root{--pri:#7B3F1E;--pri2:#A8652F;--nv:#2A1408;--acc:#D9822B;--or:#F5A524;--bg:#FAF5EF;--line:#E7D9CA;--mut:#6B5E55}
*{box-sizing:border-box}html{scroll-behavior:smooth}img{max-width:100%;height:auto}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--nv);background:var(--bg);line-height:1.6;font-size:17px}
header{background:var(--pri);color:#fff;padding:28px 20px 34px}
.wrap{max-width:860px;margin:0 auto;padding:0 20px}
header .lg{display:inline-flex;align-items:center;gap:12px;font-weight:800;font-size:20px}
header .lg i{width:36px;height:36px;border-radius:10px;background:#0E7C6E;position:relative;display:inline-block}
header .lg i:after{content:"";position:absolute;right:-4px;top:-4px;width:12px;height:12px;border-radius:50%;background:var(--or);border:2px solid var(--pri)}
header h1{font-size:34px;line-height:1.2;margin:18px 0 8px}
header p{margin:0;color:#F3DCC6}
main{padding:10px 0 60px}
section{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px 24px;margin:20px 0}
h2{font-size:25px;line-height:1.25;margin:0 0 12px}
h3{font-size:19px;margin:22px 0 6px}
.no{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:10px;background:var(--acc);color:#fff;font-weight:800;margin-right:10px;font-size:17px;vertical-align:2px}
video{width:100%;border-radius:14px;background:#000;display:block}
a{color:var(--pri);font-weight:600}
.shot{width:100%;border-radius:12px;border:1px solid var(--line);margin:10px 0 4px}
.shot.half{max-width:460px;display:block}
.cap{font-size:14px;color:var(--mut);margin:0 0 10px}
.note{background:#FBEFE3;border:1px solid var(--pri2);border-radius:12px;padding:12px 16px;margin:12px 0;font-size:16px}
.files{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.files div{border:1px solid var(--line);border-radius:12px;padding:12px 14px;font-size:15px}
.files b{display:block;font-size:15px;word-break:break-all}
.btn{display:inline-block;background:var(--pri);color:#fff;text-decoration:none;border-radius:12px;padding:12px 18px;margin:6px 8px 6px 0;font-weight:700}
.btn.o{background:#fff;color:var(--pri);border:2px solid var(--pri)}
table{border-collapse:collapse;width:100%;font-size:16px;margin:8px 0}
th{background:var(--pri);color:#fff;text-align:left;padding:6px 10px}td{border-bottom:1px solid var(--line);padding:6px 10px;vertical-align:top}
details{border-top:1px solid var(--line);padding:10px 0}details:first-of-type{border-top:0}
summary{font-weight:700;cursor:pointer}
footer{text-align:center;color:var(--mut);font-size:14px;padding:10px 20px 40px}
@media(max-width:620px){.files{grid-template-columns:1fr}header h1{font-size:28px}section{padding:18px 16px}}
</style></head>
<body>
<header><div class="wrap"><span class="lg"><i></i>readyku</span>
<h1>Titip Jual ke Warung &amp; Toko</h1>
<p>Video tutorial dan panduan bergambar. Template Excel &amp; Google Sheets untuk yang menitipkan kue, makanan, atau produk ke warung, kantin, kafe, dan toko: barang laku dan setoran otomatis, barang basi, jadwal keliling, nota WhatsApp, dan laba per toko.</p>
<p style="margin-top:10px"><a href="Guide_Consignment-Tracker_EN.pdf" style="color:#fff">English guide (PDF)</a></p></div></header>
<main><div class="wrap">

<section id="video"><h2>Video tutorial (2 menit)</h2>
<video controls preload="metadata" playsinline poster="poster.jpg"><source src="tutorial.mp4" type="video/mp4"></video>
<p class="cap">Tanpa suara narasi: ikuti teks di sisi kiri video. Data di video adalah data contoh Dapur Mbak Lia.</p>
<a class="btn" href="Panduan_Titip-Jual_ID.pdf">Unduh panduan PDF (ID)</a><a class="btn o" href="Guide_Consignment-Tracker_EN.pdf">Guide PDF (EN)</a></section>

<section id="paket"><h2>Isi paket</h2>
<div class="files">
<div><b>Readyku_Titip-Jual_Contoh_ID.xlsx</b>Data contoh Dapur Mbak Lia: 10 mitra, 6 produk, Jan–Des 2026. Pakai untuk latihan.</div>
<div><b>Readyku_Titip-Jual_Kosong_ID.xlsx</b>Sudah bersih. Ini file kerja usahamu.</div>
<div><b>Readyku_Consignment-Tracker_Sample_EN.xlsx</b>Versi bahasa Inggris dengan data contoh.</div>
<div><b>Readyku_Consignment-Tracker_Blank_EN.xlsx</b>Versi bahasa Inggris, kosong.</div>
</div>
<p>Ditambah PDF Mulai di Sini, panduan lengkap ID dan EN, dan file video tutorial.</p></section>

<section id="buka"><h2>Buka file</h2>
<h3>Microsoft Excel (2016 ke atas, Microsoft 365, Excel Mac, Excel untuk web)</h3>
<p>Ekstrak ZIP dulu, lalu klik dua kali file <b>Kosong_ID</b>. Tidak ada makro, jadi tidak perlu mengaktifkan apa pun.</p>
<h3>Google Sheets</h3>
<p>Buka drive.google.com, klik <b>Baru</b> lalu <b>Upload file</b>, pilih file .xlsx. Setelah terunggah, klik kanan file itu, pilih <b>Buka dengan</b> lalu <b>Google Spreadsheet</b>. Di menu <b>File</b>, klik <b>Simpan sebagai Google Spreadsheet</b>, lalu kerjakan di salinan baru itu.</p>
<div class="note">Kolom <b>putih</b> diisi. Kolom <b>abu-abu</b> berisi rumus otomatis, jangan diketik atau dihapus. Kolom <b>Cek</b> memberi tanda ✓ atau ⚠ dengan penjelasan. Simpan salinan file setiap bulan sebagai cadangan.</div>
<img class="shot half" src="home.jpg" alt="Halaman Home: pilih bahasa ID atau EN, nama usaha, dan menu ke setiap sheet" loading="lazy">
<p class="cap">Home: ganti bahasa ID / EN, isi nama usaha, lalu pakai tombol menu.</p></section>

<section id="langkah"><h2>Pakai dalam 5 langkah</h2>
<h3><span class="no">1</span>Pengaturan dan produk</h3>
<p>Diisi sekali di awal. Di <b>Pengaturan</b>: nama, WA, dan rekening atau QRIS (tampil di nota), kunjungi tiap berapa hari (bawaan), dan batas hari untuk mengingatkan setoran. <b>Tanggal hari ini</b> dikosongkan saja supaya otomatis.</p>
<img class="shot" src="set_top.jpg" alt="Sheet Pengaturan: alamat, WA, rekening, tanggal hari ini, kunjungi tiap, ingatkan setoran" loading="lazy">
<p>Di <b>Produk</b>, satu baris per produk (sampai 30): <b>HPP</b> per pcs (modal bahan + kemasan), <b>harga titip</b> (yang disetor toko ke kamu), <b>harga jual eceran</b> di rak, dan <b>umur simpan</b> dalam hari.</p>
<img class="shot" src="pr.jpg" alt="Sheet Produk: nama, satuan, HPP, harga titip, harga jual eceran, umur simpan" loading="lazy">

<h3><span class="no">2</span>Mitra: tempat titip</h3>
<p>Satu baris per warung, kantin, kafe, toko oleh-oleh, atau minimarket (sampai 60). Isi nomor WA, skema setoran, dan kunjungi tiap berapa hari. Mitra yang berhenti jangan dihapus; ubah statusnya jadi Berhenti.</p>
<table><tr><th>Skema</th><th>Cara hitung</th><th>Contoh</th></tr>
<tr><td><b>Harga titip</b></td><td>Toko menyetor harga tetap per pcs.</td><td>Donat dijual Rp3.000, disetor Rp2.500. Laku 12 = setor Rp30.000.</td></tr>
<tr><td><b>Komisi %</b></td><td>Toko mengambil persen dari harga jual, sisanya disetor.</td><td>Kacang Rp17.000, komisi 15% = setor Rp14.450 per bungkus.</td></tr></table>
<img class="shot" src="mi_left.jpg" alt="Sheet Mitra: nama, jenis, PIC, WA, alamat, skema setoran, komisi, kunjungi tiap, status" loading="lazy">
<p>Kolom abu-abu di kanan terisi sendiri: kunjungan terakhir, kunjungi lagi, stok di toko, nilai stok, <b>belum disetor</b>, dan setoran terakhir.</p>
<img class="shot" src="mi_auto.jpg" alt="Kolom otomatis Mitra: kunjungan terakhir, kunjungi lagi, stok, belum disetor" loading="lazy">
<p>Satu toko dapat harga beda (misalnya kantin sekolah)? Isi di <b>Harga Khusus</b>: mitra + produk + harga setor. Harga ini berlaku untuk pasangan itu saja.</p>
<img class="shot" src="hk.jpg" alt="Sheet Harga Khusus: mitra, produk, harga setor khusus per pcs" loading="lazy">

<h3><span class="no">3</span>Setiap kali datang ke toko</h3>
<p>Catat di <b>Kunjungan</b>, satu baris per produk, urut tanggal: <b>sisa di rak</b> (yang masih ada saat kamu datang, 0 kalau habis), <b>tarik basi / rusak</b>, <b>tarik bagus</b>, dan <b>kirim baru</b>. Titip pertama di satu toko: sisa dikosongkan.</p>
<div class="note"><b>Laku = stok sebelum − sisa.</b> Contoh Bu Ani 17 Des: donat stok sebelum 13, sisa 1, berarti laku 12 × Rp2.500 = <b>Rp30.000</b>. Stok sekarang = sisa − ditarik + kirim baru.</div>
<img class="shot" src="vi_one.jpg" alt="Sheet Kunjungan: tanggal, mitra, produk, sisa di rak, tarik basi, tarik bagus, kirim baru, stok sebelum, laku, harga, nilai setoran, stok sekarang" loading="lazy">
<p>Uang yang diterima dari mitra dicatat di <b>Setoran</b>: tanggal, mitra, jumlah, cara bayar. Boleh sebagian. Kolom <b>Belum disetor setelah ini</b> langsung menunjukkan sisanya.</p>
<img class="shot" src="st.jpg" alt="Sheet Setoran: tanggal, mitra, jumlah, cara bayar, belum disetor setelah ini" loading="lazy">

<h3><span class="no">4</span>Jadwal keliling dan nota</h3>
<p><b>Jadwal Keliling</b> mengurutkan mitra dari yang paling mendesak: <b style="color:#B42318">Lewat n hari</b>, <b style="color:#9A5B00">Hari ini</b>, <b style="color:#1D4ED8">Besok</b>, lalu tanggal berikutnya. Kunjungi lagi = kunjungan terakhir + MIN(kunjungi tiap, umur simpan produk yang masih ada di toko), jadi jadwal maju kalau ada kue yang cepat basi. Klik <b>Kirim WA</b> untuk mengabari mitra.</p>
<img class="shot" src="jd_full.jpg" alt="Jadwal Keliling: ringkasan lewat jadwal, hari ini, besok, dan daftar mitra dengan tombol Kirim WA" loading="lazy">
<p><b>Nota</b>: pilih mitra (tanggal kosong = kunjungan terakhir). Berisi laku per produk, subtotal, yang ditarik dan dikirim, belum disetor sebelumnya, dibayar hari ini, dan sisanya. Cetak A4 atau salin teks WhatsApp di bawahnya.</p>
<img class="shot half" src="nt_doc.jpg" alt="Nota titip jual Warung Bu Ani 17 Des 2026: roti, donat, molen, total 95.000 lunas" loading="lazy">
<img class="shot half" src="nt_wa.jpg" alt="Teks nota untuk WhatsApp siap salin dan tombol kirim ringkasan" loading="lazy">

<h3><span class="no">5</span>Pantau untung per toko</h3>
<p><b>Kartu Mitra</b>: pilih mitra dan tahun. Terlihat laku, nilai setoran, basi, <b>tingkat laku</b> = laku ÷ (laku + basi + ditarik), laba, stok di toko, dan belum disetor, per bulan dan per produk.</p>
<img class="shot" src="kp_full.jpg" alt="Kartu Mitra Warung Pak Darmo 2026: laku 2.732, basi 1.425, tingkat laku 65,7%, laba 637.600" loading="lazy">
<p class="cap">Contoh di file: Warung Pak Darmo laku 2.732 pcs setahun, tetapi 1.425 pcs basi sehingga laba hanya Rp637.600. Ramai belum tentu untung.</p>
<p><b>Dashboard</b> per bulan: barang laku, nilai setoran, uang diterima, belum disetor, stok di toko, basi, laba bersih, tingkat laku, grafik 12 bulan, dan daftar mitra paling untung serta yang untungnya tipis. <b>Laporan Tahunan</b> merinci per bulan, per mitra, dan per produk.</p>
<img class="shot" src="dash_full.jpg" alt="Dashboard: kotak angka bulan ini, grafik, dan daftar perhatian" loading="lazy"></section>

<section id="tanya"><h2>Tanya jawab</h2>
<details><summary>Saya tidak jago Excel. Bisa memakainya?</summary><p>Bisa. Mulai dari file Contoh untuk melihat hasilnya, lalu pindah ke file Kosong. Yang diisi hanya kolom putih; semua hitungan jalan sendiri.</p></details>
<details><summary>Laba dihitung bagaimana?</summary><p>Laba bersih = nilai setoran barang laku − HPP barang laku − HPP barang basi atau rusak − biaya lain. Nilai setoran dihitung saat barang laku, walau uangnya belum disetor; yang belum disetor terlihat terpisah.</p></details>
<details><summary>Toko bayar sebulan sekali?</summary><p>Tidak masalah. Catat setoran saat uangnya diterima. Sampai dibayar, angka belum disetor terus terlihat di Mitra, Jadwal, Kartu Mitra, dan Dashboard.</p></details>
<details><summary>Sudah ada barang di toko waktu mulai memakai template?</summary><p>Di baris pertama toko itu, catat jumlah yang sekarang ada di rak sebagai Kirim baru. Kunjungan berikutnya dihitung dari situ.</p></details>
<details><summary>Berapa banyak yang bisa dicatat?</summary><p>60 mitra, 30 produk, 300 harga khusus, 8.000 baris kunjungan, 2.000 setoran, dan 1.000 biaya per file. Penuh? Mulai file Kosong baru dan catat stok yang masih ada di toko sebagai kiriman pertama.</p></details>
<details><summary>Harga titip naik?</summary><p>Mengubah harga di Produk juga mengubah hitungan baris lama. Supaya riwayat tidak berubah, buat produk baru (misalnya "Donat Kentang Gula 2027") atau pakai Harga Khusus untuk mitra tertentu.</p></details>
<details><summary>Saya pemilik toko yang menerima titipan. Bisa dipakai?</summary><p>Template ini dibuat untuk pihak penitip. Pemilik toko tetap bisa memakainya untuk mencatat titipan per penitip; nilai setoran berarti uang yang harus dibayar ke penitip.</p></details>
<details><summary>Tombol WA hanya membuka chat tanpa pesan?</summary><p>Biasanya karena nama usaha atau nama mitra sangat panjang (link WhatsApp di Excel dibatasi 255 karakter). Salin teks nota dari sheet Nota.</p></details>
<details><summary>Bisa dipakai di HP?</summary><p>Bisa dibuka di aplikasi Google Sheets atau Excel di HP, cocok untuk mencatat kunjungan langsung di toko. Untuk mencetak nota lebih nyaman di laptop atau komputer.</p></details>
</section>

<section><h2>Template lain</h2><p>Katalog lengkap Readyku dan paket All-Access ada di <a href="https://readykuid.lynk.id/">readykuid.lynk.id</a>. Pertanyaan: <b>readyku.id@gmail.com</b> · Instagram <b>@readyku.id</b>.</p></section>
</div></main>
<footer>Readyku · Ready to use templates · Lisensi untuk 1 usaha, tidak untuk dijual ulang.</footer>
</body></html>
'''
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(HTML)
print("ok", OUT, sorted(os.listdir(OUT)))
