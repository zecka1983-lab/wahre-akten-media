for n in kopfH schreckH hkbliebH hkspurenH; do
  D=$(python3 -c "import json;print(json.load(open('timeline_$n.json'))['duration'])"); H=$(python3 -c "print($D/2)")
  MODE=v DATA=data_$n.js node render.js video s_${n}_1.mp4 0 $H & MODE=v DATA=data_$n.js node render.js video s_${n}_2.mp4 $H $D & wait
  printf "file s_${n}_1.mp4\nfile s_${n}_2.mp4\n" > cat_$n.txt
  ffmpeg -v error -y -f concat -i cat_$n.txt -i final_audio_$n.wav -map 0:v -map 1:a -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 256k -af loudnorm=I=-14:TP=-1 -shortest -movflags +faststart /home/user/upload/short_${n%H}_helmut.mp4
  echo "DONE $n"
done
echo HELMUTDONE
