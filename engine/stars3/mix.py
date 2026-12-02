import json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; rng = np.random.default_rng(1)
D = json.loads(open("data.js").read()[9:-1]); N = int((D["duration"] + 0.5) * SR); T = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x); lp = lambda x, f: sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
sfx = np.zeros(N)
def put(x, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(x))
    if 0 <= i < N: sfx[i:j] += x[:j - i] * g
def whoosh(d=.35): t = T(d); return bp(rng.standard_normal(len(t)), 500, 5000) * np.sin(np.pi * t / d) ** 2 * .5
def boom(d=1.6): t = T(d); f = 50 * np.exp(-t * 2) + 30; return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5) * 1.6) * .9
def hit(): t = T(.6); return np.sin(2 * np.pi * 60 * t) * np.exp(-t * 8) + bp(rng.standard_normal(len(t)), 2000, 9000) * np.exp(-t * 25) * .4
def kaching(): t = T(.8); return (np.sin(2 * np.pi * 2093 * t) + .6 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 6) * .35 + bp(rng.standard_normal(len(t)), 3000, 9000) * np.exp(-t * 30) * .4
def riser(d=1.4): t = T(d); return bp(rng.standard_normal(len(t)), 1500, 8000) * (t / d) ** 2.5 * .5
for k, s in enumerate(D["shots"][1:]): put(whoosh(), s["t0"] - .17, .55); put(hit(), s["t0"], .35)
for r in D["ranks"]: put(boom(), r["t"] + .03, 1.0)
for m in D["money"]:
    if m["val"] or m["fmt"] != "$0": put(kaching(), m["t"] + .5, .9)
    else: put(hit(), m["t"], .9)
for st in D.get("stamps", []): put(boom(1.2), st["t"], 1.0); put(hit(), st["t"], 1.0)
put(riser(), D["ranks"][-1]["t"] - 1.4, .8); put(boom(2.2), 0.05, .8)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "../stars/voice.wav", "-ar", str(SR), "-ac", "1", "-af", "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=3", "voice48.wav"])
v, _ = sf.read("voice48.wav", dtype="float32"); voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
sfx /= np.abs(sfx).max(); mix = voice * 1.25 + sfx * .3; mix /= np.abs(mix).max() / .95
sf.write("final_audio.wav", np.stack([mix, mix], 1).astype(np.float32), SR); print("ok")
