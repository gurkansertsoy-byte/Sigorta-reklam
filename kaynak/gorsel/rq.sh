#!/bin/bash
# render queue: films listed in rqueue.txt, one after another; ends when the list is empty and rqstop exists
cd /opt/ad
while true; do
  f=$(head -n 1 rqueue.txt 2>/dev/null | tr -d ' ')
  if [ -z "$f" ]; then [ -e rqstop ] && break; sleep 2; continue; fi
  sed -i 1d rqueue.txt; nice -n 10 src/renderall.sh "$f" ${1:-2} ${2:-21}
done
echo RQDONE
