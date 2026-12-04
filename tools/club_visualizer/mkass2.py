import json,re
L=[l.strip() for l in open('lyrics_user.txt',encoding='utf-8-sig').read().split('\n')]
L=[l for l in L if l and not l.endswith(':') and l!='проигрыш']
# 12 verse1+chorus lines indexes: v1=0-3, ch=4-7, v2=8-11, ch=12-15, ch=16-19 (3rd chorus)
ch=L[4:8]; v1=L[0:4]; v2=L[8:12]
table=[]  # (start,end,text)
def add(ts,texts):
    for (a,b),t in zip(ts,texts): table.append((a,b,t))
add([(16.5,20.2),(20.2,24.1),(24.3,28.0),(28.0,31.7)],v1)
add([(33.8,37.1),(37.1,41.0),(41.0,45.0),(45.0,48.7)],ch)
add([(79.1,83.1),(83.1,86.9),(86.9,90.8),(90.8,94.6)],v2)
add([(96.6,100.0),(100.0,103.8),(103.8,107.9),(107.9,111.7)],ch)
add([(157.7,160.8),(160.8,164.8),(164.8,168.8),(168.8,172.6)],ch)
# hooks: real word timings from whisper
d=json.load(open('lyrics.json'))
hooks=[]
for s in d:
    if 'Субтитры' in s['text']: continue
    if 'колени' in s['text'] and s['text'].count('колени')>=1 and len(s['words'])<=8 and not any(k in s['text'] for k in ('Заряжаю','Мне не','Ты боль','Как со','Так со')):
        cur=[]
        for w in s['words']:
            if w['w'].strip()=='На' and cur and cur[-1]['w'].strip()=='упал': hooks.append(cur);cur=[]
            cur.append(w)
        hooks.append(cur)
def tm(x):
    x=max(0,x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
items=[]
for a,b,t in table:
    ws=t.replace(' — ',' ').split(); n=len(ws)
    wt=[len(w)+2 for w in ws]; tot=sum(wt); dur=(b-a)-0.25
    ks=[max(1,round(dur*w/tot*100)) for w in wt]
    items.append((a,b,[(w,k) for w,k in zip(ws,ks)]))
for g in hooks:
    items.append((g[0]['s'],g[-1]['e'],[(w['w'].strip(),max(1,round((w['e']-w['s'])*100))) for w in g]))
items.sort(key=lambda x:x[0])
def build(W,H,off,lo,hi,fs,mv,wrap):
    hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: K,Inter,{fs},&H00FFE070&,&H00FFFFFF&,&H00301020&,&H80000000&,-1,0,0,0,100,100,0,0,1,{round(fs*0.07)},{round(fs*0.04)},2,{round(W*0.06)},{round(W*0.06)},{mv},1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    ev=[]
    for i,(a,b,ws) in enumerate(items):
        st=a-0.15; en=b+0.5
        if i+1<len(items): en=min(en,items[i+1][0]-0.1)
        if st<lo or st>=hi: continue
        en=min(en,hi); n=len(ws); br=(n+1)//2 if (wrap and n>3) else -1
        txt=''
        for k,(w,kk) in enumerate(ws):
            if k==br: txt+='\\N'
            txt+='{\\kf%d}%s '%(kk,w)
        ev.append(f"Dialogue: 0,{tm(st-off)},{tm(en-off)},K,,0,0,0,,{{\\fad(120,200)}}{txt.strip()}")
    return hdr+"\n".join(ev)+"\n"
open('long.ass','w',encoding='utf8').write(build(1920,1080,0,0,999,66,95,False))
open('short.ass','w',encoding='utf8').write(build(1080,1920,82,82.0,127,78,420,True))
print(len(items),'cues'); print(open('long.ass',encoding='utf-8-sig').read().split('[Events]')[1][:1200])
