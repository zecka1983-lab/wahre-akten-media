import subprocess,json,glob,numpy as np,cv2,re
R="/tmp/claude-0/s/159616377518/scratchpad/yen/"; SP=R+"../"
net=cv2.dnn.readNetFromONNX(SP+"det/yolov8n.onnx")
def detect(bgr):
    h,w=bgr.shape[:2]; s=640/max(h,w); im=cv2.resize(bgr,(int(w*s),int(h*s))); pad=np.zeros((640,640,3),np.uint8); pad[:im.shape[0],:im.shape[1]]=im
    net.setInput(cv2.dnn.blobFromImage(pad,1/255.,(640,640),swapRB=True)); o=net.forward()[0].T; sc=o[:,4]; m=sc>0.3; o=o[m]; sc=sc[m]
    bx=[[(c[0]-c[2]/2)/s,(c[1]-c[3]/2)/s,c[2]/s,c[3]/s] for c in o]
    if not bx: return []
    idx=cv2.dnn.NMSBoxes(bx,sc.tolist(),0.3,0.5); return [bx[i] for i in np.array(idx).flatten()]
sc=json.load(open(R+"scenes.json")); res={}
for p in sorted(glob.glob(R+"видео/*/*.mp4")):
    name=p.split("/")[-1]; cuts=[0]+sc[name]["cuts"]
    o=subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0",p]).decode().strip().split(","); vw,vh=int(o[0]),int(o[1])
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-vf","fps=3,scale=640:-2","-an","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    hh=(int(vh*640/vw)//2)*2; fr=np.frombuffer(r,np.uint8).reshape(-1,hh,640,3); n=len(fr)
    two=[];mot=[];big=[]
    for i,f in enumerate(fr):
        d=[b for b in detect(f) if b[3]>0.25*hh*0.6]; two.append(len(d)>=2); big.append(len(d)>=1)
        mot.append(0 if i==0 else float(np.abs(f[::4,::4].astype(np.int16)-fr[i-1][::4,::4]).mean()))
    L=[]
    for a,b in zip(cuts,cuts[1:]+[n/3]):
        if b-a<2.8 or a+0.3>n/3: continue
        i0=int((a+0.3)*3); i1=min(n,int((b-0.2)*3)); 
        if i1-i0<5: continue
        L.append({"a":round(a+0.3,1),"b":round(b-0.2,1),"two":round(float(np.mean(two[i0:i1])),2),"mot":round(float(np.mean(mot[i0+1:i1])),1)})
    res[name]=L; print(name,len(L),flush=True)
json.dump(res,open(R+"score.json","w"))
