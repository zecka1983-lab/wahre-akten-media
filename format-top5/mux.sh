#!/bin/bash
# Final assembly. Inputs: hook video (muted here), photos6.mp4 (build_frames6.py), voice wav (untouched), click.wav, subs3.ass (build_subs3.py)
# Hook = first 80 frames (to the start of "Platz fünf"), video only. Voice track runs from 0 unchanged.
# Click times (ms) = start of each star's block. Adjust adelay values per script.
V=hook.mp4; A=voice.wav
ffmpeg -y -i $V -i photos6.mp4 -i $A -i click.wav -filter_complex "\
[0:v]trim=end_frame=80,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,fps=30,format=yuv420p[hv];\
[1:v]setpts=PTS-STARTPTS,fps=30,format=yuv420p[pv];[hv][pv]concat=n=2:v=1:a=0[cv];\
[cv]ass=subs3.ass:fontsdir=/usr/share/fonts/opentype/inter[v];\
[2:a]aformat=sample_rates=44100:channel_layouts=stereo[va];\
[3:a]asplit=5[k1][k2][k3][k4][k5];\
[k1]adelay=2667|2667[d1];[k2]adelay=18420|18420[d2];[k3]adelay=31700|31700[d3];[k4]adelay=45780|45780[d4];[k5]adelay=57560|57560[d5];\
[va][d1][d2][d3][d4][d5]amix=inputs=6:normalize=0:duration=first[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart out.mp4
