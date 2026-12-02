"""German VO via ElevenLabs (with-timestamps) -> voice.wav + timeline.json + data.js (TL line)"""
import json, os, sys, subprocess, base64, time, re, numpy as np, soundfile as sf, urllib.request
P = os.path.dirname(os.path.abspath(__file__)); T = f"{P}/tts_el"; os.makedirs(T, exist_ok=True)
VOICE = {
 "N": ("xouqnknI7nCiPaJ9gwt8", 1.08, 0.42, 0.35),
}
SR = 24000
def tts(text, vid, speed, stab, style):
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2", "language_code": "de",
        "voice_settings": {"stability": stab, "similarity_boost": 0.8, "style": style, "use_speaker_boost": True, "speed": speed}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128",
        data=body, headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    d = json.load(urllib.request.urlopen(req, timeout=120))
    al = d["alignment"]; ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    words = []; cur = ""; ws = we = None
    for c, a, b in zip(ch, st, en):
        if c.isspace():
            if cur: words.append([cur, ws, we]); cur = ""
            continue
        if not cur: ws = a
        cur += c; we = b
    if cur: words.append([cur, ws, we])
    clean = []
    for w, a, b in words:
        w2 = re.sub(r"[.,!?:;\"„“…]", "", w)
        if w2: clean.append([w2, a, b])
    return base64.b64decode(d["audio_base64"]), clean
def decode(mp3):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], input=mp3, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
sc = json.load(open(f"{P}/script.json"))
cache_f = f"{T}/cache.json"; cache = json.load(open(cache_f)) if os.path.exists(cache_f) else {}
for s in sc:
    if s["sp"] in ("pig", "sfx"): continue
    v = VOICE[s["sp"]]; key = f"{v}|{s['text']}"; wav = f"{T}/{s['id']}.wav"
    if cache.get(s["id"], {}).get("key") == key and os.path.exists(wav): continue
    for att in range(5):
        try: mp3, words = tts(s["text"], *v); break
        except Exception as ex: print("retry", s["id"], ex); time.sleep(3 + att * 3)
    else: raise SystemExit("tts failed " + s["id"])
    a = decode(mp3)
    idx = np.where(np.abs(a) > 0.01)[0]; st = max(0, idx[0] - int(.03 * SR)); a = a[st: idx[-1] + int(.08 * SR)]
    words = [[w, round(max(0, b - st / SR), 3), round(e - st / SR, 3)] for w, b, e in words]
    for k in range(len(words) - 1, 0, -1):
        gap = words[k][1] - words[k - 1][2]
        if gap > 0.42:
            cut = gap - 0.32; i0 = int((words[k - 1][2] + 0.12) * SR); a = np.concatenate([a[:i0], a[i0 + int(cut * SR):]])
            for j in range(k, len(words)): words[j] = [words[j][0], round(words[j][1] - cut, 3), round(words[j][2] - cut, 3)]
    sf.write(wav, a, SR); cache[s["id"]] = {"key": key, "words": words}
    print("tts", s["id"], s["sp"], round(len(a) / SR, 2), " ".join(w[0] for w in words), flush=True)
    json.dump(cache, open(cache_f, "w"), indent=1, ensure_ascii=False)
GAP = {"h1": .35, "h2": .6, "s1": .4, "s2": .45, "s3": .5, "s4": .55, "s5": .4, "s6": .6, "s7": .6, "cta": .8}
out = [np.zeros(int(.2 * SR), np.float32)]; t = .2; tl = []
for s in sc:
    if s["sp"] in ("pig", "sfx"):
        d = s["dur"]; a = np.zeros(int(d * SR), np.float32); words = [[s["text"], 0.0, d * 0.8]] if s["text"] else []
    else:
        a, _ = sf.read(f"{T}/{s['id']}.wav", dtype="float32"); words = [list(w) for w in cache[s["id"]]["words"]]
    if s["id"] == "__none__":
        ins = .45; k = [i for i, w in enumerate(words) if w[0].lower() == "nichts"][0]; cut = int((words[k][1] - .02) * SR)
        a = np.concatenate([a[:cut], np.zeros(int(ins * SR), np.float32), a[cut:]])
        words = [w if i < k else [w[0], w[1] + ins, w[2] + ins] for i, w in enumerate(words)]
    dur = len(a) / SR
    tl.append({"id": s["id"], "sp": s["sp"], "start": round(t, 3), "end": round(t + dur, 3),
               "words": [[w[0], round(t + w[1], 3), round(t + w[2], 3)] for w in words]})
    g = GAP[s["id"]]; out += [a, np.zeros(int(g * SR), np.float32)]; t += dur + g
v = np.concatenate(out); sf.write(f"{P}/voice.wav", v, SR)
d = {"duration": round(len(v) / SR + 0.3, 3), "lines": tl}
json.dump(d, open(f"{P}/timeline.json", "w"), indent=1, ensure_ascii=False)
lines = open(f"{P}/data.js").read().split("\n")
lines = ["window.TL=" + json.dumps(d, ensure_ascii=False) + ";" if l.startswith("window.TL=") else l for l in lines]
open(f"{P}/data.js", "w").write("\n".join(lines)); print("duration", d["duration"])
