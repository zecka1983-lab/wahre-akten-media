import subprocess, numpy as np, cv2, json
SP="/tmp/claude-0/s/159616377518/scratchpad"; CD=SP+"/car"
VID={k:CD+f"/{k}.mp4" for k in ("peel","ego","bmw","avtr","bug")}
net=cv2.dnn.readNetFromONNX(SP+"/det/yolov8n.onnx")
yn=cv2.FaceDetectorYN_create(SP+"/sr/yunet.onnx","",(320,320),0.7,0.3,5000)
def info(k):
    o=subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",VID[k]],capture_output=True,text=True).stdout.strip().split(",")
    return int(o[0]),int(o[1])
def decode(k,t0,n,w=None):
    W0,H0=info(k); vf="fps=30"+(f",scale={w}:-2" if w else "")
    p=subprocess.run(["ffmpeg","-loglevel","error","-ss",f"{t0:.3f}","-i",VID[k],"-vf",vf,"-frames:v",str(n),"-an","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    ww=w or W0; hh=(int(round(H0*ww/W0))//2*2) if w else H0
    return np.frombuffer(p,np.uint8).reshape(-1,hh,ww,3)
def cars(bgr):
    h,w=bgr.shape[:2]; s=640/max(h,w)
    im=cv2.resize(bgr,(int(w*s),int(h*s))); pad=np.zeros((640,640,3),np.uint8); pad[:im.shape[0],:im.shape[1]]=im
    net.setInput(cv2.dnn.blobFromImage(pad,1/255.,(640,640),swapRB=True)); o=net.forward()[0].T
    sc=o[:,4+2:4+3].max(1); sc=np.maximum(sc,o[:,4+5]); sc=np.maximum(sc,o[:,4+7]); m=sc>0.2; o=o[m]; sc=sc[m]
    bx=[[(c[0]-c[2]/2)/s,(c[1]-c[3]/2)/s,c[2]/s,c[3]/s] for c in o]
    if not bx: return []
    idx=cv2.dnn.NMSBoxes(bx,sc.tolist(),0.2,0.5)
    return [tuple(float(v) for v in bx[i])+(float(sc[i]),) for i in np.array(idx).flatten()]
def persons(bgr):
    h,w=bgr.shape[:2]; s=640/max(h,w)
    im=cv2.resize(bgr,(int(w*s),int(h*s))); pad=np.zeros((640,640,3),np.uint8); pad[:im.shape[0],:im.shape[1]]=im
    net.setInput(cv2.dnn.blobFromImage(pad,1/255.,(640,640),swapRB=True)); o=net.forward()[0].T
    sc=o[:,4]; m=sc>0.25; o=o[m]; sc=sc[m]
    if len(sc)==0: return []
    bx=[[(c[0]-c[2]/2)/s,(c[1]-c[3]/2)/s,c[2]/s,c[3]/s] for c in o]
    idx=cv2.dnn.NMSBoxes(bx,sc.tolist(),0.25,0.5)
    return [tuple(float(v) for v in bx[i]) for i in np.array(idx).flatten()]
def faces_hi(bgr,thr=0.88):
    h,w=bgr.shape[:2]; s=640/w if w>640 else 1.0
    im=cv2.resize(bgr,(int(w*s),int(h*s))) if s!=1 else bgr
    yn.setInputSize((im.shape[1],im.shape[0])); _,d=yn.detect(im)
    return [] if d is None else [tuple(float(v)/s for v in r[:4]) for r in d if r[-1]>=thr]
def faces(bgr):
    h,w=bgr.shape[:2]; s=640/w if w>640 else 1.0
    im=cv2.resize(bgr,(int(w*s),int(h*s))) if s!=1 else bgr
    yn.setInputSize((im.shape[1],im.shape[0])); _,d=yn.detect(im)
    return [] if d is None else [tuple(float(v)/s for v in r[:4]) for r in d]
def ma(v,k):
    v=np.asarray(v,float); p=k//2; return np.convolve(np.pad(v,(p,p),mode='edge'),np.ones(k)/k,mode='valid')
def track_cx(frames_small, scale, fixed=None):
    """returns per-frame (cx,cy,w,h) in source coords"""
    out=[]; cur=None
    for f in frames_small:
        cs=cars(f); best=None
        if cs:
            if cur is None: best=max(cs,key=lambda b:b[2]*b[3])
            else:
                def sc(b):
                    c1=(b[0]+b[2]/2,b[1]+b[3]/2); d=np.hypot(c1[0]-cur[0],c1[1]-cur[1])/max(b[2],1)
                    return b[2]*b[3]*max(0.05,1-d)
                best=max(cs,key=sc)
        if best is not None: cur=(best[0]+best[2]/2,best[1]+best[3]/2,best[2],best[3])
        out.append(cur)
    first=next((o for o in out if o is not None),None)
    out=[o if o is not None else first for o in out]
    a=np.array([o if o is not None else (f.shape[1]/2,f.shape[0]/2,0,0) for o,f in zip(out,frames_small)],float)
    a=a/scale; return np.stack([ma(a[:,0],9),ma(a[:,1],9),ma(a[:,2],15),ma(a[:,3],15)],1), (first is not None)
