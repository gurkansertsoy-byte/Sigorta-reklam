#!/bin/bash
# one big model at a time: photo service (until it reads DUR in kq.txt), then the waiting texts and clips (bq.txt), and so on. /opt/ad/ystop ends it.
cd /opt/ad; export PYTHONPYCACHEPREFIX=/opt/ad/pyc
[ -n "$1" ] && { while kill -0 $1 2>/dev/null && ! grep -q "$2" logs/kserve.log; do sleep 1; done; kill $1 2>/dev/null; sleep 1; }
while [ ! -e ystop ]; do
  if [ -s bq.txt ]; then
    K=$(awk '$1!="" && $1!~/^#/{print $8}' bq.txt | sort -u | while read k; do [ -e cond/ltx_$k.npy ] || echo $k; done)
    [ -n "$K" ] && echo "$K" | xargs -n 17 nice -n 3 venv/bin/python src/metin.py >> logs/metin.log 2>&1
    for s in enc dit dec; do nice -n 3 venv/bin/python src/bolge.py $s >> logs/bolge.log 2>&1; done
  fi
  [ -e ystop ] && break
  if [ -s kq.txt ]; then nice -n 3 venv/bin/python src/kserve.py >> logs/kserve.log 2>&1; fi; sleep 2
done
