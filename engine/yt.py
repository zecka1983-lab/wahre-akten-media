import subprocess, json, re, urllib.parse, sys
def fetch(q, sp):
    url='https://www.youtube.com/results?search_query='+urllib.parse.quote(q)+('&sp='+sp if sp else '')+'&hl=en&gl=US'
    return subprocess.run(['curl','-s','-m','30','-A','Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36','-H','Accept-Language: en-US,en;q=0.9','-b','CONSENT=YES+1',url],capture_output=True,text=True).stdout
def parse(html):
    i=html.find('ytInitialData')
    if i<0: return []
    j=html.find('{',i); dec=json.JSONDecoder(); d,_=dec.raw_decode(html[j:])
    out=[]
    def walk(o):
        if isinstance(o,dict):
            for key in ('videoRenderer','reelItemRenderer','shortsLockupViewModel'):
                if key in o:
                    v=o[key]
                    if key=='videoRenderer':
                        t=''.join(r.get('text','') for r in v.get('title',{}).get('runs',[]))
                        out.append(('video',t,v.get('viewCountText',{}).get('simpleText',''),v.get('publishedTimeText',{}).get('simpleText',''),''.join(r.get('text','') for r in v.get('ownerText',{}).get('runs',[]))))
                    elif key=='shortsLockupViewModel':
                        ov=v.get('overlayMetadata',{});out.append(('short',ov.get('primaryText',{}).get('content',''),ov.get('secondaryText',{}).get('content',''),'',''))
                    else:
                        out.append(('reel',v.get('headline',{}).get('simpleText',''),v.get('viewCountText',{}).get('simpleText',''),'',''))
            for x in o.values(): walk(x)
        elif isinstance(o,list):
            for x in o: walk(x)
    walk(d); return out
if __name__=='__main__':
    for q in sys.argv[1:]:
        for sp in ['CAM%3D','']:
            r=parse(fetch(q,sp))
            print(f'\n=== {q} [{"by views" if sp else "relevance"}] {len(r)}')
            for x in r[:14]: print(' | '.join(x))
