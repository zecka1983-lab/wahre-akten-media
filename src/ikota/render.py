import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool
sys.path.insert(0, "/tmp/work/make")

W, H = 1080, 1920
OW, OH = 720, 1280
FPS = 24
T = json.load(open("/tmp/work/timeline.json"))
TL = T["timeline"]
TOTAL = T["total"]
ENV = np.load("/tmp/work/env.npy")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(s): return ImageFont.truetype(FB, s)
F = {s: font(s) for s in (38, 46, 54, 64, 80, 110, 150, 200)}

INK = (43, 38, 58)
SKIN = (242, 194, 155)
HAIR = (74, 52, 38)
SWEATER = (63, 166, 106)
BLOB = (76, 201, 192)
BLOB_L = (170, 240, 232)

# moments of hiccup ("ИК!") in seconds
HIC = [TL[0]["start"] + 0.15, TL[1]["end"] - 0.45, TL[11]["start"] + 0.12, TL[25]["start"] + 0.1,
       TL[7]["end"] + 7.2, TL[9]["start"] + 1.6]

def lerp(a, b, t): return a + (b - a) * max(0, min(1, t))
def ease(t):
    t = max(0, min(1, t)); return t * t * (3 - 2 * t)

def cur_line(t):
    for L in TL:
        if L["start"] - 0.05 <= t <= L["end"] + 0.1: return L
    return None

def env_at(f, sp, line):
    if line is None or line["sp"] != sp: return 0.0
    v = np.mean(ENV[max(0, f - 1):f + 2])
    return float(min(1, v * 1.3))

def hiccup_amt(t):
    # 0..1 decaying pulse after each hiccup time
    best = 0
    for h in HIC:
        d = t - h
        if 0 <= d < 0.6: best = max(best, 1 - d / 0.6)
    return best

# ------------------------------------------------------------------ primitives
def ell(d, cx, cy, rx, ry, fill, outline=INK, w=7):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill, outline=outline, width=w)

def rrect(d, x0, y0, x1, y1, r, fill, outline=INK, w=7):
    d.rounded_rectangle([x0, y0, x1, y1], r, fill=fill, outline=outline, width=w)

def text_c(d, x, y, s, fnt, fill=(255, 255, 255), stroke=INK, sw=8):
    d.text((x, y), s, font=fnt, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke)

def burst(d, cx, cy, r1, r2, n, rot, fill, outline=INK):
    pts = []
    for k in range(n * 2):
        a = rot + k * math.pi / n
        r = r1 if k % 2 == 0 else r2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline, width=7)

def eye(d, cx, cy, r, look, blink, pr=0.45):
    if blink:
        d.line([cx - r, cy, cx + r, cy], fill=INK, width=8); return
    ell(d, cx, cy, r, r * 1.1, (255, 255, 255), w=6)
    px = cx + look[0] * r * 0.35
    py = cy + look[1] * r * 0.35
    ell(d, px, py, r * pr, r * pr * 1.05, INK, outline=INK, w=2)
    ell(d, px - r * 0.12, py - r * 0.15, r * 0.14, r * 0.14, (255, 255, 255), outline=(255, 255, 255), w=1)

# ------------------------------------------------------------------ characters
def draw_guy(d, cx, cy, s, t, mouth, hic, mood="norm", look=(1, 0)):
    """cx,cy = center of head. s = scale."""
    bob = math.sin(t * 3.1) * 6 * s - hic * 40 * s
    cy = cy + bob
    # body
    ell(d, cx, cy + 330 * s, 190 * s, 210 * s, SWEATER, w=int(7 * s))
    rrect(d, cx - 70 * s, cy + 90 * s, cx + 70 * s, cy + 190 * s, 30 * s, SKIN, w=int(7 * s))
    # arms
    ell(d, cx - 185 * s, cy + 360 * s, 55 * s, 120 * s, SWEATER, w=int(7 * s))
    ell(d, cx + 185 * s, cy + 360 * s, 55 * s, 120 * s, SWEATER, w=int(7 * s))
    # legs
    rrect(d, cx - 130 * s, cy + 500 * s, cx - 20 * s, cy + 700 * s, 30 * s, (60, 66, 100), w=int(7 * s))
    rrect(d, cx + 20 * s, cy + 500 * s, cx + 130 * s, cy + 700 * s, 30 * s, (60, 66, 100), w=int(7 * s))
    # head
    ell(d, cx, cy, 160 * s, 170 * s, SKIN, w=int(8 * s))
    # hair
    d.chord([cx - 165 * s, cy - 185 * s, cx + 165 * s, cy + 40 * s], 180, 360, fill=HAIR, outline=INK, width=int(7 * s))
    for k in (-1, 0, 1):
        d.polygon([(cx + k * 70 * s - 40 * s, cy - 150 * s), (cx + k * 70 * s, cy - 215 * s), (cx + k * 70 * s + 40 * s, cy - 150 * s)], fill=HAIR)
    # ears
    ell(d, cx - 160 * s, cy + 10 * s, 28 * s, 40 * s, SKIN, w=int(6 * s))
    ell(d, cx + 160 * s, cy + 10 * s, 28 * s, 40 * s, SKIN, w=int(6 * s))
    # eyes + glasses
    blink = (int(t * 24) % 96) in (0, 1, 2)
    ex = 62 * s
    for sx in (-1, 1):
        eye(d, cx + sx * ex, cy - 10 * s, 36 * s, look, blink and hic == 0, pr=0.5 if mood != "shock" else 0.3)
        d.ellipse([cx + sx * ex - 58 * s, cy - 68 * s, cx + sx * ex + 58 * s, cy + 48 * s], outline=(30, 30, 40), width=int(8 * s))
    d.line([cx - ex + 58 * s, cy - 10 * s, cx + ex - 58 * s, cy - 10 * s], fill=(30, 30, 40), width=int(8 * s))
    # brows
    tilt = -14 if mood == "annoyed" else (16 if mood == "shock" else 0)
    for sx in (-1, 1):
        d.line([cx + sx * ex - 40 * s, cy - 85 * s - sx * tilt * s * -0.5, cx + sx * ex + 40 * s, cy - 85 * s + sx * tilt * s * -0.5 - 6 * s], fill=INK, width=int(10 * s))
    # nose
    ell(d, cx, cy + 40 * s, 24 * s, 20 * s, (232, 170, 130), w=int(5 * s))
    # mouth
    mo = mouth + (0.6 if mood == "shock" else 0)
    mh = 8 * s + 62 * s * min(1, mo)
    my = cy + 100 * s
    if hic > 0.2:
        ell(d, cx, my + 10 * s, 36 * s, 46 * s, (140, 40, 50), w=int(7 * s))
    else:
        ell(d, cx, my, 54 * s, mh, (140, 40, 50), w=int(7 * s))
        if mo > 0.35:
            d.chord([cx - 40 * s, my - mh + 6 * s, cx + 40 * s, my - mh + 50 * s], 0, 180, fill=(255, 255, 255))

def draw_blob(d, cx, cy, s, t, mouth, hic, mood="norm", look=(-1, 0)):
    """cx,cy = center of body."""
    sq = hic  # squash/stretch
    sy = 1 + 0.22 * math.sin(hic * math.pi) * (1 if hic > 0.5 else -0.6)
    sx = 1 / sy
    bob = math.sin(t * 2.6 + 1) * 8 * s
    cy = cy + bob - hic * 50 * s
    rx, ry = 190 * s * sx, 210 * s * sy
    # feet
    ell(d, cx - 80 * s, cy + ry - 5 * s, 55 * s, 28 * s, BLOB, w=int(7 * s))
    ell(d, cx + 80 * s, cy + ry - 5 * s, 55 * s, 28 * s, BLOB, w=int(7 * s))
    # arms
    ell(d, cx - rx - 10 * s, cy + 40 * s, 42 * s, 62 * s, BLOB, w=int(7 * s))
    ell(d, cx + rx + 10 * s, cy + 40 * s, 42 * s, 62 * s, BLOB, w=int(7 * s))
    ell(d, cx, cy, rx, ry, BLOB, w=int(8 * s))
    ell(d, cx, cy + 50 * s, rx * 0.7, ry * 0.6, BLOB_L, outline=BLOB_L, w=1)
    # shine
    d.arc([cx - rx * 0.7, cy - ry * 0.75, cx - rx * 0.1, cy - ry * 0.15], 200, 260, fill=(255, 255, 255), width=int(10 * s))
    # eyes
    blink = (int(t * 24 + 40) % 110) in (0, 1, 2)
    for sx_ in (-1, 1):
        eye(d, cx + sx_ * 70 * s, cy - 60 * s, 46 * s, look, blink, pr=0.5)
    # cheeks
    for sx_ in (-1, 1):
        ell(d, cx + sx_ * 115 * s, cy + 5 * s, 26 * s, 16 * s, (255, 150, 170), outline=(255, 150, 170), w=1)
    # mouth
    mh = 8 * s + 52 * s * min(1, mouth + (0.7 if hic > 0.3 else 0))
    ell(d, cx, cy + 40 * s, 44 * s, mh, (150, 40, 80), w=int(6 * s))
    if mouth > 0.4 or hic > 0.3:
        ell(d, cx, cy + 40 * s + mh * 0.55, 26 * s, mh * 0.4, (255, 120, 140), outline=(255, 120, 140), w=1)

def popup_ik(d, cx, cy, t, size=1.0):
    h = hiccup_amt(t)
    if h <= 0: return
    age = 1 - h
    sc = (0.4 + 1.0 * ease(age * 4)) * size
    burst(d, cx, cy, 190 * sc, 120 * sc, 9, t * 2, (255, 222, 70))
    text_c(d, cx, cy, "ИК!", F[110] if sc > 0.8 else F[80], (255, 255, 255))

# ------------------------------------------------------------------ backgrounds
def bg_room(img, d, t):
    for y in range(0, 1300, 20):
        c = int(lerp(255, 240, y / 1300)), int(lerp(214, 170, y / 1300)), int(lerp(150, 110, y / 1300))
        d.rectangle([0, y, W, y + 20], fill=c)
    d.rectangle([0, 1300, W, H], fill=(120, 84, 66))
    d.rectangle([0, 1290, W, 1310], fill=(90, 60, 48))
    # window
    rrect(d, 70, 300, 410, 700, 24, (160, 215, 255), w=9)
    d.line([240, 300, 240, 700], fill=INK, width=8); d.line([70, 500, 410, 500], fill=INK, width=8)
    ell(d, 330, 400, 36, 36, (255, 240, 150), outline=(255, 240, 150), w=1)
    # clock
    ell(d, 880, 420, 80, 80, (255, 255, 255), w=8)
    ang = -math.pi / 2 + 2 * math.pi * 8.25 / 12
    d.line([880, 420, 880 + 40 * math.cos(ang), 420 + 40 * math.sin(ang)], fill=INK, width=8)
    ang2 = -math.pi / 2 + 2 * math.pi * 0.25
    d.line([880, 420, 880 + 58 * math.cos(ang2), 420 + 58 * math.sin(ang2)], fill=INK, width=6)
    # shelf with plant
    rrect(d, 600, 640, 1020, 668, 10, (150, 100, 70), w=6)
    rrect(d, 880, 560, 960, 640, 12, (200, 110, 90), w=6)
    for k, a in enumerate((-30, 0, 30)):
        d.line([920, 560, 920 + 60 * math.sin(math.radians(a)), 470], fill=(50, 150, 80), width=14)

def bg_plain(img, d, color_top, color_bot):
    for y in range(0, H, 20):
        k = y / H
        c = tuple(int(lerp(color_top[i], color_bot[i], k)) for i in range(3))
        d.rectangle([0, y, W, y + 20], fill=c)

# ------------------------------------------------------------------ scenes
def scene_chat(img, d, t, f, L, line_idx):
    bg_room(img, d, t)
    g_open = env_at(f, "G", L)
    i_open = env_at(f, "I", L)
    hic = hiccup_amt(t)
    close = (line_idx == 0)
    if close:
        z = lerp(1.7, 1.45, (t - TL[0]["start"]) / 2.2)
        draw_guy(d, 540, 830, z, t, g_open, hic, "annoyed", (0, 0))
        popup_ik(d, 800, 520, t, 1.1)
        return
    mood_g = "shock" if line_idx in (22, 24) else ("annoyed" if line_idx in (2, 4) else "norm")
    draw_guy(d, 290, 880, 1.0, t, g_open, hic if line_idx in (2,) else 0, mood_g, (1, 0))
    draw_blob(d, 780, 1000, 1.05, t, i_open, hic, "norm", (-1, 0))
    popup_ik(d, 700, 560, t)

def scene_end(img, d, t, f, L, line_idx):
    scene_chat(img, d, t, f, L, line_idx)
    # part 2 teaser card on the last line
    if t > TL[25]["start"] + 0.5:
        a = ease((t - TL[25]["start"] - 0.5) / 0.5)
        y = 1160 + (1 - a) * 400
        rrect(d, 120, y - 130, 960, y + 130, 40, (255, 222, 70), w=9)
        text_c(d, 540, y - 45, "ЧАСТЬ 2", F[110], (43, 38, 58), (255, 222, 70), 0)
        text_c(d, 540, y + 62, "задержка дыхания: работает?", F[38], (43, 38, 58), (255, 222, 70), 0)

def scene_diaph(img, d, t, f, L, line_idx):
    bg_plain(img, d, (214, 232, 255), (236, 244, 255))
    # phase: 0 breathing (line7) / 1 irritation + contraction (line8) / 2 hic (line9)
    u = (t - L["start"]) / max(0.1, L["end"] - L["start"])
    breath = math.sin(t * 2.2)
    contract = 0.0; glottis = 0.0; irritation = 0.0
    if line_idx == 7:
        pass
    elif line_idx == 8:
        irritation = ease(u * 4) * (1 - ease((u - 0.35) * 6))
        contract = ease((u - 0.35) * 8)
        glottis = ease((u - 0.75) * 8)
    else:
        contract = 1 - ease(u * 3) * 0.2
        glottis = 1
    # torso outline
    rrect(d, 230, 320, 850, 1180, 160, (255, 226, 205), w=9)
    # trachea
    rrect(d, 505, 330, 575, 640, 18, (200, 230, 250), w=6)
    # glottis (two flaps)
    gy = 430
    gap = 26 * (1 - glottis) + 2
    d.polygon([(505, gy - 20), (540 - gap, gy), (505, gy + 20)], fill=(220, 90, 110), outline=INK)
    d.polygon([(575, gy - 20), (540 + gap, gy), (575, gy + 20)], fill=(220, 90, 110), outline=INK)
    # lungs
    ly = 760 + 14 * breath * (1 - contract)
    sh = 1 + 0.06 * breath * (1 - contract)
    for sx in (-1, 1):
        ell(d, 540 + sx * 150, ly, 120 * sh, 230 * sh, (255, 150, 160), w=8)
        d.line([540, 640, 540 + sx * 130, 690], fill=INK, width=8)
    # diaphragm dome
    top = 960 + 90 * contract * 0.9 - 30 * breath * (1 - contract)
    shake = 8 * irritation * math.sin(t * 60)
    pts = []
    for k in range(0, 101):
        x = 270 + 540 * k / 100
        yy = top + shake + 130 * (((x - 540) / 270) ** 2) - 130 * 0
        pts.append((x, yy - 60 * (1 - ((x - 540) / 270) ** 2)))
    d.line(pts, fill=(235, 120, 40), width=26, joint="curve")
    d.line(pts, fill=(255, 170, 80), width=10, joint="curve")
    # irritation sparks
    if irritation > 0.1:
        for k in range(5):
            bx = 340 + k * 100; by = top + 70
            burst(d, bx, by, 26, 12, 5, t * 8 + k, (255, 222, 70))
    # air arrow
    if contract > 0.3 and glottis < 0.9:
        ay = 520 + 160 * ((t * 3) % 1)
        d.polygon([(540, ay + 70), (500, ay), (580, ay)], fill=(90, 160, 255), outline=INK)
    # labels
    def label(x0, y0, x1, y1, s):
        d.line([x0, y0, x1, y1], fill=INK, width=5)
        ell(d, x0, y0, 9, 9, INK, w=1)
        text_c(d, x1, y1 - 34, s, F[46], (255, 255, 255))
    label(540 - 150, 720, 190, 560, "Лёгкие") if False else None
    text_c(d, 175, 560, "Лёгкие", F[46], (255, 255, 255)); d.line([262, 575, 420, 700], fill=INK, width=5)
    text_c(d, 880, 1085, "Диафрагма", F[46], (255, 255, 255)); d.line([800, 1060, 700, top + 40], fill=INK, width=5)
    text_c(d, 880, 430, "Голосовая\nщель" if False else "Щель", F[46], (255, 255, 255)); d.line([800, 435, 600, 432], fill=INK, width=5)
    # step banner
    steps = {7: "1. Диафрагма: вдох-выдох", 8: "2. Раздражение → сжатие", 9: "3. Щель захлопнулась: ИК!"}
    rrect(d, 90, 200, 990, 300, 40, (255, 255, 255), w=8)
    text_c(d, 540, 250, steps[line_idx], F[46], INK, INK, 0)
    if line_idx == 9: popup_ik(d, 820, 640, t, 0.9)
    draw_blob_mini(d, t, f, L)

def draw_blob_mini(d, t, f, L):
    draw_blob(d, 900, 1450, 0.42, t, env_at(f, "I", L), hiccup_amt(t), "norm", (-1, 0))

def card_banner(d, n, title):
    rrect(d, 90, 200, 990, 330, 40, (255, 255, 255), w=8)
    text_c(d, 540, 235, f"ПРИЧИНА №{n}", F[46], (235, 90, 70), (255, 255, 255), 0)
    text_c(d, 540, 295, title, F[64], INK, INK, 0)

def scene_cause(img, d, t, f, L, line_idx):
    n = {13: 1, 14: 2, 15: 3, 16: 4}[line_idx]
    u = (t - L["start"]) / max(0.1, L["end"] - L["start"])
    if n == 1:
        bg_plain(img, d, (255, 238, 200), (255, 210, 160)); card_banner(d, 1, "Еда на скорости")
        sh = math.sin(t * 14) * 6
        # burger
        d.chord([300, 760 + sh, 780, 1000 + sh], 180, 360, fill=(235, 165, 80), outline=INK, width=8)
        rrect(d, 290, 1000 + sh, 790, 1050 + sh, 20, (110, 200, 90), w=8)
        rrect(d, 300, 1050 + sh, 780, 1130 + sh, 30, (140, 80, 60), w=8)
        rrect(d, 290, 1130 + sh, 790, 1200 + sh, 30, (235, 165, 80), w=8)
        for k in range(3):
            d.line([180, 880 + k * 70, 250, 880 + k * 70], fill=INK, width=8)
            d.line([830, 880 + k * 70, 900, 880 + k * 70], fill=INK, width=8)
        # air bubbles swallowed
        for k in range(5):
            yy = 700 - ((t * 120 + k * 60) % 300)
            ell(d, 440 + k * 55, yy + 100, 14, 14, (255, 255, 255), w=4)
        text_c(d, 540, 1330, "+ проглоченный воздух", F[54], (255, 255, 255))
    elif n == 2:
        bg_plain(img, d, (255, 220, 220), (255, 190, 170)); card_banner(d, 2, "Газировка")
        rrect(d, 400, 700, 680, 1280, 70, (120, 60, 40), w=8)
        rrect(d, 480, 560, 600, 740, 20, (120, 60, 40), w=8)
        rrect(d, 470, 540, 610, 585, 14, (230, 60, 60), w=8)
        rrect(d, 420, 900, 660, 1000, 20, (255, 255, 255), w=6)
        text_c(d, 540, 950, "COLA", F[54], (230, 60, 60), (255, 255, 255), 0)
        for k in range(9):
            yy = 1250 - ((t * 140 + k * 71) % 520)
            ell(d, 440 + (k * 37) % 200, yy, 12 + k % 3 * 4, 12 + k % 3 * 4, (255, 220, 190), outline=(255, 255, 255), w=3)
        text_c(d, 540, 1360, "пузырьки давят на диафрагму", F[46], (255, 255, 255))
    elif n == 3:
        bg_plain(img, d, (225, 240, 255), (255, 225, 200)); card_banner(d, 3, "Резкий жар и холод")
        # cup
        rrect(d, 190, 900, 470, 1180, 40, (255, 255, 255), w=8)
        ell(d, 500, 1020, 50, 60, (255, 255, 255), w=8)
        rrect(d, 205, 915, 455, 960, 20, (170, 100, 60), outline=(170, 100, 60), w=1)
        for k in range(3):
            pts = [(260 + k * 70 + 14 * math.sin(t * 4 + yy / 30 + k), 860 - yy) for yy in range(0, 160, 10)]
            d.line(pts, fill=(235, 90, 70), width=10)
        text_c(d, 330, 1260, "ГОРЯЧО", F[54], (235, 90, 70))
        # ice
        rot = math.sin(t * 2) * 6
        rrect(d, 650, 930 + rot, 900, 1180 + rot, 30, (190, 235, 255), w=8)
        d.line([690, 970 + rot, 740, 1000 + rot], fill=(255, 255, 255), width=10)
        text_c(d, 775, 1260, "ЛЁД", F[54], (60, 140, 220))
        text_c(d, 540, 1040, "⇄" if False else "VS", F[80], (255, 255, 255))
    else:
        bg_plain(img, d, (255, 245, 190), (255, 215, 150)); card_banner(d, 4, "Стресс и смех до слёз")
        cx, cy = 540, 880
        ell(d, cx, cy, 230, 230, (255, 214, 80), w=9)
        sh = math.sin(t * 20) * 6
        for sx in (-1, 1):
            d.arc([cx + sx * 90 - 45, cy - 80 + sh, cx + sx * 90 + 45, cy - 10 + sh], 200, 340, fill=INK, width=12)
            ell(d, cx + sx * 150, cy + 40 + (t * 90 % 100), 14, 22, (110, 190, 255), w=3)
        d.chord([cx - 120, cy + 10 + sh, cx + 120, cy + 170 + sh], 0, 180, fill=(140, 40, 50), outline=INK, width=8)
        for k, (bx, by) in enumerate(((220, 640), (860, 700), (240, 1120))):
            d.polygon([(bx, by - 70), (bx + 40, by - 10), (bx + 10, by - 10), (bx + 50, by + 70), (bx - 30, by), (bx, by)], fill=(255, 222, 70), outline=INK)
        text_c(d, 540, 1260, "эмоции сбивают дыхание", F[54], (255, 255, 255))
    draw_blob_mini(d, t, f, L)

def scene_time(img, d, t, f, L, line_idx):
    bg_plain(img, d, (226, 244, 232), (240, 250, 244))
    rrect(d, 90, 200, 990, 330, 40, (255, 255, 255), w=8)
    text_c(d, 540, 265, "Сколько длится икота?", F[64], INK, INK, 0)
    u = (t - TL[20]["start"]) / (TL[21]["end"] - TL[20]["start"])
    segs = [("пара минут", (110, 200, 120), 0.0, 0.34), ("до часа", (255, 205, 80), 0.34, 0.68), ("> 48 часов", (235, 80, 80), 0.68, 1.0)]
    x0, x1, y0, y1 = 120, 960, 700, 820
    rrect(d, x0 - 6, y0 - 6, x1 + 6, y1 + 6, 30, (255, 255, 255), w=8)
    for name, col, a, b in segs:
        p = ease((u - a * 0.9) / 0.3)
        xa = lerp(x0, x1, a); xb = lerp(x0, x1, b)
        if p > 0:
            d.rectangle([xa + 4, y0 + 4, max(xa + 4, xa + (xb - xa) * p - 4), y1 - 4], fill=col)
        text_c(d, (xa + xb) / 2, y1 + 70, name, F[46], (255, 255, 255))
    if u > 0.85:
        pul = 1 + 0.08 * math.sin(t * 10)
        cx, cy, r = 540, 1210, 130 * pul
        ell(d, cx, cy, r, r, (255, 255, 255), w=9)
        d.rectangle([cx - r * 0.18, cy - r * 0.6, cx + r * 0.18, cy + r * 0.6], fill=(235, 60, 60))
        d.rectangle([cx - r * 0.6, cy - r * 0.18, cx + r * 0.6, cy + r * 0.18], fill=(235, 60, 60))
        text_c(d, 540, 1410, "это повод к врачу", F[54], (255, 255, 255))
    draw_blob_mini(d, t, f, L)

SCENES = dict(hook=scene_chat, chat=scene_chat, diaph=scene_diaph, time=scene_time, end=scene_end)

# ------------------------------------------------------------------ subtitles
def chunks(text, maxc=22):
    words = text.split(); lines = []; cur = ""
    for w in words:
        if len(cur) + len(w) + 1 <= maxc or not cur: cur = (cur + " " + w).strip()
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    out = []
    for k in range(0, len(lines), 2): out.append(lines[k:k + 2])
    return out

CH = {L["i"]: chunks(L["text"]) for L in TL}

def draw_sub(d, t, L):
    if L is None or t > L["end"] + 0.05: return
    cs = CH[L["i"]]
    weights = [sum(len(x) for x in c) for c in cs]
    u = (t - L["start"]) / max(0.1, L["end"] - L["start"])
    acc = 0; tot = sum(weights); pick = cs[-1]
    for c, w in zip(cs, weights):
        acc += w / tot
        if u <= acc: pick = c; break
    col = (255, 255, 255) if L["sp"] == "G" else (255, 238, 120)
    n = len(pick)
    ytop = 1560
    bh = 90 * n + 40
    rrect(d, 80, ytop, 1000, ytop + bh, 36, (20, 18, 32), outline=(20, 18, 32), w=1)
    for k, line in enumerate(pick):
        text_c(d, 540, ytop + 20 + 45 + k * 90, line, F[64], col, INK, 4)

def draw_title(d):
    rrect(d, 200, 70, 880, 170, 50, (20, 18, 32), outline=(255, 222, 70), w=6)
    text_c(d, 540, 120, "ИКОТА · ЧАСТЬ 1", F[54], (255, 255, 255), (20, 18, 32), 0)

# ------------------------------------------------------------------ frame
def render(f):
    t = f / FPS
    L = cur_line(t)
    img = Image.new("RGB", (W, H), (255, 214, 160))
    d = ImageDraw.Draw(img)
    if L is None:
        L2 = TL[0] if t < TL[0]["start"] else TL[-1]
        fn = scene_chat if t < TL[0]["start"] else scene_end
        fn(img, d, t, f, None, 0 if t < TL[0]["start"] else 25)
    else:
        SCENES.get(L["scene"], scene_cause if L["scene"].startswith("cause") else scene_chat)(img, d, t, f, L, L["i"])
    draw_title(d)
    draw_sub(d, t, L)
    return img.resize((OW, OH), Image.LANCZOS).tobytes()

if __name__ == "__main__":
    if sys.argv[1] == "test":
        for fr in [int(x) for x in sys.argv[2:]]:
            Image.frombytes("RGB", (OW, OH), render(fr)).save(f"/tmp/work/t_{fr}.png")
        sys.exit()
    nf = int(TOTAL * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                           "-i", "/tmp/work/master.wav", "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", sys.argv[1]], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for k, b in enumerate(p.imap(render, range(nf), chunksize=8)):
            ff.stdin.write(b)
            if k % 200 == 0: print(k, "/", nf, flush=True)
    ff.stdin.close(); ff.wait(); print("done")
