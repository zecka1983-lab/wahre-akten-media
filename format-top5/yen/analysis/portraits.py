import subprocess,numpy as np,cv2,os,json
from PIL import Image,ImageDraw,ImageFont
R="/tmp/claude-0/s/159616377518/scratchpad/yen/"; SP=R+"../"
yn=cv2.FaceDetectorYN_create(SP+"sr/yunet.onnx","",(320,320),0.85,0.3,5000)
P={"woods":"видео/Michael Woods/In the line of duty 4 ( Donnie Yen vs Michael Woods )_EDIT.mp4","miura":"видео/General Miura/1_EDIT.mp4","wu":"видео/Wu Jing/11_EDIT.mp4","wang":"видео/Wang Bao/Kung Fu Killer - Final Scene (Donnie Yen vs Wang Bao Qiang).mp4","adk":"видео/Scott Adkins/The_Final_Battle__Donnie_Yen_vs_Scott_Adkins_in_IP_MAN_4__The_Finale.mp4","shal":"видео/Даррен Шалави/1_EDIT.mp4","sam":"видео/Sammo hung/Donnie Yen vs Sammo Hung HQ.mp4"}
f=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",30)
meta={}
for k,p in P.items():
    r=subprocess.run(["ffmpeg","-v","error","-i",R+p,"-vf","fps=1/2,scale=960:-2","-an","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    o=subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0",R+p]).decode().strip().split(","); vw,vh=int(o[0]),int(o[1]); hh=int(vh*960/vw)//2*2
    fr=np.frombuffer(r,np.uint8).reshape(-1,hh,960,3); C=[]
    for i,im in enumerate(fr):
        yn.setInputSize((960,hh)); _,d=yn.detect(im)
        if d is None or len(d)!=1: continue
        x,y,w,h=d[0][:4]
        if w<70 or x<0 or y<0 or x+w>960: continue
        sharp=cv2.Laplacian(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)[int(y):int(y+h),int(x):int(x+w)],cv2.CV_64F).var()
        C.append((sharp*w,i*2,im,(x,y,w,h)))
    C.sort(key=lambda c:-c[0]); pick=[]; 
    for c in C:
        if all(abs(c[1]-q[1])>8 for q in pick): pick.append(c)
        if len(pick)==6: break
    pick.sort(key=lambda c:c[1]); meta[k]=[c[1] for c in pick]
    sh=Image.new("RGB",(6*240,320))
    for j,(s,t,im,(x,y,w,h)) in enumerate(pick):
        cx=x+w/2; ww=min(960,hh*9/16*1.0); x0=int(min(max(cx-ww/2,0),960-ww)); crop=im[:, x0:x0+int(ww)]
        pil=Image.fromarray(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)).resize((240,320)); ImageDraw.Draw(pil).text((6,4),f"{j+1}  ({t}s)",font=f,fill=(255,255,0)); sh.paste(pil,(j*240,0))
    sh.save(R+f"cs2/por_{k}.png"); print(k,meta[k],flush=True)
json.dump(meta,open(R+"portrait_meta.json","w"))
