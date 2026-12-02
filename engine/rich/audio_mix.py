"""Synthesize SFX + light pizzicato music, duck under voice, mix to final_audio.wav."""
import json, os, numpy as np, soundfile as sf
P = os.path.dirname(os.path.abspath(__file__))
SR = 48000
rng = np.random.default_rng(7)
tl = json.load(open(f"{P}/timeline.json")); L = {l["id"]: l for l in tl["lines"]}
S = lambda i: L[i]["start"]; E = lambda i: L[i]["end"]
def Wt(i, txt, n=0):
    k = 0
    for w in L[i]["words"]:
        if "".join(ch for ch in w[0].lower() if ch.isalnum()).startswith(txt):
            if k == n: return w[1]
            k += 1
    raise KeyError(i + txt)
DUR = tl["duration"] + 0.5
N = int(DUR * SR)
t_ = lambda d: np.arange(int(d * SR)) / SR

def env_exp(d, k): return np.exp(-t_(d) * k)
def lowpass(x, a):  # one-pole
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def noise(d): return rng.standard_normal(int(d * SR))

def pop():
    t = t_(0.09); f = 900 * np.exp(-t * 25) + 300
    return 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(0.09, 40)
def whoosh(d=0.55):
    n = noise(d); t = t_(d); e = np.sin(np.pi * t / d) ** 2
    hp = n - lowpass(n, 0.05); return 0.35 * lowpass(hp, 0.25) * e
def thump(f0=70, d=0.5, amp=0.9):
    t = t_(d); f = f0 * (1 + 2 * np.exp(-t * 30))
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 7)
def bang():
    d = 0.6; n = noise(d) * env_exp(d, 18); return 0.8 * (lowpass(n, 0.35) + 0.6 * thump(55, d, 1.0))
def boom():
    d = 1.0; return 0.6 * (lowpass(noise(d) * env_exp(d, 6), 0.04) * 3 + thump(45, d, 0.8))
def knock():
    return 0.7 * (thump(180, 0.15, 1.0) + 0.4 * lowpass(noise(0.15), 0.3) * env_exp(0.15, 40))
def bell(f=880):
    d = 2.2; t = t_(d)
    return 0.25 * sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * (2 + m)) for m, a in [(1, 1), (2.76, .4), (5.4, .2)])
def crackle(d=1.2):
    x = np.zeros(int(d * SR))
    for _ in range(40):
        i = rng.integers(0, len(x) - 2000); x[i:i + 600] += noise(600 / SR) * env_exp(600 / SR, 60) * rng.uniform(.1, .4)
    return x
def sting():  # comedic descending "wah"
    d = 0.9; t = t_(d); f = 330 * 2 ** (-t * 0.9)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.12
    return lowpass(s * env_exp(d, 2.5), 0.15)

sfx = np.zeros(N)
def put(x, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(x)); sfx[i:j] += g * x[:j - i]


def grunt(d=0.35, f0=95):
    t = t_(d); f = f0 * (1 + 0.3 * np.sin(np.pi * t / d))
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + 0.3 * rng.standard_normal(len(t))
    return 0.5 * lowpass(s, 0.08) * np.sin(np.pi * t / d) ** 0.5
def horn(d=1.2, f=110):
    t = t_(d); e = np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.3)
    return 0.35 * e * (np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*1.5*t) + 0.3*np.sin(2*np.pi*f*2*t))

def rumble(d=2.5, amp=1.0):
    n = noise(d); x = lowpass(lowpass(n, 0.01), 0.02) * 6
    t = t_(d); e = np.minimum(1, t / 0.05) * np.exp(-t * 1.6) * (1 + 0.4 * np.sin(t * 9))
    return amp * x * e
def step(): return 0.5 * (thump(110, 0.09, 1.0) + 0.5 * lowpass(noise(0.09), 0.2) * env_exp(0.09, 45))
def siren(d=1.6):
    t = t_(d); f = 760 + 260 * np.sin(2 * np.pi * 1.6 * t); s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return 0.22 * s * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.2)
def newsting():
    t = t_(1.2); out = 0
    for f, a in [(220, 1), (330, .6), (440, .5), (659, .35)]: out = out + a * np.sin(2 * np.pi * f * t)
    return 0.18 * out * np.exp(-t * 2.2) * np.minimum(1, t / 0.01)
def rocket(d=0.9):
    n = noise(d); t = t_(d); e = np.minimum(1, t / d) ** 2 * np.minimum(1, (d - t) / 0.05)
    hp = n - lowpass(n, 0.08); return 0.45 * lowpass(hp, 0.3 + 0.3 * 0) * e
def big_boom(): return 0.9 * boom() + 0.5 * np.concatenate([bang(), np.zeros(int(0.4 * SR))])[:int(1.0 * SR)] + 0.0
def ring():
    d = 1.4; t = t_(d); s = 0.5 * (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)); gate = ((t % 0.7) < 0.45).astype(float)
    return 0.2 * s * gate
def tick(): return 0.25 * lowpass(noise(0.03), 0.6) * env_exp(0.03, 120)

def kaching():
    t = t_(0.9); out = 0
    for f, a in [(2093, 1), (2637, .7), (3136, .5)]: out = out + a * np.sin(2 * np.pi * f * t) * np.exp(-t * 6)
    return 0.25 * out
def riser(d=1.5):
    n = noise(d); t = t_(d); hp = n - lowpass(n, 0.03); return 0.25 * hp * (t / d) ** 2
def tick(): return 0.25 * lowpass(noise(0.03), 0.6) * env_exp(0.03, 120)
# ---------- events ----------
put(boom(), 0.0, 0.8)
for id_ in ["p5", "p4", "p3", "p2", "p1"]:
    put(whoosh(0.45), S(id_) - 0.35, 1.0); put(boom(), S(id_) - 0.02, 0.9); put(thump(55, 0.6, 1.0), S(id_))
for id_, w in [("p5", "vermögen"), ("p4", "rund"), ("p3", "rund"), ("p2", "rund"), ("p1", "rund")]:
    tm = Wt(id_, w); put(kaching(), tm + 0.75, 1.0)
    for k in range(12): put(tick(), tm + k * 0.06, 0.7)
put(kaching(), Wt("h1", "zwei") + 0.7, 1.0)
for k in range(12): put(tick(), Wt("h1", "zwei") - 0.1 + k * 0.06, 0.7)
put(riser(1.6), S("p1") - 1.6, 1.0)
for t in [Wt("h1", "zusammen"), Wt("h1", "fast"), Wt("h1", "fast") + 0.27, Wt("h1", "zwei"), Wt("h1", "billionen"), Wt("h1", "dollar"), S("h2"),
          Wt("h1", "mehr"), Wt("p5", "neunzehn"), Wt("p5", "heute"), Wt("p3", "name"), Wt("p2", "am"), Wt("p1", "geboren"), Wt("p4", "als"), Wt("p4", "später"), Wt("p3", "google"), Wt("p3", "heute"), Wt("p2", "1994"),
          Wt("p1", "tesla"), Wt("p1", "spacex"), Wt("p1", "xai"), Wt("p1", "laut"), S("fact"), Wt("fact", "über"), S("cta")]:
    put(whoosh(0.3), t - 0.18, 0.6)
put(sting(), Wt("h2", "doppelt"), 0.4)
for k in range(10): put(tick(), Wt("fact", "über") + k * 0.08, 0.7)
# ---- music: Karplus-Strong pizzicato march, 112 bpm ----
def pluck(freq, d=0.5, amp=0.3, damp=0.996):
    n = int(SR / freq); buf = rng.uniform(-1, 1, n); out = np.empty(int(d * SR))
    for i in range(len(out)):
        out[i] = buf[i % n]; buf[i % n] = damp * 0.5 * (buf[i % n] + buf[(i + 1) % n])
    return amp * out * np.linspace(1, 0, len(out)) ** 0.5
NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
cache = {}
def P_(m, d, a):
    k = (m, d)
    if k not in cache: cache[k] = pluck(NOTE(m), d, 1.0)
    return a * cache[k]
music = np.zeros(N); beat = 60 / 112
prog = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
mel = [72, 76, 79, 76, 74, 71, 74, 79, 72, 76, 81, 76, 77, 72, 69, 72]
def mput(x, t):
    i = int(t * SR); j = min(N, i + len(x));
    if i < N: music[i:j] += x[:j - i]


# punchy half-time beat, 140 bpm (C minor)
beat = 60 / 140; t = 0.0; bar = 0
progm = [48, 44, 51, 46]
def hat(): return 0.12 * (noise(0.03) - lowpass(noise(0.03), 0.3)) * env_exp(0.03, 150)
def clap(): return 0.3 * lowpass(noise(0.15), 0.6) * env_exp(0.15, 25)
while t < DUR:
    root = progm[bar % 4]
    for b in range(8):
        tb = t + b * beat / 2
        mput(hat(), tb)
        if b in (0, 3): mput(thump(50, 0.4, 0.9), tb); mput(P_(root - 12, 0.4, 0.3), tb)
        if b == 4: mput(clap(), tb)
        if b in (0, 2, 4, 6): mput(P_(root + 12 + [0, 3, 7, 10][b // 2], 0.25, 0.08), tb)
    t += 4 * beat; bar += 1
g = np.ones(N); tt = np.arange(N) / SR
def ramp(t0, t1, v0, v1):
    m = (tt >= t0) & (tt < t1); g[m] = v0 + (v1 - v0) * (tt[m] - t0) / (t1 - t0)
ramp(S("p1") - 1.6, S("p1"), 1, 0.2); ramp(S("p1"), S("p1") + 0.3, 0.2, 1)
g[tt > DUR - 0.8] *= np.linspace(1, 0, (tt > DUR - 0.8).sum())
music *= g
# ---- voice + ducking ----
import subprocess
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{P}/voice.wav","-af","highpass=f=90,equalizer=f=3200:t=q:w=1.2:g=3.5,highshelf=f=7000:g=2.5,acompressor=threshold=-22dB:ratio=3.5:attack=4:release=90:makeup=4",f"{P}/voice_fx.wav"])
v, vsr = sf.read(f"{P}/voice_fx.wav", dtype="float32")
v = np.interp(np.arange(0, len(v), vsr / SR), np.arange(len(v)), v)
voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
envv = np.abs(voice); k = int(0.15 * SR); envv = np.convolve(envv, np.ones(k) / k, "same")
duck = 1 - 0.7 * np.clip(envv / 0.02, 0, 1)
mix = voice * 1.35 + music * 0.2 * duck + sfx * 0.42
mix /= max(1e-9, np.abs(mix).max()) / 0.95
sf.write(f"{P}/final_audio.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
print("ok", DUR)
