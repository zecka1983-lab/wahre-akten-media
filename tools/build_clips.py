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
os.makedirs('clips',exist_ok=True)
look="colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,eq=contrast=1.1:brightness=-0.02:saturation=0.5,vignette=PI/4.5,noise=alls=9:allf=t,setsar=1"
durs=[]
for k,(s,st,dur) in enumerate(seq):
    dur+=T; durs.append(dur); nf=int(dur*30)
    out=f'clips/c{k:02d}.mp4'
    enc=['-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',out]
    if os.path.exists(out): continue
    if s[0]=='vid':
        sl=s[4]; dk=',eq=brightness=-0.06:contrast=1.15:gamma=0.92' if s[5] else ''
        x0=int((1472-603)*s[3])
        vf=(f"setpts={sl}*PTS,fps=30,crop=603:1072:{x0}:0,scale=1080:1920:flags=lanczos{dk},"
            f"zoompan=z='1.03+0.04*on/{nf}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,{look}")
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s[2]),'-i',s[1],'-map','0:v:0','-t',f'{dur:.3f}','-vf',vf,'-an']+enc,check=True)
    elif s[0] in ('zoom','neg'):
        im=Image.open(f'up/{s[1]}.jpg'); W,H=im.size; cw=s[4]; ch=int(cw*16/9)
        x0=int(min(max(s[2]*W-cw/2,0),W-cw)); y0=int(min(max(s[3]*H-ch/2,0),H-ch))
        ng='negate,' if s[0]=='neg' else ''
        vf=(f"crop={cw}:{ch}:{x0}:{y0},scale=1080:1920:flags=lanczos,{ng}fps=30,"
            f"zoompan=z='1+0.12*on/{nf}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,{look}")
        subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',f'up/{s[1]}.jpg','-t',f'{dur:.3f}','-vf',vf]+enc,check=True)
    else:
        ng=',negate' if s[0]=='fitneg' else ''
        fc=(f"[0]scale=-2:2208,crop=1080:1920,boxblur=25:3,eq=brightness=-0.12[bg];"
            f"[0]crop=w=min(iw\\,ih*4/3):h=min(ih\\,iw*3/4),scale=1000:750{ng},pad=1024:774:12:12:color=0xEEE8DC[fg];[bg][fg]overlay=(W-w)/2:960-h/2,fps=30,"
            f"zoompan=z='1+0.09*on/{nf}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,{look}")
        subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',f'up/{s[1]}.jpg','-t',f'{dur:.3f}','-filter_complex',fc]+enc,check=True)
cl=sorted(glob.glob('clips/c*.mp4'))
first=set(); idx=0
for i in range(len(shots)): first.add(idx); idx+=len(shots[i])
args=[];f=[];prev='[0:v]';off=0
for c in cl: args+=['-i',c]
for k in range(1,len(cl)):
    off+=durs[k-1]-T
    tr='fadeblack' if k in first else 'fade'
    f.append(f"{prev}[{k}:v]xfade=transition={tr}:duration={T}:offset={off:.3f}[v{k}]"); prev=f'[v{k}]'
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',';'.join(f),'-map',prev,'-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','video.mp4'],check=True)
print('video ok',len(seq))
