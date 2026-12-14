#!/bin/bash
# qa.sh file.mp4... : durasi, ukuran, freeze >2 dtk, frame hitam, loudness
for f in "$@"; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  wh=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$f")
  r=$(ffmpeg -i "$f" -vf "blackdetect=d=0.3:pix_th=0.05,freezedetect=n=0.001:d=2" -an -f null - 2>&1 | grep -oE "(black_start|freeze_start|freeze_duration):[0-9.]+" | tr '\n' ' ')
  l=$(ffmpeg -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -s ' ' | tr '\n' ' ')
  echo "$(basename "$f") ${wh} dur=${d} ${r:-bersih} |${l}"
done
