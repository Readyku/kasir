#!/bin/bash
# usage: render_shots.sh <variant> <outprefix>   (env LOC=id|en, DPI)
cd /home/claude/titip
mkdir -p shots tmp
RENDER=1 python3 src/build_titip.py $1 tmp/$2.xlsx >/dev/null
PROF=/tmp/lo_profile_${LOC:-id}
soffice -env:UserInstallation=file://$PROF --headless --convert-to pdf --outdir tmp tmp/$2.xlsx >/dev/null 2>&1
rm -f shots/$2-*.png
pdftoppm -r ${DPI:-110} -png tmp/$2.pdf shots/$2 2>/dev/null
ls shots | grep "^$2" | wc -l
