# Usage: python3 make_short.py STORY.json WORKDIR
# WORKDIR must contain up/<img>.jpg ; produces shorts/short_<name>.mp4
import json,subprocess,os,glob,math,sys,base64,urllib.request,shutil
from PIL import Image
TOOLS=os.path.dirname(os.path.abspath(__file__))
S=json.load(open(sys.argv[1])); WD=sys.argv[2]; os.chdir(WD)
TEMPO=S.get('tempo',1.15); T=0.3
def run(a): subprocess.run(a,check=True)
# ---------- TTS (ElevenLabs Helmut)
if not os.path.exists('words.json'):
    words=[];t=0.0;parts=[]
    for i,txt in enumerate(S['lines']):
        body=json.dumps({"text":txt,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.5,"similarity_boost":0.8,"style":0.3,"use_speaker_boost":True,"speed":0.95}}).encode()
        req=urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/g1jpii0iyvtRs8fqXsd1/with-timestamps?output_format=mp3_44100_128",data=body,headers={"Content-Type":"application/json","xi-api-key":"proxy-injected"})
        d=json.load(urllib.request.urlopen(req,timeout=180))
        open(f'l{i}.mp3','wb').write(base64.b64decode(d['audio_base64']))
        run(['ffmpeg','-v','error','-y','-i',f'l{i}.mp3','-ar','44100','-ac','1',f'l{i}.wav'])
        dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'l{i}.wav']))
        a=d['alignment'];cur='';cs=None
        for c,s,e in zip(a['characters'],a['character_start_times_seconds'],a['character_end_times_seconds']):
            if c.isspace():
                if cur: words.append([cur,t+cs,t+pe,i]); cur=''
            else:
                if not cur: cs=s
                cur+=c; pe=e
        if cur: words.append([cur,t+cs,t+pe,i])
        parts.append((i,t,dur)); t+=dur+0.3
    json.dump({"words":words,"lines":parts,"total":t},open('words.json','w'),ensure_ascii=False)
d=json.load(open('words.json'))
if not os.path.exists('voice.wav'):
    fl=''.join(f"[{i}]apad=pad_dur=0.3[a{i}];" for i in range(len(d['lines'])))
    ins=sum([['-i',f'l{i}.wav'] for i in range(len(d['lines']))],[])
    run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fl+''.join(f'[a{i}]' for i in range(len(d['lines'])))+f"concat=n={len(d['lines'])}:v=0:a=1,atempo={TEMPO},highpass=f=70,equalizer=f=1000:t=q:w=0.8:g=-2,highshelf=f=8000:g=-1.5,bass=g=2:f=100,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=120:makeup=3,aecho=0.8:0.5:45|90:0.12|0.07[o]",'-map','[o]','voice.wav'])
lines=d['lines']; total=d['total']/TEMPO
print('voice',round(total,1),'s')
spans=[]
for k,(i,t,dur) in enumerate(lines):
    a=t/TEMPO; b=(lines[k+1][1]/TEMPO) if k+1<len(lines) else total+0.8
    spans.append((a,b))
shots=S['shots']; seq=[]
for i,(a,b) in enumerate(spans):
    n=len(shots[i]); w=(b-a)/n
    for j,s in enumerate(shots[i]): seq.append((s,a+j*w,w))
# ---------- clips
os.makedirs('clips',exist_ok=True)
look="colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,eq=contrast=1.1:brightness=0.03:saturation=0.5,vignette=PI/4.5,noise=alls=9:allf=t,setsar=1"
durs=[]
for k,(s,st,dur) in enumerate(seq):
    dur+=T; durs.append(dur); nf=int(dur*30)
    out=f'clips/c{k:02d}.mp4'
    enc=['-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',out]
    if os.path.exists(out): continue
    src=f"up/{s['i']}.jpg"; kind=s['k']
    dk=",eq=brightness=-0.15:contrast=1.15" if s.get('dark') else ""
    br=f",eq=brightness={s['br']}" if s.get('br') else ""
    if kind in ('zoom','neg'):
        im=Image.open(src); W,H=im.size; cx,cy,cw=s['c']; cw=min(cw,W,int(H*9/16)); ch=int(cw*16/9)
        x0=int(min(max(cx*W-cw/2,0),W-cw)); y0=int(min(max(cy*H-ch/2,0),H-ch))
        ng='negate,' if kind=='neg' else ''
        z=s.get('z',0.12); zs=f"1+{z}*on/{nf}" if not s.get('out') else f"1+{z}-{z}*on/{nf}"
        vf=(f"crop={cw}:{ch}:{x0}:{y0},scale=1080:1920:flags=lanczos,{ng}fps=30{dk}{br},"
            f"zoompan=z='{zs}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,{look}")
        run(['ffmpeg','-v','error','-y','-loop','1','-i',src,'-t',f'{dur:.3f}','-vf',vf]+enc)
    else:  # fit card
        ng=',negate' if kind=='fitneg' else ''
        im=Image.open(src); W,H=im.size
        if W>=H: fw,fh=1000,int(1000*min(H/W,0.8)); crop=f"crop=w=min(iw\\,ih*{W}/{H}):h=ih"
        else: fh=1150; fw=int(1150*W/H); fw=min(fw,1000)
        fw-=fw%2; fh-=fh%2
        fc=(f"[0]scale=-2:2208,crop=1080:1920,boxblur=25:3,eq=brightness=-0.05[bg];"
            f"[0]scale={fw}:{fh}:force_original_aspect_ratio=increase,crop={fw}:{fh}{ng}{dk}{br},pad={fw+24}:{fh+24}:12:12:color=0xEEE8DC[fg];[bg][fg]overlay=(W-w)/2:{s.get('y',960)}-h/2,fps=30,"
            f"zoompan=z='1+0.09*on/{nf}':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,{look}")
        run(['ffmpeg','-v','error','-y','-loop','1','-i',src,'-t',f'{dur:.3f}','-filter_complex',fc]+enc)
cl=[f'clips/c{k:02d}.mp4' for k in range(len(seq))]
first=set(); idx=0
for i in range(len(shots)): first.add(idx); idx+=len(shots[i])
args=[];f=[];prev='[0:v]';off=0
for c in cl: args+=['-i',c]
for k in range(1,len(cl)):
    off+=durs[k-1]-T
    tr='fadeblack' if k in first else 'fade'
    f.append(f"{prev}[{k}:v]xfade=transition={tr}:duration={T}:offset={off:.3f}[v{k}]"); prev=f'[v{k}]'
run(['ffmpeg','-v','error','-y',*args,'-filter_complex',';'.join(f),'-map',prev,'-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p','video.mp4'])
# ---------- ASS
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
hdr=open(os.path.join(TOOLS,'ass_header.txt')).read()
ev=[]
def ellipse(cx,cy,rx,ry,n=48):
    pts=[(cx+rx*math.cos(2*math.pi*i/n-1.2),cy+ry*math.sin(2*math.pi*i/n-1.2)) for i in range(n+1)]
    return 'm %d %d '%pts[0]+' '.join('l %d %d'%p for p in pts[1:])
def ell(t0,t1,cx,cy,rx,ry,dur=500):
    x0,y0,x1,y1=(cx-rx-20,cy-ry-20,cx+rx+20,cy+ry+20); t1=min(t1,t0+1.6)
    ev.append(f"Dialogue: 3,{ts(t0)},{ts(t1)},D,,0,0,0,,{{\\an7\\pos(0,0)\\1a&HFF&\\bord4\\shad1\\clip({x0},{y0},{x0+1},{y1})\\t(0,{dur},\\clip({x0},{y0},{x1},{y1}))\\fad(0,250)\\p1}}{ellipse(cx,cy,rx,ry)}")
def label(t0,t1,x,y,txt,rot=-8):
    t1=min(t1,t0+1.8)
    ev.append(f"Dialogue: 4,{ts(t0)},{ts(t1)},H,,0,0,0,,{{\\pos({x},{y})\\frz{rot}\\fscx60\\fscy60\\t(0,160,\\fscx100\\fscy100)\\fad(60,200)}}{txt}")
def stamp(t0,t1,x,y,txt):
    ev.append(f"Dialogue: 5,{ts(t0)},{ts(t1)},S,,0,0,0,,{{\\pos({x},{y})\\frz12\\fscx220\\fscy220\\alpha&HFF&\\t(0,140,\\fscx100\\fscy100\\alpha&H00&)\\fad(0,200)}}{txt}")
    ev.append(f"Dialogue: 5,{ts(t0)},{ts(t1)},D,,0,0,0,,{{\\pos({x},{y})\\an7\\org({x},{y})\\frz12\\1a&HFF&\\3a&HFF&\\shad0\\t(0,140,\\3a&H00&)\\fad(0,200)\\p1}}m -420 -100 l 420 -100 l 420 100 l -420 100 l -420 -100")
for k,(s,st,dur) in enumerate(seq):
    t0=st+0.5; t1=st+dur
    if 'ell' in s: ell(t0+0.3,t1,*s['ell'])
    if 'lab' in s: label(t0+0.5,t1,*s['lab'])
    if k==len(seq)-2 and S.get('stamp'): stamp(t0+0.6,t1,540,520,S['stamp'])
for li,txt in S.get('cap',{}).items():
    li=int(li); a=spans[li][0]+0.15; b=min(spans[li][0]+3.2,spans[li][1])
    ev.append(f"Dialogue: 7,{ts(a)},{ts(b)},C,,0,0,0,,{{\\pos(540,300)\\clip(0,0,0,1920)\\t(0,700,\\clip(0,0,1080,1920))\\fad(0,250)}}{txt}")
ev.append(f"Dialogue: 8,{ts(0)},{ts(total+0.8)},F,,0,0,0,,{{\\pos(540,1865)}}{S.get('tag','Wahre Geschichte')}")
MAP=S.get('map',{}); KEY=set(S.get('key',[]))
W=d['words']
for k,(w,a,b,li) in enumerate(W):
    a/=TEMPO;b/=TEMPO
    nxt=W[k+1][1]/TEMPO if k+1<len(W) else b+0.4
    end=min(nxt,b+0.35) if nxt-b<0.6 else b+0.25
    txt=w.strip('„“".,!?:;–-…\'').upper()
    if not txt: continue
    txt=MAP.get(txt,txt)
    col="{\\c&H2B2BEB&}" if (any(c.isdigit() for c in txt) or txt in KEY) else ""
    e=max(end,a+0.15); ms=int((e-a)*1000)
    ev.append(f"Dialogue: 6,{ts(a)},{ts(e)},W,,0,0,0,,{{\\pos(540,1000)\\blur5\\fad(80,0)\\fscx115\\fscy115\\t(0,130,\\fscx100\\fscy100)\\t({max(ms-110,140)},{ms},\\alpha&HE0&)}}{col}{txt}")
open('subs.ass','w').write(hdr+"\n".join(ev)+"\n")
if not os.path.exists('fonts'): shutil.copytree(os.path.join(TOOLS,'fonts'),'fonts')
dust=os.path.join(TOOLS,'dust.mp4')
FX="[0]crop=1040:1850:x='20+1.2*sin(n*0.12)':y='35+1.2*sin(n*0.09)',scale=1080:1920,eq=brightness='0.015*sin(t*23)+0.01*sin(t*7)':contrast=1.08:eval=frame,noise=alls=16:allf=t,vignette=PI/3.6[v];[2]scale=1080:1920,fps=30,format=yuv420p[d];[v][d]blend=c0_mode=screen:c0_opacity=0.55:c1_opacity=0:c2_opacity=0,format=yuv420p,ass=subs.ass:fontsdir=fonts[o]"
out=os.path.join(os.path.dirname(TOOLS),'shorts',f"short_{S['name']}.mp4")
run(['ffmpeg','-v','error','-y','-i','video.mp4','-i','voice.wav','-i',dust,'-filter_complex',FX,'-map','[o]','-map','1:a','-c:v','libx264','-crf','22','-preset','medium','-maxrate','5M','-bufsize','10M','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5','-shortest','-movflags','+faststart',out])
print('done',out)
