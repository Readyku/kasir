#!/bin/bash
cd /home/claude/kos
mkdir -p dist/1_File_Produk out/rc
declare -A N=([contoh_id]=Readyku_Kelola-Kos-Kontrakan_Contoh_ID [kosong_id]=Readyku_Kelola-Kos-Kontrakan_Kosong_ID [sample_en]=Readyku_Boarding-House-Rental-Manager_Sample_EN [blank_en]=Readyku_Boarding-House-Rental-Manager_Blank_EN)
for v in contoh_id kosong_id sample_en blank_en; do python3 src/build_kos.py $v dist/1_File_Produk/${N[$v]}.xlsx >/dev/null; ./recalc.sh dist/1_File_Produk/${N[$v]}.xlsx out/rc; done
python3 src/check.py out/rc/${N[contoh_id]}.xlsx ID 2>/dev/null | grep -E "errors|TOTAL|^Bills|^Dash"
python3 src/check.py out/rc/${N[sample_en]}.xlsx EN 2>/dev/null | grep -E "errors|TOTAL|^Bills|^Dash|^Kuitansi"
python3 src/check.py out/rc/${N[kosong_id]}.xlsx ID blank 2>/dev/null
python3 src/check.py out/rc/${N[blank_en]}.xlsx EN blank 2>/dev/null
