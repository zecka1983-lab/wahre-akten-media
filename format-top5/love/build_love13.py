import os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops

SP = "/tmp/claude-0/s/159616377518/scratchpad"; B = SP + "/ex2/видео"
W, H, FPS = 1080, 1920, 30
HOOK_F = 124
TOTAL = round(67.16 * FPS)
D = {"jolie": "Брэд Питт и Анджелина", "aniston": "Брэд Питт и Дженнифер", "law": "Джуд", "kristen": "Кристен", "arnold": "Арнольд", "depp": "Джонни"}
def path(k, n):
    d = [x for x in os.listdir(B) if x.startswith(D[k])][0]
    f = [x for x in os.listdir(f"{B}/{d}") if x.split("_")[1] == n][0]
    return f"{B}/{d}/{f}"
PLAN = [
 [("aniston","169",4.133),("aniston","247",8.0),("jolie","189",10.8),("jolie","197",14.0),("jolie","203",17.0)],
 [("law","229",20.6),("law","197",24.0),("law","179",28.0)],
 [("kristen","199",31.7),("kristen","209",35.2),("kristen","228",39.5)],
 [("arnold","195",43.5),("arnold","211",46.7),("arnold","245",50.2)],
 [("depp","243",53.6),("depp","193",57.0),("depp","258",61.0),("depp","177",64.0)],
]
THREAD = {("aniston","247"):"red",("jolie","197"):"gold",("law","197"):"red",("law","179"):"torn",("kristen","209"):"red",("kristen","228"):"torn",("arnold","211"):"red",("arnold","245"):"torn",("depp","258"):"torn"}
GL = {("aniston","247"),("jolie","203"),("law","179"),("kristen","228"),("arnold","245"),("depp","258")}
ENDS = [20.6, 31.7, 43.5, 53.6, 67.16]
# red date stamps: (time of the spoken word, text)
STAMPS = [(7.92, "2005"), (24.72, "2005"), (36.56, "2012"), (46.80, "25 JAHRE")]

yn = cv2.FaceDetectorYN_create(SP + "/sr/yunet.onnx", "", (320, 320), 0.8, 0.3, 5000)
sr = cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel(SP + "/sr/FSRCNN_x4.pb"); sr.setModel("fsrcnn", 4)
RNG = np.random.default_rng(11)
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf" if os.path.exists("/usr/share/fonts/opentype/inter/Inter-Black.otf") else "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2)
VIG = (1.0 - 0.34 * np.clip(_r - 0.30, 0, None) ** 1.6).astype(np.float32)

def ease(x): return x * x * (3 - 2 * x)
def eout(x): return 1 - (1 - x) ** 3

def load(p):
    im = Image.open(p).convert("RGB")
    if im.width < 600:
        a = sr.upsample(cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)); im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)); dsc0 = 4.0
    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR); dsc = 1.0
    if max(bgr.shape[:2]) > 1600: dsc = 1600 / max(bgr.shape[:2]); bgr = cv2.resize(bgr, None, fx=dsc, fy=dsc)
    yn.setInputSize((bgr.shape[1], bgr.shape[0])); _, det = yn.detect(bgr)
    fs = [] if det is None else [tuple(float(v) / dsc for v in d[:4]) for d in det]
    fs = sorted(fs, key=lambda f: -f[2] * f[3])
    if not fs: return im, (im.width * 0.5, im.height * 0.3, im.width * 0.35, im.width * 0.35), []
    sel = [fs[0]] + [f for f in fs[1:2] if f[2] * f[3] > 0.35 * fs[0][2] * fs[0][3]]
    def un(sel):
        x0 = min(f[0] for f in sel); y0 = min(f[1] for f in sel); x1 = max(f[0] + f[2] for f in sel); y1 = max(f[1] + f[3] for f in sel)
        return ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
    s = max(W / im.width, H / im.height); bw = W / s
    u = un(sel)
    if u[2] * 1.08 > bw: u = un(sel[:1])
    return im, u, sel

# ---------- effects ----------
def grade(arr):
    g = arr.mean(2, keepdims=True)
    arr = g * 0.20 + arr * 0.80                       # slight desaturation
    arr = (arr - 128.0) * 1.09 + 128.0                # contrast
    arr[..., 0] += 4; arr[..., 2] -= 3                # warm highlights
    return arr * VIG[..., None]

def dust(arr):
    for _ in range(int(RNG.integers(3, 8))):
        x = int(RNG.integers(0, W - 6)); y = int(RNG.integers(0, H - 6)); w = int(RNG.integers(1, 4)); h = int(RNG.integers(1, 4))
        arr[y:y + h, x:x + w] += 90
    if RNG.random() < 0.10:                            # film scratch
        x = int(RNG.integers(0, W - 2)); y0 = int(RNG.integers(0, H // 2)); arr[y0:y0 + int(RNG.integers(300, 900)), x:x + 1] += 45
    return arr

def glitch(arr, dx):
    arr[..., 0] = np.roll(arr[..., 0], dx, axis=1)
    arr[..., 2] = np.roll(arr[..., 2], -dx, axis=1)
    band = int(RNG.integers(200, 1500)); hgt = int(RNG.integers(20, 90))
    arr[band:band + hgt] = np.roll(arr[band:band + hgt], int(RNG.integers(-60, 60)), axis=1)
    return arr

_stamp_cache = {}
def stamp_img(text):
    if text in _stamp_cache: return _stamp_cache[text]
    f = ImageFont.truetype(FONT, 170)
    bb = f.getbbox(text); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = 40; w, h = tw + 2 * pad + 40, th + 2 * pad + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((3, 3, w - 4, h - 4), outline=(0, 0, 0, 255), width=22); d.rectangle((10, 10, w - 11, h - 11), outline=(255, 255, 255, 255), width=8)
    d.rectangle((26, 26, w - 27, h - 27), outline=(0, 0, 0, 255), width=11); d.rectangle((30, 30, w - 31, h - 31), outline=(255, 255, 255, 255), width=4)
    d.text((w // 2 - tw // 2 - bb[0], h // 2 - th // 2 - bb[1]), text, font=f, fill=(255, 255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255))
    im = im.rotate(-6, expand=True, resample=Image.BICUBIC)
    mx = 860
    if im.width > mx: im = im.resize((mx, int(im.height * mx / im.width)), Image.LANCZOS)
    _stamp_cache[text] = im
    return im

def apply_stamp(fr, ks, text):
    """ks = frames since the stamp started; returns (frame, shake)"""
    if ks < 0 or ks > 52: return fr, (0, 0)
    st = stamp_img(text)
    if ks < 5: sc = 1.7 - 0.7 * eout(ks / 5.0); al = min(1.0, (ks + 1) / 3.0)
    else: sc = 1.0; al = 1.0 if ks < 42 else max(0.0, 1.0 - (ks - 42) / 10.0)
    w, h = int(st.width * sc), int(st.height * sc)
    s2 = st.resize((w, h), Image.BICUBIC)
    if al < 1.0: s2.putalpha(s2.split()[3].point(lambda v: int(v * al)))
    fr = fr.copy(); fr.paste(s2, (W // 2 - w // 2, 1170 - h // 2), s2)
    shake = (int(RNG.integers(-16, 17)), int(RNG.integers(-12, 13))) if ks < 7 else (0, 0)
    return fr, shake

def polaroid(fr, k):
    """block opener: the photo slams in as a tilted polaroid, then zooms to full screen (k = 0..45)"""
    pad_s, pad_t, pad_b = 54, 54, 190
    card = Image.new("RGB", (W + 2 * pad_s, H + pad_t + pad_b), (243, 239, 230)); card.paste(fr, (pad_s, pad_t))
    bg = fr.resize((W // 10, H // 10), Image.BILINEAR).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14))
    bg = Image.eval(bg, lambda v: int(v * 0.30))
    if k < 10:
        p = eout(k / 9.0); s = 1.15 - 0.47 * p; rot = 9 - 11.5 * p; cy = H / 2 - 70 - (1 - p) * 420; sh = 1
    elif k < 30:
        p = (k - 10) / 19.0; s = 0.68 + 0.012 * p; rot = -2.5 + 0.8 * p; cy = H / 2 - 70; sh = 1
    else:
        p = ease((k - 30) / 15.0); s = 0.68 + 0.32 * p; rot = -1.7 * (1 - p); cy = (H / 2 - 70) + 70 * p; sh = 1 - p
    cw, ch = int(card.width * s), int(card.height * s)
    c = card.resize((cw, ch), Image.BICUBIC).convert("RGBA")
    # soft shadow
    shd = Image.new("RGBA", (cw, ch), (0, 0, 0, 170))
    if abs(rot) > 0.01:
        c = c.rotate(rot, expand=True, resample=Image.BICUBIC); shd = shd.rotate(rot, expand=True, resample=Image.BICUBIC)
    inner_cy_off = (pad_t + H / 2 - ch / (2 * s)) * s * 0 + ((pad_t + H / 2) - (card.height / 2)) * s   # inner centre vs card centre
    ox = W // 2 - c.width // 2; oy = int(cy - inner_cy_off - c.height / 2)
    out = bg.copy()
    if sh > 0.05:
        sh_im = shd.filter(ImageFilter.GaussianBlur(22)); sh_im.putalpha(sh_im.split()[3].point(lambda v: int(v * sh)))
        out.paste(sh_im, (ox + 26, oy + 40), sh_im)
    out.paste(c, (ox, oy), c)
    return out

LABELS = ["AKTE: BRAD PITT", "AKTE: JUDE LAW", "AKTE: KRISTEN STEWART", "AKTE: ARNOLD SCHWARZENEGGER", "AKTE: JOHNNY DEPP"]
RED = (222, 28, 28); GOLD = (255, 200, 61); CREAM = (245, 236, 214); BROWN = (95, 45, 25)
_tag = {}
def tag_img(text):
    if text in _tag: return _tag[text]
    f = ImageFont.truetype(FONT, 46); bb = f.getbbox(text); tw = bb[2] - bb[0]; th = bb[3] - bb[1]
    w, h = tw + 150, th + 56
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 22), (110, 22), (130, 0), (w - 6, 0), (w - 6, h), (0, h)], fill=(236, 214, 150, 245))   # manila tab
    d.rectangle((0, 22, w - 6, h), fill=(236, 214, 150, 245))
    d.rectangle((16, 36, 26, h - 14), fill=BROWN + (255,))
    d.text((52, h // 2 + 8 - th // 2 - bb[1]), text, font=f, fill=(40, 20, 15, 255))
    _tag[text] = im; return im

TAGY = {}
def overlays(fr, k, gf, bi, block_start, faces, box, thread):
    d = ImageDraw.Draw(fr, "RGBA")
    x0, y0, ww, wh = box; sx, sy = W / ww, H / wh
    fl = [((f[0] - x0) * sx, (f[1] - y0) * sy, f[2] * sx, f[3] * sy) for f in faces]
    fl_all = fl
    fl = [f for f in fl if f[0] > 25 and f[1] > 25 and f[0] + f[2] < W - 25 and f[1] + f[3] < H - 25]
    if len(fl) < len(fl_all): thread = None
    t0 = 46 if block_start else 6
    kk = k - t0
    if thread and kk >= 0 and fl:
        a = 255 if kk < 70 else max(0, 255 - (kk - 70) * 25)
        if kk < 6: a = int(255 * kk / 6)
        if a > 0:
            for (fx, fy, fw, fh) in fl:
                g = 0.20 + 0.08 * max(0, 1 - kk / 8.0)
                l, t, r, b = fx - fw * g, fy - fh * (g + 0.08), fx + fw * (1 + g), fy + fh * (1 + g); L = fw * 0.28
                c = (GOLD if thread == 'gold' else (235, 45, 45)) + (a,)
                others = [o for o in fl if o != (fx, fy, fw, fh)]
                def bad(x, y):
                    if not (8 <= x <= W - 8 and 8 <= y <= H - 8): return True
                    return any(o[0] - o[2] * 0.06 < x < o[0] + o[2] * 1.06 and o[1] - o[3] * 0.06 < y < o[1] + o[3] * 1.06 for o in others)
                L = fw * 0.22
                for (cx, cy, dx, dy) in ((l, t, 1, 1), (r, t, -1, 1), (l, b, 1, -1), (r, b, -1, -1)):
                    for (ex, ey) in ((cx, cy + dy * L), (cx + dx * L, cy)):
                        if any(bad(cx + (ex - cx) * q / 6, cy + (ey - cy) * q / 6) for q in range(7)): continue
                        d.line([(ex, ey), (cx, cy)], fill=c, width=7)
    # red thread between two faces
    if thread and len(fl) == 2 and kk >= 14:
        pr = min(1.0, (kk - 14) / 12.0); a = 255 if kk < 90 else max(0, 255 - (kk - 90) * 20)
        if a > 0:
            (ax, ay, aw, ah), (bx, by, bw_, bh_) = fl
            P = [(ax + aw / 2, max(45, ay - ah * 0.48)), (bx + bw_ / 2, max(45, by - bh_ * 0.48))]
            col = (GOLD if thread == "gold" else (225, 35, 35)) + (a,)
            def curve(u0, u1, extra=0.0, rip=0.0):
                pp = []
                m = max(2, int(30 * abs(u1 - u0)))
                for t in range(m + 1):
                    u = u0 + (u1 - u0) * t / m
                    x = P[0][0] + (P[1][0] - P[0][0]) * u
                    y = P[0][1] + (P[1][1] - P[0][1]) * u - 0.12 * abs(P[1][0] - P[0][0]) * u * (1 - u) * 4
                    pp.append((x, y))
                return pp
            def pins():
                for q in P:
                    d.ellipse((q[0] - 13, q[1] - 13, q[0] + 13, q[1] + 13), fill=col, outline=(70, 20, 20, a), width=3)
            if thread != "torn" or kk < 40:
                pts = curve(0, pr if thread != "torn" or kk < 26 else 1.0)
                if len(pts) > 1: d.line(pts, fill=col, width=6)
                if pr > 0.05: pins()
            else:
                tt = min(1.0, (kk - 40) / 14.0); gap = 0.06 + 0.22 * tt
                for (u0, u1, sgn) in ((0, 0.5 - gap, 1), (1, 0.5 + gap, -1)):
                    pp = curve(u0, u1)
                    # loose end droops down
                    n = len(pp)
                    pp = [(x + sgn * -0 , y + (6 + 26 * tt) * ((i / (n - 1)) ** 2)) for i, (x, y) in enumerate(pp)]
                    d.line(pp, fill=col, width=6)
                    ex, ey = pp[-1]
                    for dx_, dy_ in ((-9, 14), (0, 18), (9, 12)):
                        d.line([(ex, ey), (ex + dx_, ey + dy_)], fill=col, width=3)
                pins()
    if False:
        (ax, ay, aw, ah), (bx, by, bw_, bh_) = fl
        mx = (ax + aw / 2 + bx + bw_ / 2) / 2; my = (ay + by) / 2 - max(ah, bh_) * 0.30 + 0.0
        hk = kk - 26; sc = (1.0 + 0.9 * (1 - eout(min(1, hk / 8.0)))) * (1 + 0.07 * math.sin(hk * 0.5)); a = 255 if kk < 90 else max(0, 255 - (kk - 90) * 20)
        r = 34 * sc; pts = []
        for i in range(60):
            t = i / 60 * 2 * math.pi
            pts.append((mx + r * 0.0625 * 16 * math.sin(t) ** 3, my - r * 0.0625 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - 0))
        if a > 0:
            d.polygon(pts, fill=(235, 30, 60, a), outline=(255, 255, 255, a))
    # folder tab
    tk = k - (46 if block_start else 0)
    if block_start and 0 <= tk < 85:
        tg = tag_img(LABELS[bi]); sl = eout(min(1, tk / 8.0)) if tk < 70 else 1 - ease((tk - 70) / 15.0)
        ox = int(-tg.width + (tg.width + 40) * sl)
        if tk == 0:
            ys = 250
            for cand in (250, 1290, 1700, 150, 1000):
                if all(not (fx - 60 < tg.width + 40 and fx + fw + 60 > 0 and fy - 60 < cand + tg.height and fy + fh + 60 > cand) for (fx, fy, fw, fh) in fl):
                    ys = cand; break
            TAGY[bi] = ys
        fr.paste(tg, (ox, TAGY.get(bi, 250)), tg)
    # progress bar + REC
    pg = gf / TOTAL
    if (gf // 15) % 2 == 0: d.ellipse((58, 118, 84, 144), fill=(235, 30, 30, 255))
    sec = gf / FPS
    d.text((98, 112), "REC %02d:%02d" % (sec // 60, sec % 60), font=ImageFont.truetype(FONT, 34), fill=(255, 255, 255, 220))
    return fr

def render(ff, im, face, faces, n, idx, f0, bi, block_start=False, thread=None, gl=False):
    iw, ih = im.size; s = max(W / iw, H / ih); bw, bh = W / s, H / s
    fcx, fcy, fw, fh = face
    zmax = [1.10, 1.06][idx % 2]
    zmax = max(1.0, min(zmax, bw / (fw * 1.12), bh / (fh * 1.3)))
    sgn = 1 if idx % 2 == 0 else -1
    for k in range(n):
        p = ease(k / max(1, n - 1)); z = 1.0 + (zmax - 1.0) * p
        ww, wh = min(bw / z, iw), min(bh / z, ih)
        lock = (z - 1.0) / max(1e-6, (zmax - 1.0)) * 0.6 + 0.4 if zmax > 1.0 else 0.6
        cx = (iw / 2) * (1 - lock) + fcx * lock; cy = (ih / 2) * (1 - lock) + (fcy + 0.12 * wh) * lock
        amp = 1.0 if zmax >= 1.04 else 2.2
        cx += sgn * (p - 0.5) * 0.05 * amp * ww; cy += (0.5 - p) * 0.035 * amp * wh
        x0 = max(0.0, min(max(cx - ww / 2, 0), iw - ww)); y0 = max(0.0, min(max(cy - wh / 2, 0), ih - wh))
        fr = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + ww, y0 + wh))
        if block_start and k < 46:
            fr = polaroid(fr, k)
        fr = overlays(fr, k, f0 + k, bi, block_start, faces, (x0, y0, ww, wh), thread)
        # stamps (absolute frame time)
        shake = (0, 0)
        for st_t, st_text in STAMPS:
            fr, sk = apply_stamp(fr, f0 + k - round(st_t * FPS), st_text)
            if sk != (0, 0): shake = sk
        if shake != (0, 0): fr = ImageChops.offset(fr, shake[0], shake[1])
        arr = np.asarray(fr, dtype=np.float32).copy()
        arr = grade(arr)
        arr += RNG.normal(0, 1.3, (H, W, 1)).astype(np.float32)
        arr = dust(arr)
        if gl and k < 4:
            arr = glitch(arr, [22, 12, 5, 2][k]); al = [0.22, 0.10, 0.03, 0][k]; arr = arr * (1 - al) + 255 * al
        elif idx > 0 and block_start and k < 3:
            al = [0.55, 0.30, 0.12][k]; arr = arr * (1 - al) + 255 * al
        ff.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", SP + "/photos_love15.mp4"], stdin=subprocess.PIPE)
frame = HOOK_F; idx = 0
for bi, block in enumerate(PLAN):
    for i, (k, n, t0) in enumerate(block):
        t1 = block[i + 1][2] if i + 1 < len(block) else ENDS[bi]
        f0 = frame; f1 = TOTAL if (bi == 4 and i + 1 == len(block)) else round(t1 * FPS)
        im, face, faces = load(path(k, n))
        render(ff, im, face, faces, f1 - f0, idx, f0, bi, block_start=(i == 0), thread=THREAD.get((k, n)), gl=((k, n) in GL)); frame = f1; idx += 1
        print(k, n, f0, f1, flush=True)
ff.stdin.close(); ff.wait(); print("frames", frame - HOOK_F, "expected", TOTAL - HOOK_F)
