#!/bin/bash
# qa_shorts.sh file.mp4... : durasi, freeze >2 dtk, frame hitam
for f in "$@"; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  r=$(ffmpeg -i "$f" -vf "blackdetect=d=0.3:pix_th=0.05,freezedetect=n=0.001:d=2" -an -f null - 2>&1 | grep -oE "(black_start|freeze_start|freeze_duration):[0-9.]+" | tr '\n' ' ')
  echo "$(basename "$f") dur=$d ${r:-bersih}"
done
