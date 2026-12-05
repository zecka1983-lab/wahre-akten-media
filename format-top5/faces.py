import os, json, cv2
EX="/tmp/claude-0/s/159616377518/scratchpad/ex"
casc=[cv2.CascadeClassifier(cv2.data.haarcascades+n) for n in ("haarcascade_frontalface_alt2.xml","haarcascade_frontalface_default.xml","haarcascade_profileface.xml")]
out={}
for d in sorted(os.listdir(EX)):
    p=f"{EX}/{d}"
    if not os.path.isdir(p): continue
    for f in sorted(os.listdir(p)):
        im=cv2.imread(f"{p}/{f}")
        if im is None:
            from PIL import Image; import numpy as np
            im=cv2.cvtColor(np.array(Image.open(f"{p}/{f}").convert("RGB")),cv2.COLOR_RGB2BGR)
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); g=cv2.equalizeHist(g)
        h,w=g.shape; m=max(20,w//12)
        res=[]
        for c in casc:
            r=c.detectMultiScale(g,1.08,5,minSize=(m,m))
            if len(r): res=[tuple(int(v) for v in x) for x in r]; break
        out[f"{d}/{f}"]=dict(size=[w,h],faces=res)
        print(d[:8],f[:22],w,h,res)
json.dump(out,open("faces.json","w"))
