# Readyku #14 Absen & Gajian Karyawan UMKM (template Excel/Google Sheets, tanpa makro)

Folder kerja sesi: /home/claude/ag (src/, assets/, dist/, out/, shots/). Python 3 + openpyxl, LibreOffice, pdftoppm.

- `src/build_gaji.py <contoh_id|kosong_id|sample_en|blank_en> out.xlsx` : membangun 4 file. Label lewat `src/kamus.py` (Kamus, VLOOKUP + LANG_COL), data contoh + model acuan Python di `src/sample_data.py`.
- `build_all.sh` : bangun 4 file ke dist/1_File_Produk, recalc LibreOffice (`recalc.sh`), lalu `src/check.py` (0 error + buku besar 53 periode x 30 karyawan cocok dengan model).
- `src/test_scenarios.py` : isi file Kosong seperti pembeli (mingguan, 2 mingguan, bulanan, keluar/masuk tengah periode, naik upah, kode tambahan, kasbon dibayar tunai), recalc, cocokkan dengan model.
- `render_shots.sh <variant> <prefix>` (env DPI) : tangkapan layar per sheet lewat RENDER=1 -> PDF -> PNG.
- `src/make_logo.py` : logo Readyku (font PJS dari npm @fontsource/plus-jakarta-sans, woff2 -> ttf).

Mesin hitung: sheet tersembunyi `Hitung` = tabel periode (53 baris) + buku besar 1.590 baris (periode x karyawan). Kasbon berantai per periode (sisa periode lalu + kasbon baru - bayar tunai, dipotong min(sisa, cicilan terbaru, gaji)). Nama terdefinisi penting: TGLMULAI, CYC, HK, RND, REF_D, LEB, CUR_P, SELP, HT_* (kolom buku besar), KB_*, EMP_*, KD_*.
Jebakan: nama mirip alamat sel (D0, TGL0) dihindari; ENCODEURL ditulis `_xlfn.ENCODEURL`; format bersyarat tidak memakai nama terdefinisi (Google Sheets); kotak periode kosong jangan di-MATCH ke label kosong.
