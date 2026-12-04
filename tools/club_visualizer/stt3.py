import numpy as np, json
from faster_whisper import WhisperModel
a=np.fromfile('a16k.raw',dtype='float32'); sr=16000
m=WhisperModel('large-v3',device='cpu',compute_type='int8',cpu_threads=4)
p="Каждой ночью город прячет наши тела. На выход строгий ворот и умные глаза. Раскованной походкой мы прячемся в углах. Под ультрафиолетом браслеты на руках."
t0=8
segs,_=m.transcribe(a[t0*sr:36*sr],language='ru',word_timestamps=True,beam_size=5,initial_prompt=p,condition_on_previous_text=False,no_speech_threshold=0.95,log_prob_threshold=-3,compression_ratio_threshold=4,temperature=0)
for s in segs: print(round(s.start+t0,1),round(s.end+t0,1),s.text.strip(),flush=True)
# energy in vocal band per second
import numpy as np
x=a; 
for t in range(8,36,2):
    seg=x[t*sr:(t+2)*sr]; sp=np.abs(np.fft.rfft(seg)); f=np.fft.rfftfreq(len(seg),1/sr)
    print(t, round(float(sp[(f>300)&(f<3400)].mean()),2), end=' | ')
