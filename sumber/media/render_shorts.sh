#!/bin/bash
# render_shorts.sh : render s01..s10 -> out/shorts/Short_Kasir_NN_<judul>_SFX.mp4 (+ loudnorm)
cd /home/claude/media/vid
for n in $(seq -w 1 10); do
  j=$(python3 -c "import json;print(json.load(open('shorts_judul.json'))[str(int('$n'))].replace(',','').replace(' ','-'))")
  f=../out/shorts/Short_Kasir_${n}_${j}_SFX.mp4
  [ -f "$f" ] && continue
  python3 render.py s$n.html 1080 1920 /tmp/raw_s$n.mp4 > /tmp/render_s$n.log 2>&1 && bash norm.sh /tmp/raw_s$n.mp4 "$f" >> /tmp/render_s$n.log 2>&1
  echo "selesai $n $(tail -1 /tmp/render_s$n.log)"
done
echo SEMUA_SELESAI
