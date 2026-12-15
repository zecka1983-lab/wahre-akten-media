import subprocess,re,sys,json,glob
R="/tmp/claude-0/s/159616377518/scratchpad/yen/"
out={}
for p in sorted(glob.glob(R+"видео/*/*.mp4")):
    r=subprocess.run(["ffmpeg","-hide_banner","-i",p,"-vf","fps=12,scale=320:-2,select='gt(scene,0.22)',showinfo,blackdetect=d=0.04:pix_th=0.12","-an","-f","null","-"],capture_output=True,text=True).stderr
    cuts=[float(x) for x in re.findall(r"pts_time:([\d.]+)",r)]
    blk=[(float(a),float(b)) for a,b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)",r)]
    out[p.split("/")[-1]]={"cuts":cuts,"black":blk}; print(p.split("/")[-1],len(cuts),len(blk),flush=True)
json.dump(out,open(R+"scenes.json","w"))
