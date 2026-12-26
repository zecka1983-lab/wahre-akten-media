import json,subprocess,os,glob,math
from PIL import Image
TEMPO=1.15; T=0.3
d=json.load(open('words.json'))
BV='vid/berlin.mp4'
N=1
shots={0:[('vid',BV,200,0.5,1.1,N),('vid',BV,1246,0.5,1.3,N)],
1:[('vid',BV,214,0.5,1.0,0),('vid',BV,1948.3,0.35,1.6,N),('vid',BV,206.6,0.5,1.1,N)],
2:[('fit','sign'),('vid',BV,1248.3,0.5,1.3,N)],
3:[('vid',BV,663,0.5,1.25,N),('vid',BV,1252,0.5,1.3,N)],
4:[('vid',BV,162,0.5,1.1,N),('fit','plan')],
5:[('vid',BV,632,0.6,1.2,N),('vid',BV,208.3,0.5,1.2,N)],
6:[('vid',BV,1221.3,0.6,1.4,N),('vid',BV,1223.8,0.68,1.4,N)],
7:[('vid',BV,166,0.5,1.2,N),('vid',BV,1959,0.5,1.2,N)],
8:[('vid',BV,201,0.5,1.2,N)]}
lines=d['lines']; total=d['total']/TEMPO
spans=[]
for k,(i,t,dur) in enumerate(lines):
    a=t/TEMPO; b=(lines[k+1][1]/TEMPO) if k+1<len(lines) else total+0.8
    spans.append((a,b))
seq=[]
for i,(a,b) in enumerate(spans):
    n=len(shots[i]); w=(b-a)/n
    for j,s in enumerate(shots[i]): seq.append((s,a+j*w,w))
# ---------- ASS: subtitles + annotations
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Bebas Neue,118,&H1AFFFFFF,&H00FFFFFF,&H55000000,&H90000000,0,0,0,0,100,100,4,0,1,7,0,5,0,0,0,1
Style: H,Caveat,140,&H002B2BEB,&H00FFFFFF,&H00FFFFFF,&H80000000,1,0,0,0,100,100,0,0,1,3,2,5,0,0,0,1
Style: D,Arial,10,&H00FFFFFF,&H00FFFFFF,&H002B2BEB,&H60000000,0,0,0,0,100,100,0,0,1,9,2,7,0,0,0,1
Style: C,Libre Baskerville,74,&H00D8E8F0,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,6,0,3,14,0,5,0,0,0,1
Style: F,Libre Baskerville,34,&H60FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,1,0,0,100,100,2,0,1,2,0,5,0,0,0,1
Style: S,Anton,155,&H002B2BEB,&H00FFFFFF,&H002B2BEB,&H00000000,0,0,0,0,100,100,6,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[]
def ellipse(cx,cy,rx,ry,n=48):
    pts=[(cx+rx*math.cos(2*math.pi*i/n-1.2),cy+ry*math.sin(2*math.pi*i/n-1.2)) for i in range(n+1)]
    return 'm %d %d '%pts[0]+' '.join('l %d %d'%p for p in pts[1:])
def line(x0,y0,x1,y1):
    ang=math.atan2(y1-y0,x1-x0); h=26
    a1=(x1-h*math.cos(ang-0.5),y1-h*math.sin(ang-0.5)); a2=(x1-h*math.cos(ang+0.5),y1-h*math.sin(ang+0.5))
    return 'm %d %d l %d %d m %d %d l %d %d l %d %d'%(x0,y0,x1,y1,a1[0],a1[1],x1,y1,a2[0],a2[1])
def draw(t0,t1,path,box,dur=350):
    x0,y0,x1,y1=box; t1=min(t1,t0+1.6)
    ev.append(f"Dialogue: 3,{ts(t0)},{ts(t1)},D,,0,0,0,,{{\\an7\\pos(0,0)\\1a&HFF&\\bord4\\shad1\\clip({x0},{y0},{x0+1},{y1})\\t(0,{dur},\\clip({x0},{y0},{x1},{y1}))\\fad(0,250)\\p1}}{path}")
def label(t0,t1,x,y,txt,rot=-8):
    t1=min(t1,t0+1.8)
    ev.append(f"Dialogue: 4,{ts(t0)},{ts(t1)},H,,0,0,0,,{{\\pos({x},{y})\\frz{rot}\\fscx60\\fscy60\\t(0,160,\\fscx100\\fscy100)\\fad(60,200)}}{txt}")
def stamp(t0,t1,x,y,txt):
    ev.append(f"Dialogue: 5,{ts(t0)},{ts(t1)},S,,0,0,0,,{{\\pos({x},{y})\\frz12\\fscx220\\fscy220\\alpha&HFF&\\t(0,140,\\fscx100\\fscy100\\alpha&H00&)\\fad(0,200)}}{txt}")
    ev.append(f"Dialogue: 5,{ts(t0)},{ts(t1)},D,,0,0,0,,{{\\pos({x},{y})\\an7\\org({x},{y})\\frz12\\1a&HFF&\\3a&HFF&\\shad0\\t(0,140,\\3a&H00&)\\fad(0,200)\\p1}}m -420 -100 l 420 -100 l 420 100 l -420 100 l -420 -100")

def ell(t0,t1,cx,cy,rx,ry,dur=500):
    draw(t0,t1,ellipse(cx,cy,rx,ry),(cx-rx-20,cy-ry-20,cx+rx+20,cy+ry+20),dur)
def flash(t,op='00'):
    ev.append(f"Dialogue: 9,{ts(t)},{ts(t+0.35)},D,,0,0,0,,{{\\an7\\pos(0,0)\\bord0\\shad0\\1c&HFFFFFF&\\1a&H{op}&\\t(0,300,\\1a&HFF&)\\p1}}m 0 0 l 1080 0 l 1080 1920 l 0 1920")
def wt(word,n=0):
    return [a/TEMPO for w,a,b_,l in d['words'] if word in w][n]
for k,(s,st,dur) in enumerate(seq):
    t0=st+0.5; t1=st+dur
    if s[0]=='fit' and s[1]=='sign': label(t0+0.3,t1,800,560,'verrostet',-6)
    if s[0]=='fit' and s[1]=='plan': ell(t0+0.3,t1,775,985,95,75); label(t0+0.5,t1,800,820,'hier?',-6)
    if k==len(seq)-2: stamp(t0+0.6,t1,540,560,'VERSCHOLLEN')
for dt in (0.0,0.18,0.5,0.62): flash(wt('flackern')+dt,'B0')
CAP={1:'BERLIN · NOVEMBER 1927',5:'DIE NÄCHSTE NACHT · 2:40 UHR'}
for li,txt in CAP.items():
    a=spans[li][0]+0.15; b=min(spans[li][0]+3.2,spans[li][1])
    ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},C,,0,0,0,,{{\\pos(540,300)\\clip(0,0,0,1920)\\t(0,700,\\clip(0,0,1080,1920))\\fad(0,250)}}{txt}")
ev.append(f"Dialogue: 8,{ts(0)},{ts(total+0.8)},F,,0,0,0,,{{\\pos(540,1865)}}Fiktive Geschichte")
MAP={'ZWEI':'2','VIERZIG':'40','FÜNFZIG':'50'}
KEY={'UNHEIMLICHSTE','BAHNHOF','KARTE','BAHNSTEIG','GIBT','MENSCHEN','SCHWEIGEND','IHN','KEINEN','EINZIGER','GESICHT','LEER','NIE','GRUSS','UNIFORM'}
W=d['words']
for k,(w,a,b,li) in enumerate(W):
    a/=TEMPO;b/=TEMPO
    nxt=W[k+1][1]/TEMPO if k+1<len(W) else b+0.4
    end=min(nxt,b+0.35) if nxt-b<0.6 else b+0.25
    txt=w.strip('„“".,!?:;–-').upper()
    if not txt: continue
    txt=MAP.get(txt,txt)
    col="{\\c&H2B2BEB&}" if (any(c.isdigit() for c in txt) or txt in KEY) else ""
    e=max(end,a+0.15); ms=int((e-a)*1000)
    ev.append(f"Dialogue: 6,{ts(a)},{ts(e)},W,,0,0,0,,{{\\pos(540,1000)\\blur5\\fad(80,0)\\fscx115\\fscy115\\t(0,130,\\fscx100\\fscy100)\\t({max(ms-110,140)},{ms},\\alpha&HE0&)}}{col}{txt}")
open('subs.ass','w').write(hdr+"\n".join(ev)+"\n")
FX="[0]crop=1040:1850:x='20+1.2*sin(n*0.12)':y='35+1.2*sin(n*0.09)',scale=1080:1920,eq=brightness='0.015*sin(t*23)+0.01*sin(t*7)':contrast=1.08:eval=frame,noise=alls=16:allf=t,vignette=PI/3.6[v];[2]scale=1080:1920,fps=30,format=yuv420p[d];[v][d]blend=c0_mode=screen:c0_opacity=0.55:c1_opacity=0:c2_opacity=0,format=yuv420p,ass=subs.ass:fontsdir=fonts[o]"
subprocess.run(['ffmpeg','-v','error','-y','-i','video.mp4','-i','voice.wav','-i','dust.mp4','-filter_complex',FX,'-map','[o]','-map','1:a','-c:v','libx264','-crf','22','-preset','medium','-maxrate','5M','-bufsize','10M','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5','-shortest','-movflags','+faststart','/home/user/wahre-akten-media/shorts/short_bahnhof.mp4'],check=True)
print('done')
