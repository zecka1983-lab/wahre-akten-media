set -e
until grep -q ESRDONE esr1.log; do sleep 15; done
cp shots.js shots_sd.js
sed -i 's#"dir": "shots/#"dir": "shots_hd/#g' shots.js
D=$(python3 -c "import json;print(json.load(open('timeline.json'))['duration'])")
node render.js video p1.mp4 0 21 & node render.js video p2.mp4 21 42 & node render.js video p3.mp4 42 $D & wait
printf "file p1.mp4\nfile p2.mp4\nfile p3.mp4\n" > cat.txt
ffmpeg -v error -y -f concat -i cat.txt -i final_audio.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1 -c:a aac -b:a 256k -shortest /home/user/nosferatu_v2_hd.mp4
ffmpeg -v error -y -i /home/user/nosferatu_v2_hd.mp4 -c:v libx264 -crf 26 -preset fast -c:a copy /home/user/nosferatu_v2_hd_preview.mp4
echo HDDONE
