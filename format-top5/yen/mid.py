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
