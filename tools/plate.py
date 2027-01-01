# plate.py in.jpg out.jpg [thr] : crop the photo plate (largest dense dark block)
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); g=np.asarray(im.convert('L')).astype(float)
thr=float(sys.argv[3]) if len(sys.argv)>3 else 0.45
def block(prof):
    m=prof>thr; best=(0,0);s=None
    for i,v in enumerate(list(m)+[False]):
        if v and s is None: s=i
        if not v and s is not None:
            if i-s>best[1]-best[0]: best=(s,i)
            s=None
    return best
dark=g<float(sys.argv[4]) if len(sys.argv)>4 else g<150
r=block(dark.mean(1)); sub=dark[r[0]:r[1]]
c=block(sub.mean(0))
y0,y1=r; x0,x1=c; p=6
box=(x0+p,y0+p,x1-p,y1-p); im.crop(box).save(sys.argv[2],quality=92); print(sys.argv[2],box)
