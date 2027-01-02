"""Draws every frame with PIL and muxes voice, SFX and ambience. Usage: python3 render.py OUTDIR [--still t1,t2]"""
import json, math, random, subprocess, sys, wave, pathlib
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 60
OUT = pathlib.Path(sys.argv[1])
BG, CARD, LINE = (9, 13, 22), (20, 27, 43), (52, 64, 92)
WHITE, GREY, YEL, RED, GRN, POST = (244, 246, 250), (148, 158, 178), (250, 204, 21), (239, 68, 68), (34, 197, 94), (255, 204, 0)
FD = "/usr/share/fonts/opentype/inter/"

@lru_cache(None)
def font(size, w="Black"):
    return ImageFont.truetype(f"{FD}InterDisplay-{w}.otf", int(size))

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x): x = clamp(x); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2
def de(v, dec=0): return f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")

def text(d, xy, s, size, fill=WHITE, w="Black", anchor="mm", maxw=960):
    while size > 20 and font(size, w).getlength(s) > maxw:
        size -= 4
    d.text(xy, s, font=font(size, w), fill=fill, anchor=anchor)

def box(d, xyxy, r=40, fill=CARD, outline=LINE, width=3):
    x0, y0, x1, y1 = xyxy
    for i in range(14, 0, -2):  # soft shadow
        d.rounded_rectangle((x0 - i, y0 - i + 18, x1 + i, y1 + i + 18), r + i, fill=(0, 0, 0, 16))
    d.rounded_rectangle(xyxy, r, fill=fill, outline=outline, width=width)

def pill(d, cx, cy, s, fill, fg, size=46):
    wdt = font(size).getlength(s) + 70
    d.rounded_rectangle((cx - wdt / 2, cy - size, cx + wdt / 2, cy + size), size, fill=fill)
    text(d, (cx, cy), s, size, fg)

def arrow(d, a, b, col, width=34):
    (x0, y0), (x1, y1) = a, b
    ang = math.atan2(y1 - y0, x1 - x0); L = width * 2.2
    bx, by = x1 - L * math.cos(ang), y1 - L * math.sin(ang)
    d.line((x0, y0, bx, by), fill=col, width=width)
    d.polygon([(x1, y1), (bx - width * 1.2 * math.sin(ang), by + width * 1.2 * math.cos(ang)),
               (bx + width * 1.2 * math.sin(ang), by - width * 1.2 * math.cos(ang))], fill=col)

def envelope(d, x, y, wd, fill=POST, fg=(20, 20, 20)):
    ht = wd * 0.62
    d.rounded_rectangle((x, y, x + wd, y + ht), wd * 0.04, fill=fill)
    lw = max(3, int(wd * 0.012))
    d.line((x + 4, y + 4, x + wd / 2, y + ht * 0.56, x + wd - 4, y + 4), fill=fg, width=lw, joint="curve")

def lock(d, cx, cy, p):
    col = YEL if p > 0 else GREY
    lift = 60 * ease(p)
    d.arc((cx - 60, cy - 130 - lift, cx + 60, cy - 10 - lift), 180, 360, fill=col, width=24)
    d.line((cx - 48, cy - 72 - lift, cx - 48, cy), fill=col, width=24)
    d.line((cx + 48, cy - 72 - lift, cx + 48, cy - (0 if p <= 0 else lift * .6) - 10), fill=col, width=24)
    d.rounded_rectangle((cx - 95, cy - 10, cx + 95, cy + 140), 30, fill=col)
    d.ellipse((cx - 20, cy + 35, cx + 20, cy + 75), fill=BG)
    d.rectangle((cx - 8, cy + 65, cx + 8, cy + 105), fill=BG)

# ---------------- scenes: t = seconds since scene start, T = absolute time ----------------
def s_phone(d, t, T):
    box(d, (190, 170, 890, 1190), 80, fill=(13, 18, 30), width=6)
    d.rounded_rectangle((430, 195, 650, 235), 20, fill=(0, 0, 0))
    text(d, (540, 320), "09:41", 110, WHITE, "Bold")
    y = 420 + (1 - back(t / .5)) * -300
    box(d, (225, y, 855, y + 400), 44, fill=(32, 40, 62))
    d.ellipse((260, y + 35, 340, y + 115), fill=RED); text(d, (300, y + 75), "!", 60)
    text(d, (365, y + 55), "Deine Bank", 38, WHITE, "Bold", "lm")
    text(d, (365, y + 100), "jetzt  •  Beispiel", 30, GREY, "Medium", "lm")
    shake = math.sin(t * 40) * 8 * clamp(1 - (t - .5))
    text(d, (540 + shake, y + 250), "-€€€", 170, RED)
    text(d, (540, y + 355), "Neue Abbuchungen", 38, GREY, "Bold")
    if t > .9:
        p = back((t - .9) / .4)
        text(d, (540, 930), "3 NEUE", 130 * p + 1, YEL)
        text(d, (540, 1065), "PREIS-FALLEN!", 100 * p + 1, WHITE, maxw=660)

def s_wallet(d, t, T):
    text(d, (540, 300), "HEIMLICH", 150, RED)
    text(d, (540, 450), "TIEFER IN DIE TASCHE", 70, WHITE)
    for i in range(9):
        ph = (t * .85 + i * .17) % 1.0
        x = 300 + (i * 137) % 480; y = 560 + ph * 420
        d.ellipse((x - 55, y - 55, x + 55, y + 55), fill=YEL, outline=(180, 140, 0), width=8)
        text(d, (x, y), "€", 70, (90, 65, 0))
    box(d, (220, 900, 860, 1200), 50, fill=(72, 46, 34), outline=(140, 98, 70), width=6)
    d.rounded_rectangle((640, 990, 900, 1110), 34, fill=(110, 74, 52), outline=(160, 115, 84), width=5)
    d.ellipse((690, 1026, 738, 1074), fill=YEL)

def s_calendar(d, t, T):
    flip = clamp(t / .9)
    months = ["OKTOBER", "NOVEMBER", "DEZEMBER", "JANUAR"]
    m = months[min(3, int(flip * 4))]
    box(d, (240, 240, 840, 800), 50, fill=WHITE, outline=WHITE)
    d.rounded_rectangle((240, 240, 840, 390), 50, fill=RED); d.rectangle((240, 340, 840, 390), fill=RED)
    for x in (360, 720):
        d.rounded_rectangle((x - 18, 200, x + 18, 290), 18, fill=GREY)
    text(d, (540, 318), "2027" if m == "JANUAR" else "2026", 70)
    sq = 1 - abs(math.sin(flip * 4 * math.pi)) * .7 if flip < 1 else 1
    text(d, (540, 520), m, 110 * sq + 10, BG, maxw=540)
    text(d, (540, 680), "1", 190 * sq + 10, BG)
    for i, x in enumerate((270, 540, 810)):
        lock(d, x, 1040, (t - 1.0 - i * .45) / .3)

def number_head(d, n, t):
    p = back(t / .45)
    d.ellipse((540 - 130 * p, 340 - 130 * p, 540 + 130 * p, 340 + 130 * p), fill=YEL)
    text(d, (540, 340), n, 170 * p + 1, BG)

def s_ticket_intro(d, t, T):
    number_head(d, "1", t)
    x = (1 - ease((t - .6) / .5)) * 1100
    box(d, (110 + x, 580, 970 + x, 1110), 50, fill=(28, 36, 58), outline=YEL, width=5)
    text(d, (540 + x, 690), "DEUTSCHLAND", 92, WHITE, maxw=780)
    text(d, (540 + x, 795), "TICKET", 92, YEL)
    for i in range(22):
        d.ellipse((140 + x + i * 37, 880, 156 + x + i * 37, 896), fill=LINE)
    d.rounded_rectangle((180 + x, 940, 520 + x, 1040), 26, outline=GREY, width=6)
    for wx in (235, 465):
        d.ellipse((wx - 28 + x, 1020, wx + 28 + x, 1076), fill=GREY)
    for i in range(4):
        d.rectangle((205 + x + i * 76, 962, 260 + x + i * 76, 1005), fill=(90, 170, 255))
    text(d, (760 + x, 995), "ABO  •  2027", 46, GREY, "Bold")

def s_think(d, t, T):
    text(d, (540, 300), "VIELE DENKEN:", 80, GREY)
    box(d, (150, 420, 930, 900), 140, fill=WHITE, outline=WHITE)
    for cx, cy, r in ((330, 960, 55), (260, 1045, 32)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE)
    text(d, (540, 590), "63 €", 250, BG)
    text(d, (540, 780), "pro Monat?", 70, (90, 100, 120), "Bold")
    if T >= 14.79:
        p = back((T - 14.79) / .3); s = 2 - p
        lay = Image.new("RGBA", (900, 300)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((10, 10, 890, 290), 40, fill=(9, 13, 22, 235), outline=RED, width=18)
        text(ld, (450, 150), "FALSCH!", 180, RED)
        lay = lay.rotate(10, expand=True, resample=Image.BICUBIC)
        lay = lay.resize((int(lay.width * s), int(lay.height * s)))
        d._image.alpha_composite(lay, (540 - lay.width // 2, 680 - lay.height // 2))

def s_compare_ticket(d, t, T):
    text(d, (540, 250), "DEUTSCHLANDTICKET", 78, WHITE)
    box(d, (130, 350, 950, 670))
    text(d, (540, 420), "VORHER", 52, GREY)
    text(d, (540, 550), "63,00 €", 160, GREY)
    p = ease((t - .35) / .4)
    if p > 0:
        d.line((260, 590, 260 + 560 * p, 590 - 90 * p), fill=RED, width=24)
    if T >= 16.47:
        x = (1 - back((T - 16.47) / .45)) * 900
        box(d, (90 + x, 740, 990 + x, 1170), outline=YEL, width=8)
        text(d, (540 + x, 830), "AB SOFORT", 60, WHITE)
        text(d, (540 + x, 975), "66,80 €", 230, YEL, maxw=850)
        text(d, (540 + x, 1128), "pro Monat", 48, GREY, "Bold")

def s_loss(d, t, T):
    month = T < 19.75
    u = t if month else T - 19.75
    val = (3.8 if month else 45.6) * ease(u / .55)
    text(d, (540, 300), "JEDEN MONAT MEHR" if month else "IM GANZEN JAHR", 74, WHITE)
    box(d, (90, 420, 990, 800), outline=RED, width=6)
    text(d, (540, 610), f"+{de(val, 2)} €", 220, RED, maxw=840)
    pill(d, 540, 800, "/ MONAT" if month else "/ JAHR", RED, WHITE, 56)
    arrow(d, (540, 900), (540, 900 + 270 * ease(t / .6)), RED, 60)

def s_post_intro(d, t, T):
    number_head(d, "2", t)
    y = 580 + (1 - back((t - .5) / .5)) * 900
    envelope(d, 130, y, 820)
    text(d, (540, y + 400), "DEUTSCHE POST", 90, (20, 20, 20), maxw=740)
    if t > 1.2:
        p = 2 - back((t - 1.2) / .3)
        r = 130 * p; cx, cy = 820, y + 40
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(9, 13, 22, 230), outline=RED, width=12)
        text(d, (cx, cy - 25), "NEU", 70 * p, RED); text(d, (cx, cy + 40), "2027", 56 * p, WHITE)

def s_letter_old(d, t, T):
    text(d, (540, 280), "STANDARDBRIEF", 96, WHITE)
    envelope(d, 190, 380, 700, fill=(226, 230, 238))
    d.rectangle((740, 420, 850, 540), fill=POST)
    text(d, (795, 480), "95", 58, BG)
    box(d, (180, 880, 900, 1180))
    text(d, (540, 950), "BISHER", 52, GREY)
    text(d, (540, 1080), "0,95 €", 160, WHITE)
    p = ease((T - 25.4) / .5)
    if p > 0:
        d.line((290, 1120, 290 + 500 * p, 1120 - 80 * p), fill=RED, width=22)

def s_stamp_compare(d, t, T):
    text(d, (540, 260), "BRIEFMARKE", 90, WHITE)
    box(d, (110, 370, 970, 610))
    text(d, (250, 490), "VORHER", 44, GREY); text(d, (680, 490), "0,95 €", 140, GREY)
    arrow(d, (540, 630), (540, 730), YEL, 34)
    p = back(t / .45)
    box(d, (110, 750, 970, 1010), outline=YEL, width=8)
    text(d, (250, 880), "JETZT", 44, YEL); text(d, (680, 880), "1,15 €", 160 * p + 1, YEL)
    if T >= 27.8:
        q = back((T - 27.8) / .35)
        pill(d, 540, 1130, "+21 %", RED, WHITE, int(80 * q) + 1)

def s_many(d, t, T):
    text(d, (540, 250), "KLINGT NACH WENIG?", 80, YEL)
    for i in range(int(clamp(t / 1.6) * 48)):
        c, r = i % 6, i // 6
        envelope(d, 105 + c * 150, 360 + r * 105, 125, fill=POST if (i * 7) % 5 else (226, 230, 238))

def s_revenue(d, t, T):
    text(d, (540, 250), "RECHNE MAL HOCH:", 72, GREY)
    box(d, (90, 340, 990, 640))
    text(d, (540, 430), "1 Mio. Briefe × 0,20 €", 68, WHITE, maxw=840)
    text(d, (540, 550), f"+{de(200000 * ease(t / .8))} €", 130, YEL, maxw=840)
    for i in range(7):
        h = (60 + i * i * 11) * ease((t - i * .07) / .45)
        d.rounded_rectangle((140 + i * 118, 1170 - h, 230 + i * 118, 1170), 18, fill=YEL if i == 6 else (86, 98, 132))
    arrow(d, (150, 1010), (150 + 760 * ease(t / .9), 1010 - 300 * ease(t / .9)), RED, 24)

def s_hammer(d, t, T):
    flash = .5 + .5 * math.sin(t * 14) if t < .8 else 0
    d.rectangle((-60, -60, W + 60, H + 60), fill=(int(150 + 60 * flash), 14, 20))
    p = back(t / .35)
    d.polygon([(540, 300 - 10), (540 - 280 * p, 760), (540 + 280 * p, 760)], fill=YEL)
    text(d, (540, 590), "!", 300 * p + 1, (150, 14, 20))
    text(d, (540, 880), "DER EIGENTLICHE", 90, WHITE)
    text(d, (540, 1050), "HAMMER!", 210 * p + 1, YEL)

def s_kk(d, t, T):
    number_head(d, "3", t)
    y = 580 + (1 - back((t - .35) / .5)) * 900
    box(d, (150, y, 930, y + 500), 60, fill=(28, 36, 58), outline=RED, width=5)
    text(d, (540, y + 90), "KRANKENKASSE", 84, WHITE, maxw=700)
    d.rounded_rectangle((230, y + 170, 350, y + 265), 18, fill=(214, 177, 70))
    d.line((230, y + 217, 350, y + 217), fill=(140, 110, 30), width=5)
    d.line((290, y + 170, 290, y + 265), fill=(140, 110, 30), width=5)
    for i, wdt in enumerate((400, 300, 350)):
        d.rounded_rectangle((420, y + 180 + i * 40, 420 + wdt * .95, y + 200 + i * 40), 10, fill=LINE)
    text(d, (540, y + 400), "GESETZLICH VERSICHERT?", 52, YEL, maxw=700)

def s_chart(d, t, T):
    text(d, (540, 230), "BEITRAGSBEMESSUNGS-", 66, WHITE)
    text(d, (540, 310), "GRENZE", 66, WHITE)
    box(d, (90, 390, 990, 1190))
    base = 1070
    a = ease(t / .6); b = ease((T - 41.2) / 1.3)
    d.rounded_rectangle((200, base - 320 * a, 440, base), 24, fill=(86, 98, 132))
    text(d, (320, base - 320 * a - 50), "69.750 €", 56, GREY)
    h = 320 + 140 * b
    if T >= 41.2:
        d.rounded_rectangle((640, base - h * ease((T - 41.2) / .5), 880, base), 24, fill=RED)
        text(d, (760, base - h * ease((T - 41.2) / .5) - 55), f"{de(69750 + 6750 * b)} €", 70, YEL)
    text(d, (320, base + 60), "2026", 52, GREY); text(d, (760, base + 60), "2027", 52, WHITE)
    text(d, (540, 450), "Euro brutto pro Jahr", 40, GREY, "Bold")

def s_payslip(d, t, T):
    box(d, (120, 190, 960, 1190), 30, fill=(236, 238, 243), outline=WHITE)
    text(d, (540, 265), "GEHALTSABRECHNUNG", 60, BG, maxw=760)
    text(d, (540, 325), "Beispiel", 32, (110, 118, 135), "Bold")
    d.line((170, 370, 910, 370), fill=(190, 194, 205), width=4)
    for i in range(3):
        y = 405 + i * 55
        d.rounded_rectangle((170, y, 500 - i * 40, y + 22), 11, fill=(196, 201, 213))
        d.rounded_rectangle((760, y, 910, y + 22), 11, fill=(196, 201, 213))
    text(d, (320, 640), "BRUTTO", 66, BG); text(d, (760, 640), "ABZÜGE", 66, RED)
    arrow(d, (190, 880), (190 + 270 * ease(t / .5), 880), (110, 118, 135), 44)
    text(d, (320, 980), "gleich", 52, (110, 118, 135), "Bold")
    g = ease((t - .6) / 1.2)
    arrow(d, (760, 1140), (760, 1140 - 430 * g - 1), RED, 60)
    if t > 1.4:
        d.ellipse((610, 585, 910, 695), outline=RED, width=10)

def s_service(d, t, T):
    text(d, (540, 290), "UND DAFÜR?", 100, WHITE)
    box(d, (90, 420, 520, 1060), outline=RED, width=6)
    text(d, (305, 500), "BEITRAG", 66, WHITE, maxw=380)
    arrow(d, (305, 960), (305, 960 - 340 * ease(t / .7) - 1), RED, 56)
    box(d, (560, 420, 990, 1060))
    text(d, (775, 500), "LEISTUNG", 66, WHITE, maxw=380)
    if t > .45:
        p = back((t - .45) / .35)
        for y in (720, 820):
            d.rounded_rectangle((775 - 120 * p, y - 24, 775 + 120 * p, y + 24), 24, fill=GREY)
        text(d, (775, 960), "nicht mehr", 50, GREY, "Bold")

def s_scale(d, t, T):
    text(d, (540, 270), "ALLES WIRD TEURER", 82, RED)
    ang = .27 * back((t - .3) / 1.1)
    px, py, L = 540, 590, 320
    d.polygon([(px, py), (px - 150, 1150), (px + 150, 1150)], fill=(60, 72, 104))
    lx, ly = px - L * math.cos(ang), py + L * math.sin(ang)
    rx, ry = px + L * math.cos(ang), py - L * math.sin(ang)
    d.line((lx, ly, rx, ry), fill=WHITE, width=24)
    d.ellipse((px - 34, py - 34, px + 34, py + 34), fill=YEL)
    for x, y, lab, col, r in ((lx, ly, "PREISE", RED, 150), (rx, ry, "LÖHNE", GRN, 100)):
        d.line((x, y, x - 140, y + 300), fill=GREY, width=8); d.line((x, y, x + 140, y + 300), fill=GREY, width=8)
        d.ellipse((x - r, y + 300 - 2 * r + 20, x + r, y + 320), fill=col)
        d.polygon([(x - 45, y + 340 - 2 * r), (x + 45, y + 340 - 2 * r), (x + 22, y + 370 - 2 * r), (x - 22, y + 370 - 2 * r)], fill=col)
        text(d, (x, y + 320 - r), lab, int(r * .42), WHITE)
        d.rounded_rectangle((x - 175, y + 320, x + 175, y + 344), 12, fill=WHITE)

def s_recap(d, t, T):
    angry = T >= 56.9
    text(d, (540, 270), "PURE ABZOCKE?" if angry else "GERECHTFERTIGT?", 100, RED if angry else YEL)
    rows = (("Deutschlandticket", "66,80 €"), ("Standardbrief", "1,15 €"), ("Beitragsgrenze KV", "76.500 €"))
    for i, (a, b) in enumerate(rows):
        x = (1 - ease((t - i * .3) / .4)) * 1100
        y = 400 + i * 260
        box(d, (90 + x, y, 990 + x, y + 220), outline=RED if angry else LINE, width=5)
        text(d, (140 + x, y + 110), a, 52, WHITE, "Bold", "lm", 450)
        text(d, (940 + x, y + 110), b, 86, YEL, "Black", "rm", 340)

def s_vote(d, t, T):
    text(d, (540, 260), "DEINE MEINUNG?", 100, WHITE)
    for i, (x0, x1, col, num, lab) in enumerate(((50, 520, GRN, "1", "FAIR"), (560, 1030, RED, "2", "ABZOCKE!"))):
        p = back((t - .1 - i * .25) / .45)
        pulse = 1 + .035 * math.sin(T * 7 + i * math.pi)
        cx, hw = (x0 + x1) / 2, (x1 - x0) / 2 * p * pulse
        if hw < 5: continue
        box(d, (cx - hw, 400, cx + hw, 1120), 60, fill=col, outline=WHITE, width=6)
        text(d, (cx, 660), num, 360 * p + 1, WHITE)
        text(d, (cx, 960), f"= {lab}", 82, WHITE, maxw=430)
    text(d, (540, 1200), "Schreib 1 oder 2 in die Kommentare", 46, YEL, "Bold")

# start time, scene, footnote, sfx
SCENES = [
    (0.00, s_phone, "", "alert"), (3.20, s_wallet, "", "whoosh"), (5.85, s_calendar, "", "whoosh"),
    (8.42, s_ticket_intro, "", "pop"), (11.56, s_think, "", "whoosh"),
    (15.45, s_compare_ticket, "Quelle: Bundesregierung", "cash"), (18.41, s_loss, "Rechnung: 12 × 3,80 €", "cash"),
    (20.93, s_post_intro, "", "pop"), (23.56, s_letter_old, "", "whoosh"),
    (26.84, s_stamp_compare, "Quelle: DHL Group  •  vorläufig genehmigt", "cash"), (28.73, s_many, "", "pop"),
    (31.70, s_revenue, "Eigene Beispielrechnung, Umsatz, nicht Gewinn", "cash"), (33.92, s_hammer, "", "alert"),
    (36.81, s_kk, "", "whoosh"), (39.43, s_chart, "Quelle: BMAS, SV-Rechengrößen 2027", "cash"),
    (44.40, s_payslip, "Betrifft nur Einkommen über 69.750 € brutto im Jahr", "whoosh"), (48.75, s_service, "", "pop"),
    (50.83, s_scale, "", "whoosh"), (54.07, s_recap, "", "pop"), (59.45, s_vote, "", "alert"),
]
REPL = [("sechsundsechzig Euro achtzig", "66,80 €"), ("dreiundsechzig Euro", "63 Euro"), ("fünfundneunzig Cent", "95 Cent"),
        ("einen Euro fünfzehn", "1,15 €"), ("sechsundsiebzigtausendfünfhundert Euro", "76.500 Euro")]

al = json.loads((OUT / "align.json").read_text())
words = []; cur = ""
for c, b, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
    if c.isspace():
        if cur: words.append([cur, s, last]); cur = ""
    else:
        if not cur: s = b
        cur += c; last = e
if cur: words.append([cur, s, last])
for spoken, shown in REPL:
    n = len(spoken.split())
    for i in range(len(words) - n + 1):
        seg = " ".join(w[0] for w in words[i:i + n])
        if seg.rstrip(".,!?") == spoken:
            words[i:i + n] = [[shown + seg[len(spoken):], words[i][1], words[i + n - 1][2]]]
            break
chunks = []; ch = []
for w in words:
    if ch and (len(" ".join(x[0] for x in ch + [w])) > 22):
        chunks.append(ch); ch = []
    ch.append(w)
    if len(ch) == 3 or w[0][-1] in ".,!?": chunks.append(ch); ch = []
if ch: chunks.append(ch)
DUR = round(words[-1][2] + 3.4, 2)

def subtitles(img, T):
    idx = None
    for i, c in enumerate(chunks):
        if c[0][1] <= T: idx = i
    if idx is None or T > chunks[idx][-1][2] + .6: return
    c = chunks[idx]
    size = 92
    toks = [w[0].upper() for w in c]
    while sum(font(size).getlength(x) for x in toks) + font(size).getlength(" ") * (len(toks) - 1) > 940: size -= 4
    f = font(size); sp = f.getlength(" ")
    total = sum(f.getlength(x) for x in toks) + sp * (len(toks) - 1)
    d = ImageDraw.Draw(img, "RGBA"); x = 540 - total / 2; y = 1375
    d.rounded_rectangle((x - 34, y - 78, x + total + 34, y + 78), 30, fill=(0, 0, 0, 170))
    active = max([i for i, w in enumerate(c) if w[1] <= T] or [0])
    for i, tok in enumerate(toks):
        wd = f.getlength(tok)
        if i == active:
            d.rounded_rectangle((x - 12, y - 64, x + wd + 12, y + 64), 20, fill=YEL)
            d.text((x, y), tok, font=f, fill=BG, anchor="lm")
        else:
            d.text((x, y), tok, font=f, fill=WHITE, anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0))
        x += wd + sp

def make_bg():
    grid = Image.new("RGB", (W + 90, H + 90), BG); d = ImageDraw.Draw(grid)
    for x in range(0, W + 90, 90): d.line((x, 0, x, H + 90), fill=(22, 30, 48), width=2)
    for y in range(0, H + 90, 90): d.line((0, y, W + 90, y), fill=(22, 30, 48), width=2)
    yy, xx = np.mgrid[0:1400, 0:1400]
    a = np.clip(1 - np.hypot(xx - 700, yy - 700) / 700, 0, 1) ** 2
    return grid, Image.fromarray((a * 95).astype(np.uint8), "L")
GRID, GLOW = make_bg()

def frame(T):
    i = max(k for k, s in enumerate(SCENES) if s[0] <= T)
    start, fn, note, _ = SCENES[i]
    end = SCENES[i + 1][0] if i + 1 < len(SCENES) else DUR
    t = T - start
    off = int(T * 24) % 90
    img = GRID.crop((off, off, off + W, off + H)).convert("RGBA")
    col = RED if fn in (s_loss, s_kk, s_payslip, s_scale, s_phone) else (60, 100, 220)
    img.paste(Image.new("RGB", GLOW.size, col), (int(-160 + 200 * math.sin(T * .5)), int(-80 + 150 * math.cos(T * .37))), GLOW)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fn(d, t, T)
    if note:
        text(d, (540, 1245), note, 30, GREY, "Medium")
    # slow zoom in/out plus a punch-in at every cut
    prog = t / (end - start)
    z = (1.0 + .05 * prog if i % 2 == 0 else 1.05 - .05 * prog) + .07 * (1 - ease(t / .22))
    pan = (18 * prog - 9) * (1 if i % 3 else -1)
    cx, cy = 540, 720
    a = 1 / z
    layer = layer.transform((W, H), Image.AFFINE, (a, 0, cx - (cx + pan) * a, 0, a, cy - cy * a), resample=Image.BILINEAR)
    img.alpha_composite(layer)
    subtitles(img, T)
    ImageDraw.Draw(img).rectangle((0, 0, int(W * T / DUR), 10), fill=YEL)
    return img.convert("RGB")

# ---------------- audio ----------------
SR = 44100
def sfx(kind):
    rng = np.random.default_rng(3)
    t = np.arange(int(SR * .6)) / SR
    if kind == "whoosh":
        n = rng.standard_normal(len(t)); k = np.ones(24) / 24
        n = np.convolve(n, k, "same")
        return n * np.exp(-((t - .16) / .07) ** 2) * 1.1
    if kind == "pop":
        f = 320 + 900 * np.exp(-t * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) * .7
    if kind == "cash":
        y = rng.standard_normal(len(t)) * np.exp(-t * 90) * .35
        for f, dl in ((1568, .06), (2093, .14), (3136, .14)):
            u = np.clip(t - dl, 0, None)
            y += np.sin(2 * np.pi * f * u) * np.exp(-u * 11) * (t >= dl) * .22
        return y
    y = np.zeros_like(t)  # alert
    for dl in (0, .17):
        m = (t >= dl) & (t < dl + .12)
        y[m] = np.sin(2 * np.pi * 880 * (t[m] - dl)) * .45
    return y

def audio():
    n = int(SR * DUR); t = np.arange(n) / SR
    amb = sum(np.sin(2 * np.pi * f * t) * g for f, g in ((55, .5), (82.5, .3), (110.4, .2), (164.6, .08)))
    amb *= (.75 + .25 * np.sin(2 * np.pi * .11 * t)) * .07
    beat = (t % .75)
    amb += np.sin(2 * np.pi * 62 * beat) * np.exp(-beat * 18) * .055
    amb *= np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 1.5, 0, 1)
    fx = np.zeros(n)
    extra = [(14.79, "alert"), (16.47, "cash"), (19.75, "cash"), (27.8, "pop"), (41.2, "cash"), (56.9, "pop")]
    for at, kind in [(s[0], s[3]) for s in SCENES] + extra:
        s = sfx(kind); i = max(0, int((at - (.12 if kind == "whoosh" else 0)) * SR)); m = min(len(s), n - i)
        fx[i:i + m] += s[:m]
    mix = (amb + fx * .32).astype(np.float32)
    with wave.open(str(OUT / "bed.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())

def segment(args):
    k, a, b = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-threads", "2",
        str(OUT / f"seg{k}.mp4")], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0

if __name__ == "__main__":
    if "--still" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--still") + 1].split(",")]
        sheet = Image.new("RGB", (360 * 5, 640 * math.ceil(len(ts) / 5)))
        for i, x in enumerate(ts):
            sheet.paste(frame(x).resize((360, 640)), ((i % 5) * 360, (i // 5) * 640))
        sheet.save(OUT / "sheet.jpg", quality=88); sys.exit()
    total = int(DUR * FPS); step = math.ceil(total / 12)
    jobs = [(k, a, min(a + step, total)) for k, a in enumerate(range(0, total, step))]
    with Pool(4) as pool: pool.map(segment, jobs, chunksize=1)
    audio()
    (OUT / "list.txt").write_text("".join(f"file 'seg{j[0]}.mp4'\n" for j in jobs))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "list.txt"), "-i", str(OUT / "voice.mp3"),
        "-i", str(OUT / "bed.wav"), "-filter_complex",
        f"[1:a]apad,atrim=0:{DUR}[v];[v][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart",
        str(OUT / "klartext-drei-preisfallen.mp4")], check=True)
    print("done", DUR)
