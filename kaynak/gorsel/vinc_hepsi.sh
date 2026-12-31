#!/bin/bash
# film 14: all pictures of the tower crane (the fixed mast once, the turning part for every moment of both scenes)
cd /opt/ad; for h in gun firtina; do nice -n 5 bvenv/bin/python scenes/vinc.py out/vinc_$h $h sabit 1188 2272 48 $h; nice -n 5 bvenv/bin/python scenes/vinc.py out/vinc_$h $h 0-151 1188 2272 24 $h; done; echo VINCTAMAM
