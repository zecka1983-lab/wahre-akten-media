"""Long-form horror bed: slow drone (changes per chapter), air, sparse bells, chapter booms, label hits; ducked voice -> final_audio.wav
usage: python audio_mix.py timeline.json voice.wav"""
from scipy.ndimage import uniform_filter1d
import json, sys, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; rng = np.random.default_rng(5)
NAME = sys.argv[1]; tl = json.load(open(f"timeline_{NAME}.json")); VO = f"voice_{NAME}.wav"
D = json.loads(open(f"data_{NAME}.js").read()[len("window.D="):-1])
DUR = tl["duration"]; N = int(DUR * SR); tt = np.arange(N) / SR; T = lambda d: np.arange(int(d * SR)) / SR
lp = lambda x, f: sosfilt(butter(2, f, "low", fs=SR, output="sos"), x); hp = lambda x, f: sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
music = np.zeros(N); sfx = np.zeros(N)
def put(buf, x, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(x))
    if 0 <= i < N and j > i: buf[i:j] += x[:j - i] * g
def boom(d=3.0):
    t = T(d); f = 46 * np.exp(-t * 1.2) + 26
    return np.tanh((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6) + lp(rng.standard_normal(len(t)), 250) * np.exp(-t * 7) * .5) * 1.5) * .9
def whoosh(d=.7):
    t = T(d); return bp(rng.standard_normal(len(t)), 300, 3500) * np.sin(np.pi * t / d) ** 2 * .35
def hit():
    t = T(1.5); return np.sin(2 * np.pi * 52 * t) * np.exp(-t * 3.5) * .8 + bp(rng.standard_normal(len(t)), 2000, 8000) * np.exp(-t * 14) * .2
note = lambda m: 440 * 2 ** ((m - 69) / 12)
# drone: root changes with chapter (D minor -> Bb -> G minor -> A)
roots = [38, 38, 34, 31, 38, 33, 34, 38]
chap_t = [0] + [c["t"] for c in D["chap"]] + [DUR]
root = np.zeros(N)
for k in range(len(chap_t) - 1): root[int(chap_t[k] * SR):int(chap_t[k + 1] * SR)] = roots[k % len(roots)]
root = uniform_filter1d(root, SR); root[:SR] = roots[0]; root[-SR:] = roots[(len(chap_t) - 2) % len(roots)]
f0 = 440 * 2 ** ((root - 69) / 12); ph = 2 * np.pi * np.cumsum(f0) / SR
lfo = .5 + .5 * np.sin(2 * np.pi * .05 * tt)
drone = .5 * np.sin(ph) + .3 * np.sin(ph * 1.5 + .4 * np.sin(2 * np.pi * .09 * tt)) + .2 * np.sin(ph * 2) + .1 * np.sin(ph * 2.4)
music += drone * (.55 + .45 * lfo) + lp(hp(rng.standard_normal(N), 250), 1500) * (.12 + .12 * lfo)
bell = lambda f: (np.sin(2 * np.pi * f * T(4)) + .4 * np.sin(2 * np.pi * f * 2.76 * T(4))) * np.exp(-T(4) * 1.3)
t = 6.0; seq = [74, 77, 81, 80, 77, 74, 73]; k = 0
while t < DUR - 8: put(music, bell(note(seq[k % 7])), t, .07); t += 7.5 + 3 * rng.random(); k += 1
put(sfx, hit(), .3, .8)
for c in D["chap"]: put(sfx, whoosh(1.2), c["t"] - .4, .8); put(sfx, boom(), c["t"] + .1, .9)
for l in D["labels"]: put(sfx, hit() if l["kind"] == "title" else whoosh(.6), l["t"] - (0 if l["kind"] == "title" else .2), .9 if l["kind"] == "title" else .5)
for i, s in enumerate(D["segs"][1:]): put(sfx, whoosh(.9), s["t0"] - .45, .18)
# ---- horror layers ----
amb = np.zeros(N)
gust = uniform_filter1d(np.abs(rng.standard_normal(N // 4800 + 2)), 3); gust = np.interp(tt, np.arange(len(gust)) * 0.1, gust)
amb += bp(rng.standard_normal(N), 180, 900) * (0.25 + gust * 0.6) * 0.5
def creak(d=None):
    d = d or 0.6 + rng.random() * 0.8; t = T(d); f = 220 - 90 * t / d + 25 * np.sin(2 * np.pi * 3 * t)
    pulses = (np.sin(2 * np.pi * np.cumsum(55 + 20 * rng.random() + 0 * t) / SR) > 0.6).astype(float)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * pulses * np.sin(np.pi * t / d) ** 0.5
    return bp(x + 0.3 * rng.standard_normal(len(t)) * pulses, 150, 1800) * 0.6
def step():
    t = T(0.35); return lp(np.sin(2 * np.pi * 70 * t) * np.exp(-t * 22) + bp(rng.standard_normal(len(t)), 250, 900) * np.exp(-t * 35) * 0.6, 900)
def heartbeat():
    t = T(0.3); b = np.sin(2 * np.pi * 48 * t) * np.exp(-t * 16); o = np.zeros(int(0.9 * SR)); o[:len(b)] += b; o[int(.24 * SR):int(.24 * SR) + len(b)] += .7 * b; return o
def cluster(d=3.0):
    t = T(d); x = sum(np.sign(np.sin(2 * np.pi * f * t + rng.random())) * 0.15 + np.sin(2 * np.pi * f * 1.003 * t) for f in (311, 330, 466, 494, 622))
    return hp(x, 200) * (1 - np.exp(-t * 40)) * np.exp(-t * 1.1) * 0.25
L = {l["id"]: l for l in tl["lines"]}
t = 30.0
while t < DUR - 20:
    put(sfx, creak(), t, 0.35); t += 9 + 9 * rng.random()
for a, b in D.get("steps", []):
    t = a + 0.3
    while t < b + 1.0: put(sfx, step(), t, 0.55); t += 0.75 + 0.1 * rng.random()
if "n4" in L:
    t = L["n4"]["start"]
    while t < L["n6"]["end"]: put(sfx, heartbeat(), t, 0.6); t += 0.95
g = np.ones(N)
for s0 in D.get("sting", []):
    put(sfx, cluster(), s0 - 0.05, 0.9); put(sfx, boom(), s0 - 0.05, 0.9)
    m = (tt > s0 - 1.3) & (tt < s0); g[m] *= np.clip((s0 - 0.15 - tt[m]) / 1.0, 0.05, 1)
m = tt < 2; g[m] = tt[m] / 2; m = tt > DUR - 4; g[m] *= np.linspace(1, 0, m.sum()); music *= g
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VO, "-af", os.environ.get("VFX", "highpass=f=80,equalizer=f=3000:t=q:w=1.2:g=3,acompressor=threshold=-22dB:ratio=3:attack=5:release=100:makeup=3"), "-ar", str(SR), "-ac", "1", f"voice_fx_{NAME}.wav"])
v, _ = sf.read(f"voice_fx_{NAME}.wav", dtype="float32"); voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
env = uniform_filter1d(np.abs(voice), int(.3 * SR)); duck = 1 - float(os.environ.get("DUCK", ".55")) * np.clip(env / .02, 0, 1)
music /= np.abs(music).max(); sfx /= np.abs(sfx).max()
amb /= np.abs(amb).max(); amb *= g
mix = voice * 1.3 + music * .17 * duck + sfx * .35 + amb * .06 * (0.5 + 0.5 * duck); mix /= np.abs(mix).max() / .95
sf.write(f"final_audio_{NAME}.wav", np.stack([mix, mix], 1).astype(np.float32), SR); print("ok", DUR)
