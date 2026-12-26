#!/bin/bash
# the quiet clips of bq.txt (parca.SAKIN), batch by batch: photo -> latents, clip model, pictures, 60 pictures a second.   logs/zincir.log: START/END(exit code) of every step
cd /opt/ad; export PYTHONPYCACHEPREFIX=/opt/ad/pyc PYTHONPATH=src; L=logs/zincir.log; O=logs/sakin_out.log
run(){ echo "$(date -u +%H:%M:%S) START $*" >> $L; nice -n 0 venv/bin/python "$@" >> $O 2>&1; echo "$(date -u +%H:%M:%S) END($?) $*" >> $L; }
run src/bolge.py enc      # (clips named …f: copy _z0 and _zs of the same scene instead, they are the same)
for tur in $(seq 30); do
  k=0; for n in $(awk '{print $1}' bq.txt); do [ -f clip/${n}_z.npy ] || k=1; done; [ $k = 0 ] && break
  run src/bolge.py dit; run src/bolge.py dec
done
echo "$(date -u +%H:%M:%S) SAKINBITTI" >> $L
