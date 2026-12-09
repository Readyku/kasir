#!/bin/bash
# norm.sh in.mp4 out.mp4 : audio SFX dinaikkan ke sekitar -16 LUFS, puncak -1.5 dBTP; video disalin
ffmpeg -y -loglevel error -i "$1" -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=20" -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$2"
ffmpeg -i "$2" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr '\n' ' '; echo
