#!/bin/bash
# render_all.sh nama... : render -> normalisasi loudness (-16 LUFS) -> out/<nama>.mp4
cd "$(dirname "$0")"
for n in "$@"; do
  python3 render.py html/$n.html 1080 1920 out/${n}_raw.mp4 30 2>&1 | grep -E "selesai|error|Error" 
  ./norm.sh out/${n}_raw.mp4 out/$n.mp4 -16
done
echo SEMUA_SELESAI
