import json
d=json.load(open('lyrics.json'))
lines=[]
for s in d:
    if 'DimaTorzok' in s['text'] or 'Субтитры' in s['text']: continue
    ws=s['words']
    # split repeated hook "На колени я упал" into separate cues
    grp=[];cur=[]
    for w in ws:
        if w['w'].strip()=='На' and cur and cur[-1]['w'].strip()=='упал': grp.append(cur);cur=[]
        cur.append(w)
    grp.append(cur)
    for g in grp:
        ws2=[dict(w=x['w'].strip().replace('Так со','Как со'),s=x['s'],e=x['e']) for x in g]
        if ws2[0]['w']=='Так' : ws2[0]['w']='Как'
        lines.append(ws2)
def t(x):
    x=max(0,x); h=int(x//3600); m=int(x%3600//60); s=x%60
    return f"{h}:{m:02d}:{s:05.2f}"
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
    for i,ws in enumerate(lines):
        st=ws[0]['s']-0.15; en=ws[-1]['e']+0.5
        if i+1<len(lines): en=min(en,lines[i+1][0]['s']-0.1)
        if st<lo or st>=hi: continue
        en=min(en,hi)
        n=len(ws); br=(n+1)//2 if (wrap and n>3) else -1
        txt=''
        for k,w in enumerate(ws):
            dur=max(1,round((w['e']-w['s'])*100))
            if k==br: txt+='\\N'
            txt+='{\\kf%d}%s '%(dur,w['w'])
        ev.append(f"Dialogue: 0,{t(st-off)},{t(en-off)},K,,0,0,0,,{{\\fad(120,200)}}{txt.strip()}")
    return hdr+"\n".join(ev)+"\n"
open('long.ass','w').write(build(1920,1080,0,0,999,66,95,False))
open('short.ass','w').write(build(1080,1920,82,82.0,127,78,420,True))
print(open('short.ass').read()[-900:])
