#!/bin/bash
# every state of the ten-storey house in full size, the important ones first ; then the maps of when each part appears
cd /opt/ad; export PYTHONPYCACHEPREFIX=/opt/ad/pyc; P="nice -n 9 bvenv/bin/python scenes/bina.py out/bina"
$P s0,s10 1188 56 gun; $P f 1188 72 gun; $P s10 1188 56 firtina; $P s0 1188 48 firtina; $P s10,f 1188 16 gun map; $P s9,s8,s7,s6,s5,s4,s3,s2,s1 1188 56 gun; $P s9,s8,s7,s6,s5,s4,s3,s2,s1 1188 16 gun map; echo BINATAMAM
