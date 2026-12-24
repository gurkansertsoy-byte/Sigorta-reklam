#!/bin/bash
# motion descriptions -> text states for the video model (needs about 10 GB, so never next to the picture service)
cd /opt/ad; while pgrep -f 'comp/filmler.py render|src/precache.py' >/dev/null; do sleep 2; done; L=../models/ltx; [ -z "$1" ] && { [ "$(venv/bin/python src/hareket.py write)" = 0 ] && { echo LTXTEXTDONE; exit; }; }       # with an argument: use ltx_list.txt as it is
SD_LTX_LIST=/opt/ad/ltx_list.txt ../sdbuild/bin/sd-cli -M vid_gen --diffusion-model $L/ltx-2.3-22b-distilled-1.1-Q4_K_M.gguf --vae $L/video_vae.safetensors --llm $L/gemma-3-12b-it-Q4_K_M.gguf --embeddings-connectors $L/connectors.safetensors --mmap --disable-prefetch --cfg-scale 1 -p x -W 64 -H 64 --video-frames 9 -t 4 -o /opt/ad/out/x.webm > logs/ltxtext.log 2>&1
echo "exit $?"; venv/bin/python src/hareket.py collect; echo LTXTEXTDONE
