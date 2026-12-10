#!/bin/bash
# norm.sh in.mp4 out.mp4 [LUFS] : audio SFX dikompres ringan lalu dinormalkan (target -16, hasil -16..-18 LUFS), video disalin
L=${3:--17}
ffmpeg -y -loglevel error -i "$1" -c:v copy -af "acompressor=threshold=-26dB:ratio=4:attack=3:release=150:makeup=8dB,alimiter=limit=0.85:level=false,loudnorm=I=$L:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$2"
ffmpeg -i "$2" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr '\n' ' '; echo
