#!/bin/bash
# the production line: films listed in rqueue.txt are rendered, then the next clips of mqueue.txt are made (texts -> first pictures -> motion -> small clips -> sharp clips), and so on
# can be started again at any time: a batch that was interrupted (lq.txt) is finished first
cd /opt/ad; L=logs/motion.log; N=${1:-6}
rend() { while [ -s rqueue.txt ]; do f=$(head -n 1 rqueue.txt | tr -d ' '); [ -n "$f" ] && src/renderall.sh "$f" 4 21 >> $L 2>&1; sed -i "0,/^$f *$/{/^$f *$/d}" rqueue.txt; done; }
left() { awk '{print $1"_"$3}' lq.txt | while read a; do [ -e clip/${a}_hd.npy ] || echo $a; done; }
batch() {
  src/ltxtext.sh >> $L 2>&1; venv/bin/python src/lrun.py enc >> $L 2>&1; venv/bin/python src/lrun.py dit >> $L 2>&1 || { echo "MOTIONEXIT $?" >> $L; exit 1; }
  venv/bin/python src/lrun.py dec >> $L 2>&1; J=$(left); for a in $J; do [ -e clip/$a.npy ] && echo $a; done | xargs -r -P 2 -n 1 venv/bin/python src/cliphd.py 2>&1 | grep -v HDDONE >> $L; for a in $J; do [ -e clip/${a}_hd.npy ] && rm -f clip/$a.npy; done; echo "BATCHDONE $(echo $J) $(date +%H:%M)" >> $L
}
rend; [ -s lq.txt ] && [ -n "$(left)" ] && batch
while [ -s mqueue.txt ] || [ -s rqueue.txt ]; do
  rend
  if [ -s mqueue.txt ]; then head -n $N mqueue.txt > lq.txt; sed -i "1,${N}d" mqueue.txt; batch; fi
done
echo "LINEDONE $(date +%H:%M)" >> $L
