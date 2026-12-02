import numpy as np, subprocess, sys, json
FPS = 6
A = []; idx = []
for p in range(1, 6):
    a = np.fromfile(f"match/a{p}.raw", np.uint8).reshape(-1, 24, 32).astype(np.float32)
    A.append(a); idx += [(p, i / FPS) for i in range(len(a))]
A = np.concatenate(A).reshape(-1, 768)
def norm(x):
    x = x - x.mean(1, keepdims=True); return x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-6)
An = norm(A)
def hd(t, n=10):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", "src/hd.mp4", "-t", str(n / FPS + 0.05), "-vf", f"fps={FPS},scale=32:24,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8)[: n * 768].reshape(-1, 768).astype(np.float32)
out = {}
for t in map(float, sys.argv[1:]):
    H = norm(hd(t)); sims = H @ An.T  # (n, N)
    n = len(H); N = An.shape[0]
    best = None
    for spd in (0.8, 0.9, 1.0, 1.1, 1.25):  # alpha frames per hd frame
        offs = np.round(np.arange(n) * spd).astype(int)
        sc = np.zeros(N - offs[-1])
        for k, o in enumerate(offs): sc += sims[k, o:o + len(sc)]
        sc /= n; j = int(sc.argmax())
        if best is None or sc[j] > best[0]: best = (float(sc[j]), j, spd)
    s, j, spd = best; p, at = idx[j]
    out[t] = [p, round(at, 2), round(s, 3), spd]; print(t, "-> part", p, "t", round(at, 2), "score", round(s, 3), "spd", spd, flush=True)
json.dump(out, open("match/map.json", "w"))
