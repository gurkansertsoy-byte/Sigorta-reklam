#!/bin/bash
# finished films with the whole computer and all of its memory, then the picture models go on:  film.sh 1 2 ...
# the photo service is closed (its unfinished job goes back to the front of the queue); clips go on later from their last finished step
cd /opt/ad; export PYTHONPYCACHEPREFIX=/opt/ad/pyc
for p in $(pgrep -f 'bash src/yonet.sh'); do [ $p != $$ ] && kill $p; done
if pgrep -f 'src/kserve\.py' >/dev/null; then pkill -f 'src/kserve\.py'; sleep 1; [ -s kq.now ] && python3 src/kq.py front "$(cat kq.now)" >/dev/null; fi; rm -f kq.now
pkill -f 'src/(bolge|metin)\.py'; sleep 1
for f in "$@"; do venv/bin/python comp/film.py $f > logs/film$f.log 2>&1; echo "FILM $f $(tail -1 logs/film$f.log | cut -c1-120)"; done
echo FILMDONE; exec bash src/yonet.sh >> logs/yonet.log 2>&1
