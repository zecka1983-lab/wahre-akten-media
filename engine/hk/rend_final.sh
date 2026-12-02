until grep -q STARSDONE ../stars/mv.log 2>/dev/null; do sleep 30; done
D=$(python3 -c "import json;print(json.load(open('timeline_el.json'))['duration'])")
node render.js video g1.mp4 0 180 & node render.js video g2.mp4 180 360 & node render.js video g3.mp4 360 $D & wait
printf "file g1.mp4\nfile g2.mp4\nfile g3.mp4\n" > catg.txt
ffmpeg -v error -y -f concat -i catg.txt -i final_audio.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 256k -af loudnorm=I=-14:TP=-1 -shortest -movflags +faststart /home/user/upload/YouTube_LONG_Hinterkaifeck.mp4
echo HKDONE
