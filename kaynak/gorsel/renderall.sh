#!/bin/bash
# renderall.sh "f1 f2 …" [procs] : films with sound into out/film
cd /opt/ad; mkdir -p out/film; N=(x 01-tanitim 02-kasko 03-konut 04-isyeri 05-saglik 06-26-sirket 07-police-yenileme 08-kaza-aninda 09-dask 10-dogum 11-tup-bebek 12-hayat)
for f in $1; do i=${f#f}; n=${N[$i]}; t=$(date +%s); venv/bin/python comp/filmler.py render $f out/film/$n.tmp.mp4 wav/$n.wav ${2:-4} ${3:-18} > logs/r_$f.log 2>&1 && mv out/film/$n.tmp.mp4 out/film/$n.mp4 && echo "RENDERDONE $f $(( $(date +%s)-t ))s" || echo "RENDERFAIL $f"; done
