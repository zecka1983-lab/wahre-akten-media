import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops

SP = "/tmp/claude-0/s/159616377518/scratchpad"; B = SP + "/ex5"
W, H, FPS = 1080, 1920, 30
AUDIO = 73.169
TOTAL = round(AUDIO * FPS)
HOOK_F = round(2.98 * FPS)
BLK = [2.98, 20.76, 33.0, 42.96, 57.42]
TAGS = [("USAIN BOLT", "SPRINTER · JAMAIKA"), ("DAVID BECKHAM", "FUSSBALL-WELTSTAR"), ("MIKE TYSON", "SCHWERGEWICHTS-WELTMEISTER"),
        ("LIONEL MESSI", "ARGENTINIEN"), ("CRISTIANO RONALDO", "FUSSBALL-IKONE")]
STAMPS = [(12.02, "9,58 SEK"), (24.32, "FREISTÖSSE"), (36.06, "WELTMEISTER"), (51.92, "2022"), (63.42, "REKORDE"), (72.42, "FAVORIT?")]
def P(a, b): return f"{B}/{a}/{b}_0.mp4"
# (end time, clip, start in clip, crop (x,y,w,h) in source px or None)
SHOTS = [
 (5.9,  P("Усэйн Болт","DZNINp_jD-L"), 11.5, None),
 (9.2,  P("Усэйн Болт","CZkIjqRA1HO"), 8.0, None),
 (12.2, P("Усэйн Болт","CdRO7RVI8FP"), 11.0, None),
 (14.3, P("Усэйн Болт","DIbQzpbIp9M"), 6.0, (0,280,720,720)),
 (17.3, P("Усэйн Болт","DcL9uFEM9Cr"), 0.2, None),
 (20.76,P("Усэйн Болт","DcK-keVMibw"), 43.0, None),
 (23.5, P("бэкхем","DADi60cI2Bp"), 0.8, None),
 (26.3, P("бэкхем","DXjDLcWAhQn"), 4.6, None),
 (28.8, P("бэкхем","DeJGoDNjSji"), 12.4, None),
 (30.9, P("бэкхем","DX1HfmRgZFC"), 24.5, None),
 (33.0, P("бэкхем","DX1HfmRgZFC"), 19.0, None),
 (35.8, P("тайсон","C4lc-Eopu19"), 8.0, None),
 (38.8, P("тайсон","CN9qrl4npxl"), 0.5, None),
 (40.9, P("тайсон","CofLVUWPprH"), 3.0, (0,222,576,578)),
 (42.96,P("тайсон","DcllLvyFNTU"), 6.0, None),
 (45.9, P("месси","DS412YBDiZj"), 0.2, None),
 (48.9, P("месси","DKENMTKMzwt"), 7.5, None),
 (52.0, P("месси","DS412YBDiZj"), 6.5, None),
 (55.0, P("месси","Da6c2uCCQLq"), 10.0, None),
 (57.42,P("месси","DfkLwM1vI2s"), 3.0, None),
 (60.4, P("Рональду","DZ8egL3vkbu"), 12.0, None),
 (63.4, P("Рональду","DRCSEEqiO1S"), 1.0, None),
 (66.4, P("Рональду","DYHgR_XPetV"), 4.0, None),
 (69.0, P("Рональду","DIjUVsroBFW"), 2.0, (0,100,648,1152)),
 (71.8, P("Рональду","DKwhJN8t4CH"), 3.0, None),
 (73.17,f"{B}/Хук/DfYI3nXx8sD_0.mp4", 4.0, None),
]
RINGS = {1: (520, 770, 190, 310), 2: (300, 780, 250, 330), 16: (230, 520, 330, 500), 21: (290, 1380, 200, 190), 22: (330, 520, 260, 400)}
sys.path.insert(0, SP + "/det")
import track as TRK
TRACKS = {i: np.load(f"{SP}/det/t{i}.npy") for i in (1, 2, 16, 22)}
PATCH = {0: ((860, 80, 1040, 175), None), 23: ((820, 100, 1080, 250), None), 19: ((640, 45, 1080, 235), 0.45)}
def patch(im, idx, k, n):
    if idx not in PATCH: return im
    (x0, y0, x1, y1), lim = PATCH[idx]
    if lim is not None and k > lim * n: return im
    bl = im.crop((x0 - 40, y0 - 40, min(W, x1 + 40), y1 + 40)).filter(ImageFilter.GaussianBlur(22))
    mask = Image.new("L", bl.size, 0); ImageDraw.Draw(mask).rectangle((40, 40, 40 + (min(W, x1) - x0), 40 + (y1 - y0)), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(14))
    dk = Image.new("RGB", bl.size, (14, 12, 12)); bl = Image.blend(bl, dk, 0.35)
    im = im.copy(); im.paste(bl, (x0 - 40, y0 - 40), mask); return im
GLITCH = {2, 5, 8, 11, 14, 17, 20, 23}

yn = cv2.FaceDetectorYN_create(SP + "/sr/yunet.onnx", "", (320, 320), 0.8, 0.3, 5000)
sr = cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel(SP + "/sr/FSRCNN_x4.pb"); sr.setModel("fsrcnn", 4)
RNG = np.random.default_rng(11)
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf" if os.path.exists("/usr/share/fonts/opentype/inter/Inter-Black.otf") else "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2)
VIG = (1.0 - 0.34 * np.clip(_r - 0.30, 0, None) ** 1.6).astype(np.float32)

def ease(x): return x * x * (3 - 2 * x)
def eout(x): return 1 - (1 - x) ** 3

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
    f = ImageFont.truetype(FONT, 118)
    bb = f.getbbox(text); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = 26; w, h = tw + 2 * pad + 30, th + 2 * pad + 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((2, 2, w - 3, h - 3), outline=(0, 0, 0, 255), width=16); d.rectangle((7, 7, w - 8, h - 8), outline=(255, 255, 255, 255), width=6)
    d.rectangle((18, 18, w - 19, h - 19), outline=(0, 0, 0, 255), width=8); d.rectangle((21, 21, w - 22, h - 22), outline=(255, 255, 255, 255), width=3)
    d.text((w // 2 - tw // 2 - bb[0], h // 2 - th // 2 - bb[1]), text, font=f, fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0, 255))
    im = im.rotate(-5, expand=True, resample=Image.BICUBIC)
    mx = 600
    if im.width > mx: im = im.resize((mx, int(im.height * mx / im.width)), Image.LANCZOS)
    _stamp_cache[text] = im
    return im

def apply_stamp(fr, ks, text):
    """ks = frames since the stamp started; returns (frame, shake)"""
    if ks < 0 or ks > 52: return fr, (0, 0)
    st = stamp_img(text)
    if ks < 5: sc = 1.5 - 0.5 * eout(ks / 5.0); al = min(1.0, (ks + 1) / 3.0)
    else: sc = 1.0; al = 1.0 if ks < 42 else max(0.0, 1.0 - (ks - 42) / 10.0)
    w, h = int(st.width * sc), int(st.height * sc)
    s2 = st.resize((w, h), Image.BICUBIC)
    if al < 1.0: s2.putalpha(s2.split()[3].point(lambda v: int(v * al)))
    fr = fr.copy(); fr.paste(s2, (W // 2 - w // 2, 1130 - h // 2), s2)
    shake = (int(RNG.integers(-16, 17)), int(RNG.integers(-12, 13))) if ks < 7 else (0, 0)
    return fr, shake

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
SHOT_DX = False
def ring_arrow(im, bb, k, n):
    x, y, w, h = bb; cx = x + w / 2
    if k < 10 or k > 62: return im
    a = 255 if k < 54 else max(0, int(255 * (62 - k) / 8))
    pa = min(1.0, (k - 10) / 8.0)
    im = im.copy(); d = ImageDraw.Draw(im, "RGBA")
    tip = (cx + (0.22 * w if SHOT_DX else 0), y + h * 0.04 - 14)                      # just above the top of the target
    dirx = -1 if cx > W / 2 else 1
    tail = (tip[0] + dirx * 190, tip[1] - 250)
    tail = (min(max(tail[0], 70), W - 70), max(tail[1], 150))
    ex = (tail[0] + (tip[0] - tail[0]) * pa, tail[1] + (tip[1] - tail[1]) * pa)
    d.line([tail, ex], fill=(0, 0, 0, a), width=21); d.line([tail, ex], fill=(235, 38, 38, a), width=12)
    ang = math.atan2(tip[1] - tail[1], tip[0] - tail[0])
    head = [(ex[0] + 52 * math.cos(ang), ex[1] + 52 * math.sin(ang)), (ex[0] + 40 * math.cos(ang + 2.45), ex[1] + 40 * math.sin(ang + 2.45)), (ex[0] + 40 * math.cos(ang - 2.45), ex[1] + 40 * math.sin(ang - 2.45))]
    d.polygon(head, fill=(235, 38, 38, a), outline=(0, 0, 0, a))
    return im

def draw_overlays(fr, k, gf, bi, block_start, detect_bgr):
    d = ImageDraw.Draw(fr, "RGBA")
    tk = k - 10
    if block_start and 0 <= tk < 85:
        tg = tag_img(TAGS[bi]); sl = eout(min(1, tk / 8.0)) if tk < 70 else 1 - ease((tk - 70) / 15.0)
        ox = int(-tg.width + (tg.width + 40) * sl)
        if tk == 0:
            yn.setInputSize((detect_bgr.shape[1], detect_bgr.shape[0])); _, det = yn.detect(detect_bgr)
            fl = [] if det is None else [tuple(float(v) for v in dd[:4]) for dd in det]
            ys = 900 if bi == 2 else 250
            for cand in ((900,) if bi == 2 else (250, 150, 900, 1000)):
                if all(not (fx - 60 < tg.width + 40 and fx + fw + 60 > 0 and fy - 60 < cand + tg.height and fy + fh + 60 > cand) for (fx, fy, fw, fh) in fl):
                    ys = cand; break
            TAGY[bi] = ys
        fr.paste(tg, (ox, TAGY.get(bi, 250)), tg)
    if (gf // 15) % 2 == 0: d.ellipse((58, 118, 84, 144), fill=(235, 30, 30, 255))
    sec = gf / FPS
    d.text((98, 112), "REC %02d:%02d" % (sec // 60, sec % 60), font=ImageFont.truetype(FONT, 34), fill=(255, 255, 255, 220))
    return fr

def finish(ff, fr, gf, k, gl, block_start, idx):
    shake = (0, 0)
    for st_t, st_text in STAMPS:
        fr, sk = apply_stamp(fr, gf - round(st_t * FPS), st_text)
        if sk != (0, 0): shake = sk
    if shake != (0, 0): fr = ImageChops.offset(fr, shake[0], shake[1])
    arr = np.asarray(fr, dtype=np.float32).copy()
    arr = grade(arr)
    arr += RNG.normal(0, 1.3, (H, W, 1)).astype(np.float32)
    arr = dust(arr)
    if gl and k < 4:
        arr = glitch(arr, [22, 12, 5, 2][k]); al = [0.22, 0.10, 0.03, 0][k]; arr = arr * (1 - al) + 255 * al
    elif block_start and k < 3 and idx > 0:
        al = [0.55, 0.30, 0.12][k]; arr = arr * (1 - al) + 255 * al
    ff.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())

ONLYS = [int(v) for v in os.environ['ONLY'].split(',')] if os.environ.get('ONLY') else None
ONLY = None
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", SP + "/photos_ath6.mp4"], stdin=subprocess.PIPE)
FS = W * H * 3

blk_frames = [round(t * FPS) for t in BLK]
f0 = HOOK_F
for idx, (tend, clip, ss, crop) in enumerate(SHOTS):
    f1 = TOTAL if idx == len(SHOTS) - 1 else round(tend * FPS)
    n = f1 - f0
    if ONLYS is not None and idx not in ONLYS:
        f0 = f1; continue
    vf = (f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}," if crop else "") + f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS}"
    pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-i", clip, "-t", f"{n / FPS + 0.2:.3f}", "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    block_start = f0 in blk_frames; bi = blk_frames.index(f0) if block_start else -1
    bi_cur = max(i for i, b in enumerate(blk_frames) if b <= f0)
    last = None; trk = None; tbb = RINGS.get(idx)
    for k in range(n):
        buf = pr.stdout.read(FS)
        if len(buf) == FS: last = buf
        elif last is None: break
        im = Image.frombuffer("RGB", (W, H), last, "raw", "RGB", 0, 1)
        if idx in TRACKS and 10 <= k <= 62:
            tr = TRACKS[idx]; a = 255 if k < 54 else max(0, int(255 * (62 - k) / 8)); a = int(a * min(1.0, (k - 9) / 5.0))
            im = TRK.oval(im, tr[min(k, len(tr) - 1)], 1.0, a)
        im = patch(im, idx, k, n)
        p = ease(k / max(1, n - 1)); z = (1.0 + 0.05 * p) * (1.0 + (0.0 if block_start else 0.06) * max(0.0, 1 - k / 7.0))
        if z > 1.0005:
            ww, wh = W / z, H / z
            im = im.resize((W, H), Image.BICUBIC, box=((W - ww) / 2, (H - wh) / 2, (W + ww) / 2, (H + wh) / 2))
        det = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR) if (block_start and k == 10) else None
        fr = draw_overlays(im.copy(), k, f0 + k, bi_cur, block_start, det)
        finish(ff, fr, f0 + k, k, idx in GLITCH, block_start, idx)
    pr.stdout.close(); pr.wait()
    print(idx, f0, f1, flush=True); f0 = f1
ff.stdin.close(); ff.wait(); print("done", f0, TOTAL)
