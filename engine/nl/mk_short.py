"""mk_short.py NAME -> voice_NAME.wav + timeline_NAME.json from shorts.json spec (reuses long-video TTS; new lines via ElevenLabs)"""
import json, sys, os, numpy as np, soundfile as sf, subprocess
src = open("build_el.py").read(); exec(src[:src.index("sc = json.load")])
name = sys.argv[1]; spec = None; OUTN = os.environ.get("OUTN", name)
T = os.environ.get("TDIR", T)
if os.environ.get("HVOICE"): VID = tuple([os.environ["HVOICE"]] + [float(x) for x in os.environ.get("HSET", "0.95,0.5,0.3").split(",")])
os.makedirs(T, exist_ok=True)
if not os.path.exists(f"{T}/cache.json"): open(f"{T}/cache.json", "w").write("{}")
cache = json.load(open(f"{T}/cache.json"))
sc = json.load(open(os.environ.get("SCRIPT", "script.json"))); TXT = {l[0]: l[1] for c in sc["chapters"] for l in c["lines"]}; SH = {l[0]: l[2] for c in sc["chapters"] for l in c["lines"]}
SPEC = os.environ.get("SPEC", "shorts.json")
spec = json.load(open(SPEC))[name]
out = [np.zeros(int(.3 * SR), np.float32)]; t = .3; tl = []
for it in spec["lines"]:
    if isinstance(it, list): lid, shots = it[0], it[1]; lid, pre = (lid.split("|") + ["0"])[:2]; pre = float(pre); text = TXT[lid]
    elif isinstance(it, str): lid, pre = (it.split("|") + ["0"])[:2]; pre = float(pre); text, shots = TXT[lid], SH[lid]
    else: lid, text, shots, pre = it["id"], it["text"], it["shots"], it.get("pre", 0)
    if lid not in cache or not os.path.exists(f"{T}/{lid}.wav") or cache[lid]["key"] != f"{VID}|{text}":
        mp3, words = tts(text, *VID); a = decode(mp3); idx = np.where(np.abs(a) > 0.01)[0]; st = max(0, idx[0] - int(.03 * SR)); a = a[st: idx[-1] + int(.1 * SR)]
        words = [[w, round(max(0, b - st / SR), 3), round(e - st / SR, 3)] for w, b, e in words]
        sf.write(f"{T}/{lid}.wav", a, SR); cache[lid] = {"key": f"{VID}|{text}", "words": words}; json.dump(cache, open(f"{T}/cache.json", "w"), indent=1, ensure_ascii=False); print("tts new", lid)
    if pre: out.append(np.zeros(int(pre * SR), np.float32)); t += pre
    a, _ = sf.read(f"{T}/{lid}.wav", dtype="float32"); dur = len(a) / SR
    tl.append({"id": lid, "chapter": "c0", "start": round(t, 3), "end": round(t + dur, 3), "text": text, "shots": shots,
               "words": [[w[0], round(t + w[1], 3), round(t + w[2], 3)] for w in cache[lid]["words"]]})
    out += [a, np.zeros(int(.38 * SR), np.float32)]; t += dur + .38
out.append(np.zeros(int(1.2 * SR), np.float32)); v = np.concatenate(out); sf.write(f"voice_{OUTN}24.wav", v, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"voice_{OUTN}24.wav", "-ar", "48000", f"voice_{OUTN}.wav"])
json.dump({"duration": round(len(v) / SR, 3), "lines": tl}, open(f"timeline_{OUTN}.json", "w"), ensure_ascii=False, indent=0)
print(name, "duration", round(len(v) / SR, 1))
