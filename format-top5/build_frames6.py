import os, json, subprocess, numpy as np, cv2
from PIL import Image
SP="/tmp/claude-0/s/159616377518/scratchpad"; EX=SP+"/ex"
W,H,FPS=1080,1920,30
HOOK_F=80
TOTAL=round(70.71*FPS)
faces=json.load(open(SP+"/faces.json"))
sr=cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel(SP+"/sr/FSRCNN_x4.pb"); sr.setModel("fsrcnn",4)

# (dir prefix, file key, face index or manual box, start time)
PLAN=[
 ("Zoe",[("imgi_145",None,2.667),("imgi_199",2,5.4),("imgi_163",0,8.0),("imgi_188",0,10.6),("imgi_148",1,13.2),("imgi_160",1,15.8)],18.42),
 ("Tammy",[("imgi_126",0,18.42),("imgi_115",0,21.1),("imgi_143",0,23.7),("imgi_117",0,26.3),("imgi_127",0,29.0)],31.7),
 ("Daniel",[("imgi_162",0,31.7),("imgi_204",0,34.5),("imgi_212",0,37.4),("imgi_183",0,40.4),("imgi_185",0,43.2)],45.78),
 ("Vernon",[("VJones.jpg",0,45.78),("VJones4",0,47.8),("VJones2",0,49.8),("VJones3",0,51.8),("VJones1",0,53.7),("VJones6",0,55.6)],57.56),
 ("Joe",[("imgi_133",0,57.56),("imgi_142",0,60.2),("imgi_139",0,62.8),("imgi_161",0,65.4),("Screenshot_2",0,68.0)],70.71),
]
MANUAL={"imgi_145":(460,300,260,260)}
def find(p,k):
    d=[x for x in os.listdir(EX) if x.startswith(p)][0]
    f=[x for x in os.listdir(f"{EX}/{d}") if k in x][0]
    return d,f
def ease(x): return x*x*(3-2*x)

def load(p,k,fi):
    d,f=find(p,k)
    im=Image.open(f"{EX}/{d}/{f}").convert("RGB")
    fb=faces[f"{d}/{f}"]["faces"]
    if k in MANUAL: box=MANUAL[k]
    else: box=fb[fi]
    sc=1.0
    if im.width<600:
        a=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
        a=sr.upsample(a); im=Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2RGB)); sc=4.0
    fx,fy,fw,fh=[v*sc for v in box]
    return im,(fx+fw/2,fy+fh/2,fw,fh)

def render(ff,im,face,n,idx):
    iw,ih=im.size
    s=max(W/iw,H/ih)
    bw,bh=W/s,H/s                      # source window at zoom 1
    fcx,fcy=face[0],face[1]
    zmax=[1.13,1.06][idx%2]
    zin=True
    for k in range(n):
        p=ease(k/max(1,n-1))
        z=1.0+(zmax-1.0)*(p if zin else 1-p)
        ww,wh=bw/z,bh/z
        # centre: face-weighted, face sits in upper-middle of the frame; more face-lock as zoom grows
        lock=(z-1.0)/(zmax-1.0)*0.6+0.4
        cx=(iw/2)*(1-lock)+fcx*lock
        cy=(ih/2)*(1-lock)+(fcy+0.10*wh)*lock
        # drift for movement (pan)
        drift=(p-0.5)*0.03*ww*1
        cx+=drift
        ww=min(ww,iw); wh=min(wh,ih)
        x0=max(0.0,min(max(cx-ww/2,0),iw-ww)); y0=max(0.0,min(max(cy-wh/2,0),ih-wh))
        fr=im.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+ww,y0+wh))
        ff.stdin.write(fr.tobytes())

ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
 "-c:v","libx264","-preset","medium","-crf","14","-pix_fmt","yuv420p",SP+"/photos6.mp4"],stdin=subprocess.PIPE)
frame=HOOK_F; idx=0
for p,photos,pend in PLAN:
    for i,(k,fi,t0) in enumerate(photos):
        t1=photos[i+1][2] if i+1<len(photos) else pend
        f0=frame; f1=TOTAL if (p=="Joe" and i+1==len(photos)) else round(t1*FPS)
        im,face=load(p,k,fi) if fi is not None else load(p,k,0)
        render(ff,im,face,f1-f0,idx); frame=f1; idx+=1
        print(p,k,f0,f1,flush=True)
ff.stdin.close(); ff.wait(); print("frames",frame-HOOK_F)
