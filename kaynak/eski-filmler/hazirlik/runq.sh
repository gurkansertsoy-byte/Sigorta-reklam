#!/bin/bash
# sequential render queue: executes /opt/ad/q/*.job in name order
cd /opt/ad/scenes; idle=0
while [ $idle -lt 900 ]; do
  j=$(ls /opt/ad/q/*.job 2>/dev/null | head -1)
  if [ -z "$j" ]; then sleep 5; idle=$((idle+5)); continue; fi
  idle=0; n=$(basename $j .job); mv $j /opt/ad/q/$n.run; s=$(date +%s)
  nice -n 5 bash /opt/ad/q/$n.run > /opt/ad/q/$n.log 2>&1; rc=$?
  mv /opt/ad/q/$n.run /opt/ad/q/$n.done; echo "$n rc=$rc $(( $(date +%s)-s ))s rendered=$(grep -c RENDERED /opt/ad/q/$n.log) $(grep -m1 -E 'Error|Traceback' /opt/ad/q/$n.log)" | tee -a /opt/ad/q/summary.txt
done
