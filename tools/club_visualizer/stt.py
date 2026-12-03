import json
from faster_whisper import WhisperModel
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4)
segs,info=m.transcribe(__import__('numpy').fromfile('a16k.raw',dtype='float32'),word_timestamps=True,vad_filter=False,condition_on_previous_text=False,beam_size=5)
print(info.language,info.language_probability,flush=True)
out=[]
for s in segs:
    out.append(dict(start=s.start,end=s.end,text=s.text.strip(),words=[dict(w=w.word,s=w.start,e=w.end) for w in (s.words or [])]))
    print(round(s.start,1),round(s.end,1),s.text.strip(),flush=True)
json.dump(out,open('lyrics.json','w'),ensure_ascii=False)
