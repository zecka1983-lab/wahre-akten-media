"""Dark horror bed (drone + pulse + bells) + SFX (boom, whoosh, riser, stamp), ducked under voice -> final_audio.wav"""
import json, os, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
P = os.path.dirname(os.path.abspath(__file__)); SR = 48000; rng = np.random.default_rng(3)
tl = json.load(open(f"{P}/timeline.json")); L = {l["id"]: l for l in tl["lines"]}
S = lambda i: L[i]["start"]; E = lambda i: L[i]["end"]
def Wt(i, w, n=0):
    k = 0
    for x in L[i]["words"]:
        if x[0].lower().startswith(w.lower()):
            if k == n: return x[1]
            k += 1
    raise KeyError(i + w)
shots = json.loads(open(f"{P}/shots.js").read()[len("window.SHOTS="):-1])
DUR = tl["duration"] + 0.5; N = int(DUR * SR); tt = np.arange(N) / SR
T = lambda d: np.arange(int(d * SR)) / SR
def lp(x, f): return sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
sfx = np.zeros(N); music = np.zeros(N)
def put(buf, x, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(x))
    if i < N and j > i: buf[i:j] += x[:j - i] * g
# ---- sfx ----
def boom(d=2.2):
    t = T(d); f = 48 * np.exp(-t * 1.5) + 28
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    n = lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 9) * 0.6
    return np.tanh((s + n) * 1.6) * 0.9
def whoosh(d=0.5):
    t = T(d); n = rng.standard_normal(len(t)); e = np.sin(np.pi * t / d) ** 2
    return bp(n, 400, 4000) * e * 0.35
def riser(d=1.6):
    t = T(d); n = hp(rng.standard_normal(len(t)), 1200) * (t / d) ** 2.5
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * (t / d) ** 2) / SR) * (t / d) ** 3 * 0.15
    return (n * 0.3 + tone)
def stamp():
    t = T(0.5); return np.tanh(lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 25) * 3) * 0.6 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 12) * 0.6
def hit():
    t = T(1.2); return (np.sin(2 * np.pi * 55 * t) * np.exp(-t * 4) + bp(rng.standard_normal(len(t)), 2000, 9000) * np.exp(-t * 18) * 0.3) * 0.8
def heartbeat():
    t = T(0.35); b = np.sin(2 * np.pi * 50 * t) * np.exp(-t * 18)
    out = np.zeros(int(0.8 * SR)); out[:len(b)] += b; out[int(.22 * SR):int(.22 * SR) + len(b)] += b * 0.7; return lp(out, 200) * 1.2
for s in shots[1:]: put(sfx, whoosh(0.45), s["t0"] - 0.22, 0.6)
put(sfx, hit(), 0.18, 0.9); put(sfx, boom(1.8), Wt("h1", "dracula") - 0.05, 0.9); put(sfx, stamp(), Wt("h1", "gericht") - 0.05, 0.9)
put(sfx, riser(1.4), Wt("h2", "wie") - 1.35, 0.8); put(sfx, boom(1.8), Wt("h2", "wie"), 0.9)
put(sfx, stamp(), Wt("s1", "die") - 0.05, 0.9)
put(sfx, hit(), Wt("s2", "graf"), 0.6)
for k in range(3): put(sfx, heartbeat(), Wt("s3", "legende") + k * 0.8, 0.7)
put(sfx, hit(), Wt("s4", "1925"), 0.8)
put(sfx, riser(1.2), Wt("s4", "alle") - 1.1, 0.7); put(sfx, stamp(), Wt("s4", "alle") - 0.05, 1.0); put(sfx, boom(1.6), Wt("s4", "alle") - 0.05, 0.6)
put(sfx, stamp(), Wt("s5", "pleite") - 0.08, 0.8)
put(sfx, riser(1.5), Wt("s6", "nosferatu") - 1.45, 0.8); put(sfx, boom(), Wt("s6", "nosferatu") - 0.05, 0.9)
put(sfx, hit(), Wt("s7", "sonnen"), 0.8)
put(sfx, boom(2.5), S("cta") - 0.1, 0.7)
# ---- music: drone in D minor + pulse + sparse bells ----
def note(m): return 440 * 2 ** ((m - 69) / 12)
lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * tt)
drone = sum(a * np.sin(2 * np.pi * note(m) * tt + 0.3 * np.sin(2 * np.pi * 0.11 * tt * (i + 1))) for i, (m, a) in enumerate([(38, .5), (45, .3), (50, .22), (53, .12)]))
air = lp(hp(rng.standard_normal(N), 300), 1800) * (0.15 + 0.15 * lfo)
music += drone * (0.6 + 0.4 * lfo) + air
# pulse (low tom) from s1 on, 100 bpm
beat = 60 / 100; tom = lambda: np.sin(2 * np.pi * np.cumsum(90 * np.exp(-T(.4) * 8) + 45) / SR) * np.exp(-T(.4) * 9)
t = S("s1")
while t < S("cta"):
    if not (Wt("s4", "alle") - 0.3 < t < E("s4") + 0.2): put(music, tom(), t, 0.55)
    t += beat
# bells (minor arpeggio)
bell = lambda f: (np.sin(2 * np.pi * f * T(2.5)) + 0.4 * np.sin(2 * np.pi * f * 2.76 * T(2.5))) * np.exp(-T(2.5) * 2.2)
seq = [62, 65, 69, 68]; t = S("s1"); k = 0
while t < S("cta"):
    put(music, bell(note(seq[k % 4] + 12)), t, 0.09); t += beat * 4; k += 1
g = np.ones(N)
def ramp(t0, t1, v0, v1):
    m = (tt >= t0) & (tt < t1); g[m] = v0 + (v1 - v0) * (tt[m] - t0) / max(1e-3, t1 - t0)
ramp(0, 0.4, 0, 1)
ramp(Wt("s4", "alle") - 0.4, Wt("s4", "alle"), 1, 0.35); ramp(Wt("s4", "alle"), E("s4") + 0.2, 0.35, 0.35); ramp(E("s4") + 0.2, E("s4") + 0.6, 0.35, 1)
g[tt > DUR - 1.2] *= np.linspace(1, 0, (tt > DUR - 1.2).sum())
music *= g
# ---- voice + ducking ----
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{P}/voice.wav", "-af", "highpass=f=70,equalizer=f=1000:t=q:w=0.8:g=-2,highshelf=f=8000:g=-1.5,bass=g=2:f=100,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=120:makeup=3,aecho=0.8:0.5:45|90:0.12|0.07", f"{P}/voice_fx.wav"])
v, vsr = sf.read(f"{P}/voice_fx.wav", dtype="float32")
v = np.interp(np.arange(0, len(v), vsr / SR), np.arange(len(v)), v)
voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
envv = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
duck = 1 - 0.72 * np.clip(envv / 0.02, 0, 1)
music /= np.abs(music).max(); sfx /= max(1e-9, np.abs(sfx).max())
mix = voice * 1.3 + music * 0.16 * duck + sfx * 0.42
mix /= np.abs(mix).max() / 0.95
sf.write(f"{P}/final_audio.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
print("ok", DUR)
