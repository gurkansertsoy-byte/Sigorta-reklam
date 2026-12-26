#!/bin/bash
# everything that is left, one step after the other (never two big models in memory at once). logs/zincir.log: START/END(exit code) of every step
cd /opt/ad; export PYTHONPYCACHEPREFIX=/opt/ad/pyc; py="nice -n 3 venv/bin/python"; L=logs/zincir.log
run(){ echo "$(date -u +%H:%M:%S) START $*" >> $L; $py "$@" >> logs/zincir_out.log 2>&1; echo "$(date -u +%H:%M:%S) END($?) $*" >> $L; }
while pgrep -f 'src/bolge60\.py' >/dev/null; do sleep 2; done
for a in "$@"; do case $a in
  hazir) run src/bolge.py dec f1_berber f8_ara112 f1_aile f8_ucgen; run src/bolge60.py f1_berber f8_ara112 f1_aile f8_ucgen;;
  4) rm -rf fcache/04-isyeri; run comp/film.py 4;;
  2) run comp/tazele.py 2 5.0 12.9; run comp/yama.py 2 0 12.85;;
  1) run src/bolge60.py f1_berberb; run comp/yama.py 1 12.5 15.3;;
  8) run comp/yama.py 8 7.5 10.85; mv out/08-kaza-aninda.mp4 out/y8a.mp4; run comp/yama.py 8 14.95 16.0 out/y8a.mp4;;
  12) run src/bolge.py dec f12_bisiklet; run src/bolge60.py f12_bisiklet f12_cizgi; run comp/yama.py 12 0 3.45;;
  model) run src/bolge.py dit; run src/bolge.py dec;;
  6) run src/bolge60.py f6_kapi; run comp/tazele.py 6 0 2.8 13.7 16.6; run comp/film.py 6;;
  11) run src/bolge60.py f11_yurub; run comp/tazele.py 11 7.4 11.8; run comp/film.py 11;;
  7) run src/bolge60.py f7_telefon; run comp/tazele.py 7 3.7 99; run comp/film.py 7;;
esac; done
echo "$(date -u +%H:%M:%S) ZINCIRBITTI" >> $L
