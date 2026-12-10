# Readyku #15 Kelola Kos & Kontrakan (template Excel/Google Sheets, tanpa makro)

Folder kerja sesi: /home/claude/kos (src/, assets/, dist/, out/, shots/, tmp/, media/). Python 3 + openpyxl, LibreOffice, pdftoppm.
Font PJS: npm @fontsource/plus-jakarta-sans (woff2 -> ttf lewat fontTools + brotli) ke assets/PJS-400..800.ttf, lalu `python3 src/make_logo.py`.

- `src/build_kos.py <contoh_id|kosong_id|sample_en|blank_en> out.xlsx` : 4 file. Label lewat `src/kamus.py` (Kamus, VLOOKUP + LANG_COL). Data contoh + model acuan Python + simulasi pembayaran di `src/sample_data.py`.
- `build_all.sh` : bangun 4 file ke dist/1_File_Produk, recalc LibreOffice (`recalc.sh`), lalu `src/check.py` (0 error + buku besar 80 penghuni x 36 bulan = model Python).
- `src/test_scenarios.py` : isi file Kosong seperti pembeli (4 skenario: tanggal masuk, tanggal tetap 5 + prorata tanpa denda, tanggal tetap 28 + siklus 2 bulan, penuh 80 penghuni x 60 kamar x 1.900 pembayaran), recalc, cocokkan.
- `render_shots.sh <variant> <prefix>` (env LOC=id|en, DPI) : semua sheet -> PDF -> PNG (profil LibreOffice id-ID untuk titik ribuan: `mkprof.sh /tmp/lo_profile_id id-ID`).

Mesin hitung: sheet tersembunyi `Hitung` = tabel 36 bulan (MON_*) + buku besar 2.880 baris (penghuni x bulan, kolom LC di build_kos.py, nama HT_*).
Per baris: siklus mulai (EDATE dari jangkar = tanggal masuk atau tanggal tetap), sewa x bulan per siklus, prorata bulan pertama (mode tanggal tetap, ROUND -3), listrik = pemakaian bulan lalu (grid USE tersembunyi di sheet Meteran; Meter saat masuk untuk penghuni baru) x tarif + admin, tagihan lain, denda (sekali per tagihan sewa bila pembayaran s.d. jatuh tempo + toleransi < kumulatif tagihan), saldo berjalan (FIFO lewat kumulatif). Pembayaran/tagihan lain yang bertanggal sebelum bulan pertama masuk ke bulan pertama.
Helper per penghuni di sheet Penghuni kolom X..BB (TEN_*): ON, U, M, A (jangkar), PRO, PAYREF, OWED, NUNP, OLD, NEXT, ACTKAMAR, WA62, DEPCUT (cara bayar "Potong deposit"), DEPRET, kunci daftar dashboard.
Jebakan: kriteria SUMIF/COUNTIF dengan desimal ditulis ">"&0.5 (bukan ">0.5", gagal di locale Indonesia); nama range minimal 4 huruf (CURSYM, BIZNAME, ADMFEE, REKBAYAR); format bersyarat tidak memakai nama terdefinisi; tombol WA pakai SUBSTITUTE (tanpa ENCODEURL), link <= 255 karakter (contoh maks 190); daftar rapi (Tagihan, Kartu, teks WA Kuitansi) memakai SMALL atas kolom kunci tersembunyi.
