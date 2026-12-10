#!/bin/bash
# render_all.sh nama... : render (frame CDP) -> normalisasi -17 LUFS -> out/<nama>.mp4 ; W H dari env (default 1080x1920)
cd "$(dirname "$0")"
for n in "$@"; do
  python3 render.py html/$n.html ${W:-1080} ${H:-1920} out/${n}_raw.mp4 30 2>&1 | grep -E "selesai|error|Error"
  ./final_norm.sh out/${n}_raw.mp4 out/$n.mp4 -17
done
