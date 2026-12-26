# Voyager-1-Short: Szenen, Untertitel, Ton. Arbeitsordner muss words.json, l*.wav, vid/, up/, fonts/ enthalten.
import json,subprocess,os,sys
TEMPO=1.17; T=0.35
OUT=sys.argv[1]
d=json.load(open('words.json')); lines=d['lines']; total=d['total']/TEMPO
def run(*a): subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
V='vid/Voyager'; B=V+'Beauty_S0'; L=V+'LightDay_0'
L1=L+'1_Launch_from_Earth_clean.mp4'; L2=L+'2_Orbit_Exit.mp4'; L3=L+'3_Earth_to_Moon_to_Neptune_clean.mp4'
# ('full', datei, start, x_von, x_bis, gamma)  = 9:16-Ausschnitt
# ('wide', datei, start, x0, breite)           = breiter Ausschnitt auf dunklem Grund (Grafiken)
# ('photo', id, x_von, x_bis)                  = Foto, bildfüllend mit Schwenk
shots={
 0:[('full',B+'2.mp4',0.0,.52,.52,1.15),('full',B+'3.mp4',0.5,.42,.36,1.2)],
 1:[('full',B+'4.mp4',1.0,.40,.46,1.35),('photo','PIA21746',.46,.50)],
 2:[('full',B+'5.mp4',6.0,.46,.40,1.5)],
 3:[('photo','PIA23795',.55,.75)],
 4:[('wide',L3,17.0,0,1340)],
 5:[('wide',L1,2.0,0,1300),('wide',L3,45.0,0,1100)],
 6:[('photo','PIA21732',.38,.60)],
 7:[('full',B+'3.mp4',1.0,.34,.42,1.2)],
 8:[('full',B+'2.mp4',13.5,.50,.50,1.15)],
 9:[('wide',L2,34.0,200,1720)],
 10:[('full',B+'5.mp4',13.0,.42,.36,1.5),('full',B+'4.mp4',9.0,.62,.70,1.3)],
 11:[('photo','PIA21741',.45,.55),('full',B+'3.mp4',6.0,.42,.36,1.2)],
 12:[('full',B+'1.mp4',5.0,.34,.44,1.2)],
}
spans=[]
for k,(i,t,dur) in enumerate(lines):
    a=t/TEMPO; b=lines[k+1][1]/TEMPO if k+1<len(lines) else total+0.6
    spans.append((a,b))
seq=[]
for i,(a,b) in enumerate(spans):
    w=(b-a)/len(shots[i])
    for s in shots[i]: seq.append((s,w))
os.makedirs('clips',exist_ok=True)
durs=[]
for k,(s,w) in enumerate(seq):
    n=round((w+T)*30); dur=n/30; durs.append(dur)
    enc=['-frames:v',str(n),'-an','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p',f'clips/c{k:02d}.mp4']
    p=f'min(n/{n},1)'
    if s[0]=='full':
        _,f,st,x0,x1,g=s
        vf=(f"fps=30,crop=608:1080:x='max(0,min(iw-608,iw*({x0}+({x1}-{x0})*{p})-304))':y=0,"
            f"scale=1080:1920:flags=lanczos,eq=gamma={g}:saturation=1.08,unsharp=5:5:0.4,setsar=1,format=yuv420p")
        run('-ss',str(st),'-i',f,'-vf',vf,*enc)
    elif s[0]=='wide':
        _,f,st,x0,cw=s
        h=round(1080*1080/cw/2)*2
        vf=(f"fps=30,crop={cw}:1080:{x0}:0,scale=1080:{h}:flags=lanczos,format=rgba,"
            f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*min(1,min(Y,H-Y)/120)'[fg];"
            f"color=c=0x141920:s=1080x1920:r=30[bg];[bg][fg]overlay=0:(H-h)/2:shortest=1,"
            f"eq=gamma=1.25:contrast=1.12,unsharp=5:5:0.8,setsar=1,format=yuv420p")
        run('-ss',str(st),'-i',f,'-filter_complex',vf,*enc)
    else:
        _,pid,x0,x1=s
        # 2x überabtasten, damit der Schwenk nicht ruckelt
        vf=(f"scale=-2:3840:flags=lanczos,crop=2160:3840:x='max(0,min(iw-2160,iw*({x0}+({x1}-{x0})*{p})-1080))':y=0,"
            f"scale=1080:1920:flags=lanczos,eq=contrast=1.06,vignette=PI/5,setsar=1,format=yuv420p")
        run('-loop','1','-framerate','30','-i',f'up/{pid}.jpg','-vf',vf,*enc)
args=[];fc=[];prev='[0:v]';off=0
for k in range(len(seq)): args+=['-i',f'clips/c{k:02d}.mp4']
for k in range(1,len(seq)):
    off+=durs[k-1]-T
    fc.append(f"{prev}[{k}:v]xfade=transition={'smoothleft' if k in (4,8) else 'fade'}:duration={T}:offset={off:.3f}[v{k}]"); prev=f'[v{k}]'
run(*args,'-filter_complex',';'.join(fc),'-map',prev,'-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','video.mp4')
# ---------- Ton
inp=[];fc=[]
for k,(i,t,dur) in enumerate(lines):
    inp+=['-i',f'l{i}.wav']; fc.append(f"[{k}]adelay={int(t*1000)}:all=1[a{k}]")
fc.append(''.join(f'[a{k}]' for k in range(len(lines)))+f"amix=inputs={len(lines)}:normalize=0,atempo={TEMPO},highpass=f=70,equalizer=f=1000:t=q:w=0.8:g=-2,highshelf=f=8000:g=-1.5,bass=g=2:f=100,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=120:makeup=3,aecho=0.8:0.5:45|90:0.12|0.07,apad=pad_dur=0.8[o]")
run(*inp,'-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','voice.wav')
# ---------- Untertitel
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Bebas Neue,132,&H1EFFFFFF,&H00FFFFFF,&H50000000,&H90000000,0,0,0,0,100,100,3,0,1,5,3,5,0,0,0,1
Style: T,Bebas Neue,52,&H28FFFFFF,&H00FFFFFF,&H70000000,&H90000000,0,0,0,0,100,100,6,0,1,3,0,5,0,0,0,1
Style: F,Bebas Neue,30,&H70FFFFFF,&H00FFFFFF,&H90000000,&H00000000,0,0,0,0,100,100,2,0,1,2,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[]; end=total+0.6
ev.append(f"Dialogue: 1,{ts(0)},{ts(end)},T,,0,0,0,,{{\\pos(540,230)\\fad(300,0)}}{{\\c&H2B2BEB&}}● {{\\c&HFFFFFF&}}VOYAGER 1 · DEZEMBER 2026")
ev.append(f"Dialogue: 1,{ts(0)},{ts(end)},F,,0,0,0,,{{\\pos(540,1590)}}Animationen & Fotos: NASA / JPL-Caltech / Goddard")
def card(li,big,small):
    a=spans[li][0]+0.3; b=spans[li][1]
    for y,fs,col,txt in ((520,150,'&HFFFFFF&',big),(635,56,'&H3030F0&',small)):
        ev.append(f"Dialogue: 3,{ts(a)},{ts(b)},T,,0,0,0,,{{\\pos(540,{y})\\fs{fs}\\c{col}\\alpha&H10&\\fad(200,150)}}{txt}")
card(4,'1 LICHTTAG','≈ 25,9 MILLIARDEN KILOMETER')
card(5,'24 STUNDEN','PRO RICHTUNG')
MAP={'SECHSUNDZWANZIG':'26','VIERUNDZWANZIG':'24','VIERZEHNTEN':'14.','NEUNZEHNTEN':'19.'}
KEY={'26','MILLIARDEN','KILOMETER','1977','WIEDER','FERNSTE','14.','KEINE','DATEN','LEERES','NIEMAND','LICHTTAG','24','1981','19.','DEZEMBER','FORSCHUNGSDATEN','INTERSTELLAREN','ZEIT','ABGESCHALTET','GOLDENE','SCHALLPLATTE','DU','ERSTES'}
W=d['words']
for k,(w,a,b,li) in enumerate(W):
    a/=TEMPO;b/=TEMPO
    nxt=W[k+1][1]/TEMPO if k+1<len(W) else b+0.6
    e=max(nxt if nxt-b<0.45 else b+0.3, a+0.12)
    raw=w.strip('„“".,!?:;–-').upper()
    if not raw: continue
    txt=MAP.get(raw,raw)
    col="{\\c&H3030F0&}" if txt in KEY else ""
    size="\\fs108" if len(txt)>13 else ""
    ev.append(f"Dialogue: 6,{ts(a)},{ts(e)},W,,0,0,0,,{{\\pos(540,1070){size}\\blur0.6\\fscx86\\fscy86\\t(0,90,\\fscx100\\fscy100)}}{col}{txt}")
open('subs.ass','w').write(ass+"\n".join(ev)+"\n")
run('-i','video.mp4','-i','voice.wav','-vf','ass=subs.ass:fontsdir=fonts','-map','0:v','-map','1:a','-c:v','libx264','-crf','20','-preset','medium','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5','-ar','48000','-shortest','-movflags','+faststart',OUT)
print('done',end)
