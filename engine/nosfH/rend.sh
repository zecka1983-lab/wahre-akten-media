until grep -q HELMUTDONE ../nl/rh.log; do sleep 20; done
D=$(python3 -c "import json;print(json.load(open('timeline.json'))['duration'])")
node render.js video p1.mp4 0 28 & node render.js video p2.mp4 28 56 & node render.js video p3.mp4 56 $D & wait
printf "file p1.mp4\nfile p2.mp4\nfile p3.mp4\n" > cat.txt
ffmpeg -v error -y -f concat -i cat.txt -i final_audio.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 256k -af loudnorm=I=-14:TP=-1 -shortest -movflags +faststart /home/user/upload/short_dracula_helmut.mp4
echo DRACDONE
