#!/bin/bash
cd /home/claude/titip
mkdir -p dist/1_File_Produk out/rc
declare -A N=([contoh_id]=Readyku_Titip-Jual_Contoh_ID [kosong_id]=Readyku_Titip-Jual_Kosong_ID [sample_en]=Readyku_Consignment-Tracker_Sample_EN [blank_en]=Readyku_Consignment-Tracker_Blank_EN)
for v in ${@:-contoh_id kosong_id sample_en blank_en}; do
  python3 src/build_titip.py $v dist/1_File_Produk/${N[$v]}.xlsx >/dev/null || exit 1
  ./recalc.sh dist/1_File_Produk/${N[$v]}.xlsx out/rc
done
