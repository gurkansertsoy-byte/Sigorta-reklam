#!/bin/bash
# watch.sh name fps cols -> contact sheets of the finished file + stream facts
f=/opt/ad/final/$1.mp4; o=/opt/ad/out/watch_$1; rm -f ${o}_*.jpg
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,bit_rate,color_space -of compact=p=0 $f
ffmpeg -v error -y -i $f -vf "fps=$2,scale=230:-2:flags=area,drawtext=text='%{pts\:hms}':fontsize=16:fontcolor=yellow:x=5:y=5:fontfile=/opt/ad/ttf/$(ls /opt/ad/ttf | grep -i 'barlow.*600\|barlow.*700' | head -1),tile=$3x$4:padding=3" -q:v 3 ${o}_%d.jpg
ls ${o}_*.jpg
