import os, sys, math, glob, subprocess, numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
SP = "/tmp/claude-0/s/159616377518/scratchpad"; M = SP + "/mil"
W, H, FPS = 1080, 1920, 30
TEND = float(os.environ.get("TEND", "89.473")); TOTAL = round(TEND * FPS)
OUT = os.environ.get("OUT", M + "/mil_full.mp4")
def V(a, b): return f"{M}/Видео/{a}/{b}.mp4"
def PH(d, pre): return glob.glob(f"{M}/Видео/{d}/*/{pre}*")[0]
J, S, Z, A, C = "Michael Jordan", "Шакил онил", "ZZ TOP", "Амитабх Баччан", "Джордж клуни"
BLK = [5.15, 19.86, 38.76, 56.10, 73.26]
TAGS = [("MICHAEL JORDAN", "BASKETBALL-LEGENDE"), ("SHAQUILLE O'NEAL", "NBA-LEGENDE"), ("ZZ TOP", "ROCK-BAND AUS TEXAS"), ("AMITABH BACHCHAN", "BOLLYWOOD-STAR"), ("GEORGE CLOONEY", "SCHAUSPIELER")]
# (end, kind, src, start, patch rects [(x0,y0,x1,y1)])
SHOTS = [
 (5.15, "hook", M + "/Видео/Хук/HOOK.mp4", 0.0, []),
 # Jordan
 (7.35, "photo", PH(J, "imgi_243"), 0, []), (10.0, "cover", V(J, "DgJI6C8JSOO_0"), 1.0, []), (12.5, "fit", V(J, "CFSew7bgK64_0"), 14.0, []),
 (15.5, "cover", V(J, "DgJI6C8JSOO_0"), 10.0, []), (17.3, "photo", PH(J, "imgi_221"), 0, []), (19.86, "photo", PH(J, "imgi_246"), 0, []),
 # Shaq
 (22.2, "photo", PH(S, "imgi_186"), 0, []), (24.9, "cover", V(S, "DG3sFvxOQQC_0"), 39.0, []), (27.5, "cover", V(S, "DG3sFvxOQQC_0"), 48.0, []),
 (30.1, "cover", V(S, "DeLCp-ku4QM_0"), 4.0, []), (32.5, "cover", V(S, "DeEjU8QxjcB_0"), 1.0, []), (34.8, "photo", PH(S, "imgi_226"), 0, []),
 (37.0, "cover", V(S, "DeLCp-ku4QM_0"), 30.0, []), (38.76, "photo", PH(S, "imgi_199"), 0, []),
 # ZZ Top
 (41.2, "cover", V(Z, "DXasHTZkVbK_0"), 3.0, []), (43.8, "cover", V(Z, "DacboJ4NiY7_0"), 2.0, []), (46.0, "photo", PH(Z, "imgi_191"), 0, []),
 (49.4, "cover", V(Z, "C1uq1mDRDvc_0"), 9.5, [(10, 30, 240, 135)]), (51.9, "cover", V(Z, "Dfx_QB0trcp_0"), 2.0, []), (54.2, "photo", PH(Z, "imgi_214"), 0, []),
 (56.1, "cover", V(Z, "DacboJ4NiY7_0"), 14.0, []),
 # Bachchan
 (58.4, "photo", PH(A, "imgi_189"), 0, []), (61.0, "cover", V(A, "DDMq_xiTwvg_0"), 0.5, []), (63.6, "cover", V(A, "DdiEw3fIC2f_0"), 1.0, []),
 (66.2, "cover", V(A, "DaaXo6gMUC-_0"), 3.0, [(280, 1625, 820, 1705)]), (68.7, "cover", V(A, "DMs9yCUtkmw_0"), 1.0, []), (70.8, "photo", PH(A, "imgi_216"), 0, [(240, 1675, 800, 1750)]),
 (73.26, "cover", V(A, "Dfh6jUDi0WU_0"), 9.0, []),
 # Clooney
 (75.6, "photo", PH(C, "imgi_212"), 0, []), (78.3, "cover", V(C, "Dcy98n3tc4Z_0"), 3.0, []), (80.9, "cover", V(C, "DQLRbgxEZuU_0"), 0.3, []),
 (83.4, "cover", V(C, "DeSSjHdh-Uf_0"), 5.0, []), (86.0, "cover", V(C, "DXgsHyJCutJ_0"), 2.0, []), (TEND, "photo", PH(C, "imgi_221"), 0, []),
]
# (time, text, y, x offset, angle)
STAMPS = [(11.64, "NEIN DANKE", 1130, 0, -5), (16.1, "PRINZIPIEN", 1100, 60, 3),
          (32.9, "KEIN DEAL", 1150, -50, -4), (36.3, "BEZAHLBAR", 1100, 40, 4),
          (46.9, "BART AB?", 1140, 0, -6), (49.65, "NEIN", 1100, 70, 5), (53.2, "MARKENZEICHEN", 1130, -40, -3),
          (66.0, "SEIN GESICHT", 1110, 30, 4), (71.0, "UNGESUND", 1130, -40, -4),
          (82.7, "ABGESAGT", 1120, 20, -5), (86.7, "MENSCHENRECHTE", 1100, -30, 3)]
GLITCH = {3, 8, 12, 17, 21, 25, 30, 33}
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
    for (x0, y0, x1, y1) in rects:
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
def apply_stamp(fr, ks, text, y, xo, ang):
    if ks < 0 or ks > 52: return fr, (0, 0)
    st = stamp_img(text, ang)
    if ks < 5: sc = 1.5 - 0.5 * eout(ks / 5.0); al = min(1.0, (ks + 1) / 3.0)
    else: sc = 1.0; al = 1.0 if ks < 42 else max(0.0, 1.0 - (ks - 42) / 10.0)
    w, h = int(st.width * sc), int(st.height * sc); s2 = st.resize((w, h), Image.BICUBIC)
    if al < 1.0: s2.putalpha(s2.split()[3].point(lambda v: int(v * al)))
    fr = fr.copy(); fr.paste(s2, (W // 2 + xo - w // 2, y - h // 2), s2)
    return fr, ((int(RNG.integers(-14, 15)), int(RNG.integers(-10, 11))) if ks < 7 else (0, 0))
# ---- tag ----
BROWN = (95, 45, 25); _tag = {}; TAGY = {}
def tag_img(lbl):
    if lbl in _tag: return _tag[lbl]
    l1, l2 = lbl; f = F(46); f2 = F(30); b1 = f.getbbox(l1); b2 = f2.getbbox(l2); tw = max(b1[2] - b1[0], b2[2] - b2[0]); h1 = b1[3] - b1[1]; h2 = b2[3] - b2[1]
    w, h = tw + 150, h1 + h2 + 80; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 22), (110, 22), (130, 0), (w - 6, 0), (w - 6, h), (0, h)], fill=(236, 214, 150, 245)); d.rectangle((0, 22, w - 6, h), fill=(236, 214, 150, 245))
    d.rectangle((16, 36, 26, h - 14), fill=BROWN + (255,)); d.text((52, 38 - b1[1]), l1, font=f, fill=(40, 20, 15, 255)); d.text((52, 38 + h1 + 14 - b2[1]), l2, font=f2, fill=(120, 40, 30, 255))
    _tag[lbl] = im; return im
def tag_layer(fr, k, bi, det):
    tk = k - 10
    if 0 <= tk < 85:
        tg = tag_img(TAGS[bi]); sl = eout(min(1, tk / 8.0)) if tk < 70 else 1 - ease((tk - 70) / 15.0); ox = int(-tg.width + (tg.width + 40) * sl)
        if tk == 0:
            yn.setInputSize((det.shape[1], det.shape[0])); _, dd = yn.detect(det)
            fl = [] if dd is None else [tuple(float(v) for v in x[:4]) for x in dd]; ys = 250
            for cand in (250, 150, 900, 1000):
                if all(not (fx - 60 < tg.width + 40 and fx + fw + 60 > 0 and fy - 60 < cand + tg.height and fy + fh + 60 > cand) for (fx, fy, fw, fh) in fl): ys = cand; break
            TAGY[bi] = ys
        fr = fr.copy(); fr.paste(tg, (ox, TAGY.get(bi, 250)), tg)
    return fr

# ---- MONEY theme elements ----
def make_coin(d):
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.ellipse((1, 1, d - 2, d - 2), fill=(255, 200, 61, 255), outline=(120, 80, 10, 255), width=max(2, d // 14)); g.ellipse((d * .16, d * .16, d * .84, d * .84), outline=(200, 140, 20, 255), width=max(2, d // 20))
    f = F(int(d * .56)); bb = f.getbbox("$"); g.text((d / 2 - (bb[2] + bb[0]) / 2, d / 2 - (bb[3] + bb[1]) / 2), "$", font=f, fill=(150, 95, 10, 255)); return im
def make_bill(w):
    h = int(w * .5); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle((0, 0, w - 1, h - 1), 6, fill=(118, 170, 112, 255), outline=(32, 76, 40, 255), width=max(3, w // 30)); g.rounded_rectangle((w * .06, h * .12, w * .94, h * .88), 4, outline=(60, 112, 66, 255), width=max(2, w // 50))
    g.ellipse((w * .34, h * .16, w * .66, h * .84), fill=(150, 196, 142, 255), outline=(60, 112, 66, 255), width=max(2, w // 50))
    f = F(int(h * .5)); bb = f.getbbox("$"); g.text((w / 2 - (bb[2] + bb[0]) / 2, h / 2 - (bb[3] + bb[1]) / 2), "$", font=f, fill=(34, 80, 42, 255)); return im
SPR = []
for i in range(11):
    base = make_coin(64 + (i * 13) % 40) if i % 2 == 0 else make_bill(130 + (i * 17) % 50); side = -1 if i % 2 == 0 else 1
    SPR.append(dict(im=base, x=(70 + (i * 61) % 150) if side < 0 else (W - 70 - (i * 59) % 150), ph=i * 0.9, sp=210 + (i * 37) % 130, rot=40 + (i * 23) % 90, off=(i * 211) % 2000))
def rain(fr, t, t0, t1, down=False):
    if t < t0 or t > t1: return fr
    al = min(1.0, (t - t0) / 0.4, (t1 - t) / 0.5); fr = fr.copy()
    for s in SPR:
        run = ((t - t0) * s["sp"] + s["off"]) % (H + 280)
        y = (-140 + run) if down else (H + 140 - run); x = s["x"] + 34 * math.sin(t * 1.6 + s["ph"])
        im = s["im"].rotate((t * s["rot"] + s["ph"] * 50) % 360, expand=True, resample=Image.BICUBIC); im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * al * 0.92)))
        fr.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)
    return fr
def counter(fr, t, t0, t1, tcut):
    if t < t0 or t > t1: return fr
    a = min(1.0, (t - t0) / 0.25, (t1 - t) / 0.2); p = ease(min(1, (t - t0) / max(0.01, (tcut - 1.0 - t0)))) if t < tcut else 1
    s = f"{int(999999 * p):,}".replace(",", ".") + " $"
    lay = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.rounded_rectangle((120, 60, W - 120, 270), 26, fill=(10, 10, 10, 190), outline=(255, 200, 61, 255), width=5)
    t1s = "ANGEBOT PRO JAHR · DOSENBOHNEN"; b = F(34).getbbox(t1s); d.text((W / 2 - (b[2] + b[0]) / 2, 82), t1s, font=F(34), fill=(245, 236, 214, 255))
    b = F(100).getbbox(s); d.text((W / 2 - (b[2] + b[0]) / 2, 128 - b[1] * 0.2), s, font=F(100), fill=(255, 200, 61, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255))
    lay.putalpha(lay.split()[3].point(lambda v: int(v * a))); fr = fr.copy(); fr.paste(lay, (0, 1190 - 165), lay); return fr
def card(fr, t, t0, t1, img, cy, side, rot0):
    """slide-in card with settle; side=-1 from left, 1 from right"""
    if t < t0 or t > t1: return fr
    a = min(1.0, (t - t0) / 0.2, (t1 - t) / 0.25); e = eout(min(1, (t - t0) / 0.45))
    ang = rot0 + (1 - e) * 7 * side + 1.2 * math.sin(t * 2.2)
    im = img.rotate(ang, expand=True, resample=Image.BICUBIC); im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    x = int(W / 2 + side * (1 - e) * 900 - im.width / 2); fr = fr.copy(); fr.paste(im, (x, int(cy - im.height / 2)), im); return fr
def pricetag_img(label, price):
    im = Image.new("RGBA", (640, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(60, 50), (580, 50), (620, 165), (580, 280), (60, 280), (20, 165)], fill=(245, 236, 214, 255), outline=(0, 0, 0, 255)); d.line([(60, 50), (580, 50), (620, 165), (580, 280), (60, 280), (20, 165), (60, 50)], fill=(0, 0, 0, 255), width=8)
    d.ellipse((50, 145, 90, 185), fill=(0, 0, 0, 0), outline=(0, 0, 0, 255), width=7); d.line([(70, 145), (70, 10), (300, 0)], fill=(60, 40, 30, 255), width=6)
    b = F(34).getbbox(label); d.text((340 - (b[2] + b[0]) / 2, 82), label, font=F(34), fill=(150, 30, 30, 255)); b = F(88).getbbox(price); d.text((340 - (b[2] + b[0]) / 2, 140 - b[1] * 0.1), price, font=F(88), fill=(20, 20, 20, 255))
    return im
def contract_img(l1, l2):
    im = Image.new("RGBA", (700, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rectangle((20, 20, 680, 310), fill=(244, 240, 228, 255), outline=(0, 0, 0, 255), width=7)
    for yy in (230, 262, 285): d.line([(60, yy), (640, yy)], fill=(180, 170, 150, 255), width=3)
    b = F(34).getbbox(l1); d.text((350 - (b[2] + b[0]) / 2, 46), l1, font=F(34), fill=(30, 30, 30, 255)); b = F(100).getbbox(l2); d.text((350 - (b[2] + b[0]) / 2, 100 - b[1] * 0.1), l2, font=F(100), fill=(20, 20, 20, 255))
    d.line([(420, 255), (470, 232), (500, 258), (540, 226), (590, 250)], fill=(20, 40, 160, 255), width=5); return im
def ticket_img(l1, l2):
    im = Image.new("RGBA", (760, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 20, 750, 280), 18, fill=(250, 248, 240, 255), outline=(0, 0, 0, 255), width=7)
    d.line([(560, 24), (560, 276)], fill=(0, 0, 0, 255), width=4)
    for k_ in range(20): d.rectangle((590 + (k_ * 7) % 140, 70 + (k_ % 3) * 2, 592 + (k_ * 7) % 140 + (2 if k_ % 2 else 4), 230), fill=(0, 0, 0, 255))
    d.rectangle((10, 20, 750, 80), fill=(20, 60, 120, 255)); b = F(34).getbbox(l1); d.text((40, 36), l1, font=F(34), fill=(255, 255, 255, 255))
    b = F(78).getbbox(l2); d.text((40, 120), l2, font=F(78), fill=(20, 20, 20, 255)); d.text((40, 225), "1 DREHTAG", font=F(30), fill=(120, 40, 30, 255)); return im
def banner_img(t1, t2):
    im = Image.new("RGBA", (860, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 20, 850, 220), 24, fill=(10, 10, 10, 195), outline=(118, 190, 112, 255), width=6)
    b = F(34).getbbox(t1); d.text((430 - (b[2] + b[0]) / 2, 44), t1, font=F(34), fill=(245, 236, 214, 255)); b = F(92).getbbox(t2); d.text((430 - (b[2] + b[0]) / 2, 94 - b[1] * 0.1), t2, font=F(92), fill=(118, 210, 120, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255)); return im
PT = pricetag_img("REEBOK-VERTRAG", "40.000.000 $"); CT = contract_img("WERBEVERTRAG · GILLETTE", "1.000.000 $"); TK = ticket_img("FLUGGESELLSCHAFT", "35.000.000 $"); BN = banner_img("HONORAR", "ZURÜCKGEZAHLT")
def elements(fr, t):
    fr = rain(fr, t, 6.5, 11.9); fr = counter(fr, t, 6.9, 11.58, 11.5)
    fr = card(fr, t, 22.1, 27.0, PT, 1130, -1, -3)
    fr = card(fr, t, 40.5, 44.6, CT, 1130, 1, 3)
    fr = rain(fr, t, 58.6, 64.4, down=True); fr = card(fr, t, 59.2, 64.2, BN, 1150, -1, -2)
    fr = card(fr, t, 75.5, 81.0, TK, 1130, 1, 2)
    return fr

# ---- photo compositing: whole photo (no face crop), blurred backdrop, light roll-in ----
def photo_pack(path):
    im = Image.open(path).convert("RGB"); s = max(W / im.width, H / im.height)
    sm = im.resize((max(1, int(im.width * s / 4)), max(1, int(im.height * s / 4))), Image.LANCZOS); l = (sm.width - W // 4) // 2; tp = (sm.height - H // 4) // 2
    bg = sm.crop((l, tp, l + W // 4, tp + H // 4)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC); bg = Image.blend(bg, Image.new("RGB", (W, H), (10, 8, 8)), 0.45)
    fs = min(W / im.width, H / im.height); fg = im.resize((int(im.width * fs), int(im.height * fs)), Image.LANCZOS); return bg, fg
def photo_frame(bg, fg, k, n, side):
    z = 1.0 + 0.035 * ease(k / max(1, n - 1)); w, h = int(fg.width * z), int(fg.height * z); f2 = fg.resize((w, h), Image.BICUBIC)
    e = eout(min(1, k / 9.0)); dx = int(side * (1 - e) * W * 0.55); fr = bg.copy()
    fr.paste(f2, ((W - w) // 2 + dx, (H - h) // 2 - 20), None); return fr

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", M + "/mil_video_full.mp4"], stdin=subprocess.PIPE)
FS = W * H * 3; blk = [round(t * FPS) for t in BLK]; ONLY = [int(v) for v in os.environ["ONLY"].split(",")] if os.environ.get("ONLY") else None
f0 = 0; side_ctr = 1
for idx, (tend, kind, src, ss, rects) in enumerate(SHOTS):
    f1 = TOTAL if idx == len(SHOTS) - 1 else round(tend * FPS); n = f1 - f0; pr = None; last = None
    if ONLY is not None and idx not in ONLY: f0 = f1; continue
    if kind == "photo": bg, fg = photo_pack(src); side_ctr = -side_ctr; pside = side_ctr
    else:
        if kind == "hook": vf = f"crop=608:1080:658:0,scale={W}:{H}:flags=lanczos,fps={FPS}"
        elif kind == "cover": vf = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS}"
        else: vf = (f"split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=14,eq=brightness=-0.22:saturation=0.8,scale={W}:{H}:flags=bicubic[bg];"
                    f"[b]scale={W}:{W}:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2-130,fps={FPS}")
        pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-i", src, "-t", f"{n / FPS + 0.2:.3f}", ("-vf" if kind != "fit" else "-filter_complex"), vf,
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
            if kind != "fit" and abs(z - 1) > 0.0005:
                ww, wh = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - ww) / 2, (H - wh) / 2, (W + ww) / 2, (H + wh) / 2))
        if rects: im = patch(im, rects)
        gf = f0 + k; t = gf / FPS
        det = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR) if (block_start and k == 10) else None
        fr = im
        if bi_cur >= 0 and (block_start or f0 - blk[bi_cur] < 100): fr = tag_layer(fr, gf - blk[bi_cur], bi_cur, det if det is not None else np.zeros((10, 10, 3), np.uint8)) if (gf - blk[bi_cur]) != 10 or det is not None else fr
        fr = elements(fr, t)
        shake = (0, 0)
        for st_t, st_text, sy, sx, sa in STAMPS:
            fr, sk = apply_stamp(fr, gf - round(st_t * FPS), st_text, sy, sx, sa)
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
fc = (f"[0:v]ass={M}/subs_mil.ass:fontsdir=/usr/share/fonts/opentype/inter[v];[1:a]atrim=0:{TEND},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo[a0];" + parts +
      "[a0]" + "".join(f"[c{i}]" for i in range(len(BLK))) + f"amix=inputs={len(BLK)+1}:normalize=0:duration=first,alimiter=limit=0.97[a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", M + "/mil_video_full.mp4", "-i", M + "/звук/565656.wav", "-i", SP + "/click.wav", "-filter_complex", fc,
                "-map", "[v]", "-map", "[a]", "-t", str(TEND), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", OUT], check=True)
print("done", OUT)
