#!/bin/bash
# upload-size renders: crf 20, max 10 Mbps
cd /opt/ad
for x in "$@"; do set -- $x; s=$(date +%s); nice -n 4 ./venv/bin/python comp/films.py render $1 final/$2.mp4 wav/$2.wav 4 20 > final/$2.log 2>&1; echo "$2 rc=$? $(( $(date +%s)-s ))s $(stat -c %s final/$2.mp4 2>/dev/null) v2" >> final/summary.txt; done
