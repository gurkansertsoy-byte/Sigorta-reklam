#!/bin/bash
# one big model at a time: photo service (until it reads DUR in kq.txt), then the waiting texts and clips (bq.txt), and so on. /opt/ad/ystop ends it.
cd /opt/ad; export PYTHONPYCACHEPREFIX=/opt/ad/pyc
[ -n "$1" ] && { while kill -0 $1 2>/dev/null && ! grep -q "$2" logs/kserve.log; do sleep 1; done; kill $1 2>/dev/null; sleep 1; }
while [ ! -e ystop ]; do
  if [ -s bq.txt ]; then
    K=$(awk '$1!="" && $1!~/^#/{print $8}' bq.txt | sort -u | while read k; do [ -e cond/ltx_$k.npy ] || echo $k; done)
    # if the text model has to be loaded at all, it also does the texts of the films that still wait in bsira.txt
    [ -n "$K" ] && [ -s bsira.txt ] && K=$( (echo "$K"; F=$(paste -sd'|' bsira.txt); PYTHONPATH=src python3 src/parca.py | grep -E "^($F) " | awk '{print $8}' | while read k; do [ -e cond/ltx_$k.npy ] || echo $k; done) | sort -u)
    [ -n "$K" ] && echo "$K" | xargs -n 17 nice -n 3 venv/bin/python src/metin.py >> logs/metin.log 2>&1
    for s in enc dit dec; do nice -n 3 venv/bin/python src/bolge.py $s >> logs/bolge.log 2>&1; done
  fi
  [ -e ystop ] && break
  # every clip of bq.txt is finished: the next film of bsira.txt (one film number or clip name per line) comes in
  if [ -s bsira.txt ] && ! awk '$1!="" && $1!~/^#/{print $1}' bq.txt | while read k; do [ -e clip/$k.npy ] || echo $k; done | grep -q .; then
    F=$(head -1 bsira.txt); sed -i 1d bsira.txt; PYTHONPATH=src python3 src/parca.py | grep -E "^($F) " > bq.tmp; [ -s bq.tmp ] && mv bq.tmp bq.txt && echo "NEXT $F" >> logs/bolge.log
  fi
  if [ -s kq.txt ]; then nice -n 3 venv/bin/python src/kserve.py >> logs/kserve.log 2>&1; fi; sleep 2
done
