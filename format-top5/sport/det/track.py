import json,numpy as np,math
from PIL import Image,ImageDraw
SP="/tmp/claude-0/s/159616377518/scratchpad"; W,H=1080,1920
def iou(a,b):
    ax,ay,aw,ah=a;bx,by,bw,bh=b
    ix=max(0,min(ax+aw,bx+bw)-max(ax,bx)); iy=max(0,min(ay+ah,by+bh)-max(ay,by))
    i=ix*iy; return i/(aw*ah+bw*bh-i+1e-9)
def ma(v,k):
    v=np.asarray(v,float); p=k//2; vp=np.pad(v,(p,p),mode='edge'); return np.convolve(vp,np.ones(k)/k,mode='valid')
def track(idx,start=None):
    dt=json.load(open(f"{SP}/det/s{idx}.json")); n=len(dt)
    d0=sorted(dt[0],key=lambda b:-b[2]*b[3]); cur=tuple(d0[start or 0][:4]); out=[]; miss=0
    for k in range(n):
        best=None;bs=0
        for b in dt[k]:
            bb=tuple(b[:4]); ar=(bb[2]*bb[3])/(cur[2]*cur[3])
            if ar<0.5 or ar>2.0: continue
            c1=(bb[0]+bb[2]/2,bb[1]+bb[3]/2); c0=(cur[0]+cur[2]/2,cur[1]+cur[3]/2)
            dist=math.hypot(c1[0]-c0[0],c1[1]-c0[1])/max(cur[2],cur[3])
            s=iou(bb,cur)+max(0,0.6-dist)
            if s>bs: bs=s;best=bb
        if best is not None and bs>0.25: cur=best; miss=0
        else: miss+=1
        out.append(cur)
    a=np.array(out,float)
    cx=ma(a[:,0]+a[:,2]/2,9); cy=ma(a[:,1]+a[:,3]/2,9); w=ma(a[:,2],21); h=ma(a[:,3],21)
    return np.stack([cx,cy,w,h],1)
def oval(im,box,frac,a=255):
    cx,cy,w,h=box
    ry=h/2+34; rx=max(w/2+34,ry*0.5)
    ry=min(ry,880); 
    S=2; pad=40
    x0=int(cx-rx-pad);y0=int(cy-ry-pad);x1=int(cx+rx+pad);y1=int(cy+ry+pad)
    L=Image.new("RGBA",((x1-x0)*S,(y1-y0)*S),(0,0,0,0)); d=ImageDraw.Draw(L)
    bb=[(cx-rx-x0)*S,(cy-ry-y0)*S,(cx+rx-x0)*S,(cy+ry-y0)*S]
    end=270
    d.arc(bb,-90,end,fill=(0,0,0,a),width=22*S//1); d.arc([bb[0]+2*S,bb[1]+2*S,bb[2]-2*S,bb[3]-2*S],-90,end,fill=(235,38,38,a),width=10*S)
    L=L.resize((x1-x0,y1-y0),Image.LANCZOS)
    im=im.copy(); im.paste(L,(x0,y0),L); return im
