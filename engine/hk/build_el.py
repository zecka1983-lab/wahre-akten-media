"""German VO via ElevenLabs (with-timestamps) -> voice.wav + timeline.json + data.js (TL line)"""
import json, os, sys, subprocess, base64, time, re, numpy as np, soundfile as sf, urllib.request
P = os.path.dirname(os.path.abspath(__file__)); T = f"{P}/tts_el"; VID = ("xouqnknI7nCiPaJ9gwt8", 1.0, 0.45, 0.35); os.makedirs(T, exist_ok=True)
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
L = [(c["id"], l[0], l[1]) for c in sc["chapters"] for l in c["lines"]]
def one(item):
    ch, lid, text = item; key = f"{VID}|{text}"; wav = f"{T}/{lid}.wav"
    if cache.get(lid, {}).get("key") == key and os.path.exists(wav): return
    for att in range(5):
        try: mp3, words = tts(text, *VID); break
        except Exception as ex: print("retry", lid, ex, flush=True); time.sleep(3 + att * 3)
    else: raise SystemExit("tts failed " + lid)
    a = decode(mp3); idx = np.where(np.abs(a) > 0.01)[0]; st = max(0, idx[0] - int(.03 * SR)); a = a[st: idx[-1] + int(.1 * SR)]
    words = [[w, round(max(0, b - st / SR), 3), round(e - st / SR, 3)] for w, b, e in words]
    for k in range(len(words) - 1, 0, -1):
        gap = words[k][1] - words[k - 1][2]
        if gap > 0.55:
            cut = gap - 0.45; i0 = int((words[k - 1][2] + 0.15) * SR); a = np.concatenate([a[:i0], a[i0 + int(cut * SR):]])
            for j in range(k, len(words)): words[j] = [words[j][0], round(words[j][1] - cut, 3), round(words[j][2] - cut, 3)]
    sf.write(wav, a, SR); cache[lid] = {"key": key, "words": words}
    print("tts", lid, round(len(a) / SR, 2), flush=True)
import concurrent.futures as cf
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(one, L))
json.dump(cache, open(cache_f, "w"), indent=1, ensure_ascii=False)
PRE = {"b5": 1.2, "b7b": 0.9, "b9": 1.3, "m2": 1.4, "m8": 1.5, "n6": 1.2, "z5": 1.3, "e2b": 0.7, "q6": 1.0, "a2b": 0.6, "v8": 0.8}
out = [np.zeros(int(1.0 * SR), np.float32)]; t = 1.0; tl = []; prev = None
for ch, lid, text in L:
    g = (1.6 if prev and ch != prev else 0) + PRE.get(lid, 0)
    if g: out.append(np.zeros(int(g * SR), np.float32)); t += g
    a, _ = sf.read(f"{T}/{lid}.wav", dtype="float32"); dur = len(a) / SR
    tl.append({"id": lid, "chapter": ch, "start": round(t, 3), "end": round(t + dur, 3), "text": text,
               "words": [[w[0], round(t + w[1], 3), round(t + w[2], 3)] for w in cache[lid]["words"]]})
    out += [a, np.zeros(int(.5 * SR), np.float32)]; t += dur + .5; prev = ch
out.append(np.zeros(int(2.5 * SR), np.float32)); v = np.concatenate(out)
subprocess.run(["true"]); sf.write(f"{P}/voice_el24.wav", v, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{P}/voice_el24.wav", "-ar", "48000", f"{P}/voice_el.wav"])
json.dump({"duration": round(len(v) / SR, 3), "lines": tl}, open(f"{P}/timeline_el.json", "w"), indent=0, ensure_ascii=False)
print("duration", round(len(v) / SR / 60, 2), "min")
