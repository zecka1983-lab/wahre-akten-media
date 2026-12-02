"""Free draft voice (Piper thorsten-high) per line -> voice_draft.wav + timeline_draft.json"""
import json, subprocess, os, numpy as np, soundfile as sf
M = "../models/piper/de_DE-thorsten-high.onnx"; SR = 48000
d = json.load(open("script.json")); os.makedirs("tts_draft", exist_ok=True)
GAP = {"line": 0.45, "chapter": 1.6}
PRE = {"b5": 1.2, "b9": 1.3, "m2": 1.4, "m8": 1.5, "n6": 1.2, "z5": 1.3, "e4": 0.8}
out = []; lines = []; t = 1.0; out.append(np.zeros(int(SR * 1.0)))
for ci, c in enumerate(d["chapters"]):
    if ci: out.append(np.zeros(int(SR * GAP["chapter"]))); t += GAP["chapter"]
    for lid, txt in c["lines"]:
        if lid in PRE: out.append(np.zeros(int(SR * PRE[lid]))); t += PRE[lid]
        f = f"tts_draft/{lid}.wav"
        if not os.path.exists(f):
            subprocess.run(["piper", "-m", M, "-f", "raw.wav", "--length-scale", "1.1", "--sentence-silence", "0.35"], input=txt, text=True, capture_output=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "raw.wav", "-af", "asetrate=22050*0.94,aresample=48000,atempo=1.04,bass=g=4:f=120,aecho=0.8:0.5:40:0.15,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ac", "1", "-ar", str(SR), f])
        a, _ = sf.read(f, dtype="float32")
        lines.append({"id": lid, "chapter": c["id"], "start": round(t, 3), "end": round(t + len(a) / SR, 3), "text": txt})
        out.append(a); t += len(a) / SR
        out.append(np.zeros(int(SR * GAP["line"]))); t += GAP["line"]
out.append(np.zeros(int(SR * 2))); t += 2
sf.write("voice_draft.wav", np.concatenate(out), SR)
json.dump({"duration": round(t, 3), "lines": lines}, open("timeline_draft.json", "w"), ensure_ascii=False, indent=0)
print("duration", round(t / 60, 2), "min")
