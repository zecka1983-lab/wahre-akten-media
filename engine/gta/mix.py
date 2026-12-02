import json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; rng = np.random.default_rng(2); DUR = 24.3; N = int(DUR * SR); T = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
W = json.load(open("tl.json"))["words"]
def Wd(w, n=0):
    k = 0
    for x in W:
        if x[0].lower().startswith(w):
            if k == n: return x[1]
            k += 1
sfx = np.zeros(N)
def put(x, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(x))
    if 0 <= i < N: sfx[i:j] += x[:j - i] * g
whoosh = lambda d=.35: bp(rng.standard_normal(int(d * SR)), 500, 5000) * np.sin(np.pi * T(d) / d) ** 2 * .5
def boom(d=1.4): t = T(d); return np.tanh(np.sin(2 * np.pi * np.cumsum(50 * np.exp(-t * 2) + 30) / SR) * np.exp(-t * 2.5) * 1.6)
def ding(f=1760): t = T(.4); return np.sin(2 * np.pi * f * t) * np.exp(-t * 10) * .5
def cash(): t = T(.7); return (np.sin(2 * np.pi * 2093 * t) + .6 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 6) * .35 + bp(rng.standard_normal(len(t)), 3000, 9000) * np.exp(-t * 30) * .4
def jingle():  # mission passed: rising major arpeggio + chord
    out = np.zeros(int(2.4 * SR))
    for k, m in enumerate([60, 64, 67, 72]):
        f = 440 * 2 ** ((m - 69) / 12); t = T(1.6); x = (np.sign(np.sin(2 * np.pi * f * t)) * .3 + np.sin(2 * np.pi * f * t)) * np.exp(-t * 2.2) * .25
        i = int(k * 0.12 * SR); out[i:i + len(x)] += x[:len(out) - i]
    return out
cuts = [Wd("hund") - .25, Wd("diese") - .1, Wd("platz") - .1, Wd("platz", 1) - .1, Wd("mit") - .1, Wd("kellner") - .15, Wd("heute") - .1]
for t in cuts: put(whoosh(), t - .17, .6)
put(boom(), 0.05, .7); put(boom(), Wd("hund") - .1, .8); put(cash(), Wd("geld"), .8)
for k in range(5): put(ding(1500 + k * 120), Wd("fünf") + k * .12, .7)
put(boom(), Wd("platz", 1) - .05, 1.0); put(jingle(), Wd("star-lord") - .1, 1.0)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "../stars/voice.wav", "-t", str(DUR), "-ar", str(SR), "-ac", "1", "-af", "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=3", "v.wav"])
v, _ = sf.read("v.wav", dtype="float32"); voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
g = np.ones(N); g[-int(.4 * SR):] = np.linspace(1, 0, int(.4 * SR))
sfx /= np.abs(sfx).max(); mix = (voice * 1.25 + sfx * .32) * g; mix /= np.abs(mix).max() / .95
sf.write("audio.wav", np.stack([mix, mix], 1).astype(np.float32), SR); print("ok")
