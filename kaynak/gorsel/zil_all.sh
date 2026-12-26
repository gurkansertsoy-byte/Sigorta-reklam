#!/bin/bash
# all bell-panel passes in five slices (keeps memory low)
cd /opt/ad
for p in a b c; do for z in "-12.98 -10.40" "-10.40 -7.60" "-7.60 -4.80" "-4.80 -2.00" "-2.00 0.65"; do set -- $z; o=out/zil/${p}_$1.exr; [ -s $o ] && continue; t=$(date +%s); nice -n 12 bvenv/bin/python scenes/zil.py $p 560 40 $o $1 $2 > logs/zil_$p.log 2>&1; echo "$p $z $(( $(date +%s)-t ))s"; done; done; echo ALLDONE
