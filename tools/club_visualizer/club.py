import numpy as np, subprocess, sys
from PIL import Image, ImageFilter
out,W,H,RW,RH=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
f0,nf=int(sys.argv[6]),int(sys.argv[7])
d=np.load('feat.npz'); spec=d['spec']; rms=d['rms']; FPS=int(d['fps']); NB=spec.shape[1]
sm=np.zeros_like(spec)
for i in range(len(spec)):
    prev=sm[i-1] if i else 0
    sm[i]=np.where(spec[i]>prev,prev+(spec[i]-prev)*0.75,prev+(spec[i]-prev)*0.2)
k=np.array([1,4,6,4,1],np.float32)/16
sm=np.stack([np.convolve(np.pad(r,2,mode='edge'),k,'valid') for r in sm]); sm=np.minimum(sm,1.0)
bassr=sm[:,:8].mean(1); hir=sm[:,30:].mean(1)
slow=np.convolve(np.pad(rms,(45,45),mode='edge'),np.ones(91)/91,'valid'); slow=(slow-slow.min())/(slow.max()-slow.min())
flux=np.maximum(0,np.diff(spec[:,:10].mean(1),prepend=0)); flux=flux/np.percentile(flux,99)
flash=np.zeros_like(flux); last=-99
for i in range(len(flux)):
    flash[i]=flash[i-1]*0.6 if i else 0
    if flux[i]>1.1 and i-last>9: flash[i]=1.0; last=i   # strobe pops, at most ~3/s
asp=RW/RH
ys,xs=np.mgrid[0:RH,0:RW].astype(np.float32)
X=xs/RW*asp; Y=ys/RH; PX=xs/RW
PAL=[((1.0,0.1,0.8),(0.1,0.8,1.0)),((1.0,0.25,0.1),(1.0,0.8,0.2)),((0.2,1.0,0.4),(0.2,0.4,1.0)),((0.6,0.2,1.0),(1.0,0.3,0.6)),((0.1,0.9,1.0),(1.0,0.1,0.3))]
NBEAM=8 if asp>1 else 6
# crowd
rngc=np.random.default_rng(7)
rows=[dict(y=0.80,r=0.050,n=14,col=0.045,amp=0.020),dict(y=0.88,r=0.070,n=10,col=0.02,amp=0.030),dict(y=0.97,r=0.100,n=6,col=0.006,amp=0.040)]
for r in rows:
    r['n']=max(2,int(round(r['n']*min(1,asp/1.78)+0.4)))
    r['x']=(np.arange(r['n'])+rngc.uniform(0.1,0.9,r['n']))/r['n']*asp
    r['ph']=rngc.uniform(0,6.28,r['n']); r['arm']=rngc.random(r['n'])<0.45; r['ax']=rngc.uniform(-1,1,r['n'])
Xc=np.arange(RW,dtype=np.float32)/RW*asp
def heightfield(r,t,b,e):
    top=np.full(RW,9.0,np.float32)
    for j in range(r['n']):
        yc=r['y']-r['amp']*b*(0.6+0.4*np.sin(t*2.1+r['ph'][j]))-0.006*np.sin(t*1.3+r['ph'][j])
        dx=Xc-r['x'][j]; hh=np.sqrt(np.clip(r['r']**2-dx*dx,0,None))
        t_=np.where(np.abs(dx)<r['r'],yc-hh,9.0)
        # shoulders
        sh=np.where(np.abs(dx)<r['r']*1.9,yc+r['r']*0.9-np.clip(np.abs(dx)-r['r']*0.9,0,None)*0.3,9.0)
        top=np.minimum(top,np.minimum(t_,sh))
        if r['arm'][j] and e>0.35:
            raise_=0.5+0.5*np.sin(t*3.0+r['ph'][j])
            ah=r['r']*(2.2+1.6*raise_)
            ax=r['x'][j]+r['ax'][j]*r['r']*1.6+0.03*np.sin(t*3+r['ph'][j])
            dxa=np.abs(Xc-ax); top=np.minimum(top,np.where(dxa<r['r']*0.17,yc-ah+dxa*1.2,9.0))
    return top
vf=f'scale={W}:{H}:flags=lanczos,format=yuv420p'
cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{RW}x{RH}','-r',str(FPS),'-i','-','-vf',vf,'-an','-c:v','libx264','-preset','medium','-crf','21',out]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for f in range(nf):
    gi=f0+f; i=min(gi,len(sm)-1); t=gi/FPS
    b,h,fl,e=bassr[i],hir[i],flash[i],slow[i]
    sec=int(t//16); pal=PAL[sec%len(PAL)]; c1=np.array(pal[0],np.float32); c2=np.array(pal[1],np.float32)
    img=np.zeros((RH,RW,3),np.float32)
    img+=np.array([0.012,0.010,0.03],np.float32)+np.array([0.03,0.02,0.07],np.float32)*(1-Y)[...,None]
    haze=(0.55+0.45*np.sin(X*4+t*0.25)*np.sin(Y*5-t*0.18+1)).astype(np.float32)*(0.5+0.5*Y)
    inten=0.35+0.9*e
    # LED wall
    px0,px1,py0,py1=0.18*asp,0.82*asp,0.14,0.50
    gw,gh=64,24
    cx=np.clip(((X-px0)/(px1-px0)*gw),-1,gw).astype(int); cy=np.clip(((Y-py0)/(py1-py0)*gh),-1,gh).astype(int)
    inpanel=(cx>=0)&(cx<gw)&(cy>=0)&(cy<gh)
    gxx=np.arange(gw); gyy=np.arange(gh)[:,None]
    mode=(sec//2)%3
    barh=sm[i][np.minimum((gxx*NB//gw),NB-1)]*gh*0.95
    if mode==0: cell=(gh-gyy)<barh[None,:]; val=cell*1.0
    elif mode==1: rr=np.sqrt(((gxx-gw/2)/2.0)**2+(gyy-gh/2)**2); val=(0.5+0.5*np.sin(rr*0.9-t*5-b*4))*(0.3+b)
    else: val=(0.5+0.5*np.sin(gxx*0.35+t*3)*np.sin(gyy*0.5-t*2+b*3))*(0.3+0.9*b)
    val=np.broadcast_to(val,(gh,gw)).astype(np.float32)
    mix=(gxx[None,:]/gw)[0]; ccol=c1[None,None,:]*(1-mix[None,:,None])+c2[None,None,:]*mix[None,:,None]
    cellimg=(val[...,None]*ccol*np.ones((gh,1,1),np.float32))
    fx=(X-px0)/(px1-px0)*gw; fy=(Y-py0)/(py1-py0)*gh
    grid=((fx%1>0.12)&(fy%1>0.12)).astype(np.float32)
    led=cellimg[np.clip(cy,0,gh-1),np.clip(cx,0,gw-1)]*(inpanel*grid)[...,None]
    img+=led*(0.5+0.7*inten)+ (inpanel[...,None]*c1*0.02)
    # beams
    blend=np.clip((t-16*(sec+1)+1.5)/1.5,0,1); blend=blend*blend*(3-2*blend)
    def angs(m,j):
        c=(j-(NBEAM-1)/2)
        if m==0: return 0.55*np.sin(t*0.7+j*0.55)
        if m==1: return 0.7*np.sin(t*0.9+j*np.pi)*(1 if j%2 else -1)*0.8-c*0.05
        return c*0.16+0.12*b*np.sign(c+0.01)
    for j in range(NBEAM):
        sx=asp*(j+0.5)/NBEAM
        m0=sec%3; m1=(sec+1)%3
        th=angs(m0,j)*(1-blend)+angs(m1,j)*blend
        dx=X-sx; dy=Y-0.03
        s_,c_=np.sin(th),np.cos(th)
        al=dx*s_+dy*c_; pe=dx*c_-dy*s_
        w=0.02+0.10*np.clip(al,0,None)
        I=np.exp(-(pe/w)**2)*(0.035/w)*(al>0)
        pump=0.25+1.1*sm[i][(j*7+3)%NB]
        col=c1 if j%2==0 else c2
        img+=I[...,None]*col*(pump*inten*0.9)*(0.5+0.8*haze[...,None])
        g=np.exp(-((dx)**2+(Y-0.03)**2)/0.0006)
        img+=g[...,None]*col*1.2
    # lasers
    if h>0.18 and e>0.3:
        for j in range(8):
            th=(j-3.5)*0.17*(1+h)+0.3*np.sin(t*1.4+j)
            sx=asp/2; dx=X-sx; dy=Y-0.03
            s_,c_=np.sin(th),np.cos(th); al=dx*s_+dy*c_; pe=dx*c_-dy*s_
            L=np.exp(-(pe/0.0025)**2)*(al>0)+0.2*np.exp(-(pe/0.015)**2)*(al>0)
            img+=L[...,None]*np.array([0.2,1.0,0.35],np.float32)*h*1.4
    # floor glow
    gl=np.exp(-((Y-0.78)/0.14)**2)
    img+=gl[...,None]*(c1*0.5+c2*0.5)*(0.15+0.5*b)*haze[...,None]
    # crowd
    for r in rows:
        top=heightfield(r,t,b,e)
        m=(Y>top[None,:]); rim=(Y>top[None,:])&(Y<top[None,:]+0.008)
        img=np.where(m[...,None],r['col'],img)
        img+=rim[...,None]*(c1*0.5+c2*0.5)*(0.5+0.6*inten)*0.5
    # strobe + shake
    img+=fl*0.5*np.array([1,1,1],np.float32)*(0.4+0.6*Y[...,None])
    sh=int(round(b*b*3))
    if sh: img=np.roll(img,(sh*(1 if gi%2 else -1)),axis=0)
    # bloom
    u8=(np.clip(1-np.exp(-img*1.5),0,1)*255).astype(np.uint8)
    im=Image.fromarray(u8); bl=im.resize((RW//4,RH//4),Image.BILINEAR).filter(ImageFilter.GaussianBlur(2.5)).resize((RW,RH),Image.BILINEAR)
    res=np.clip(u8.astype(np.float32)/255+0.8*np.asarray(bl,np.float32)/255,0,1)
    vig=1-0.5*(((PX-0.5*1)/0.75)**2+((Y-0.5)/0.8)**2)
    res*=np.clip(vig,0.25,1)[...,None]
    res+=np.random.default_rng(gi).normal(0,0.004,res.shape).astype(np.float32)
    p.stdin.write((np.clip(res,0,1)*255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
