#!/bin/bash
# every finished picture becomes a film plate (upscale + depth); stops with the picture service
cd /opt/ad
while true; do nice -n 10 venv/bin/python src/prep.py new >> logs/prep.log 2>&1; [ -e kstop ] && ! pgrep -f kserve.py >/dev/null && break; sleep 15; done; echo PREPEND >> logs/prep.log
