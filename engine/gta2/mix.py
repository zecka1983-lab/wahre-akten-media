import json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; rng = np.random.default_rng(4); DUR = 21.6; N = int(DUR * SR); T = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
W = json.loads(open("tl.js").read()[len("window.TL="):-1])["words"]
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
def boom(d=1.2): t = T(d); return np.tanh(np.sin(2 * np.pi * np.cumsum(55 * np.exp(-t * 2) + 32) / SR) * np.exp(-t * 3) * 1.6)
def tick(): t = T(.04); return np.sin(2 * np.pi * 3000 * t) * np.exp(-t * 120) * .4
def clink(f): t = T(.3); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 14) * .3
def notif(): t = T(.5); return (np.sin(2 * np.pi * 1320 * t) * (t < .12) + np.sin(2 * np.pi * 1760 * t) * (t >= .12)) * np.exp(-(t % .12) * 10) * .35
def click(): t = T(.08); return bp(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 80) * .8
def jingle():
    out = np.zeros(int(2 * SR))
    for k, m in enumerate([67, 71, 74, 79]):
        f = 440 * 2 ** ((m - 69) / 12); t = T(1.3); x = (np.sign(np.sin(2 * np.pi * f * t)) * .3 + np.sin(2 * np.pi * f * t)) * np.exp(-t * 2.5) * .25
        i = int(k * .1 * SR); out[i:i + len(x)] += x[:len(out) - i]
    return out
cuts = [Wd("heute") - .12, Wd("chris") - .1, Wd("er", 1) - .1, Wd("er", 2) - .1, Wd("und", 0) - .1, Wd("und", 1) - .1]
for t in cuts: put(whoosh(), t - .17, .6)
put(boom(), .05, .7)
r0 = Wd("achtzig") - .1
for k in range(28): put(tick(), r0 + k * .05, .6)
for k in range(12): put(clink(2000 + 300 * (k % 4)), r0 + k * .09 + .55, .7)
put(boom(), Wd("chris") - .05, .7)
put(notif(), Wd("er", 1) - .05, 1.0); put(notif(), Wd("schauspielerin") - .05, 1.0)
put(click(), Wd("filmrolle") - .1, 1.0); put(jingle(), Wd("filmrolle") + .15, 1.0)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "voice.wav", "-t", str(DUR), "-ar", str(SR), "-ac", "1", "-af", "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=3", "v48.wav"])
v, _ = sf.read("v48.wav", dtype="float32"); voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
g = np.ones(N); g[-int(.4 * SR):] = np.linspace(1, 0, int(.4 * SR))
sfx /= np.abs(sfx).max(); mix = (voice * 1.25 + sfx * .32) * g; mix /= np.abs(mix).max() / .95
sf.write("audio.wav", np.stack([mix, mix], 1).astype(np.float32), SR); print("ok")
