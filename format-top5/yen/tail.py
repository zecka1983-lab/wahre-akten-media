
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
