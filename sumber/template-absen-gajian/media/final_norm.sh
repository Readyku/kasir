#!/bin/bash
# final_norm.sh raw.mp4 out.mp4 [target LUFS, default -17]
# Tahap 1: kompres ringan + loudnorm. Tahap 2: ukur, lalu koreksi gain sampai tepat target, puncak dibatasi -1,5 dBFS.
T=${3:--17}
ffmpeg -y -loglevel error -i "$1" -vn -af "acompressor=threshold=-26dB:ratio=4:attack=3:release=150:makeup=8dB,alimiter=limit=0.85:level=false,loudnorm=I=$T:TP=-1.5:LRA=11" -ar 48000 /tmp/fn1.wav
I=$(ffmpeg -i /tmp/fn1.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round($T - ($I), 2))")
ffmpeg -y -loglevel error -i "$1" -i /tmp/fn1.wav -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,alimiter=limit=0.84:level=false" -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$2"
echo "$(basename "$2") gain=${G}dB $(ffmpeg -i "$2" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -s ' ' | tr '\n' ' ')"
