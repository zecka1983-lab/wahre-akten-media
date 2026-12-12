import os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops

SP = "/tmp/claude-0/s/159616377518/scratchpad"; B = SP + "/ex4"
W, H, FPS = 1080, 1920, 30
HOOK_F = 81                       # 2.7 s hook, then freeze-zoom until block 1
AUDIO = 69.955
TOTAL = round(AUDIO * FPS)
BLK = [4.92, 18.78, 31.16, 42.40, 53.38]
FOLD = ["лорд Люкан", "Michael Rockefeller", "Jim Thompson", "Sean Flynn", "Percy Fawcett"]
FILES = [["1.png","2.png","3.png","4.png","5.png"], ["1.png","2.png","3.png","4.png","5.png"], ["1.png","2.png","3.png","4.png","5.png"],
         ["1.png","2.png","3.png","4.png","5.png"], ["1.png","2.png","3.png","4.png","5.png","6.png"]]
# stamps: (time of spoken word, text)
STAMPS = [(7.08, "1974"), (21.34, "1961"), (35.96, "1967"), (47.78, "1970"), (55.74, "1925"), (68.28, "UNGEKLÄRT")]
# documents: manual pan target (fractions of image), zoom, marker box (x0,y0,x1,y1)
DOCS = {("Jim Thompson","5.png"): dict(s=(0.42,0.45), e=(0.72,0.34), z=1.10, mark=(0.46,0.17,0.99,0.52)),
        ("лорд Люкан","5.png"):   dict(s=(0.5,0.5), e=(0.30,0.30), z=1.28, mark=(0.01,0.115,0.50,0.345)),
        ("Percy Fawcett","6.png"):dict(s=(0.5,0.50), e=(0.5,0.45), z=1.05, mark=(0.035,0.075,0.965,0.142)),
        ("Percy Fawcett","5.png"):dict(s=(0.55,0.40), e=(0.78,0.22), z=1.30, mark=(0.58,0.13,0.93,0.255))}
CAPS = [(7.33, "VERSCHWUNDEN: GROSSBRITANNIEN"), (21.59, "VERSCHWUNDEN: NEUGUINEA"), (36.21, "VERSCHWUNDEN: MALAYSIA"),
        (48.03, "VERSCHWUNDEN: KAMBODSCHA"), (55.99, "VERSCHWUNDEN: AMAZONAS")]
ARROWS = {("Jim Thompson","5.png"): "ZEUGIN SAH IHN IM GARTEN", ("лорд Люкан","5.png"): "2018: NOCH AM LEBEN?",
          ("Percy Fawcett","6.png"): "GERÜCHTE IN DER PRESSE", ("Percy Fawcett","5.png"): "LETZTER BRIEF"}
CAPY = {}
GLITCH = {("Michael Rockefeller","3.png"), ("Jim Thompson","3.png"), ("Sean Flynn","3.png"), ("лорд Люкан","3.png"), ("Percy Fawcett","4.png")}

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
    if not fs: return im, (im.width * 0.5, im.height * 0.45, im.width * 0.2, im.width * 0.2), []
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

LABELS = [("AKTE: LORD LUCAN", "STATUS: VERMISST"), ("AKTE: MICHAEL ROCKEFELLER", "STATUS: VERMISST"), ("AKTE: JIM THOMPSON", "STATUS: VERMISST"),
          ("AKTE: SEAN FLYNN", "STATUS: VERMISST"), ("AKTE: PERCY FAWCETT", "STATUS: VERMISST")]
RED = (222, 28, 28); GOLD = (255, 200, 61); CREAM = (245, 236, 214); BROWN = (95, 45, 25)
_tag = {}
def tag_img(lbl):
    if lbl in _tag: return _tag[lbl]
    l1, l2 = lbl
    f = ImageFont.truetype(FONT, 46); f2 = ImageFont.truetype(FONT, 30)
    b1 = f.getbbox(l1); b2 = f2.getbbox(l2); tw = max(b1[2] - b1[0], b2[2] - b2[0]); h1 = b1[3] - b1[1]; h2 = b2[3] - b2[1]
    w, h = tw + 150, h1 + h2 + 80
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 22), (110, 22), (130, 0), (w - 6, 0), (w - 6, h), (0, h)], fill=(236, 214, 150, 245))
    d.rectangle((0, 22, w - 6, h), fill=(236, 214, 150, 245))
    d.rectangle((16, 36, 26, h - 14), fill=BROWN + (255,))
    d.text((52, 38 - b1[1]), l1, font=f, fill=(40, 20, 15, 255))
    d.text((52, 38 + h1 + 14 - b2[1]), l2, font=f2, fill=(120, 40, 30, 255))
    _tag[lbl] = im; return im

TAGY = {}
def marker_pts(rect, seed):
    rs = np.random.RandomState(seed); x0, y0, x1, y1 = rect; pts = []
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0 - 0.01, y0 + 0.004)]
    for (ax, ay), (bx, by) in zip(corners, corners[1:]):
        for t in np.linspace(0, 1, 14, endpoint=False):
            pts.append((ax + (bx - ax) * t + rs.normal(0, 0.003), ay + (by - ay) * t + rs.normal(0, 0.002)))
    return pts

def overlays(fr, k, gf, bi, block_start, faces, box, brk, mark, isz, alabel=None):
    d = ImageDraw.Draw(fr, "RGBA")
    x0, y0, ww, wh = box; sx, sy = W / ww, H / wh; iw, ih = isz
    fl = [((f[0] - x0) * sx, (f[1] - y0) * sy, f[2] * sx, f[3] * sy) for f in faces[:1]]
    fl = [f for f in fl if f[0] > 25 and f[1] > 25 and f[0] + f[2] < W - 25 and f[1] + f[3] < H - 25]
    t0 = 46 if block_start else 6
    kk = k - t0
    if brk and kk >= 0 and fl:
        a = 255 if kk < 70 else max(0, 255 - (kk - 70) * 25)
        if kk < 6: a = int(255 * kk / 6)
        if a > 0:
            fx, fy, fw, fh = fl[0]
            g = 0.20 + 0.08 * max(0, 1 - kk / 8.0)
            l, t, r, b = fx - fw * g, fy - fh * (g + 0.08), fx + fw * (1 + g), fy + fh * (1 + g); L = fw * 0.22
            c = GOLD + (a,)
            for (cx, cy, dx, dy) in ((l, t, 1, 1), (r, t, -1, 1), (l, b, 1, -1), (r, b, -1, -1)):
                d.line([(cx, cy + dy * L), (cx, cy)], fill=c, width=7); d.line([(cx, cy), (cx + dx * L, cy)], fill=c, width=7)
    if mark is not None and k >= 6:
        pr = min(1.0, (k - 6) / 18.0)
        pts = [((px * iw - x0) * sx, (py * ih - y0) * sy) for (px, py) in marker_pts(mark, 5)]
        n = max(2, int(len(pts) * pr))
        d.line(pts[:n], fill=(225, 35, 35, 235), width=9, joint="curve")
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
    # typewriter location caption
    flc = [((f[0] - x0) * sx, (f[1] - y0) * sy, f[2] * sx, f[3] * sy) for f in faces]
    for ci, (ct, ctext) in enumerate(CAPS):
        kc = gf - round(ct * FPS)
        if 0 <= kc < 120:
            nch = min(len(ctext), 1 + kc * 2)
            a = 255 if kc < 100 else max(0, 255 - (kc - 100) * 12)
            cf = ImageFont.truetype(FONT, 36); tw_ = int(cf.getlength(ctext)) + 44; th_ = 64
            def hit(y):
                return any(fx - 40 < 58 + tw_ and fx + fw + 40 > 58 and fy - 40 < y + th_ and fy + fh + 40 > y for (fx, fy, fw, fh) in flc)
            cy_ = CAPY.get(ci)
            if cy_ is None or hit(cy_):
                cy_ = next((c for c in (185, 1700, 1290, 1000) if not hit(c)), 185); CAPY[ci] = cy_
            d.rectangle((58, cy_, 58 + tw_, cy_ + th_), fill=(0, 0, 0, int(150 * a / 255)))
            d.rectangle((58, cy_, 66, cy_ + th_), fill=GOLD + (a,))
            txt = ctext[:nch] + ("_" if (kc // 6) % 2 == 0 and nch < len(ctext) + 40 else "")
            d.text((82, cy_ + 12), txt, font=cf, fill=(245, 236, 214, a))
    # arrow pointing at the highlighted spot of a document
    if mark is not None and alabel and k >= 22:
        pr2 = min(1.0, (k - 22) / 10.0)
        mx0, my0, mx1, my1 = [(mark[0] * iw - x0) * sx, (mark[1] * ih - y0) * sy, (mark[2] * iw - x0) * sx, (mark[3] * ih - y0) * sy]
        px_ = min(max((mx0 + mx1) / 2, 140), W - 140); py_ = my1 + 18
        tx_ = px_ + (110 if px_ < W / 2 else -110); ty_ = min(py_ + 300, 1120)
        cxp, cyp = (px_ + tx_) / 2 + (70 if px_ < W / 2 else -70), (py_ + ty_) / 2
        pts = []
        for i in range(25):
            u = i / 24; pts.append(((1 - u) ** 2 * tx_ + 2 * (1 - u) * u * cxp + u * u * px_, (1 - u) ** 2 * ty_ + 2 * (1 - u) * u * cyp + u * u * py_))
        m_ = max(2, int(25 * pr2)); pp = pts[:m_]
        d.line(pp, fill=(0, 0, 0, 235), width=26, joint="curve"); d.line(pp, fill=GOLD + (255,), width=15, joint="curve")
        hx, hy = pp[-1]; qx, qy = pp[-2]; ang = math.atan2(hy - qy, hx - qx)
        head = [(hx + 60 * math.cos(ang), hy + 60 * math.sin(ang)), (hx + 50 * math.cos(ang + 2.45), hy + 50 * math.sin(ang + 2.45)), (hx + 50 * math.cos(ang - 2.45), hy + 50 * math.sin(ang - 2.45))]
        d.polygon(head, fill=GOLD + (255,), outline=(0, 0, 0, 255), width=4)
        if pr2 > 0.6:
            lf = ImageFont.truetype(FONT, 50); lw = int(lf.getlength(alabel))
            d.text((min(max(tx_ - lw / 2, 30), W - lw - 30), ty_ + 20), alabel, font=lf, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
    if (gf // 15) % 2 == 0: d.ellipse((58, 118, 84, 144), fill=(235, 30, 30, 255))
    sec = gf / FPS
    d.text((98, 112), "REC %02d:%02d" % (sec // 60, sec % 60), font=ImageFont.truetype(FONT, 34), fill=(255, 255, 255, 220))
    return fr

def finish(ff, fr, f0k, k, gl, block_start, idx):
    shake = (0, 0)
    for st_t, st_text in STAMPS:
        fr, sk = apply_stamp(fr, f0k - round(st_t * FPS), st_text)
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

def render(ff, im, face, faces, n, idx, f0, bi, key, block_start=False, brk=False, gl=False):
    iw, ih = im.size; s = max(W / iw, H / ih); bw, bh = W / s, H / s
    fcx, fcy, fw, fh = face
    doc = DOCS.get(key)
    zmax = [1.10, 1.06][idx % 2]
    zmax = max(1.0, min(zmax, bw / (fw * 1.12), bh / (fh * 1.3)))
    sgn = 1 if idx % 2 == 0 else -1
    for k in range(n):
        p = ease(k / max(1, n - 1))
        if doc:
            z = 1.0 + (doc["z"] - 1.0) * p
            ww, wh = bw / z, bh / z
            cx = (doc["s"][0] + (doc["e"][0] - doc["s"][0]) * p) * iw; cy = (doc["s"][1] + (doc["e"][1] - doc["s"][1]) * p) * ih
        else:
            z = 1.0 + (zmax - 1.0) * p
            ww, wh = min(bw / z, iw), min(bh / z, ih)
            lock = (z - 1.0) / max(1e-6, (zmax - 1.0)) * 0.6 + 0.4 if zmax > 1.0 else 0.6
            cx = (iw / 2) * (1 - lock) + fcx * lock; cy = (ih / 2) * (1 - lock) + (fcy + 0.12 * wh) * lock
            amp = 1.0 if zmax >= 1.04 else 2.2
            cx += sgn * (p - 0.5) * 0.05 * amp * ww; cy += (0.5 - p) * 0.035 * amp * wh
        x0 = max(0.0, min(max(cx - ww / 2, 0), iw - ww)); y0 = max(0.0, min(max(cy - wh / 2, 0), ih - wh))
        fr = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + ww, y0 + wh))
        if block_start and k < 46:
            fr = polaroid(fr, k)
        fr = overlays(fr, k, f0 + k, bi, block_start, faces, (x0, y0, ww, wh), brk, doc["mark"] if doc else None, (iw, ih), ARROWS.get(key))
        finish(ff, fr, f0 + k, k, gl, block_start, idx)

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", SP + "/photos_miss3.mp4"], stdin=subprocess.PIPE)
# freeze-zoom of the last hook frame until block 1
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", B + "/хук/1212 (1).mp4", "-vf", "select=eq(n\\,80)", "-frames:v", "1", SP + "/hook_last.png"])
hf = Image.open(SP + "/hook_last.png").convert("RGB")
fb = round(BLK[0] * FPS); nfz = fb - HOOK_F
for k in range(nfz):
    z = 1.0 + 0.07 * ease(k / max(1, nfz - 1)); ww, wh = W / z, H / z
    oy = max(0.0, (H - wh) / 2 - 0.02 * H * k / nfz)
    fr = hf.resize((W, H), Image.BICUBIC, box=((W - ww) / 2, oy, (W + ww) / 2, oy + wh))
    ff.stdin.write(np.asarray(fr).tobytes())
frame = fb; idx = 0
for bi in range(5):
    bstart = round(BLK[bi] * FPS); bend = round(BLK[bi + 1] * FPS) if bi < 4 else TOTAL
    files = FILES[bi]; n = len(files)
    for i, fn in enumerate(files):
        f0 = bstart + round(i * (bend - bstart) / n); f1 = bstart + round((i + 1) * (bend - bstart) / n)
        im, face, faces = load(f"{B}/{FOLD[bi]}/{fn}")
        key = (FOLD[bi], fn)
        render(ff, im, face, faces, f1 - f0, idx, f0, bi, key, block_start=(i == 0), brk=(i == 0), gl=(key in GLITCH)); idx += 1
        print(FOLD[bi], fn, f0, f1, flush=True)
ff.stdin.close(); ff.wait(); print("done total", TOTAL)
