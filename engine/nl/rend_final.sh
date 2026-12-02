D=$(python3 -c "import json;print(json.load(open('timeline_el.json'))['duration'])")
node render.js video f1.mp4 0 162 & node render.js video f2.mp4 162 324 & node render.js video f3.mp4 324 $D & wait
printf "file f1.mp4\nfile f2.mp4\nfile f3.mp4\n" > catf.txt
mkdir -p /home/user/upload
ffmpeg -v error -y -f concat -i catf.txt -i final_audio.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 256k -af loudnorm=I=-14:TP=-1 -shortest /home/user/upload/01_YouTube_LONG_Nosferatu.mp4
echo FINALDONE
