import sys,subprocess,json,numpy as np,cv2
SP="/tmp/claude-0/s/159616377518/scratchpad"
exec(open(SP+"/build_ath5.py").read().split("GLITCH")[0].split("import os")[1].join(["import os",""]) if False else "")
src=open(SP+"/build_ath5.py").read()
ns={}; exec("import os\nSP='%s'; B=SP+'/ex5'\n"%SP+src[src.index("def P("):src.index("RINGS")],ns)
SHOTS=ns["SHOTS"]; W,H=1080,1920
net=cv2.dnn.readNetFromONNX(SP+"/det/yolov8n.onnx")
def detect(bgr):
    h,w=bgr.shape[:2]; s=640/max(h,w)
    im=cv2.resize(bgr,(int(w*s),int(h*s))); pad=np.zeros((640,640,3),np.uint8); pad[:im.shape[0],:im.shape[1]]=im
    net.setInput(cv2.dnn.blobFromImage(pad,1/255.,(640,640),swapRB=True))
    o=net.forward()[0].T
    sc=o[:,4]; m=sc>0.25; o=o[m]; sc=sc[m]
    bx=[[ (c[0]-c[2]/2)/s,(c[1]-c[3]/2)/s,c[2]/s,c[3]/s] for c in o]
    idx=cv2.dnn.NMSBoxes(bx,sc.tolist(),0.25,0.5)
    return [(*[float(v) for v in bx[i]],float(sc[i])) for i in np.array(idx).flatten()]
def shot(idx):
    prev=2.98 if idx==0 else SHOTS[idx-1][0]
    tend,clip,ss,crop=SHOTS[idx]; n=round(tend*30)-round(prev*30)
    vf=(f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}," if crop else "")+f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps=30"
    p=subprocess.run(["ffmpeg","-loglevel","error","-ss",str(ss),"-i",clip,"-t",f"{n/30+0.2:.3f}","-vf",vf,"-an","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    fr=np.frombuffer(p,np.uint8).reshape(-1,H,W,3); return fr[:n]
if __name__=="__main__":
    idx=int(sys.argv[1]); fr=shot(idx); out=[]
    for k,f in enumerate(fr): out.append(detect(f))
    json.dump(out,open(f"{SP}/det/s{idx}.json","w")); np.save(f"{SP}/det/s{idx}.npy",fr[:, ::2, ::2]) 
    print(idx,len(fr),[len(o) for o in out][:20])
