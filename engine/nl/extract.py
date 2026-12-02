"""timeline + script shot ids -> clips/<line>_<k>/%04d.jpg (1440x1080, unified cold grade) + segs.json"""
import json, sys, os, subprocess, concurrent.futures as cf
tl = json.load(open(sys.argv[1])); sc = json.load(open("script.json")); CAT = json.load(open("cat.json"))
SH = {l[0]: l[2] for c in sc["chapters"] for l in c["lines"]}
CL = os.environ.get("CLIPS", "clips")
IMGDIR = os.environ.get("IMGDIR", "img"); COLOR = os.environ.get("COLOR")
GRADE = "colorchannelmixer=rr=0.80:gg=0.95:bb=1.0"
import re
CAT = CAT  # noqa
FC = json.load(open("scores.json")) if os.path.exists("scores.json") else {}
def fine(sid, need=3.0):
    k = str(sid); s = CAT[sid]
    if k not in FC:
        r = subprocess.run(["ffmpeg", "-ss", str(s["a"]), "-t", str(s["b"] - s["a"]), "-i", f"../nosf/src/alpha_{s['p']}.mpg", "-an", "-vf", "yadif,scale=160:120,select='gte(scene,0)',metadata=print", "-f", "null", "-"], capture_output=True, text=True)
        ts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]; sc = [float(x) for x in re.findall(r"scene_score=([0-9.]+)", r.stderr)]
        FC[k] = list(zip(ts, sc)); json.dump(FC, open("scores.json", "w"))
    m = (s["a"] + s["b"]) / 2; want = min(2.0, s["b"] - s["a"] - 0.5)
    for th in (0.12, 0.18, 0.25, 0.35, 0.5, 9):
        b = [s["a"]] + [s["a"] + t for t, v in FC[k] if v > th] + [s["b"]]
        for x, y in zip(b, b[1:]):
            if x <= m <= y: iv = [x, y]
        if iv[1] - iv[0] >= want: return iv
    return [s["a"], s["b"]]
L = tl["lines"]; jobs = []; segs = []
for i, l in enumerate(L):
    t0 = 0 if i == 0 else segs[-1]["t1"]; t1 = L[i + 1]["start"] - 0.25 if i + 1 < len(L) else tl["duration"]
    ids = l.get("shots") or SH[l["id"]]; step = (t1 - t0) / len(ids)
    for k, sid in enumerate(ids):
        if isinstance(sid, str):
            n = int(round((step + 1.0) * 30)); d = f"{CL}/{l['id']}_{k}"
            segs.append({"t0": round(t0 + k * step, 3), "t1": round(t0 + (k + 1) * step, 3), "dir": d, "n": n, "sid": sid}); jobs.append(("img", sid[4:], 0, 1, n, d)); continue
        s = dict(CAT[sid]); s["a"], s["b"] = fine(sid); need = step + 1.0  # +1s for crossfade
        a = s["a"] + 0.25; avail = s["b"] - a - 0.25
        f = max(1.0, need / avail); f = min(f, 2.5); span = min(avail, need / f)
        a = max(a, (s['a'] + s['b']) / 2 - span / 2)
        n = int(round(need * 30)); d = f"{CL}/{l['id']}_{k}"
        segs.append({"t0": round(t0 + k * step, 3), "t1": round(t0 + (k + 1) * step, 3), "dir": d, "n": n, "sid": sid})
        jobs.append((s["p"], a, span, f, n, d))
def run(j):
    p, a, span, f, n, d = j
    if os.path.exists(f"{d}/{n:04d}.jpg"): return
    os.makedirs(d, exist_ok=True)
    if p == "img":
        vf = (f"scale=1890:1080,crop=1440:1080,zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1440x1080:fps=30,eq=contrast=1.08:saturation=0.85" if COLOR else f"scale=1890:1080,crop=1440:1080,zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1440x1080:fps=30,format=gray,format=rgb24,{GRADE},eq=contrast=1.1:gamma=0.95,noise=alls=10:allf=t")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{IMGDIR}/{a}.jpg", "-vf", vf, "-frames:v", str(n), "-q:v", "3", f"{d}/%04d.jpg"]); return
    vf = f"yadif,setpts={f:.3f}*PTS,fps=30,crop=704:470:8:5,scale=1440:1080:flags=lanczos,hqdn3d=2:2:4:4,format=gray,format=rgb24,{GRADE},eq=contrast=1.1:gamma=0.95,unsharp=5:5:0.7:5:5:0,tpad=stop_mode=clone:stop_duration=5"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(span + 0.5), "-i", f"../nosf/src/alpha_{p}.mpg", "-vf", vf, "-frames:v", str(n), "-q:v", "3", f"{d}/%04d.jpg"])
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(run, jobs))
json.dump(segs, open(os.environ.get("SEGS", "segs.json"), "w")); print(len(segs), "segs")
