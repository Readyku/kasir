#!/bin/bash
cd /home/claude/ag
mkdir -p dist/1_File_Produk out/rc
declare -A N=([contoh_id]=Readyku_Absen-Gajian-Karyawan_Contoh_ID [kosong_id]=Readyku_Absen-Gajian-Karyawan_Kosong_ID [sample_en]=Readyku_Staff-Attendance-Payday_Sample_EN [blank_en]=Readyku_Staff-Attendance-Payday_Blank_EN)
for v in contoh_id kosong_id sample_en blank_en; do python3 src/build_gaji.py $v dist/1_File_Produk/${N[$v]}.xlsx >/dev/null; ./recalc.sh dist/1_File_Produk/${N[$v]}.xlsx out/rc; done
python3 src/check.py out/rc/${N[contoh_id]}.xlsx ID 2>/dev/null | grep -E "errors|TOTAL"
python3 src/check.py out/rc/${N[sample_en]}.xlsx EN 2>/dev/null | grep -E "errors|TOTAL|Gajian B6|dash:"
python3 src/check.py out/rc/${N[kosong_id]}.xlsx ID blank 2>/dev/null
python3 src/check.py out/rc/${N[blank_en]}.xlsx EN blank 2>/dev/null
