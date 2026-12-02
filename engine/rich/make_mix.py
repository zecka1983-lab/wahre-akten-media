D = '/tmp/claude-0/-home-user/fd2863d1-bb78-5515-94a8-70cfc3a8b525/scratchpad/'
src = open(D + 'li3/audio_mix.py').read()
base = src[:src.index('# ---------- events ----------')]
tail = src[src.index('# ---- voice + ducking ----'):]
mus = src[src.index('# ---- music'):src.index('# dark driving ostinato')]
new = r'''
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
'''
music = mus + r'''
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
'''
open(D + 'rich/audio_mix.py', 'w').write(base + new + music + tail.replace('music * 0.16 * duck', 'music * 0.2 * duck'))
print('mix script written')
