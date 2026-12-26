import random,subprocess
from PIL import Image,ImageDraw,ImageFilter
W,H,N=270,480,int(61*24)
random.seed(7)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','dust.mp4'],stdin=subprocess.PIPE)
scr=[]
for i in range(N):
    im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
    for _ in range(random.randint(2,9)):
        x,y=random.randint(0,W),random.randint(0,H);r=random.choice([0.6,0.8,1,1.3,2])
        d.ellipse([x-r,y-r,x+r,y+r],fill=random.randint(120,255))
    if random.random()<0.08:
        x,y=random.randint(0,W),random.randint(0,H);pts=[(x,y)]
        for _ in range(5): x+=random.randint(-4,4);y+=random.randint(-6,6);pts.append((x,y))
        d.line(pts,fill=200,width=1)
    if random.random()<0.03: scr.append([random.randint(10,W-10),random.randint(6,30)])
    for s in scr:
        d.line([(s[0],0),(s[0]+random.randint(-1,1),H)],fill=140,width=1); s[0]+=random.choice([-1,0,0,1]); s[1]-=1
    scr=[s for s in scr if s[1]>0]
    p.stdin.write(im.filter(ImageFilter.GaussianBlur(0.4)).tobytes())
p.stdin.close();p.wait()
