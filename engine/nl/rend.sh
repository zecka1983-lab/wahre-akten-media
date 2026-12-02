D=$(python3 -c "import json;print(json.load(open('timeline_draft.json'))['duration'])")
node render.js video q1.mp4 0 127 & node render.js video q2.mp4 127 254 & node render.js video q3.mp4 254 $D & wait
printf "file q1.mp4\nfile q2.mp4\nfile q3.mp4\n" > cat.txt
ffmpeg -v error -y -f concat -i cat.txt -i final_audio.wav -map 0:v -map 1:a -c:v libx264 -crf 22 -preset fast -c:a aac -b:a 192k -af loudnorm=I=-14:TP=-1 -shortest /home/user/nosferatu_long_draft.mp4
ffmpeg -v error -y -i /home/user/nosferatu_long_draft.mp4 -vf scale=1280:720 -c:v libx264 -crf 28 -preset veryfast -c:a aac -b:a 128k /home/user/nosferatu_long_draft_preview.mp4
echo ALLDONE
