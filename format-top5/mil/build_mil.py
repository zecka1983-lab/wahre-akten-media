import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
SP = "/tmp/claude-0/s/159616377518/scratchpad"; M = SP + "/mil"
W, H, FPS = 1080, 1920, 30
TEND = float(os.environ.get("TEND", "20.0")); TOTAL = round(TEND * FPS)
OUT = os.environ.get("OUT", M + "/mil_test.mp4")
V = lambda a, b: f"{M}/Видео/{a}/{b}.mp4"
PH = lambda a, b: f"{M}/Видео/{a}/{b}"
JD = "Michael Jordan"; JP = "Майкл Джордан Фото"
HOOK_END = 5.15
# (end, kind, src, start, extra)   kind: hook | cover | fit | photo
SHOTS = [
 (HOOK_END, "hook",  M + "/Видео/Хук/HOOK.mp4", 0.0),
 (7.6,  "photo", PH(JD, JP + "/imgi_243_michael-jordan-basketball-star.jpg"), 0),
 (10.0, "cover", V(JD, "DgJI6C8JSOO_0"), 1.0),
 (12.5, "fit",   V(JD, "CFSew7bgK64_0"), 14.0),
 (15.6, "cover", V(JD, "DgJI6C8JSOO_0"), 10.0),
 (17.6, "photo", PH(JD, JP + "/imgi_221_michael-jordan-45.jpg"), 0),
 (20.0, "photo", PH(JD, JP + "/imgi_246_1200px-Michael_Jordan.jpg"), 0),
]
BLK = [HOOK_END]; TAGS = [("MICHAEL JORDAN", "BASKETBALL-LEGENDE")]
STAMPS = [(11.64, "ABGELEHNT"), (16.1, "PRINZIPIEN")]
GLITCH = {3, 5}
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
yn = cv2.FaceDetectorYN_create(SP + "/sr/yunet.onnx", "", (320, 320), 0.8, 0.3, 5000)
RNG = np.random.default_rng(11)
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2)
VIG = (1.0 - 0.34 * np.clip(_r - 0.30, 0, None) ** 1.6).astype(np.float32)
def ease(x): return x * x * (3 - 2 * x)
def eout(x): return 1 - (1 - x) ** 3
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

# ---- stamps (white box, black outline, tilt) ----
_sc = {}
def stamp_img(text):
    if text in _sc: return _sc[text]
    f = ImageFont.truetype(FONT, 118); bb = f.getbbox(text); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = 26; w, h = tw + 2 * pad + 30, th + 2 * pad + 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((2, 2, w - 3, h - 3), outline=(0, 0, 0, 255), width=16); d.rectangle((7, 7, w - 8, h - 8), outline=(255, 255, 255, 255), width=6)
    d.rectangle((18, 18, w - 19, h - 19), outline=(0, 0, 0, 255), width=8); d.rectangle((21, 21, w - 22, h - 22), outline=(255, 255, 255, 255), width=3)
    d.text((w // 2 - tw // 2 - bb[0], h // 2 - th // 2 - bb[1]), text, font=f, fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0, 255))
    im = im.rotate(-5, expand=True, resample=Image.BICUBIC)
    if im.width > 760: im = im.resize((760, int(im.height * 760 / im.width)), Image.LANCZOS)
    _sc[text] = im; return im
def apply_stamp(fr, ks, text):
    if ks < 0 or ks > 52: return fr, (0, 0)
    st = stamp_img(text)
    if ks < 5: sc = 1.5 - 0.5 * eout(ks / 5.0); al = min(1.0, (ks + 1) / 3.0)
    else: sc = 1.0; al = 1.0 if ks < 42 else max(0.0, 1.0 - (ks - 42) / 10.0)
    w, h = int(st.width * sc), int(st.height * sc); s2 = st.resize((w, h), Image.BICUBIC)
    if al < 1.0: s2.putalpha(s2.split()[3].point(lambda v: int(v * al)))
    fr = fr.copy(); fr.paste(s2, (W // 2 - w // 2, 1130 - h // 2), s2)
    return fr, ((int(RNG.integers(-16, 17)), int(RNG.integers(-12, 13))) if ks < 7 else (0, 0))

# ---- name tag ----
BROWN = (95, 45, 25); _tag = {}
def tag_img(lbl):
    if lbl in _tag: return _tag[lbl]
    l1, l2 = lbl; f = ImageFont.truetype(FONT, 46); f2 = ImageFont.truetype(FONT, 30)
    b1 = f.getbbox(l1); b2 = f2.getbbox(l2); tw = max(b1[2] - b1[0], b2[2] - b2[0]); h1 = b1[3] - b1[1]; h2 = b2[3] - b2[1]
    w, h = tw + 150, h1 + h2 + 80; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 22), (110, 22), (130, 0), (w - 6, 0), (w - 6, h), (0, h)], fill=(236, 214, 150, 245)); d.rectangle((0, 22, w - 6, h), fill=(236, 214, 150, 245))
    d.rectangle((16, 36, 26, h - 14), fill=BROWN + (255,)); d.text((52, 38 - b1[1]), l1, font=f, fill=(40, 20, 15, 255)); d.text((52, 38 + h1 + 14 - b2[1]), l2, font=f2, fill=(120, 40, 30, 255))
    _tag[lbl] = im; return im
TAGY = {}

# ---- MONEY theme ----
def make_coin(d):
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.ellipse((1, 1, d - 2, d - 2), fill=(255, 200, 61, 255), outline=(120, 80, 10, 255), width=max(2, d // 14))
    g.ellipse((d * .16, d * .16, d * .84, d * .84), outline=(200, 140, 20, 255), width=max(2, d // 20))
    f = ImageFont.truetype(FONT, int(d * .56)); bb = f.getbbox("$"); g.text((d / 2 - (bb[2] + bb[0]) / 2, d / 2 - (bb[3] + bb[1]) / 2), "$", font=f, fill=(150, 95, 10, 255)); return im
def make_bill(w):
    h = int(w * .5); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.rounded_rectangle((0, 0, w - 1, h - 1), 6, fill=(118, 170, 112, 255), outline=(32, 76, 40, 255), width=max(3, w // 30))
    g.rounded_rectangle((w * .06, h * .12, w * .94, h * .88), 4, outline=(60, 112, 66, 255), width=max(2, w // 50))
    g.ellipse((w * .34, h * .16, w * .66, h * .84), fill=(150, 196, 142, 255), outline=(60, 112, 66, 255), width=max(2, w // 50))
    f = ImageFont.truetype(FONT, int(h * .5)); bb = f.getbbox("$"); g.text((w / 2 - (bb[2] + bb[0]) / 2, h / 2 - (bb[3] + bb[1]) / 2), "$", font=f, fill=(34, 80, 42, 255)); return im
SPR = []
for i in range(11):
    base = make_coin(64 + (i * 13) % 40) if i % 2 == 0 else make_bill(130 + (i * 17) % 50)
    side = -1 if i % 2 == 0 else 1
    SPR.append(dict(im=base, x=(70 + (i * 61) % 150) if side < 0 else (W - 70 - (i * 59) % 150), ph=i * 0.9, sp=210 + (i * 37) % 130, rot=40 + (i * 23) % 90, off=(i * 211) % 2000))
def money_layer(fr, t, t0, t1):
    if t < t0 or t > t1: return fr
    al = min(1.0, (t - t0) / 0.4, (t1 - t) / 0.5)
    fr = fr.copy()
    for s in SPR:
        y = H + 140 - ((t - t0) * s["sp"] + s["off"]) % (H + 280)
        x = s["x"] + 34 * math.sin(t * 1.6 + s["ph"])
        im = s["im"].rotate((t * s["rot"] + s["ph"] * 50) % 360, expand=True, resample=Image.BICUBIC)
        a = im.split()[3].point(lambda v: int(v * al * 0.92)); im = im.copy(); im.putalpha(a)
        fr.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)
    return fr
_cf = {}
def counter(fr, t, t0, t1, tcut):
    if t < t0 or t > t1: return fr
    a = min(1.0, (t - t0) / 0.25, (t1 - t) / 0.2); p = ease(min(1, (t - t0) / max(0.01, (tcut - 1.0 - t0)))) if t < tcut else 1
    val = int(999999 * p); s = f"{val:,}".replace(",", ".") + " $"
    lay = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((120, 60, W - 120, 270), 26, fill=(10, 10, 10, 190), outline=(255, 200, 61, 255), width=5)
    f1 = ImageFont.truetype(FONT, 34); f2 = ImageFont.truetype(FONT, 100)
    t1s = "ANGEBOT PRO JAHR · DOSENBOHNEN"; b = f1.getbbox(t1s); d.text((W / 2 - (b[2] + b[0]) / 2, 82), t1s, font=f1, fill=(245, 236, 214, 255))
    b = f2.getbbox(s); d.text((W / 2 - (b[2] + b[0]) / 2, 128 - b[1] * 0.2), s, font=f2, fill=(255, 200, 61, 255), stroke_width=4, stroke_fill=(0, 0, 0, 255))
    lay.putalpha(lay.split()[3].point(lambda v: int(v * a)))
    fr = fr.copy(); fr.paste(lay, (0, 1190 - 165), lay); return fr

def draw_overlays(fr, k, gf, bi, block_start, det):
    d = ImageDraw.Draw(fr, "RGBA"); tk = k - 10
    if block_start and 0 <= tk < 85:
        tg = tag_img(TAGS[bi]); sl = eout(min(1, tk / 8.0)) if tk < 70 else 1 - ease((tk - 70) / 15.0)
        ox = int(-tg.width + (tg.width + 40) * sl)
        if tk == 0:
            yn.setInputSize((det.shape[1], det.shape[0])); _, dd = yn.detect(det)
            fl = [] if dd is None else [tuple(float(v) for v in x[:4]) for x in dd]; ys = 250
            for cand in (250, 150, 900, 1000):
                if all(not (fx - 60 < tg.width + 40 and fx + fw + 60 > 0 and fy - 60 < cand + tg.height and fy + fh + 60 > cand) for (fx, fy, fw, fh) in fl): ys = cand; break
            TAGY[bi] = ys
        fr.paste(tg, (ox, TAGY.get(bi, 250)), tg)
    if (gf // 15) % 2 == 0: d.ellipse((58, 118, 84, 144), fill=(235, 30, 30, 255))
    sec = gf / FPS; d.text((98, 112), "REC %02d:%02d" % (sec // 60, sec % 60), font=ImageFont.truetype(FONT, 34), fill=(255, 255, 255, 220))
    return fr

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", M + "/mil_video.mp4"], stdin=subprocess.PIPE)
FS = W * H * 3; blk = [round(t * FPS) for t in BLK]

def cover_arr(im):  # PIL -> cover W,H*1.0 with slight margin for zoom
    s = max(W / im.width, H / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    l = (im.width - W) // 2; t = (im.height - H) // 2; return im.crop((l, t, l + W, t + H))

f0 = 0
for idx, (tend, kind, src, ss) in enumerate(SHOTS):
    f1 = TOTAL if idx == len(SHOTS) - 1 else round(tend * FPS); n = f1 - f0
    pr = None
    if kind == "photo":
        base = cover_arr(Image.open(src).convert("RGB"))
    else:
        if kind == "hook": vf = f"crop=608:1080:658:0,scale={W}:{H}:flags=lanczos,fps={FPS}"
        elif kind == "cover": vf = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS}"
        else:
            vf = (f"split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=14,eq=brightness=-0.22:saturation=0.8,scale={W}:{H}:flags=bicubic[bg];"
                  f"[b]scale={W}:{W}:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2-130,fps={FPS}")
        pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-i", src, "-t", f"{n / FPS + 0.2:.3f}",
                               ("-vf" if kind != "fit" else "-filter_complex"), vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    block_start = f0 in blk; bi = 0; last = None
    for k in range(n):
        if kind == "photo": im = base.copy()
        else:
            buf = pr.stdout.read(FS)
            if len(buf) == FS: last = buf
            elif last is None: break
            im = Image.frombuffer("RGB", (W, H), last, "raw", "RGB", 0, 1)
        p = ease(k / max(1, n - 1)); z = (1.0 + (0.07 if kind == "photo" else 0.04) * p) * (1.0 + (0.0 if block_start else 0.05) * max(0.0, 1 - k / 7.0))
        if z > 1.0005 and kind != "fit":
            ww, wh = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - ww) / 2, (H - wh) / 2, (W + ww) / 2, (H + wh) / 2))
        det = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR) if (block_start and k == 10) else None
        gf = f0 + k; t = gf / FPS
        fr = draw_overlays(im.copy(), k, gf, bi, block_start and idx == 1 or (block_start), det)
        fr = money_layer(fr, t, 6.5, 11.9)
        fr = counter(fr, t, 6.9, 11.74, 11.64)
        shake = (0, 0)
        for st_t, st_text in STAMPS:
            fr, sk = apply_stamp(fr, gf - round(st_t * FPS), st_text)
            if sk != (0, 0): shake = sk
        if shake != (0, 0): fr = ImageChops.offset(fr, *shake)
        arr = np.asarray(fr, dtype=np.float32).copy(); arr = grade(arr)
        arr += RNG.normal(0, 1.3, (H, W, 1)).astype(np.float32); arr = dust(arr)
        if idx in GLITCH and k < 4:
            arr = glitch(arr, [22, 12, 5, 2][k]); al = [0.22, 0.10, 0.03, 0][k]; arr = arr * (1 - al) + 255 * al
        elif block_start and k < 3:
            al = [0.55, 0.30, 0.12][k]; arr = arr * (1 - al) + 255 * al
        ff.stdin.write(np.clip(arr, 0, 255).astype(np.uint8).tobytes())
    if pr: pr.stdout.close(); pr.wait()
    print(idx, f0, f1, flush=True); f0 = f1
ff.stdin.close(); ff.wait()
# mux: video + voice + click at block start + subtitles
fc = (f"[0:v]ass={M}/subs_mil.ass:fontsdir=/usr/share/fonts/opentype/inter[v];"
      f"[1:a]atrim=0:{TEND},asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo[a0];[2:a]adelay={int(BLK[0]*1000)}|{int(BLK[0]*1000)},aformat=channel_layouts=stereo[c];[a0][c]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", M + "/mil_video.mp4", "-i", M + "/звук/565656.wav", "-i", SP + "/click.wav", "-filter_complex", fc,
                "-map", "[v]", "-map", "[a]", "-t", str(TEND), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", OUT], check=True)
print("done", OUT)
