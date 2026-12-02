D=$(python3 -c "import json;print(json.load(open('timeline_draft.json'))['duration'])")
node render.js video q1.mp4 0 137 & node render.js video q2.mp4 137 274 & node render.js video q3.mp4 274 $D & wait
printf "file q1.mp4\nfile q2.mp4\nfile q3.mp4\n" > cat.txt; echo RENDERDONE
