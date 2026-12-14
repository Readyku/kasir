# Readyku #16 Titip Jual ke Warung & Toko (template Excel/Google Sheets, tanpa makro)

Konsinyasi untuk pihak PENITIP (produsen kue/roti/keripik yang menitipkan ke banyak warung, kantin, toko oleh-oleh, kafe).
Folder kerja sesi: /home/claude/titip (src/, assets/, dist/, out/, shots/, tmp/, media/). Python 3 + openpyxl, LibreOffice, pdftoppm.
Font PJS: npm @fontsource/plus-jakarta-sans (woff2 -> ttf lewat fontTools + brotli) ke assets/PJS-400..800.ttf, lalu `python3 src/make_logo.py`.

- `src/build_titip.py <contoh_id|kosong_id|sample_en|blank_en> out.xlsx` : 4 file. `build(variant, out, S_in=dict)` mengisi data skenario (dipakai uji).
  Env: `RENDER=1` (area cetak untuk screenshot), `CROPS='{"sheet":"A1:K20"}'` (potongan), `LANG_OVERRIDE=EN|ID` (uji ganti bahasa).
- `src/kamus.py` label ID/EN (Kamus, VLOOKUP + LANG_COL). `src/sample_data.py` data contoh (Dapur Mbak Lia, 10 mitra, 6 produk, 5 Jan - 17 Des 2026, hari ini Kam 17 Des 2026) + model acuan Python (`model_rows`, `model`).
- `build_all.sh` : 4 file ke dist/1_File_Produk + recalc LibreOffice (`recalc.sh`) ke out/rc. `src/check.py file LANG [blank]` : 0 error + kolom otomatis Kunjungan, Mitra, Dashboard, Laporan = model.
- `src/test_scenarios.py [1 2 3 4]` : 4 skenario pembeli acak dengan salah ketik (sisa kosong, sisa lebih, tarik lebih, tanggal mundur, nama tidak ada, skema/status di luar daftar, komisi kosong); #4 = kapasitas penuh 8.000 baris x 60 mitra x 30 produk.
- `render_shots.sh <variant> <prefix>` (env LOC=id|en, DPI) : semua sheet -> PDF -> PNG (profil id-ID: `mkprof.sh /tmp/lo_profile_id id-ID`).

Mesin hitung:
- Kunjungan (8.000 baris, satu baris per produk per kunjungan, urut baris = urut waktu): kunci P = mitra|produk; Q = baris sebelumnya untuk kunci sama
  `LOOKUP(2,1/($P$6:$P(r-1)=$Pr),ROW(...))`; J stok sebelum = `INDEX($N$1:$N(r-1),Q)` (rentang berhenti di baris sebelumnya supaya tidak sirkular);
  Y sisa efektif (kosong = tidak dihitung = stok sebelum); K laku = MAX(0, J-Y); L harga setor = Harga Khusus (HK_KEY) > komisi (jual x (1-komisi)) > harga titip;
  M = ROUND(K x L); N stok sekarang = MAX(0, Y - basi - tarik) + kirim. V/W = HPP laku / rugi basi. X = baris untuk Nota. Z = tanggal angka.
- Hitung (tersembunyi): grid mitra x produk baris 30-89: stok terakhir (LOOKUP 2,1/ atas VIS_KEY), harga setor (hanya bila stok>0), umur simpan bila stok>0 (else 9999); tabel 12 bulan (baris 4-16) untuk grafik.
- Mitra kolom tersembunyi T..AQ: skema index (posisi di SKEMA_LIST, jadi aman ganti bahasa), interval efektif, umur min, kunci jadwal (next*100+i), kunci belum setor, metrik bulan pilihan (SELKEY) untuk daftar Dashboard.
- Jadwal: kunjungi lagi = terakhir + MIN(kunjungi tiap, umur simpan produk yang masih ada di toko). Status 1 lewat, 2 hari ini, 3 besok, 4 nanti.
- Nota: SMALL(VIS_NT) -> baris kunjungan mitra+tanggal; total stok pakai kemunculan terakhir produk (AC) supaya dua baris produk sama di tanggal sama tidak dobel.

Jebakan: kriteria desimal ">"&0.5; nama range minimal 4 huruf & bukan mirip alamat sel; format bersyarat tidak memakai nama (pakai sel lokal tersembunyi Mitra!AQ2 = REF_D, Jadwal!AC2 = BATASH);
OR/AND tidak berhenti di argumen pertama (INDEX(...,0) dan INDEX(..,"") bikin #VALUE!) -> bungkus IF bertingkat; tombol WA pakai SUBSTITUTE (tanpa ENCODEURL), link maks 255 (contoh ID 233, EN 241; kalau lewat, IFERROR membuka chat tanpa teks);
LibreOffice OK dengan LOOKUP(2,1/...) atas rentang yang berisi baris kosong. Sheet Hitung: jangan taruh tabel bulan di baris grid (pernah menimpa grid).
