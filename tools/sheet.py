# sheet.py ID START END OUT.jpg  -> montage of page thumbs with page numbers
import sys,urllib.request,io,concurrent.futures as cf
from PIL import Image,ImageDraw
idn,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
def get(n):
    try:
        r=urllib.request.urlopen(f"https://archive.org/download/{idn}/page/n{n}_w160.jpg",timeout=60).read()
        return n,Image.open(io.BytesIO(r)).convert('RGB')
    except Exception as e: return n,None
with cf.ThreadPoolExecutor(8) as ex: res=sorted(ex.map(get,range(a,b)))
cols=10; W,H=160,230; rows=(len(res)+cols-1)//cols
sh=Image.new('RGB',(cols*W,rows*H),'white'); d=ImageDraw.Draw(sh)
for k,(n,im) in enumerate(res):
    x,y=(k%cols)*W,(k//cols)*H
    if im: im.thumbnail((W-4,H-24)); sh.paste(im,(x+2,y+20))
    d.text((x+4,y+4),str(n),fill='red')
sh.save(out,quality=80)
