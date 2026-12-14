import os, sys, math, glob, subprocess, numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
SP = "/tmp/claude-0/s/159616377518/scratchpad"; M = SP + "/rescue"
W, H, FPS = 1080, 1920, 30
TEND = float(os.environ.get("TEND", "93.997")); TOTAL = round(TEND * FPS)
OUT = os.environ.get("OUT", M + "/rescue_full.mp4")
def V(a, b): return f"{M}/Видео/{a}/{b}.mp4"
def PH(d, pre): return glob.glob(f"{M}/Видео/{d}/*/{pre}*")[0]
CL, DE, WI, FO, FX = "ClintEastwood", "Patrick Dempsey", "Kate Winslet", "Harrison Ford", "Jamie fox"
BLK = [4.16, 19.80, 39.32, 56.20, 74.08]
TAGS = [("CLINT EASTWOOD", "SCHAUSPIELER & REGISSEUR"), ("PATRICK DEMPSEY", "SCHAUSPIELER"), ("KATE WINSLET", "SCHAUSPIELERIN"), ("HARRISON FORD", "SCHAUSPIELER"), ("JAMIE FOXX", "SCHAUSPIELER & MUSIKER")]
HOOKP = [(0, 0, 130, 145, 'inp')]
SHOTS = [
 (4.16, "vid", M + "/Видео/Hook/Hook.mp4", 0.0, HOOKP),
 # Clint Eastwood
 (6.4, "photo", PH(CL, "imgi_202"), 0, []), (9.2, "vid", V(CL, "Dg0owiohy1Z_0"), 0.5, []), (11.8, "vid", V(CL, "DSiOkE7DUH-_0"), 4.0, []),
 (14.4, "vid", V(CL, "DfNYrBFtGwr_0"), 10.5, []), (16.6, "photo", PH(CL, "imgi_201"), 0, []), (18.4, "vid", V(CL, "DfNYrBFtGwr_0"), 3.0, []),
 (19.80, "photo", PH(CL, "imgi_189"), 0, []),
 # Patrick Dempsey
 (22.2, "photo", PH(DE, "imgi_193"), 0, []), (24.8, "vid", V(DE, "DTbTiZLk1Y0_0"), 2.0, []), (27.4, "vid", V(DE, "DTbTiZLk1Y0_0"), 9.0, []),
 (30.0, "vid", V(DE, "DALYObtpU33_0"), 3.0, []), (32.6, "vid", V(DE, "DVFISazksc2_0"), 3.0, []), (34.6, "photo", PH(DE, "imgi_184"), 0, []),
 (37.0, "vid", V(DE, "DALYObtpU33_0"), 12.0, []), (39.32, "vid", V(DE, "DaQJJBUt7qu_0"), 0.5, []),
 # Kate Winslet
 (41.6, "photo", PH(WI, "imgi_216"), 0, []), (44.2, "vid", V(WI, "CzelEpXMOpD_0"), 3.0, []),
 (46.8, "vid", V(WI, "DE_oDNtp7AE_0"), 3.0, [(550, 1555, 1080, 1630)]), (49.4, "vid", V(WI, "CwDXZHiA2d8_0"), 6.0, []),
 (51.9, "vid", V(WI, "DPa_fIMiSAl_0"), 12.0, []), (54.0, "vid", V(WI, "DZKH9nNpac5_0"), 1.0, []), (56.20, "photo", PH(WI, "imgi_185"), 0, []),
 # Harrison Ford
 (58.4, "photo", PH(FO, "imgi_237"), 0, []), (61.0, "vid", V(FO, "DcFeJsZtDAT_0"), 3.0, []), (63.6, "vid", V(FO, "CthF-gaguyg_0"), 0.5, []),
 (66.4, "vid", V(FO, "DVXdYA0k1eu_0"), 8.0, []), (68.8, "vid", V(FO, "CK67_Dyjqqx_0"), 0.5, []), (71.4, "vid", V(FO, "DSMf86wiMUX_0"), 20.0, []),
 (73.0, "photo", PH(FO, "imgi_216"), 0, []), (74.08, "vid", V(FO, "CK67_Dyjqqx_0"), 5.0, []),
 # Jamie Foxx
 (76.3, "photo", PH(FX, "imgi_198"), 0, []), (78.9, "vid", V(FX, "DfQ46PEyH4l_0"), 2.0, []), (81.5, "vid", V(FX, "DfBpV9ItZh0_0"), 4.0, []),
 (84.1, "vid", V(FX, "DWuZjkNkjxS_0"), 26.0, []), (86.7, "vid", V(FX, "DaOQD8DjQlL_0"), 29.0, [(380, 1530, 700, 1650)]), (89.2, "vid", V(FX, "DVAMaFwjVPZ_0"), 60.0, []),
 (91.5, "vid", V(FX, "DaOQD8DjQlL_0"), 1.0, [(380, 1530, 700, 1650)]), (93.0, "photo", PH(FX, "imgi_233"), 0, []), (TEND, "vid", V(FX, "DfQ46PEyH4l_0"), 7.0, []),
]
# (time, text, y, x offset, angle)
STAMPS = [(9.6, "KÄSE", 1000, -40, -4), (12.6, "HEIMLICH-MANÖVER", 1010, 30, 3), (18.4, "GERETTET", 1010, 0, -5),
          (24.6, "AUTO AUF DEM DACH", 1130, 0, -4), (30.6, "BRECHEISEN", 1150, 50, 4), (37.4, "KAUM ZU GLAUBEN", 1120, -30, -3),
          (45.0, "BLITZ!", 1130, -40, -5), (48.2, "90 JAHRE", 1130, 40, 4), (54.0, "GERETTET", 1130, 0, -4),
          (62.4, "HUBSCHRAUBER", 1000, -30, -4), (65.8, "13 JAHRE", 1000, 40, 4), (72.0, "GEFUNDEN", 1000, 0, -5),
          (77.2, "UNFALL", 1130, 40, 4), (83.0, "EINGEKLEMMT", 1130, -40, -4), (91.0, "NUR SEKUNDEN", 1000, 0, -5)]
GLITCH = {3, 7, 11, 15, 19, 23, 27, 31, 35, 39}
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
    return fr, ((int(RNG.integers(-14, 15)), int(RNG.integers(-10, 11))) if ks < 7 else (0, 0))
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

# ---- RESCUE theme elements ----
def alpha_scale(im, a):
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a))); return im
def paste_c(fr, im, cx, cy):
    fr = fr.copy(); fr.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im); return fr
def fade(t, t0, t1, fi=0.3, fo=0.3): return max(0.0, min(1.0, (t - t0) / fi, (t1 - t) / fo))
def beat(u):
    return float(np.interp(u, [0, .35, .40, .45, .52, .58, .70, 1.0], [0, 0, .15, -.2, 1.0, -.35, .2, 0]))
def ecg_card(fr, t, t0, t1, t_ok):
    if t < t0 or t > t1: return fr
    a = fade(t, t0, t1); ok = t >= t_ok; col = (90, 230, 120, 255) if ok else (235, 50, 50, 255)
    lay = Image.new("RGBA", (880, 270), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((10, 10, 870, 260), 24, fill=(8, 12, 10, 205), outline=col, width=6)
    lab = "ATMET WIEDER" if ok else "ERSTICKUNGSNOTFALL"; b = F(40).getbbox(lab); d.text((440 - (b[2] + b[0]) / 2, 28), lab, font=F(40), fill=col)
    pts = []
    for x in range(40, 840, 4):
        tt = t - (840 - x) / 230.0
        v = 0.0 if tt < t_ok else beat(((tt - t_ok) % 0.8) / 0.8)
        v += 0.02 * math.sin(tt * 40) if tt < t_ok else 0
        pts.append((x, 175 - v * 78))
    d.line(pts, fill=col, width=6, joint="curve"); d.ellipse((pts[-1][0] - 8, pts[-1][1] - 8, pts[-1][0] + 8, pts[-1][1] + 8), fill=col)
    return paste_c(fr, alpha_scale(lay, a), W / 2, 1235)
def _grad_layer(red_left):
    arr = np.zeros((H, W, 4), np.uint8); xs = np.linspace(0, 1, W, dtype=np.float32)
    left = np.clip(1 - xs / 0.42, 0, 1) ** 1.5; right = left[::-1]
    for side, prof, c in ((0, left, (255, 30, 30) if red_left else (30, 90, 255)), (1, right, (30, 90, 255) if red_left else (255, 30, 30))):
        arr[..., 3] = np.maximum(arr[..., 3], (prof * 120)[None, :].astype(np.uint8)) if side == 0 else np.maximum(arr[..., 3], (prof * 120)[None, :].astype(np.uint8))
        m = (prof > 0.0)[None, :, None]
    # color per side
    arr2 = np.zeros((H, W, 4), np.uint8); h2 = W // 2
    cl = (255, 30, 30) if red_left else (30, 90, 255); cr = (30, 90, 255) if red_left else (255, 30, 30)
    arr2[:, :h2, 0], arr2[:, :h2, 1], arr2[:, :h2, 2] = cl; arr2[:, h2:, 0], arr2[:, h2:, 1], arr2[:, h2:, 2] = cr
    arr2[..., 3] = (np.maximum(left, right)[None, :] * 120).astype(np.uint8).repeat(H, 0)
    return Image.fromarray(arr2, "RGBA")
SIR = [_grad_layer(True), _grad_layer(False)]
def siren(fr, t, t0, t1):
    if t < t0 or t > t1: return fr
    a = fade(t, t0, t1, 0.4, 0.5); lay = alpha_scale(SIR[int(t / 0.28) % 2], a)
    return Image.alpha_composite(fr.convert("RGBA"), lay).convert("RGB")
def flames(fr, t, t0, t1, hmax=300):
    if t < t0 or t > t1: return fr
    a = fade(t, t0, t1, 0.6, 0.6); x = np.arange(W, dtype=np.float32)
    h = hmax * (0.55 + 0.22 * np.sin(x / 41.0 + t * 6.5) + 0.14 * np.sin(x / 19.0 - t * 10.0) + 0.09 * np.sin(x / 8.0 + t * 17.0)); h = np.clip(h, 40, None)
    dy = (419 - np.arange(420, dtype=np.float32))[:, None]; val = np.clip(1 - dy / h[None, :], 0, 1) ** 1.35
    arr = np.zeros((420, W, 4), np.float32); arr[..., 0] = 255; arr[..., 1] = 55 + 175 * val; arr[..., 2] = 15 + 70 * val ** 2.2; arr[..., 3] = (val ** 0.75) * 230 * a
    lay = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA").filter(ImageFilter.GaussianBlur(3))
    fr = fr.copy(); fr.paste(lay, (0, H - 420), lay); return fr
def flash(fr, t, t0, dur=0.35):
    if t < t0 or t > t0 + dur: return fr
    al = (1 - (t - t0) / dur) ** 1.5 * 0.85; ov = Image.new("RGB", (W, H), (255, 255, 255)); fr = Image.blend(fr, ov, al)
    if t - t0 < 0.14:
        d = ImageDraw.Draw(fr); d.polygon([(640, 0), (500, 520), (600, 520), (430, 1150), (720, 430), (610, 430), (760, 0)], fill=(250, 250, 160), outline=(255, 255, 255))
    return fr
def radar_card(fr, t, t0, t1, ok):
    if t < t0 or t > t1: return fr
    a = fade(t, t0, t1, 0.2, 0.25); col = (90, 230, 120, 255) if ok else (255, 190, 60, 255)
    lay = Image.new("RGBA", (880, 270), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((10, 10, 870, 260), 24, fill=(8, 12, 10, 205), outline=col, width=6)
    cx, cy, R = 135, 135, 100; d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=col, width=4); d.ellipse((cx - R // 2, cy - R // 2, cx + R // 2, cy + R // 2), outline=(col[0], col[1], col[2], 130), width=3)
    ang = (t * 3.2) % (2 * math.pi); d.line([(cx, cy), (cx + R * math.cos(ang), cy + R * math.sin(ang))], fill=col, width=5)
    d.ellipse((cx + 38, cy - 48, cx + 56, cy - 30), fill=(255, 70, 70, 255) if not ok else col)
    l1 = "GEFUNDEN" if ok else "VERMISST"; d.text((270, 52), l1, font=F(76), fill=col); d.text((270, 160), "13-JÄHRIGER PFADFINDER", font=F(34), fill=(245, 236, 214, 255))
    lay = lay.resize((int(880 * 0.66), int(270 * 0.66)), Image.LANCZOS)
    return paste_c(fr, alpha_scale(lay, a), W / 2, RADY.get(ok, 1290))
RADY = {}
def timer_card(fr, t, t0, t1):
    if t < t0 or t > t1: return fr
    a = fade(t, t0, t1); left = max(0.0, (t1 - 0.2 - t)) * 3.0; txt = "0:%02d" % int(left + 0.99)
    lay = Image.new("RGBA", (880, 270), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); col = (235, 50, 50, 255) if int(t * 4) % 2 == 0 else (255, 150, 60, 255)
    d.rounded_rectangle((10, 10, 870, 260), 24, fill=(8, 8, 8, 205), outline=col, width=6)
    b = F(36).getbbox("BIS ZUM VOLLBRAND"); d.text((440 - (b[2] + b[0]) / 2, 30), "BIS ZUM VOLLBRAND", font=F(36), fill=(245, 236, 214, 255))
    b = F(130).getbbox(txt); d.text((440 - (b[2] + b[0]) / 2, 82 - b[1] * 0.1), txt, font=F(130), fill=col, stroke_width=4, stroke_fill=(0, 0, 0, 255))
    lay = lay.resize((int(880 * 0.72), int(270 * 0.72)), Image.LANCZOS)
    return paste_c(fr, alpha_scale(lay, a), W / 2, 1290)
def elements(fr, t):
    fr = siren(fr, t, 27.6, 29.4)
    fr = flash(fr, t, 44.6); fr = flames(fr, t, 47.4, 50.2)
    fr = radar_card(fr, t, 64.0, 66.2, False)
    fr = flames(fr, t, 83.2, 86.6, 260); fr = timer_card(fr, t, 91.4, 93.6)
    return fr

# ---- photo compositing: whole photo (no face crop), blurred backdrop, light roll-in ----
def autotrim(im):
    arr = np.asarray(im).astype(np.int16); c = np.mean([arr[:6, :6].reshape(-1, 3).mean(0), arr[:6, -6:].reshape(-1, 3).mean(0), arr[-6:, :6].reshape(-1, 3).mean(0), arr[-6:, -6:].reshape(-1, 3).mean(0)], axis=0)
    m = np.abs(arr - c).max(2) > 40; rows = np.where(m.any(1))[0]; cols = np.where(m.any(0))[0]
    if len(rows) < 10 or len(cols) < 10: return im
    x0, x1, y0, y1 = cols[0] + 3, cols[-1] - 3, rows[0] + 3, rows[-1] - 3
    return im.crop((x0, y0, x1, y1)) if (x1 - x0) * (y1 - y0) < 0.97 * im.width * im.height else im
def photo_pack(path):
    im = autotrim(Image.open(path).convert("RGB")); a = im.width / im.height
    s0 = max(W / im.width, H / im.height); sm = im.resize((max(1, int(im.width * s0 / 4)), max(1, int(im.height * s0 / 4))), Image.LANCZOS)
    l = (sm.width - W // 4) // 2; tp = (sm.height - H // 4) // 2
    bg = sm.crop((l, tp, l + W // 4, tp + H // 4)).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC); bg = Image.blend(bg, Image.new("RGB", (W, H), (10, 8, 8)), 0.50)
    if 0.50 <= a <= 0.80:
        sw, sh = int(im.width * s0), int(im.height * s0); big = im.resize((sw, sh), Image.LANCZOS)
        sm_ = im if im.width <= 1600 else im.resize((1600, int(im.height * 1600 / im.width)), Image.LANCZOS); sc2 = im.width / sm_.width
        fl = faces_of(sm_)
        if fl:
            fx, fy, fw, fh = max(fl, key=lambda f: f[2] * f[3]); fx, fy, fw, fh = fx * sc2 * s0, fy * sc2 * s0, fw * sc2 * s0, fh * sc2 * s0
            x0 = int(min(max(fx + fw / 2 - W / 2, 0), sw - W)); y0 = int(min(max(fy + fh / 2 - 0.36 * H, 0), sh - H)); okf = fx - x0 > 25 and fx + fw - x0 < W - 25 and fy - y0 > 25 and fy + fh - y0 < H - 25
        else: x0, y0, okf = (sw - W) // 2, (sh - H) // 2, True
        if okf: return bg, big.crop((x0, y0, x0 + W, y0 + H))
    fs = min(W / im.width, H / im.height); return bg, im.resize((int(im.width * fs), int(im.height * fs)), Image.LANCZOS)
def photo_frame(bg, fg, k, n, side):
    z = 1.0 + 0.035 * ease(k / max(1, n - 1)); w, h = int(fg.width * z), int(fg.height * z); f2 = fg.resize((w, h), Image.BICUBIC)
    e = eout(min(1, k / 9.0)); dx = int(side * (1 - e) * W * 0.55); fr = bg.copy()
    fr.paste(f2, ((W - w) // 2 + dx, (H - h) // 2 - 20), None); return fr

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", M + "/mil_video_full.mp4"], stdin=subprocess.PIPE)
FS = W * H * 3; blk = [round(t * FPS) for t in BLK]
BOUNDS = []; _f = 0
for i_, sh_ in enumerate(SHOTS):
    _e = TOTAL if i_ == len(SHOTS) - 1 else round(sh_[0] * FPS); BOUNDS.append((_f, _e)); _f = _e
STAMP_EFF = []
for st_t, st_text, sy, sx, sa in STAMPS:
    sf = round(st_t * FPS); k_ = next(i for i, (b0, b1) in enumerate(BOUNDS) if b0 <= sf < b1)
    if BOUNDS[k_][1] - sf < 14 and k_ + 1 < len(BOUNDS): sf = BOUNDS[k_][1]; k_ += 1
    STAMP_EFF.append((sf, min(sf + 38, BOUNDS[k_][1]), st_text, sy, sx, sa))
STY = {}; ONLY = [int(v) for v in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else None
import re, json
PROBE = {}; _cb = {}
def content_box(path):
    if path in _cb: return _cb[path]
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,duration", "-of", "csv=p=0", path]).decode().strip().split(",")
    vw, vh = int(o[0]), int(o[1]); dur = float(o[2]) if o[2] not in ("N/A", "") else 5.0; PROBE[path] = (vw, vh)
    box = None
    for fr_ in (0.15, 0.4, 0.65, 0.85):
        r = subprocess.run(["ffmpeg", "-ss", f"{dur * fr_:.2f}", "-t", "1.2", "-i", path, "-vf", "cropdetect=24:2:0", "-f", "null", "-"], capture_output=True, text=True).stderr
        m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", r)
        if not m: continue
        w_, h_, x_, y_ = map(int, m[-1]); b_ = (x_, y_, x_ + w_, y_ + h_)
        box = b_ if box is None else (min(box[0], b_[0]), min(box[1], b_[1]), max(box[2], b_[2]), max(box[3], b_[3]))
    if box is None: box = (0, 0, vw, vh)
    x0, y0, x1, y1 = box; cw, ch = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
    if cw * ch >= 0.94 * vw * vh: x0, y0, cw, ch = 0, 0, vw, vh
    asp = cw / ch; mode = "cover" if asp < 0.66 else "fit"
    _cb[path] = (x0, y0, cw, ch, mode); print("box", os.path.basename(path), _cb[path], flush=True); return _cb[path]

f0 = 0; side_ctr = 1
for idx, (tend, kind, src, ss, rects) in enumerate(SHOTS):
    f1 = TOTAL if idx == len(SHOTS) - 1 else round(tend * FPS); n = f1 - f0; pr = None; last = None
    if ONLY is not None and idx not in ONLY: f0 = f1; continue
    if kind == "photo": bg, fg = photo_pack(src); side_ctr = -side_ctr; pside = side_ctr; mode = "photo"
    else:
        cx, cy, cw, ch, mode = content_box(src)
        pre = f"crop={cw}:{ch}:{cx}:{cy}," if (cw, ch) != tuple(PROBE[src]) else ""
        if mode == "cover": vf = pre + f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS}"
        else:
            vf = (pre + f"split[a][b];[a]scale=270:480,gblur=sigma=18,eq=brightness=-0.12:saturation=0.95,scale={W}:{H}:flags=bicubic[bg];"
                  f"[b]scale={W}:1700:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2-60,fps={FPS}")
        pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-i", src, "-t", f"{n / FPS + 0.2:.3f}", ("-vf" if mode == "cover" else "-filter_complex"), vf,
                               "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    block_start = f0 in blk; bi = blk.index(f0) if block_start else -1; bi_cur = max(i for i, b in enumerate(blk) if b <= f0) if f0 >= blk[0] else -1
    zout = (idx % 3 == 1)
    for k in range(n):
        if kind == "photo": im = photo_frame(bg, fg, k, n, pside)
        else:
            buf = pr.stdout.read(FS)
            if len(buf) == FS: last = buf
            elif last is None: break
            im = Image.frombuffer("RGB", (W, H), last, "raw", "RGB", 0, 1)
            p = ease(k / max(1, n - 1)); z = (1.05 - 0.05 * p) if zout else (1.0 + 0.045 * p)
            z *= (1.0 + (0.0 if block_start else 0.05) * max(0.0, 1 - k / 7.0))
            if mode == "cover" and abs(z - 1) > 0.0005:
                ww, wh = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - ww) / 2, (H - wh) / 2, (W + ww) / 2, (H + wh) / 2))
        if rects: im = patch(im, rects)
        gf = f0 + k; t = gf / FPS
        det = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR) if (block_start and k == 10) else None
        fr = im
        if block_start: fr = tag_layer(fr, k, bi, det, n - 10)
        if abs(t - 64.0) < 0.04 or abs(t - 71.5) < 0.04: RADY[abs(t - 71.5) < 0.04] = free_y(fr, 580, 180, [1290, 1100, 1450, 700])
        fr = elements(fr, t)
        shake = (0, 0)
        for si_, (sf, ef, st_text, sy, sx, sa) in enumerate(STAMP_EFF):
            if sf <= gf < ef:
                if si_ not in STY:
                    st0 = stamp_img(st_text, sa); STY[si_] = free_y(fr, st0.width, st0.height, [sy, 1130, 1000, 1260, 880, 760], sx)
                fr, sk = apply_stamp(fr, gf - sf, ef - sf, st_text, STY[si_], sx, sa)
                if sk != (0, 0): shake = sk
        if shake != (0, 0): fr = ImageChops.offset(fr, *shake)
        arr = np.asarray(fr, dtype=np.float32).copy(); arr = grade(arr); arr += RNG.normal(0, 1.3, (H, W, 1)).astype(np.float32); arr = dust(arr)
        if idx in GLITCH and k < 4 and not block_start: arr = glitch(arr, [22, 12, 5, 2][k]); al = [0.22, 0.10, 0.03, 0][k]; arr = arr * (1 - al) + 255 * al
        elif block_start and k < 3 and idx > 0: al = [0.55, 0.30, 0.12][k]; arr = arr * (1 - al) + 255 * al
        ff.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())
    if pr: pr.stdout.close(); pr.wait()
    print(idx, f0, f1, flush=True); f0 = f1
ff.stdin.close(); ff.wait()
clk = "".join(f"[2:a]adelay={int(t*1000)}|{int(t*1000)},aformat=channel_layouts=stereo[c{i}];" for i, t in enumerate(BLK[:])) if False else ""
parts = f"[2:a]asplit={len(BLK)}" + "".join(f"[s{i}]" for i in range(len(BLK))) + ";" + "".join(f"[s{i}]adelay={int(t*1000)}|{int(t*1000)},aformat=channel_layouts=stereo[c{i}];" for i, t in enumerate(BLK))
fc = (f"[0:v]ass={M}/subs_rescue.ass:fontsdir=/usr/share/fonts/opentype/inter[v];[1:a]atrim=0:{TEND},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo[a0];" + parts +
      "[a0]" + "".join(f"[c{i}]" for i in range(len(BLK))) + f"amix=inputs={len(BLK)+1}:normalize=0:duration=first,alimiter=limit=0.97[a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", M + "/mil_video_full.mp4", "-i", M + "/Звук/65656.wav", "-i", SP + "/click.wav", "-filter_complex", fc,
                "-map", "[v]", "-map", "[a]", "-t", str(TEND), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", OUT], check=True)
print("done", OUT)
