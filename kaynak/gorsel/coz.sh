#!/bin/bash
# coz.sh name…   decodes finished small clips at once, next to the waiting clip model (if the memory runs out, this one is stopped and not the model)
cd /opt/ad; echo 1000 > /proc/self/oom_score_adj; T=$(mktemp /opt/ad/bqXXXX); for n in "$@"; do grep "^$n " bq.txt; done > $T
exec venv/bin/python -c "
import sys,os; sys.path.insert(0,'/opt/ad/src'); import bolge; bolge.BQ='$T'; bolge.dec(bolge.ov.Core()); os.remove('$T'); print('COZDONE',flush=True)"
