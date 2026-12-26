# Artemis-II-Short: Szenen, Untertitel, Ton. Arbeitsordner muss words.json, l*.wav, a2/, fonts/ enthalten.
import json,subprocess,os,sys
TEMPO=1.10; T=0.15
OUT=sys.argv[1]
d=json.load(open('words.json')); lines=d['lines']; total=d['total']/TEMPO
def run(*a): subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
# (quelle, start, modus, x-mitte)  modus 'f' = bildfüllend, 'm' = breiter Ausschnitt auf unscharfem Grund.
# Kein Schwenk und kein Zoom: ruhige Kamera, nur das Originalmaterial bewegt sich.
shots={
 0:[('lift',26.0,'f',.52),('lift',33.0,'f',.52)],
 1:[('lift',41.0,'f',.52),('lift',52.0,'f',.52)],
 2:[('balc',55.0,'f',.49),('balc',68.0,'f',.49)],
 3:[('onb',24.0,'m',.52),('core',120.0,'m',.50)],
 4:[('saj',4.6,'m',.45),('icps',2.0,'m',.42)],
 5:[('icps',9.0,'m',.42),('ecl',40.0,'m',.55),('earth',6.0,'f',.50)],
 6:[('earth',11.0,'f',.50)],
 7:[('reentry',600.0,'m',.45)],
 8:[('reentry',622.0,'m',.45),('reentry',644.0,'m',.45)],
 9:[('reentry',658.0,'m',.45),('chute',8.0,'m',.45),('chute',28.0,'m',.45)],
 10:[('chute',590.0,'m',.48)],
 11:[('splash',5.5,'m',.45),('splash',11.0,'m',.48)],
 12:[('lift',56.0,'f',.52)],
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
for k,((key,st,mode,x),w) in enumerate(seq):
    n=round((w+T)*30); durs.append(n/30)
    ratio=9/16 if mode=='f' else 0.82
    crop=f"crop=w='2*trunc(ih*{ratio}/2)':h=ih:x='max(0,min(iw-ow,iw*{x}-ow/2))':y=0"
    if mode=='f':
        vf=f"fps=30,{crop},scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p"
    else:
        vf=(f"fps=30,{crop},split[a][b];[b]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:3,eq=brightness=-0.22[bg];"
            f"[a]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1,format=yuv420p")
    run('-ss',str(st),'-i',f'a2/{key}.mp4','-filter_complex',vf,'-frames:v',str(n),'-an','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p',f'clips/c{k:02d}.mp4')
    got=int(subprocess.check_output(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f'clips/c{k:02d}.mp4']))
    assert got==n,(key,st,got,n)
args=[];fc=[];prev='[0:v]';off=0
for k in range(len(seq)): args+=['-i',f'clips/c{k:02d}.mp4']
for k in range(1,len(seq)):
    off+=durs[k-1]-T
    fc.append(f"{prev}[{k}:v]xfade=transition={'fade'}:duration={T}:offset={off:.3f}[v{k}]"); prev=f'[v{k}]'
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
ev.append(f"Dialogue: 1,{ts(0)},{ts(end)},T,,0,0,0,,{{\\pos(540,230)\\fad(300,0)}}{{\\c&H2B2BEB&}}● {{\\c&HFFFFFF&}}ARTEMIS II · APRIL 2026")
ev.append(f"Dialogue: 1,{ts(0)},{ts(end)},F,,0,0,0,,{{\\pos(540,1590)}}Video: NASA")
def card(li,big,small):
    a=spans[li][0]+0.3; b=spans[li][1]
    for y,fs,col,txt in ((520,150,'&HFFFFFF&',big),(635,56,'&H3030F0&',small)):
        ev.append(f"Dialogue: 3,{ts(a)},{ts(b)},T,,0,0,0,,{{\\pos(540,{y})\\fs{fs}\\c{col}\\alpha&H10&\\fad(200,150)}}{txt}")
card(5,'406.771 KM','REKORD: SO WEIT WAR NOCH NIEMAND')
card(8,'39.700 KM/H','EINTRITT IN DIE ATMOSPHÄRE')
card(9,'2.700 °C','AM HITZESCHILD')
MAP={'ZWEITAUSENDSECHSHUNDERT':'2600','FÜNFZIG':'50','VIERHUNDERTTAUSEND':'400.000','VIERZIGTAUSEND':'40.000','ZWEITAUSENDSIEBENHUNDERT':'2700','ERSTER':'1.','SECHSTEN':'6.','ZEHNTEN':'10.','ZWEI':'II'}
KEY={'VIER','2600','TONNEN','GEZÜNDET','MOND','ERDE','ABGEWORFEN','400.000','NIE','UNTERGEHT','GEFÄHRLICHSTE','40.000','PLASMA','2700','GRAD','FALLSCHIRME','PAZIFIK','ZURÜCK','DU','EINSTEIGEN'}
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
