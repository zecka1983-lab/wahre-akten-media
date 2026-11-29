import sys, subprocess, json, numpy as np, wave
sys.path.insert(0,"/tmp/work/make")
from script import LINES
SR=44100; FPS=24
def load(i):
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"/tmp/work/tts/{i:02d}.mp3","-f","s16le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout
    a=np.frombuffer(raw,dtype=np.int16).astype(np.float32)/32768
    idx=np.where(np.abs(a)>0.012)[0]
    return a[max(0,idx[0]-int(.03*SR)):idx[-1]+int(.08*SR)] if len(idx) else a
GAP=0.22; LEAD=0.35; TAIL=1.2
parts=[np.zeros(int(LEAD*SR),np.float32)]; t=LEAD; tl=[]
for i,(sp,tx,sc) in enumerate(LINES):
    a=load(i); d=len(a)/SR
    tl.append(dict(i=i,sp=sp,text=tx,scene=sc,start=round(t,3),end=round(t+d,3)))
    parts.append(a); parts.append(np.zeros(int(GAP*SR),np.float32)); t+=d+GAP
parts.append(np.zeros(int(TAIL*SR),np.float32)); t+=TAIL-GAP
m=np.concatenate(parts)
m=m/max(1e-6,np.abs(m).max())*0.9
w=wave.open("/tmp/work/master.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((m*32767).astype(np.int16).tobytes()); w.close()
nf=int(len(m)/SR*FPS)+1; win=SR//FPS
env=np.array([np.sqrt(np.mean(m[f*win:(f+1)*win]**2)) if f*win<len(m) else 0 for f in range(nf)])
env=env/np.percentile(env[env>0.003],90)
np.save("/tmp/work/env.npy",np.clip(env,0,1.2))
json.dump(dict(timeline=tl,total=len(m)/SR,fps=FPS),open("/tmp/work/timeline.json","w"),ensure_ascii=False,indent=1)
print("duration %.1fs frames %d"%(len(m)/SR,nf))
for x in tl: print(x["i"],x["sp"],x["scene"],x["start"],x["end"])
