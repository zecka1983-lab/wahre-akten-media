import sys, json, subprocess, urllib.request, os
sys.path.insert(0,"/tmp/work/make")
from script import LINES, VOICE
for i,(sp,tx,sc) in enumerate(LINES):
    out=f"/tmp/work/tts/{i:02d}.mp3"
    if os.path.exists(out): continue
    body=json.dumps({"text":tx,"model_id":"eleven_multilingual_v2","language_code":"ru",
        "voice_settings":{"stability":0.4,"similarity_boost":0.75,"style":0.45,"use_speaker_boost":True}}).encode()
    req=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE[sp]}?output_format=mp3_44100_128",data=body,headers={"Content-Type":"application/json"})
    try:
        open(out,"wb").write(urllib.request.urlopen(req,timeout=60).read()); print("ok",i,flush=True)
    except Exception as e:
        print("ERR",i,e, getattr(e,'read',lambda:b'')()[:200]); sys.exit(1)
