#!/bin/bash
# usage: render_shots.sh <variant> <outprefix>
cd /home/claude/ag
mkdir -p shots tmp
RENDER=1 python3 src/build_gaji.py $1 tmp/$2.xlsx >/dev/null
PROF=/tmp/lo_profile_${LOC:-en}
soffice -env:UserInstallation=file://$PROF --headless --convert-to pdf --outdir tmp tmp/$2.xlsx >/dev/null 2>&1
rm -f shots/$2-*.png
pdftoppm -r ${DPI:-150} -png tmp/$2.pdf shots/$2
ls shots | grep "^$2" | wc -l
