import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image
SP = "/tmp/claude-0/s/159616377518/scratchpad"; CD = SP + "/car"
sys.path.insert(0, CD)
import lib
src = open(SP + "/build_ath6.py").read()
ns = {"__name__": "ns", "sys": sys}
exec(src[:src.index("ONLYS =")], ns)
W, H, FPS = 1080, 1920, 30
AUDIO = 77.3138
TOTAL = round(AUDIO * FPS)
BLK = [2.54, 19.96, 34.42, 49.6, 62.4]
ns["TAGS"] = [("PEEL P50", "KLEINSTES SERIENAUTO"), ("LAMBORGHINI EGOISTA", "EINSITZER-KONZEPT"), ("BMW GINA", "KAROSSERIE AUS STOFF"),
              ("MERCEDES VISION AVTR", "KUGELRÄDER"), ("BUGATTI BOLIDE", "W16 · RENNSTRECKE")]
ns["STAMPS"] = [(11.2, "1962"), (17.0, "NUR VORWÄRTS"), (24.0, "1 SITZ"), (31.0, "2013"), (40.4, "2008"), (54.2, "2020"), (66.0, "W16"), (76.0, "LIVE SEHEN?")]
# (key, video, t0, global_end_time, params)
CUTS = [
 ("h","bug",395.0,2.54,{"z":1.3}),
 ("p1","peel",44.0,5.0,{}), ("p2","peel",92.0,7.6,{}), ("p3","peel",105.0,10.3,{}), ("p4","peel",172.6,12.8,{}), ("p5","peel",324.0,15.9,{}),
 ("p6","peel",132.0,18.0,{}), ("p7","peel",153.6,19.96,{"maxsrc":1.5}),
 ("e1","ego",139.0,22.1,{}), ("e2","ego",43.2,25.5,{}), ("e3","ego",129.5,28.5,{}), ("e4","ego",67.3,30.2,{"cx":0.5}), ("e5","ego",258.9,32.3,{}), ("e6","ego",297.4,34.42,{}),
 ("b1","bmw",5.0,36.5,{}), ("b2","bmw",52.5,39.4,{}), ("b3","bmw",183.0,42.0,{}), ("b4","bmw",222.0,44.5,{}), ("b5","bmw",152.3,47.4,{}), ("b6","bmw",302.4,49.6,{}),
 ("a1","avtr",15.0,52.9,{}), ("a2","avtr",53.3,55.9,{}), ("a3","avtr",192.6,58.9,{}), ("a4","avtr",374.0,62.4,{}),
 ("g1","bug",82.0,64.5,{"z":1.35,"ya":"b"}), ("g2","bug",330.6,67.2,{"z":1.35}), ("g3","bug",135.5,69.9,{"z":1.3}), ("g4","bug",354.0,72.2,{"z":1.35}), ("g5","bug",357.8,74.2,{"z":1.35}), ("g6","bug",500.4,AUDIO,{}),
]
GLITCH = {3, 6, 9, 12, 15, 18, 21, 24, 27}
BLUR = {"peel": (0, 0, 175, 40, 640, 360), "bug": (1610, 985, 1920, 1080, 1920, 1080)}   # watermark rects in source px at given source size
sr = ns["sr"]
ONLY = os.environ.get("ONLY"); ONLY = ONLY.split(",") if ONLY else None
OUT = SP + "/car/photos_car.mp4" if not ONLY else SP + "/car/only_car.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
blk_frames = [round(t * FPS) for t in BLK]
f0 = 0
report = []
HOLD = {}
_pc = {}
CUR = [0]
def persons_cache(k, small, sc):
    key = (CUR[0], k)
    if key not in _pc:
        f = small[min(k, len(small) - 1)]
        _pc[key] = [(x / sc, y / sc, w / sc, h / sc) for (x, y, w, h) in lib.persons(f)]
    return _pc[key]
for idx, (key, vid, t0, tend, pr) in enumerate(CUTS):
    f1 = TOTAL if idx == len(CUTS) - 1 else round(tend * FPS)
    n = f1 - f0
    if ONLY and key not in ONLY: f0 = f1; continue
    W0, H0 = lib.info(vid); cw = H0 * 9 / 16
    CUR[0] = idx
    small = lib.decode(vid, t0, n + 4, 640); full = lib.decode(vid, t0, n + 4)
    tr, ok = lib.track_cx(small, 640 / W0)
    if 'cx' in pr: tr[:, 0] = pr['cx'] * W0; tr[:, 1] = H0 / 2
    medw = float(np.median(tr[:, 2])) if ok else 0
    zmax = 1.25 if vid == "peel" else 1.5
    z = pr.get("z", float(np.clip(0.7 * cw / medw, 1.0, zmax)) if medw > 0 else 1.0)
    block_start = f0 in blk_frames; bi_cur = max([i for i, b in enumerate(blk_frames) if b <= f0] or [0])
    bi = blk_frames.index(f0) if block_start else -1
    rep_f = 0
    for k in range(n):
        ks = min(k, int(pr['maxsrc'] * 30) - 1) if 'maxsrc' in pr else k
        f = full[min(ks, len(full) - 1)].copy(); t = tr[min(ks, len(tr) - 1)]
        if vid in BLUR:
            x0_, y0_, x1_, y1_, sw, sh = BLUR[vid]; sx, sy = W0 / sw, H0 / sh
            a, b, c, d = int(x0_ * sx), int(y0_ * sy), int(x1_ * sx), int(y1_ * sy)
            roi = f[b:d, a:c]; bl = cv2.GaussianBlur(roi, (0, 0), 9 * sx); f[b:d, a:c] = (bl * 0.7).astype(np.uint8)
        pz = 1.0 + 0.0
        cwz, chz = cw / z, H0 / z
        cx = min(max(t[0], cwz / 2), W0 - cwz / 2); x0 = cx - cwz / 2
        cy = min(max(t[1] if z > 1.001 else H0 / 2, chz / 2), H0 - chz / 2); y0 = cy - chz / 2
        if pr.get("ya") == "b": y0 = H0 - chz
        crop = f[int(y0):int(y0) + int(chz), int(x0):int(x0) + int(cwz)]
        if vid == "peel" and crop.shape[1] < 400:
            try: crop = sr.upsample(crop)
            except Exception: pass
        im = cv2.resize(crop, (W, H), interpolation=cv2.INTER_CUBIC)
        # --- blur heads of people (persons detected in source frame, mapped to output)
        sf = W / (cwz if crop.shape[1] >= cwz - 2 else crop.shape[1]) if False else W / cwz
        rects = []
        pers = [p_ for kk in range(max(0, k - 4), min(n, k + 5)) for p_ in persons_cache(kk, small, 640 / W0)]
        for (px, py, pw, ph) in pers:
            hx0 = px - 0.1 * pw; hy0 = py - 0.02 * ph; hx1 = px + 1.1 * pw; hy1 = py + max(0.26 * ph, 0.5 * pw)
            ox0, oy0, ox1, oy1 = (hx0 - x0) * sf, (hy0 - y0) * sf, (hx1 - x0) * sf, (hy1 - y0) * sf
            if ox1 > 0 and oy1 > 0 and ox0 < W and oy0 < H and (ox1 - ox0) < W * 0.9: rects.append((ox0, oy0, ox1, oy1))
        for (fx, fy, fw, fh) in lib.faces_hi(crop):
            fs = W / crop.shape[1]; rects.append(((fx - 0.3 * fw) * fs, (fy - 0.3 * fh) * fs, (fx + 1.3 * fw) * fs, (fy + 1.3 * fh) * fs))
        allr = []
        for r in sorted(rects, key=lambda r: -(r[2] - r[0]) * (r[3] - r[1])):
            for j, q in enumerate(allr):
                ix = min(r[2], q[2]) - max(r[0], q[0]); iy = min(r[3], q[3]) - max(r[1], q[1])
                if ix > 0 and iy > 0 and ix * iy > 0.25 * min((r[2] - r[0]) * (r[3] - r[1]), (q[2] - q[0]) * (q[3] - q[1])):
                    allr[j] = (min(r[0], q[0]), min(r[1], q[1]), max(r[2], q[2]), max(r[3], q[3])); break
            else: allr.append(r)
        for (a0, b0, a1, b1) in allr:
            a0, b0, a1, b1 = int(max(0, a0)), int(max(0, b0)), int(min(W, a1)), int(min(H, b1))
            if a1 - a0 < 6 or b1 - b0 < 6: continue
            roi = im[b0:b1, a0:a1]; bl = cv2.GaussianBlur(roi, (0, 0), min(30, max(6, (a1 - a0) / 5)))
            mk = np.zeros(roi.shape[:2], np.float32); cv2.ellipse(mk, ((a1 - a0) // 2, (b1 - b0) // 2), ((a1 - a0) // 2, (b1 - b0) // 2), 0, 0, 360, 1.0, -1)
            mk = cv2.GaussianBlur(mk, (0, 0), 6)[..., None]; im[b0:b1, a0:a1] = (roi * (1 - mk) + bl * mk).astype(np.uint8)
        im = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
        p = ns["ease"](k / max(1, n - 1)); zz = (1.0 + 0.05 * p) * (1.0 + (0.0 if block_start else 0.06) * max(0.0, 1 - k / 7.0))
        if zz > 1.0005:
            ww, wh = W / zz, H / zz
            im = im.resize((W, H), Image.BICUBIC, box=((W - ww) / 2, (H - wh) / 2, (W + ww) / 2, (H + wh) / 2))
        det = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR) if (block_start and k == 10) else None
        fr = ns["draw_overlays"](im.copy(), k, f0 + k, bi_cur, block_start, det)
        ns["finish"](ff, fr, f0 + k, k, idx in GLITCH, block_start, idx)
        if k % 10 == 0:
            rep_f += len(lib.faces(np.asarray(im)[:, :, ::-1].copy()))
    print(idx, key, f0, f1, "z=%.2f" % z, "faces(sampled)=%d" % rep_f, flush=True); f0 = f1
ff.stdin.close(); ff.wait(); print("done", f0, TOTAL)
