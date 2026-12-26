import json,urllib.request,base64,subprocess,sys
lines=json.load(open('script.json'))
words=[];t=0.0;parts=[]
for i,txt in enumerate(lines):
    body=json.dumps({"text":txt,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.5,"similarity_boost":0.8,"style":0.3,"use_speaker_boost":True,"speed":0.95}}).encode()
    req=urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/g1jpii0iyvtRs8fqXsd1/with-timestamps?output_format=mp3_44100_128",data=body,headers={"Content-Type":"application/json","xi-api-key":"proxy-injected"})
    d=json.load(urllib.request.urlopen(req,timeout=180))
    open(f'l{i}.mp3','wb').write(base64.b64decode(d['audio_base64']))
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'l{i}.mp3','-ar','44100','-ac','1',f'l{i}.wav'])
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'l{i}.wav']))
    a=d['alignment'];ch=a['characters'];st=a['character_start_times_seconds'];en=a['character_end_times_seconds']
    cur='';cs=None
    for c,s,e in zip(ch,st,en):
        if c.isspace():
            if cur: words.append([cur,t+cs,t+pe,i]); cur=''
        else:
            if not cur: cs=s
            cur+=c; pe=e
    if cur: words.append([cur,t+cs,t+pe,i])
    parts.append((i,t,dur)); t+=dur+0.3
json.dump({"words":words,"lines":parts,"total":t},open('words.json','w'),ensure_ascii=False)
print(t)
