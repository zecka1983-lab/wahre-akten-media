import os, sys, math, glob, subprocess, numpy as np, cv2, re
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
SP = "/tmp/claude-0/s/159616377518/scratchpad"; M = SP + "/yen"
W, H, FPS = 1080, 1920, 30
TEND = float(os.environ.get("TEND", "116.33")); TOTAL = round(TEND * FPS)
OUT = os.environ.get("OUT", M + "/yen_full.mp4")
WO = M + "/видео/Michael Woods/In the line of duty 4 ( Donnie Yen vs Michael Woods )_EDIT.mp4"
MI = M + "/видео/General Miura/1_EDIT.mp4"
W7 = M + "/видео/Wu Jing/11_EDIT.mp4"
WB = M + "/видео/Wang Bao/Kung Fu Killer - Final Scene (Donnie Yen vs Wang Bao Qiang).mp4"
AD = M + "/видео/Scott Adkins/The_Final_Battle__Donnie_Yen_vs_Scott_Adkins_in_IP_MAN_4__The_Finale.mp4"
SH = M + "/видео/Даррен Шалави/1_EDIT.mp4"
SA = M + "/видео/Sammo hung/Donnie Yen vs Sammo Hung HQ.mp4"
HK = M + "/Hook/Hook1.mp4"
BLK = [3.72, 18.16, 34.36, 51.48, 66.72, 84.00, 100.92]
TAGS = [("MICHAEL WOODS", "PLATZ 7"), ("HIROYUKI IKEUCHI", "PLATZ 6 · GENERAL MIURA"), ("WU JING", "PLATZ 5"), ("WANG BAO QIANG", "PLATZ 4"),
        ("SCOTT ADKINS", "PLATZ 3"), ("DARREN SHAHLAVI", "PLATZ 2 · BOXER TWISTER"), ("SAMMO HUNG", "PLATZ 1")]
# (end, mode, src, start)  cov = tracked full-screen crop, fit = tracked crop zoomed on blurred backdrop
SHOTS = [
 (3.72, "cov", HK, 0.0),
 (7.12, "fit", WO, 19.6), (11.76, "fit", WO, 53.4), (15.16, "fit", WO, 107.0), (18.16, "fit", WO, 67.8),
 (20.36, "fit", MI, 43.9), (22.96, "fit", MI, 46.5), (27.36, "fit", MI, 66.2), (30.56, "fit", MI, 130.9), (34.36, "fit", MI, 145.0),
 (38.64, "fit", W7, 99.3), (42.92, "fit", W7, 106.0), (47.20, "fit", W7, 115.6), (51.48, "fit", W7, 49.4),
 (55.98, "fit", WB, 15.6), (59.88, "fit", WB, 233.2), (63.18, "fit", WB, 125.7), (66.72, "fit", WB, 85.5),
 (70.32, "fit", AD, 6.5), (74.32, "fit", AD, 10.6), (78.52, "fit", AD, 27.2), (84.0, "fit", AD, 140.6),
 (88.2, "fit", SH, 198.6), (92.6, "fit", SH, 219.7), (96.8, "fit", SH, 227.6), (100.92, "fit", SH, 489.0),
 (105.42, "fit", SA, 60.8), (108.92, "fit", SA, 42.1), (112.62, "fit", SA, 102.0), (TEND, "fit", SA, 110.3),
]
STAMPS = []
GLITCH = set()
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
yn = cv2.FaceDetectorYN_create(SP + "/sr/yunet.onnx", "", (320, 320), 0.8, 0.3, 5000)
RNG = np.random.default_rng(11)
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2)
VIG = (1.0 - 0.34 * np.clip(_r - 0.30, 0, None) ** 1.6).astype(np.float32)
def ease(x): return x * x * (3 - 2 * x)
def eout(x): return 1 - (1 - x) ** 3
def F(sz): return ImageFont.truetype(FONT, sz)
def grade(arr):
    g = arr.mean(2, keepdims=True); arr = g * 0.20 + arr * 0.80
    arr = (arr - 128.0) * 1.09 + 128.0; arr[..., 0] += 4; arr[..., 2] -= 3
    return arr * VIG[..., None]
def dust(arr):
    for _ in range(int(RNG.integers(3, 8))):
        x = int(RNG.integers(0, W - 6)); y = int(RNG.integers(0, H - 6)); arr[y:y + int(RNG.integers(1, 4)), x:x + int(RNG.integers(1, 4))] += 90
    return arr
def glitch(arr, dx):
    arr[..., 0] = np.roll(arr[..., 0], dx, axis=1); arr[..., 2] = np.roll(arr[..., 2], -dx, axis=1)
    b = int(RNG.integers(200, 1500)); h = int(RNG.integers(20, 90)); arr[b:b + h] = np.roll(arr[b:b + h], int(RNG.integers(-60, 60)), axis=1); return arr
def patch(im, rects):
    for r_ in rects:
        x0, y0, x1, y1 = r_[:4]
        if len(r_) > 4:
            sub = np.asarray(im.crop((0, 0, 260, 260)))[..., ::-1].copy(); mk = np.zeros(sub.shape[:2], np.uint8); mk[y0:y1, x0:x1] = 255
            sub = cv2.inpaint(sub, mk, 9, cv2.INPAINT_TELEA); im = im.copy(); im.paste(Image.fromarray(sub[..., ::-1]), (0, 0)); continue
        bl = im.crop((x0 - 40, y0 - 40, min(W, x1 + 40), y1 + 40)).filter(ImageFilter.GaussianBlur(22))
        mask = Image.new("L", bl.size, 0); ImageDraw.Draw(mask).rectangle((40, 40, 40 + (min(W, x1) - x0), 40 + (y1 - y0)), fill=255); mask = mask.filter(ImageFilter.GaussianBlur(14))
        bl = Image.blend(bl, Image.new("RGB", bl.size, (14, 12, 12)), 0.35); im = im.copy(); im.paste(bl, (x0 - 40, y0 - 40), mask)
    return im

# ---- stamps ----
_sc = {}
def stamp_img(text, ang):
    key = (text, ang)
    if key in _sc: return _sc[key]
    f = F(118); bb = f.getbbox(text); tw, th = bb[2] - bb[0], bb[3] - bb[1]; pad = 26; w, h = tw + 2 * pad + 30, th + 2 * pad + 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((2, 2, w - 3, h - 3), outline=(0, 0, 0, 255), width=16); d.rectangle((7, 7, w - 8, h - 8), outline=(255, 255, 255, 255), width=6)
    d.rectangle((18, 18, w - 19, h - 19), outline=(0, 0, 0, 255), width=8); d.rectangle((21, 21, w - 22, h - 22), outline=(255, 255, 255, 255), width=3)
    d.text((w // 2 - tw // 2 - bb[0], h // 2 - th // 2 - bb[1]), text, font=f, fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0, 255))
    im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    if im.width > 780: im = im.resize((780, int(im.height * 780 / im.width)), Image.LANCZOS)
    _sc[key] = im; return im
def apply_stamp(fr, ks, dur, text, y, xo, ang):
    if ks < 0 or ks >= dur: return fr, (0, 0)
    st = stamp_img(text, ang)
    if ks < 5: sc = 1.5 - 0.5 * eout(ks / 5.0); al = min(1.0, (ks + 1) / 3.0)
    else: sc = 1.0; al = 1.0 if ks < dur - 8 else max(0.0, (dur - ks) / 8.0)
    w, h = int(st.width * sc), int(st.height * sc); s2 = st.resize((w, h), Image.BICUBIC)
    if al < 1.0: s2.putalpha(s2.split()[3].point(lambda v: int(v * al)))
    fr = fr.copy(); fr.paste(s2, (W // 2 + xo - w // 2, y - h // 2), s2)
    return fr, (0, 0)
def faces_of(pil):
    bgr = cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR); yn.setInputSize((bgr.shape[1], bgr.shape[0])); _, dd = yn.detect(bgr)
    return [] if dd is None else [tuple(float(v) for v in x[:4]) for x in dd]
def free_y(pil, w, h, prefs, xo=0, margin=50):
    fl = faces_of(pil); x0 = W / 2 + xo - w / 2; x1 = x0 + w
    for y in prefs:
        if all(not (fx - margin < x1 and fx + fw + margin > x0 and fy - margin < y + h / 2 and fy + fh + margin > y - h / 2) for (fx, fy, fw, fh) in fl): return y
    return prefs[0]
# ---- tag ----
BROWN = (95, 45, 25); _tag = {}; TAGY = {}
def tag_img(lbl):
    if lbl in _tag: return _tag[lbl]
    l1, l2 = lbl; f = F(46); f2 = F(30); b1 = f.getbbox(l1); b2 = f2.getbbox(l2); tw = max(b1[2] - b1[0], b2[2] - b2[0]); h1 = b1[3] - b1[1]; h2 = b2[3] - b2[1]
    w, h = tw + 150, h1 + h2 + 80; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 22), (110, 22), (130, 0), (w - 6, 0), (w - 6, h), (0, h)], fill=(236, 214, 150, 245)); d.rectangle((0, 22, w - 6, h), fill=(236, 214, 150, 245))
    d.rectangle((16, 36, 26, h - 14), fill=BROWN + (255,)); d.text((52, 38 - b1[1]), l1, font=f, fill=(40, 20, 15, 255)); d.text((52, 38 + h1 + 14 - b2[1]), l2, font=f2, fill=(120, 40, 30, 255))
    _tag[lbl] = im; return im
def tag_layer(fr, k, bi, det, life):
    tk = k - 10
    if 0 <= tk < life:
        tg = tag_img(TAGS[bi]); out0 = max(20, life - 14)
        sl = eout(min(1, tk / 8.0)) if tk < out0 else 1 - ease(min(1.0, (tk - out0) / 14.0)); ox = int(-tg.width + (tg.width + 40) * sl)
        if tk == 0 and det is not None:
            fl = faces_of(Image.fromarray(det[..., ::-1])); ys = 250
            for cand in (250, 150, 900, 1000):
                if all(not (fx - 60 < tg.width + 40 and fx + fw + 60 > 0 and fy - 60 < cand + tg.height and fy + fh + 60 > cand) for (fx, fy, fw, fh) in fl): ys = cand; break
            TAGY[bi] = ys
        fr = fr.copy(); fr.paste(tg, (ox, TAGY.get(bi, 250)), tg)
    return fr

# ---- tracking + rendering ----
net = cv2.dnn.readNetFromONNX(SP + "/det/yolov8n.onnx")
def detect(bgr):
    h, w = bgr.shape[:2]; s = 640 / max(h, w); im = cv2.resize(bgr, (int(w * s), int(h * s))); pad = np.zeros((640, 640, 3), np.uint8); pad[:im.shape[0], :im.shape[1]] = im
    net.setInput(cv2.dnn.blobFromImage(pad, 1 / 255., (640, 640), swapRB=True)); o = net.forward()[0].T; sc = o[:, 4]; m = sc > 0.25; o = o[m]; sc = sc[m]
    bx = [[(c[0] - c[2] / 2) / s, (c[1] - c[3] / 2) / s, c[2] / s, c[3] / s] for c in o]
    if not bx: return []
    idx = cv2.dnn.NMSBoxes(bx, sc.tolist(), 0.25, 0.5); return [tuple(bx[i]) for i in np.array(idx).flatten()]
_cb = {}
def content_box(path):
    if path in _cb: return _cb[path]
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,duration", "-of", "csv=p=0", path]).decode().strip().split(",")
    vw, vh = int(o[0]), int(o[1]); dur = float(o[2]) if o[2] not in ("N/A", "") else 5.0; box = None
    for fr_ in (0.12, 0.3, 0.5, 0.7, 0.9):
        r = subprocess.run(["ffmpeg", "-ss", f"{dur * fr_:.2f}", "-t", "1.2", "-i", path, "-vf", "cropdetect=24:2:0", "-f", "null", "-"], capture_output=True, text=True).stderr
        m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", r)
        if not m: continue
        w_, h_, x_, y_ = map(int, m[-1]); b_ = (x_, y_, x_ + w_, y_ + h_)
        box = b_ if box is None else (min(box[0], b_[0]), min(box[1], b_[1]), max(box[2], b_[2]), max(box[3], b_[3]))
    if box is None: box = (0, 0, vw, vh)
    x0, y0, x1, y1 = box; cw, ch = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
    if cw * ch >= 0.97 * vw * vh: x0, y0, cw, ch = 0, 0, vw, vh
    _cb[path] = (x0, y0, cw, ch); print("box", os.path.basename(path), _cb[path], flush=True); return _cb[path]
def track(path, box, ss, n):
    x0, y0, cw, ch = box; sc = 640.0 / cw
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-i", path, "-t", f"{n / FPS + 0.2:.3f}", "-vf", f"crop={cw}:{ch}:{x0}:{y0},fps=10,scale=640:{int(ch * sc) // 2 * 2}",
                          "-an", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    hh = int(ch * sc) // 2 * 2; fr = np.frombuffer(raw, np.uint8).reshape(-1, hh, 640, 3); cs = []; ws = []; bl = []; prev = (cw / 2, cw * 0.4)
    for f in fr:
        d = [b for b in detect(f) if b[3] > 0.22 * hh]; d.sort(key=lambda b: -b[2] * b[3])
        if d:
            top = d[:2]; bl.append([(b[0] / sc, (b[0] + b[2]) / sc) for b in top]); ux0 = min(b[0] for b in top) / sc; ux1 = max(b[0] + b[2] for b in top) / sc; cur = ((ux0 + ux1) / 2, ux1 - ux0)
        else: cur = prev; bl.append(bl[-1] if bl else [])
        cs.append(cur[0]); ws.append(cur[1]); prev = cur
    if not cs: cs = [cw / 2]; ws = [cw * 0.4]
    return np.array(cs), np.array(ws), bl
def smooth_x(cs, n):
    xs = np.interp(np.arange(n) / FPS, np.arange(len(cs)) / 10.0, cs)
    k = np.exp(-0.5 * (np.arange(-40, 41) / 14.0) ** 2); k /= k.sum(); xp = np.pad(xs, 40, mode="edge"); return np.convolve(xp, k, "valid")
def lab_stats(img):
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).astype(np.float32).reshape(-1, 3); return lab.mean(0), lab.std(0)
def grab(path, box, ss, t):
    x0, y0, cw, ch = box
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{ss + t:.2f}", "-i", path, "-frames:v", "1", "-vf", f"crop={cw}:{ch}:{x0}:{y0},scale=480:-2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    hh = int(ch * 480 / cw) // 2 * 2; return np.frombuffer(r, np.uint8)[:480 * hh * 3].reshape(hh, 480, 3)
def shot_stats(path, box, ss, dur):
    ms = []; ss_ = []
    for f_ in (0.15, 0.5, 0.85):
        try: m, s = lab_stats(grab(path, box, ss, dur * f_)); ms.append(m); ss_.append(s)
        except Exception: pass
    return (np.mean(ms, 0), np.mean(ss_, 0)) if ms else None
HOOKSTAT = None
def cmatch(img, tgt, alpha=0.65):
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).astype(np.float32); m, s = tgt["src"]; tm, ts = HOOKSTAT
    g = np.clip(ts / np.maximum(s, 1), 0.75, 1.35); out = (lab - m) * g + tm; out = lab * (1 - alpha) + out * alpha
    return cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
_cl = cv2.createCLAHE(clipLimit=1.8, tileGridSize=(6, 6))
def enhance(img, lowq=False):
    a = np.asarray(img); lab = cv2.cvtColor(a, cv2.COLOR_RGB2LAB); L = lab[..., 0]
    Lf = (L.astype(np.float32) / 255.0) ** (1.12 if lowq else 0.86) * 255.0 * (0.9 if lowq else 1.0); L2 = _cl.apply(np.clip(Lf, 0, 255).astype(np.uint8)); lab[..., 0] = (0.6 * L2 + 0.4 * Lf).astype(np.uint8)
    out = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB); bl = cv2.GaussianBlur(out, (0, 0), 1.6 if lowq else 1.2); amt = 0.9 if lowq else 0.7
    return Image.fromarray(np.clip(out.astype(np.float32) * (1 + amt) - bl.astype(np.float32) * amt, 0, 255).astype(np.uint8))
def bgblur(im):
    s = im.resize((135, 240), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)
    return Image.blend(s, Image.new("RGB", (W, H), (8, 8, 8)), 0.30)

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", M + "/yen_video.mp4"], stdin=subprocess.PIPE)
GLITCH = set()
FS = lambda cw, ch: cw * ch * 3
blk = [round(t * FPS) for t in BLK]
BOUNDS = []; _f = 0
for i_, sh_ in enumerate(SHOTS):
    _e = TOTAL if i_ == len(SHOTS) - 1 else round(sh_[0] * FPS); BOUNDS.append((_f, _e)); _f = _e
STAMP_EFF = []
GLITCH = set()
for st_t, st_text, sy, sx, sa in STAMPS:
    sf = round(st_t * FPS); k_ = next(i for i, (b0, b1) in enumerate(BOUNDS) if b0 <= sf < b1)
    if BOUNDS[k_][1] - sf < 14 and k_ + 1 < len(BOUNDS): sf = BOUNDS[k_][1]; k_ += 1
    STAMP_EFF.append((sf, min(sf + 38, BOUNDS[k_][1]), st_text, sy, sx, sa))
STY = {}; ONLY = [int(v) for v in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else None
PATCH = {}
PUSER = M + "/portraits_user/"; PFILES = ["8", "7", "9", "11", "12", "10", "13"]; PN = 62; PX = 8
def load_portrait(i):
    p = Image.open(PUSER + PFILES[i] + ".webp").convert("RGB")
    if abs(p.width / p.height - W / H) < 0.02: return p.resize((W, H), Image.LANCZOS)
    bgp = bgblur(p); fgp = p.resize((W, int(round(p.height * W / p.width))), Image.LANCZOS); bgp.paste(fgp, (0, (H - fgp.height) // 2)); return bgp
PORT = {}
_yy, _xx = np.mgrid[0:H, 0:W]; VMASK = np.clip(np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2) - 0.45, 0, 1.0).astype(np.float32); VMASK = VMASK / VMASK.max()
f0 = 0
for idx, (tend, mode, src, ss) in enumerate(SHOTS):
    f1 = TOTAL if idx == len(SHOTS) - 1 else round(tend * FPS); n = f1 - f0
    if ONLY is not None and idx not in ONLY: f0 = f1; continue
    bx0, by0, cw, ch = content_box(src)
    cs_, ws_, bl_ = track(src, (bx0, by0, cw, ch), ss, n)
    if mode == "cov": cwin = ch * W / H
    else: cwin = float(np.clip(1.38 * np.percentile(ws_, 85), max(864.0, 0.55 * cw), cw))
    cwin = min(cwin, cw); xs = smooth_x(cs_, n)
    wi = np.interp(np.arange(n) / FPS, np.arange(len(ws_)) / 10.0, ws_); wp = np.pad(wi, 15, mode="edge")
    wm = np.max(np.lib.stride_tricks.sliding_window_view(wp, 31), axis=1)[:n]; wk_ = np.convolve(np.pad(wm, 40, mode='edge'), np.exp(-0.5 * (np.arange(-40, 41) / 14.0) ** 2) / np.exp(-0.5 * (np.arange(-40, 41) / 14.0) ** 2).sum(), 'valid')
    WIDE = src in (AD, SH, SA, WB); flo = 0.62 if WIDE else 0.52
    def cut_frac(f):
        ck = np.clip(f * wk_, flo * cw, cw); bad = 0
        for k_ in range(n):
            bb = bl_[min(int(k_ * 10 / FPS), len(bl_) - 1)]; xc = float(xs[min(k_, len(xs) - 1)]); half = ck[k_] / 2; wx0 = min(max(xc - half, 0), cw - 2 * half); wx1 = wx0 + 2 * half
            if any(b0 < wx0 - 0.03 * (b1 - b0) or b1 > wx1 + 0.03 * (b1 - b0) for b0, b1 in bb): bad += 1
        return bad / n, ck
    if mode == "cov": CWK = np.full(n, cwin)
    else:
        for f_ in ([1.16, 1.25, 1.35, 1.5, 1.8] if WIDE else [1.06, 1.14, 1.24, 1.36, 1.5, 1.8]):
            cf_, CWK = cut_frac(f_)
            if cf_ < 0.04: break
        print("shot", idx, "factor", f_, "cut%.2f" % cf_, flush=True)
    LOWQ = src == WB
    sst = shot_stats(src, (bx0, by0, cw, ch), ss, n / FPS)
    if HOOKSTAT is None and idx == 0: HOOKSTAT = sst
    cm = {"src": sst} if (sst is not None and HOOKSTAT is not None and idx > 0) else None
    pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-i", src, "-t", f"{n / FPS + 0.2:.3f}", "-vf", f"crop={cw}:{ch}:{bx0}:{by0},fps={FPS}" + (",hqdn3d=3:2.5:6:5" if LOWQ else ""),
                           "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    block_start = f0 in blk; bi = blk.index(f0) if block_start else -1; last = None
    for k in range(n):
        buf = pr.stdout.read(cw * ch * 3)
        if len(buf) == cw * ch * 3: last = buf
        elif last is None: break
        src_im = Image.frombuffer("RGB", (cw, ch), last, "raw", "RGB", 0, 1)
        if cm is not None: src_im = Image.fromarray(cmatch(np.asarray(src_im), cm))
        zA = 0.02 if WIDE else 0.04; z = 1.0 + zA * ease(k / max(1, n - 1)) if idx % 2 == 0 else 1.0 + zA * (1 - ease(k / max(1, n - 1)))
        cw_k = min(CWK[min(k, n - 1)] / z, cw); ch_k = ch; cx = float(xs[min(k, len(xs) - 1)]); x0 = min(max(cx - cw_k / 2, 0), cw - cw_k); y0 = 0
        if mode == "cov":
            im = src_im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw_k, y0 + ch_k))
        else:
            fg = src_im.resize((W, int(round(ch_k * W / cw_k))), Image.LANCZOS, box=(x0, y0, x0 + cw_k, y0 + ch_k))
            fg = enhance(fg, LOWQ)
            im = bgblur(src_im); im.paste(fg, (0, (H - fg.height) // 2 - 40))
        if block_start and k < PN + PX:
            if bi not in PORT: PORT[bi] = load_portrait(bi)
            e = min(1.0, k / 9.0); e = 1 - (1 - e) ** 3; pz = (1.0 + 0.07 * min(1.0, k / PN)) * (1 + 0.5 * (1 - e) ** 2); pw = W / pz; ph = H / pz
            ox = (90 if bi % 2 == 0 else -90) * (1 - e) ** 2; ox = max(-(W - pw) / 2, min((W - pw) / 2, ox))
            pim = PORT[bi].resize((W, H), Image.BICUBIC, box=((W - pw) / 2 - ox, (H - ph) / 2, (W + pw) / 2 - ox, (H + ph) / 2))
            vs = 0.80 * (1 - e) ** 1.5 + 0.22; pa = np.asarray(pim, dtype=np.float32) * (1 - vs * VMASK[..., None]); pim = Image.fromarray(np.clip(pa, 0, 255).astype(np.uint8))
            im = pim if k < PN else Image.blend(pim, im, (k - PN + 1) / (PX + 1))
        if idx in PATCH: im = patch(im, PATCH[idx])
        gf = f0 + k; t = gf / FPS
        det = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR) if (block_start and k == 10) else None
        fr = im
        if block_start: fr = tag_layer(fr, k, bi, det, n - 10)
        for si_, (sf, ef, st_text, sy, sx, sa) in enumerate(STAMP_EFF):
            if sf <= gf < ef:
                if si_ not in STY:
                    st0 = stamp_img(st_text, sa); STY[si_] = free_y(fr, st0.width, st0.height, [sy, 1000, 1260, 880, 760], sx)
                fr, _sk = apply_stamp(fr, gf - sf, ef - sf, st_text, STY[si_], sx, sa)
        arr = np.asarray(fr, dtype=np.float32).copy(); arr = grade(arr); arr += RNG.normal(0, 1.3, (H, W, 1)).astype(np.float32); arr = dust(arr)
        if idx in GLITCH and k < 4 and not block_start: arr = glitch(arr, [22, 12, 5, 2][k]); al = [0.22, 0.10, 0.03, 0][k]; arr = arr * (1 - al) + 255 * al
        elif block_start and k < 3 and idx > 0: al = [0.55, 0.30, 0.12][k]; arr = arr * (1 - al) + 255 * al
        ff.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())
    pr.stdout.close(); pr.wait(); print(idx, f0, f1, flush=True); f0 = f1
ff.stdin.close(); ff.wait()
parts = f"[2:a]asplit={len(BLK)}" + "".join(f"[s{i}]" for i in range(len(BLK))) + ";" + "".join(f"[s{i}]adelay={int(t*1000)}|{int(t*1000)},aformat=channel_layouts=stereo[c{i}];" for i, t in enumerate(BLK))
fc = (f"[0:v]ass={M}/subs_yen.ass:fontsdir=/usr/share/fonts/opentype/inter[v];[1:a]atrim=0:{TEND},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo[a0];" + parts +
      "[a0]" + "".join(f"[c{i}]" for i in range(len(BLK))) + f"amix=inputs={len(BLK)+1}:normalize=0:duration=first,alimiter=limit=0.97[a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", M + "/yen_video.mp4", "-i", M + "/voice_tight.wav", "-i", SP + "/click.wav", "-filter_complex", fc,
                "-map", "[v]", "-map", "[a]", "-t", str(TEND), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", OUT], check=True)
print("done", OUT)
