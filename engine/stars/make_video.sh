#!/bin/bash
# usage: make_video.sh OUTPUT.mp4  — renders scene in 3 parallel chunks and muxes final_audio.wav
set -e
cd "$(dirname "$0")"
OUT=$1
D=$(python3 -c "import json;print(json.load(open('timeline.json'))['duration'])")
node check.js
node render.js video part1.mp4 30 0 28 > p1.log 2>&1 &
node render.js video part2.mp4 30 28 56 > p2.log 2>&1 &
node render.js video part3.mp4 30 56 $D > p3.log 2>&1 &
wait
grep -h done p1.log p2.log p3.log
printf "file 'part1.mp4'\nfile 'part2.mp4'\nfile 'part3.mp4'\n" > parts.txt
ffmpeg -v error -y -f concat -safe 0 -i parts.txt -c copy video_noaudio.mp4
ffmpeg -v error -y -i video_noaudio.mp4 -i final_audio.wav -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
ls -la "$OUT"
