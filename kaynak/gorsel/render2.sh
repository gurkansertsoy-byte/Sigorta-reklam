#!/bin/bash
# calendar (film 7), then the end-card logo
cd /opt/ad; P=venv/bin/python
nice -n 15 $P scenes/takvim.py 576 1024 16 out/takvim2 0-90 > logs/takvim.log 2>&1; echo TAKVIMDONE >> logs/zil_all.log
nice -n 15 $P scenes/shot_logo.py 720 1280 20 out/logo 0-999:2 > logs/logo.log 2>&1; echo LOGODONE >> logs/zil_all.log
