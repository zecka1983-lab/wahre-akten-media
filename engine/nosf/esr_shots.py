"""Re-extract every shot through Real-ESRGAN (general-x4v3), blended 60/40 with lanczos, then tint -> shots_hd/<dir>/%04d.jpg
usage: python esr_shots.py WORKER_INDEX NUM_WORKERS"""
import json, os, subprocess, sys, shutil, re
wi, nw = int(sys.argv[1]), int(sys.argv[2])
src = open("shots.py").read()
TINT = {"teal": "rr=0.50:gg=0.92:bb=1.0", "amber": "rr=1.0:gg=0.80:bb=0.50", "rose": "rr=1.0:gg=0.70:bb=0.66"}
# parse shot rows from shots.py
rows = re.findall(r'\(([^()]*?\)?[^()]*?),\s*(\d), ([\d.]+), (\d+), ([\d.]+), ([\d.]+), "(\w+)", "(\w+)"\)', src)
shots = json.loads(open("shots.js").read()[len("window.SHOTS="):-1])
assert len(rows) == len(shots), (len(rows), len(shots))
for k, (r, s) in enumerate(zip(rows, shots)):
    if k % nw != wi: continue
    _, part, t, cx, _, _, tint, tag = r
    out = s["dir"].replace("shots/", "shots_hd/")
    if os.path.exists(out) and len(os.listdir(out)) >= s["n"]: continue
    tmp_in, tmp_out = f"_esr/{k}_in", f"_esr/{k}_out"
    os.makedirs(tmp_in, exist_ok=True); os.makedirs(out, exist_ok=True)
    d = s["t1"] - s["t0"] + 0.1
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", f"src/alpha_{part}.mpg", "-t", f"{d:.3f}", "-vf",
        f"yadif,fps=30,scale=640:480,crop=480:480:{cx}:0,hqdn3d=1.5:1.5:3:3", f"{tmp_in}/%04d.png"], check=True)
    subprocess.run(["python3", "esr.py", tmp_in, tmp_out], check=True, env={**os.environ, "T": os.environ.get("T", "2")})
    vf = (f"[0:v]scale=1080:1080:flags=lanczos,format=gbrp[a];[1:v]scale=1080:1080:flags=lanczos,format=gbrp[b];"
          f"[b][a]blend=all_expr='A*0.6+B*0.4',format=gray,format=rgb24,colorchannelmixer={TINT[tint]},eq=contrast=1.12:gamma=0.95,unsharp=3:3:0.4:3:3:0[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp_in}/%04d.png", "-i", f"{tmp_out}/%04d.png", "-filter_complex", vf, "-map", "[o]", "-q:v", "3", f"{out}/%04d.jpg"], check=True)
    shutil.rmtree(tmp_in); shutil.rmtree(tmp_out)
    print("done", k, tag, len(os.listdir(out)), flush=True)
