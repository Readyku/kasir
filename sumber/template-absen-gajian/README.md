# Readyku #14 Absen & Gajian Karyawan UMKM (template Excel/Google Sheets, tanpa makro)

Folder kerja sesi: /home/claude/ag (src/, assets/, dist/, out/, shots/). Python 3 + openpyxl, LibreOffice, pdftoppm.

- `src/build_gaji.py <contoh_id|kosong_id|sample_en|blank_en> out.xlsx` : membangun 4 file. Label lewat `src/kamus.py` (Kamus, VLOOKUP + LANG_COL), data contoh + model acuan Python di `src/sample_data.py`.
- `build_all.sh` : bangun 4 file ke dist/1_File_Produk, recalc LibreOffice (`recalc.sh`), lalu `src/check.py` (0 error + buku besar 53 periode x 30 karyawan cocok dengan model).
- `src/test_scenarios.py` : isi file Kosong seperti pembeli (mingguan, 2 mingguan, bulanan, keluar/masuk tengah periode, naik upah, kode tambahan, kasbon dibayar tunai), recalc, cocokkan dengan model.
- `render_shots.sh <variant> <prefix>` (env DPI) : tangkapan layar per sheet lewat RENDER=1 -> PDF -> PNG.
- `src/make_logo.py` : logo Readyku (font PJS dari npm @fontsource/plus-jakarta-sans, woff2 -> ttf).

Mesin hitung: sheet tersembunyi `Hitung` = tabel periode (53 baris) + buku besar 1.590 baris (periode x karyawan). Kasbon berantai per periode (sisa periode lalu + kasbon baru - bayar tunai, dipotong min(sisa, cicilan terbaru, gaji)). Nama terdefinisi penting: TGLMULAI, CYC, HK, RND, REF_D, LEB, CUR_P, SELP, HT_* (kolom buku besar), KB_*, EMP_*, KD_*.
Jebakan: nama mirip alamat sel (D0, TGL0) dihindari; ENCODEURL ditulis `_xlfn.ENCODEURL`; format bersyarat tidak memakai nama terdefinisi (Google Sheets); kotak periode kosong jangan di-MATCH ke label kosong.

## Dokumen, listing, deskripsi (10 Des 2026)
- `src/crops.py` : potongan layar per bagian sheet (env CROPS JSON) ke assets/crops/{ID,EN}; ID memakai profil LibreOffice id-ID (`mkprof.sh`) supaya pemisah ribuan titik.
- `src/build_docs.py` : Panduan PDF ID/EN (11 hlm) + PDF Mulai di Sini (QR ke https://readyku.github.io/kasir/gajian/ dan readykuid.lynk.id; env TUTORIAL_URL bisa mengganti QR pertama).
- `src/build_listing.py` : 8 gambar listing 1024x1024 per bahasa. `src/deskripsi.py` : deskripsi Lynk HTML satu baris (gambar dari readyku.github.io/kasir/listing/gajian/).
- Halaman panduan publik ada di branch main: `gajian/index.html` (+ tutorial.mp4 CRF 27, poster.jpg, 2 PDF, 7 gambar).

## Video (media/)
- Mesin: `engine.js` (keyframe K(), seek(t), sfx(), words(), count(), cursor()), `rkhelp.js` (makeWin: jendela crop dengan geser/zoom + sorotan; makeGrid: "beku panel" gabungan potongan kolom/baris dari beberapa crop, sorotan & tanda tangan per sel; badge, chip, hook tanya/notif/chat/angka/vs/kalender, benefit, ending), `short.js` (video 9:16 dari window.CFG), `tut.js` (tutorial 16:9: panel teks kiri + jendela kanan + bilah kemajuan).
- `mk_media.py` : konfigurasi promo (55 dtk) + 10 Shorts -> html/*.html (koordinat crop dalam piksel sumber 300 dpi; badge/chip otomatis diletakkan di bawah jendela). `mk_tut.py` : tutorial 166 dtk.
- `stills.py page W H out.jpg t1 t2 ...` : lembar cek sebelum render. `render.py page W H out.mp4 fps` : frame CDP JPEG -> ffmpeg + SFX sintesis (`sfx.py`). ±12 fps (vertikal), ±11 fps (1920x1080).
- `final_norm.sh raw out -17` : kompres ringan + loudnorm + koreksi gain 2 tahap (hasil -17,0..-17,2 LUFS, puncak <= -1,0 dBFS). loudnorm sekali jalan saja meleset ke -19,8 LUFS untuk audio SFX yang jarang.
- `qa.sh` : freeze >2 dtk, frame hitam, loudness. Latar grid digeser pelan supaya tidak ada frame beku.
- `thumbs.py` (9:16 dengan teks hook), `thumb_tut.py` (16:9 + poster halaman panduan), `teks_posting.py` (judul, deskripsi YouTube, komentar sematan, caption tanpa emoji, hashtag <= 30 tag / 500 karakter, jadwal; nama file Short berurutan jadwal).
- Jebakan: elemen yang ditambahkan ke stage tanpa kelas `a` tetap tampil; teks pill butuh `<b class="pill">` (mk_media.pill() menambahkannya kecuali di 'poin' dan teks WA); jangan menulis ulang skrip .sh yang sedang dijalankan bash (bash membaca file sambil jalan).
