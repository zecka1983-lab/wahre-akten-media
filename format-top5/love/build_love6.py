import os, subprocess, numpy as np, cv2
from PIL import Image
SP="/tmp/claude-0/s/159616377518/scratchpad"; B=SP+"/ex2/видео"
W,H,FPS=1080,1920,30
HOOK_F=124
TOTAL=round(67.16*FPS)
D={"jolie":"Брэд Питт и Анджелина","aniston":"Брэд Питт и Дженнифер","law":"Джуд","kristen":"Кристен","arnold":"Арнольд","depp":"Джонни"}
def path(k,n):
    d=[x for x in os.listdir(B) if x.startswith(D[k])][0]
    f=[x for x in os.listdir(f"{B}/{d}") if x.split("_")[1]==n][0]
    return f"{B}/{d}/{f}"
PLAN=[
 [("aniston","169",4.133),("aniston","247",8.0),("jolie","189",10.8),("jolie","197",14.0),("jolie","203",17.0)],
 [("law","229",20.6),("law","197",24.0),("law","179",28.0)],
 [("kristen","199",31.7),("kristen","209",35.2),("kristen","228",39.5)],
 [("arnold","195",43.5),("arnold","211",46.7),("arnold","245",50.2)],
 [("depp","243",53.6),("depp","193",57.0),("depp","258",61.0),("depp","177",64.0)],
]
ENDS=[20.6,31.7,43.5,53.6,67.16]
yn=cv2.FaceDetectorYN_create(SP+"/sr/yunet.onnx","",(320,320),0.8,0.3,5000)
sr=cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel(SP+"/sr/FSRCNN_x4.pb"); sr.setModel("fsrcnn",4)

import math
from PIL import ImageDraw
RNG=np.random.default_rng(7)
_yy,_xx=np.mgrid[0:H,0:W].astype(np.float32)
_r=np.sqrt(((_xx-W/2)/(W/2))**2+((_yy-H/2)/(H/2))**2)
VIG=(1.0-0.30*np.clip(_r-0.35,0,None)**1.6).astype(np.float32)
RED=(240,40,40)
def ring(fr,k,cx,cy,rx,ry):
    t=k/FPS; a=min(1,max(0,(t-0.6)/0.7)); a=a*a*(3-2*a)
    if a>0:
        ImageDraw.Draw(fr).arc((cx-rx,cy-ry,cx+rx,cy+ry),start=-90,end=-90+360*a,fill=RED,width=11)

def ease(x): return x*x*(3-2*x)
def load(p):
    im=Image.open(p).convert("RGB"); sc=1.0
    if im.width<600:
        a=sr.upsample(cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)); im=Image.fromarray(cv2.cvtColor(a,cv2.COLOR_BGR2RGB)); sc=4.0
    bgr=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR); dsc=1.0
    if max(bgr.shape[:2])>1600: dsc=1600/max(bgr.shape[:2]); bgr=cv2.resize(bgr,None,fx=dsc,fy=dsc)
    yn.setInputSize((bgr.shape[1],bgr.shape[0])); _,det=yn.detect(bgr)
    fs=[] if det is None else [tuple(float(v)/dsc for v in d[:4]) for d in det]
    fs=sorted(fs,key=lambda f:-f[2]*f[3])
    if not len(fs): return im,(im.width*0.5,im.height*0.3,im.width*0.35,im.width*0.35),None
    sel=[fs[0]]+[f for f in fs[1:2] if f[2]*f[3]>0.35*fs[0][2]*fs[0][3]]
    def un(sel):
        x0=min(f[0] for f in sel); y0=min(f[1] for f in sel); x1=max(f[0]+f[2] for f in sel); y1=max(f[1]+f[3] for f in sel)
        return ((x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0)
    s=max(W/im.width,H/im.height); bw=W/s
    pu=un(sel); u=pu
    if u[2]*1.08>bw: u=un(sel[:1])     # pair does not fit the portrait window -> keep the main face whole
    return im,u,(pu if len(sel)>1 and pu[2]*1.08<=bw*1.0 else None)
def render(ff,im,face,n,idx,pair=None,block_start=False):
    iw,ih=im.size; s=max(W/iw,H/ih); bw,bh=W/s,H/s
    fcx,fcy,fw,fh=face
    zmax=[1.10,1.06][idx%2]
    zmax=max(1.0,min(zmax,bw/(fw*1.12),bh/(fh*1.3)))   # keep faces fully inside the window
    print('zmax',round(zmax,3),end=' ')
    sgn=1 if idx%2==0 else -1
    for k in range(n):
        p=ease(k/max(1,n-1)); z=1.0+(zmax-1.0)*p
        ww,wh=min(bw/z,iw),min(bh/z,ih)
        lock=(z-1.0)/max(1e-6,(zmax-1.0))*0.6+0.4 if zmax>1.0 else 0.6
        cx=(iw/2)*(1-lock)+fcx*lock; cy=(ih/2)*(1-lock)+(fcy+0.12*wh)*lock
        amp=1.0 if zmax>=1.04 else 2.2
        cx+=sgn*(p-0.5)*0.05*amp*ww; cy+=(0.5-p)*0.035*amp*wh
        x0=max(0.0,min(max(cx-ww/2,0),iw-ww)); y0=max(0.0,min(max(cy-wh/2,0),ih-wh))
        fr=im.resize((W,H),Image.BICUBIC,box=(x0,y0,x0+ww,y0+wh))
        if pair is not None:
            sc=W/ww; pcx=(pair[0]-x0)*sc; pcy=(pair[1]-y0)*sc; rx=pair[2]*sc*0.5*1.15+40; ry=pair[3]*sc*0.5*1.55+40
            if pcx-rx>10 and pcx+rx<W-10 and pcy-ry>10 and pcy+ry<H-10: ring(fr,k,pcx,pcy,rx,ry)
        arr=np.asarray(fr,dtype=np.float32)*VIG[...,None]+RNG.normal(0,1.3,(H,W,1)).astype(np.float32)
        if idx>0 and k<4:
            al=[0.55,0.30,0.14,0.05][k] if block_start else [0.30,0.15,0.06,0.02][k]
            arr=arr*(1-al)+255*al
        ff.stdin.write(np.clip(arr,0,255).astype(np.uint8).tobytes())
ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","medium","-crf","14","-pix_fmt","yuv420p",SP+"/photos_love6.mp4"],stdin=subprocess.PIPE)
frame=HOOK_F; idx=0
for bi,block in enumerate(PLAN):
    for i,(k,n,t0) in enumerate(block):
        t1=block[i+1][2] if i+1<len(block) else ENDS[bi]
        f0=frame; f1=TOTAL if (bi==4 and i+1==len(block)) else round(t1*FPS)
        im,face,pu=load(path(k,n)); render(ff,im,face,f1-f0,idx,pair=(pu if i==0 else None),block_start=(i==0)); frame=f1; idx+=1
        print(k,n,f0,f1,[round(v) for v in face],flush=True)
ff.stdin.close(); ff.wait(); print("frames",frame-HOOK_F,"expected",TOTAL-HOOK_F)
