import sys, math, json, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
from multiprocessing import Pool

W, H = 1080, 1920
OW, OH = 720, 1280
FPS = 24
D = "/tmp/work/de"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = {s: ImageFont.truetype(FB, s) for s in (34, 38, 46, 56, 64, 90, 130, 180)}
INK = (30, 26, 44)

# speaker, German, Russian
S = [
("R", "Stopp! Was machst du da?!", "Стоп! Что ты делаешь?!"),
("J", "Ich… werfe nur die Bananenschale weg?", "Я… просто выбрасываю банановую кожуру?"),
("R", "In den GELBEN Sack?! Das ist ein Verbrechen! Ich rufe die Polizei!", "В ЖЁЛТЫЙ мешок?! Это преступление! Вызываю полицию!"),
("J", "Du bist eine Tonne! Du hast kein Telefon!", "Ты бак! У тебя нет телефона!"),
("R", "Ich hab Empfang. Der Deckel ist meine Antenne.", "У меня связь. Крышка — моя антенна."),
("J", "Hahaha! Okay, okay. Wohin dann damit?", "Ха-ха-ха! Ладно. Так куда её?"),
("R", "Bio. Braune Tonne. Die Tonne, die zuletzt vor drei Wochen gut gerochen hat.", "Био. Коричневый бак. Тот, что последний раз хорошо пах три недели назад."),
("J", "Und die Joghurtbecher?", "А стаканчики от йогурта?"),
("R", "Gelb. Aber erst ausspülen!", "Жёлтый. Но сначала сполосни!"),
("J", "Ausspülen?! Das ist Müll!", "Споласкивать?! Это же мусор!"),
("R", "Sauberer Müll. Müll mit Manieren.", "Чистый мусор. Мусор с манерами."),
("J", "Hahaha! Müll mit Manieren! Und das Pfand?", "Ха-ха! Мусор с манерами! А залоговые бутылки?"),
("R", "Pfand? Hast du Pfand gesagt? Pfand ist heilig. Pfand ist Familie.", "Залог? Ты сказал «Pfand»? Залог священен. Залог — это семья."),
("J", "Ich hab fünf Flaschen.", "У меня пять бутылок."),
("R", "Fünf?! Das sind 1,25 Euro! Du bist reich! Ich rufe meine Anwältin.", "Пять?! Это 1,25 евро! Ты богач! Зову свою адвокатшу."),
("J", "Du hast eine Anwältin?", "У тебя есть адвокатша?"),
("R", "Die Papiertonne. Sehr, sehr streng.", "Бумажный бак. Очень, очень строгая."),
("N", "Herr Müller! Ihre Tonne steht seit elf Minuten auf dem Gehweg!", "Господин Мюллер! Ваш бак стоит на тротуаре одиннадцать минут!"),
("R", "Siehst du? Jetzt hast du die Nachbarin geweckt. Sie hat Ferngläser.", "Видишь? Ты разбудил соседку. У неё бинокли."),
("J", "Sie hat WAS?", "У неё ЧТО?"),
("R", "Sie zählt deine Mülltage. Seit 2011.", "Она считает твои дни вывоза мусора. С 2011 года."),
("J", "Hahaha! Okay, das ist gruselig.", "Ха-ха! Ладно, это жутковато."),
("R", "Gruselig? Warte, bis du den Sperrmüll siehst.", "Жутковато? Подожди, пока увидишь крупногабаритный мусор."),
("J", "Was ist Sperrmüll?", "А что это?"),
("R", "Das erkläre ich in Teil zwei. Abonnieren. Ich weiß, wo du wohnst.", "Объясню во второй части. Подписывайся. Я знаю, где ты живёшь."),
]
LAUGH = {5, 11, 21}                 # 0-based line indexes where Jonas laughs first part
PUNCH = {2, 14, 20, 24}             # punch-in zoom
# prop visibility (0-based inclusive line ranges)
PROPS = {"banana": (1, 2), "gelber_sack": (2, 4), "braune_tonne": (6, 6), "yogurt": (7, 10),
         "bottles": (11, 14), "papiertonne": (15, 16), "sperrmuell": (22, 24)}
NACHB = (17, 20)

# ------------------------------------------------------------- timeline
LEAD, GAP, OUTRO = 0.5, 0.28, 3.0
TL = []; t = LEAD
for i, (sp, de, ru) in enumerate(S):
    dur = min(6.2, max(1.5, 0.45 + len(de) * 0.068))
    TL.append(dict(i=i, sp=sp, de=de, ru=ru, start=t, end=t + dur)); t += dur + GAP
TOTAL = t - GAP + OUTRO
NF = int(TOTAL * FPS)

def cur_line(tt):
    for L in TL:
        if L["start"] - 0.02 <= tt <= L["end"] + 0.08: return L
    return None

def ease(x):
    x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def pop(x):  # overshoot
    x = max(0, min(1, x)); return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2 if x < 1 else 1

# camera arrays (pre-smoothed, deterministic)
PAN = np.zeros(NF); ZOOM = np.ones(NF); FOCY = np.zeros(NF)
def _prep():
    pan = 420.0; z = 1.0
    for f in range(NF):
        tt = f / FPS; L = cur_line(tt)
        tgt = 420
        zt = 1.0
        if L:
            tgt = {"J": 260, "R": 580, "N": 540}[L["sp"]]
            if L["i"] in PUNCH:
                u = (tt - L["start"]) / max(0.1, L["end"] - L["start"])
                zt = 1.0 + 0.10 * math.sin(math.pi * min(1, u * 1.6)) if u < 0.65 else 1.0
        if tt < TL[0]["end"]:
            zt = 1.0 + 0.35 * (1 - ease((tt - 0.0) / (TL[0]["end"])))
            tgt = 600
        pan += (tgt - pan) * 0.07; z += (zt - z) * 0.2
        PAN[f] = pan; ZOOM[f] = z
_prep()

# ------------------------------------------------------------- assets
def load(n): return Image.open(f"{D}/cut/{n}.png").convert("RGBA")
RUED = load("ruediger"); JON = load("jonas")
PR = {k: load(k) for k in ("banana", "gelber_sack", "braune_tonne", "yogurt", "bottles", "papiertonne", "sperrmuell")}
BG = Image.open(f"{D}/props/bg_yard.jpg").convert("RGB").resize((1920, 1920), Image.LANCZOS)
NB = Image.open(f"{D}/props/nachbarin.jpg").convert("RGB")

# ------------------------------------------------------------- mouth
def mouth_patch(im, cx, cy, w, h, fill=(70, 12, 22)):
    """draw open mouth with tongue and outline on a copy of im"""
    im = im.copy()
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    d.ellipse(box, fill=fill + (255,))
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).ellipse(box, fill=255)
    tl = Image.new("RGBA", im.size, (0, 0, 0, 0)); td = ImageDraw.Draw(tl)
    td.ellipse([cx - w * 0.3, cy + h * 0.05, cx + w * 0.3, cy + h * 0.62], fill=(235, 95, 110, 255))
    tl.putalpha(ImageChops.multiply(tl.getchannel("A"), mask))
    layer.alpha_composite(tl)
    d2 = ImageDraw.Draw(layer); d2.ellipse(box, outline=(20, 14, 24, 255), width=max(4, int(w * 0.04)))
    im.alpha_composite(layer)
    return im

def mouth_amount(tt, L, who):
    """0..1 openness driven by word rhythm"""
    if L is None or L["sp"] != who: return 0.0
    if tt < L["start"] or tt > L["end"]: return 0.0
    words = L["de"].split(); n = sum(len(w) + 1 for w in words)
    u = (tt - L["start"]) / max(0.1, L["end"] - L["start"]); acc = 0
    for w in words:
        a = acc / n; b = (acc + len(w) + 1) / n; acc += len(w) + 1
        if a <= u < b:
            f = (u - a) / (b - a)
            amp = 0.55 + 0.45 * abs(math.sin(hash(w) % 7 + 1))
            return amp * (math.sin(math.pi * min(1, f * 1.15)) ** 0.6)
    return 0.0

def is_laughing(tt, L):
    if L is None or L["i"] not in LAUGH or L["sp"] != "J": return False
    u = (tt - L["start"]) / max(0.1, L["end"] - L["start"])
    return u < 0.42

def char_img(who, m, laugh, ph):
    if who == "R":
        if m > 0.12: return mouth_patch(RUED, 390, 590, 250, 40 + 130 * m)
        return RUED
    if laugh: return mouth_patch(JON, 361, 545, 118, 60 + 40 * (0.5 + 0.5 * math.sin(ph * 14)))
    if m > 0.12: return mouth_patch(JON, 361, 538, 100, 22 + 70 * m)
    return JON

def paste_char(canvas, im, cx, bottom, height, rot=0.0, sx=1.0, sy=1.0):
    s = height / im.height
    w, h = max(2, int(im.width * s * sx)), max(2, int(height * sy))
    r = im.resize((w, h), Image.BICUBIC)
    if abs(rot) > 0.05: r = r.rotate(rot, expand=True, resample=Image.BICUBIC, center=(w / 2, h))
    canvas.alpha_composite(r, (int(cx - r.width / 2), int(bottom - r.height)))

def paste_prop(canvas, im, cx, cy, height, rot=0.0, alpha=1.0):
    s = height / im.height
    r = im.resize((max(2, int(im.width * s)), max(2, int(height))), Image.BICUBIC)
    if abs(rot) > 0.05: r = r.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1: r.putalpha(r.getchannel("A").point(lambda v: int(v * alpha)))
    canvas.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))

def burst(d, cx, cy, r1, r2, n, rot, fill, outline=INK):
    pts = []
    for k in range(n * 2):
        a = rot + k * math.pi / n; r = r1 if k % 2 == 0 else r2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline, width=8)

def tc(d, x, y, s, fnt, fill=(255, 255, 255), stroke=INK, sw=8):
    d.text((x, y), s, font=fnt, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke)

# ------------------------------------------------------------- subtitles
def wrap(text, maxc):
    words = text.split(); lines = []; cur = ""
    for w in words:
        if len(cur) + len(w) + 1 <= maxc or not cur: cur = (cur + " " + w).strip()
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def draw_sub(d, tt, L):
    if L is None or tt > L["end"] + 0.05: return
    de = wrap(L["de"], 24)
    chunks = [de[k:k + 2] for k in range(0, len(de), 2)]
    wts = [sum(len(x) for x in c) for c in chunks]; tot = sum(wts)
    u = (tt - L["start"]) / max(0.1, L["end"] - L["start"]); acc = 0; pick = chunks[-1]
    for c, w in zip(chunks, wts):
        acc += w / tot
        if u <= acc: pick = c; break
    ru = wrap(L["ru"], 40)
    col = {"R": (255, 226, 90), "J": (255, 255, 255), "N": (255, 170, 110)}[L["sp"]]
    h = 76 * len(pick) + 46 * len(ru) + 44
    bottom = 1840; top = bottom - h
    d.rounded_rectangle([60, top, 1020, bottom], 40, fill=(18, 16, 30, 225))
    y = top + 22 + 38
    for line in pick:
        tc(d, 540, y, line, F[64], col, INK, 5); y += 76
    y += 8
    for line in ru:
        tc(d, 540, y, line, F[34], (190, 200, 225), (18, 16, 30), 3); y += 46

def draw_title(d):
    d.rounded_rectangle([170, 60, 910, 160], 50, fill=(18, 16, 30, 235), outline=(255, 226, 90), width=6)
    tc(d, 540, 110, "MÜLLPOLIZEI · TEIL 1", F[56], (255, 255, 255), (18, 16, 30), 0)

# ------------------------------------------------------------- frame
def render(f):
    tt = f / FPS
    L = cur_line(tt)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    # background pan
    px = int(PAN[f]); px = max(0, min(1920 - W, px - 0))
    bgc = BG.crop((px, 0, px + W, 1920)).convert("RGBA")
    canvas.alpha_composite(bgc)
    # spooky tint late
    if L and L["i"] >= 21 or tt > TL[21]["start"]:
        k = min(1, (tt - TL[21]["start"]) / 4.0)
        ov = Image.new("RGBA", (W, H), (20, 10, 50, int(110 * k))); canvas.alpha_composite(ov)
    # idx helpers
    li = L["i"] if L else (0 if tt < TL[0]["start"] else len(S))
    # props
    d0 = ImageDraw.Draw(canvas)
    def vis(name):
        a, b = PROPS[name]
        if li < a or li > b: return 0.0
        ts = TL[a]["start"]; te = TL[b]["end"]
        return pop((tt - ts) / 0.35) * (1 - ease((tt - (te - 0.2)) / 0.3))
    ph = tt
    # Sperrmuell (background creepy) behind characters
    v = vis("sperrmuell")
    if v > 0:
        paste_prop(canvas, PR["sperrmuell"], 540 + math.sin(tt * 9) * 3, 1000, 820 * v, alpha=0.95 * min(1, v))
    # characters
    mR = mouth_amount(tt, L, "R"); mJ = mouth_amount(tt, L, "J"); lg = is_laughing(tt, L)
    speakR = L is not None and L["sp"] == "R"; speakJ = L is not None and L["sp"] == "J"
    bobJ = math.sin(tt * 3.2) * 8 + (math.sin(tt * 30) * 10 if lg else 0)
    bobR = math.sin(tt * 2.6 + 1) * 8
    rotJ = (math.sin(tt * 26) * 3 if lg else math.sin(tt * 1.4) * 1.2) + (-3 if speakJ else 0)
    shakeR = math.sin(tt * 40) * 2.4 if (speakR and L["i"] in (0, 2, 12, 14)) else 0
    rotR = shakeR + math.sin(tt * 1.7) * 1.2 + (2 if speakR else 0)
    jim = char_img("J", mJ, lg, tt); rim = char_img("R", mR, False, tt)
    sqR = 1 + (0.05 * math.sin(tt * 18) * mR)
    paste_char(canvas, jim, 270 + (14 if speakJ else 0), 1960 + bobJ, 1130, rotJ, 1.0 + 0.02 * mJ, 1.0 - 0.02 * mJ)
    paste_char(canvas, rim, 800 - (10 if speakR else 0), 1560 + bobR, 800, rotR, 1.0 / sqR, sqR)
    # papiertonne lawyer in the middle
    v = vis("papiertonne")
    if v > 0:
        paste_char(canvas, PR["papiertonne"], 540, 1560 + (1 - min(1, v)) * 500 + math.sin(tt * 3) * 6, 600 * min(1, v), math.sin(tt * 2) * 3)
    # floating props
    fl = math.sin(tt * 3) * 12
    for name, (cx, cy, hh) in {"banana": (500, 760, 340), "gelber_sack": (540, 640, 440), "braune_tonne": (540, 760, 520),
                               "yogurt": (540, 740, 440), "bottles": (540, 740, 440)}.items():
        v = vis(name)
        if v > 0 and not (name == "banana" and li >= 3):
            paste_prop(canvas, PR[name], cx, cy + fl, hh * v, rot=math.sin(tt * 2.5) * 6)
    d = ImageDraw.Draw(canvas)
    # antenna gag, line 5
    if li == 4:
        u = (tt - TL[4]["start"]) / (TL[4]["end"] - TL[4]["start"])
        if u > 0.35:
            cx, cy = 800, 740
            for k in range(3):
                r = 50 + k * 34 + (tt * 90) % 34
                d.arc([cx - r, cy - r, cx + r, cy + r], 215, 325, fill=(120, 230, 255, 255), width=14)
            d.line([cx, cy + 10, cx, cy + 90], fill=INK + (255,), width=10)
    # 1,25 euro burst
    if li == 14:
        u = (tt - TL[14]["start"]) / (TL[14]["end"] - TL[14]["start"])
        if u > 0.25:
            sc = pop((u - 0.25) / 0.2)
            burst(d, 330, 760, 190 * sc, 120 * sc, 10, tt * 2, (255, 226, 70, 255), INK)
            tc(d, 330, 760, "1,25 €", F[90], (255, 255, 255), INK, 8)
    # laugh bubbles
    if lg:
        k = int(tt * 7) % 3
        tc(d, 230 + k * 70, 520 - k * 30 + math.sin(tt * 20) * 6, "HAHA!", F[90], (255, 226, 90), INK, 9)
    # shout bubble for Rüdiger lines
    if speakR and L["i"] in (0, 2, 14):
        u = (tt - L["start"]) / (L["end"] - L["start"])
        if u < 0.6:
            burst(d, 840, 620, 120 * pop(u * 5), 70 * pop(u * 5), 8, tt * 3, (255, 70, 60, 255), INK)
            tc(d, 840, 620, "!", F[130], (255, 255, 255), INK, 8)
    # neighbour window
    if NACHB[0] <= li <= NACHB[1]:
        a, b = NACHB; ts = TL[a]["start"]; te = TL[b]["end"]
        v = pop((tt - ts) / 0.4) * (1 - ease((tt - (te - 0.2)) / 0.3))
        if v > 0:
            wnd = NB.resize((int(440 * v), int(440 * v)), Image.LANCZOS).convert("RGBA")
            cxn, cyn = 800, 400 + math.sin(tt * 5) * 5
            canvas.alpha_composite(wnd, (int(cxn - wnd.width / 2), int(cyn - wnd.height / 2)))
    # camera
    z = ZOOM[f]
    if z > 1.001:
        cw, ch = W / z, H / z
        fx = 700 if tt < TL[0]["end"] else 540
        fy = 1150 if tt < TL[0]["end"] else 950
        x0 = max(0, min(W - cw, fx - cw / 2)); y0 = max(0, min(H - ch, fy - ch / 2))
        canvas = canvas.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)
    d = ImageDraw.Draw(canvas)
    draw_title(d); draw_sub(d, tt, L)
    # outro card
    if tt > TL[-1]["end"] + 0.4:
        u = ease((tt - TL[-1]["end"] - 0.4) / 0.5)
        ov = Image.new("RGBA", (W, H), (10, 8, 20, int(190 * u))); canvas.alpha_composite(ov)
        d = ImageDraw.Draw(canvas)
        y = 900 + (1 - u) * 300
        d.rounded_rectangle([110, y - 220, 970, y + 220], 60, fill=(255, 226, 70, 255), outline=INK, width=9)
        tc(d, 540, y - 90, "TEIL 2", F[180], INK, (255, 226, 70), 0)
        tc(d, 540, y + 60, "SPERRMÜLL", F[90], (214, 60, 50), (255, 226, 70), 0)
        tc(d, 540, y + 150, "Abonnieren — er weiß, wo du wohnst", F[38], INK, (255, 226, 70), 0)
    return canvas.convert("RGB").resize((OW, OH), Image.LANCZOS).tobytes()

if __name__ == "__main__":
    if sys.argv[1] == "test":
        for fr in [int(x) for x in sys.argv[2:]]:
            Image.frombytes("RGB", (OW, OH), render(fr)).save(f"{D}/t_{fr}.png")
        print("frames", NF, "total", round(TOTAL, 1)); sys.exit()
    out = sys.argv[1]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-"]
    if len(sys.argv) > 2: cmd += ["-i", sys.argv[2], "-c:a", "aac", "-b:a", "160k", "-shortest"]
    cmd += ["-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as p:
        for k, b in enumerate(p.imap(render, range(NF), chunksize=8)):
            ff.stdin.write(b)
            if k % 250 == 0: print(k, "/", NF, flush=True)
    ff.stdin.close(); ff.wait(); print("done")
