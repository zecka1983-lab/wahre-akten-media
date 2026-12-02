"""v2 shot list from the unrestored public-domain print (Alpha Video DVD, archive.org Nosferatu_DVD_quality).
(video_t0, part, src_t, crop_x on 640-wide, zoom_from, zoom_to, tint, tag) -> 1080x1080 frames @30fps"""
import json, subprocess, os, sys
tl = json.load(open("timeline.json")); L = {l["id"]: l for l in tl["lines"]}
def W(i, w, n=0):
    k = 0
    for x in L[i]["words"]:
        if x[0].lower().startswith(w.lower()):
            if k == n: return x[1]
            k += 1
    raise KeyError(i + w)
S = lambda i: L[i]["start"]
TINT = {"teal": "rr=0.50:gg=0.92:bb=1.0", "amber": "rr=1.0:gg=0.80:bb=0.50", "rose": "rr=1.0:gg=0.70:bb=0.66"}
SH = [
 (0.0,                   4, 1053.9, 80, 1.08, 1.22, "teal", "window"),
 (W("h1","dracula")-0.05, 2, 670.0, 50, 1.00, 1.12, "amber", "doorway"),
 (W("h1","gericht")-0.05, 2, 772.4, 30, 1.00, 1.12, "amber", "claws"),
 (W("h1","jede")-0.05,   5, 21.9, 30, 1.00, 1.10, "teal", "stairs"),
 (S("h2")-0.1,           5, 176.9, 80, 1.00, 1.12, "rose", "orlok_room"),
 (W("h2","wie")-0.05,    4, 1061.2, 80, 1.05, 1.15, "teal", "ellen_scared"),
 (S("s1")-0.1,           4, 798.0, 80, 1.05, 1.15, "teal", "street"),
 (W("s1","ein")-0.05,    3, 970.7, 80, 1.00, 1.12, "teal", "sails"),
 (W("s1","dracula")-0.1, 2, 64.7, 93, 1.00, 1.12, "teal", "gate"),
 (W("s1","nur")-0.05,    3, 1133.5, 80, 1.05, 1.15, "teal", "arch"),
 (S("s2")-0.1,           1, 824.3, 80, 1.00, 1.10, "amber", "book"),
 (W("s2","aus")-0.05,    2, 526.5, 140, 1.00, 1.06, "amber", "closeup"),
 (W("s2","die",1)-0.05,  2, 512.9, 80, 1.00, 1.12, "amber", "table"),
 (S("s3")-0.1,           5, 110.0, 0, 1.00, 1.12, "rose", "orlok_ellen"),
 (W("s3","ja")-0.05,     2, 673.5, 50, 1.05, 1.18, "amber", "doorway2"),
 (W("s3","später")-0.05, 2, 774.7, 30, 1.00, 1.12, "amber", "claws2"),
 (S("s4")-0.1,           3, 998.9, 80, 1.00, 1.10, "teal", "harbor"),
 (W("s4","und")-0.05,    2, 137.2, 80, 1.05, 1.18, "amber", "hutter"),
 (W("s4","1925")-0.05,   4, 530.0, 0, 1.00, 1.10, "amber", "coffins"),
 (W("s4","alle")-0.05,   3, 734.2, 40, 1.00, 1.15, "teal", "rats"),
 (S("s5")-0.1,           3, 171.7, 80, 1.00, 1.12, "teal", "knock"),
 (W("s5","es")-0.05,     2, 67.4, 93, 1.08, 1.18, "teal", "gate2"),
 (S("s6")-0.1,           3, 843.7, 80, 1.00, 1.12, "teal", "ship"),
 (W("s6","und")-0.05,    3, 747.5, 40, 1.00, 1.15, "teal", "rise"),
 (S("s7")-0.1,           5, 107.3, 80, 1.00, 1.10, "rose", "rooster"),
 (W("s7","hier")-0.05,   5, 192.4, 133, 1.00, 1.10, "rose", "sun"),
 (W("s7","bei")-0.05,    3, 1182.25, 80, 1.00, 1.12, "teal", "day"),
 (S("cta")-0.1,          2, 70.0, 93, 1.00, 1.30, "teal", "gate3"),
]
END = tl["duration"]; out = []
only = [a for a in sys.argv[1:] if not a.startswith("-")]
for i, (t0, part, src, cx, z0, z1, tint, tag) in enumerate(SH):
    t1 = SH[i + 1][0] if i + 1 < len(SH) else END
    d = t1 - t0 + 0.1; dst = f"shots/{i:02d}_{tag}"
    if (not os.path.exists(f"{dst}/0001.jpg")) or (only and tag in only) or "-f" in sys.argv:
        subprocess.run(f"rm -rf {dst}", shell=True); os.makedirs(dst)
        vf = (f"yadif,fps=30,scale=640:480,crop=480:480:{cx}:0,hqdn3d=2:2:4:4,format=gray,format=rgb24,"
              f"colorchannelmixer={TINT[tint]},eq=contrast=1.12:gamma=0.95,scale=1080:1080:flags=lanczos,unsharp=5:5:0.9:5:5:0")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(src), "-i", f"src/alpha_{part}.mpg", "-t", f"{d:.3f}", "-vf", vf, "-q:v", "3", f"{dst}/%04d.jpg"], check=True)
    n = len(os.listdir(dst))
    FY = {"window": 0.35, "closeup": 0.2, "rise": 0.12, "sun": 0.2, "doorway": 0.4, "doorway2": 0.4, "orlok_ellen": 0.35, "gate": 0.45, "gate2": 0.45, "gate3": 0.45, "hutter": 0.3, "table": 0.3, "book": 0.35, "ellen_scared": 0.3}
    out.append({"t0": round(t0, 3), "t1": round(t1, 3), "dir": dst, "n": n, "z0": z0, "z1": z1, "fy": FY.get(tag, 0.5), "tag": tag})
    print(i, tag, round(t0, 2), round(d, 2), n, flush=True)
open("shots.js", "w").write("window.SHOTS=" + json.dumps(out) + ";")
