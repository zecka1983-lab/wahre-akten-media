import json, re
from PIL import ImageFont

SP = "/tmp/claude-0/s/159616377518/scratchpad"
A0 = 0.0
HOOK = 0.0
FONT_PX = 96
MAXW = 960
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", FONT_PX)

SCRIPT = [
 ("Fünf Sportler, die zu weltweiten Ikonen wurden", [0]),
 ("Platz fünf: Usain Bolt", [1]),
 ("Der jamaikanische Sprinter begeisterte die Welt mit seiner unglaublichen Geschwindigkeit.", [2]),
 ("Über 100 Meter stellte er den Weltrekord von 9,58 Sekunden auf.", [3]),
 ("Seine berühmte Siegerpose machte ihn unverwechselbar.", [4]),
 ("Bis heute gilt er als einer der größten Sprinter aller Zeiten.", [5]),
 ("Platz vier: David Beckham", [6]),
 ("Seine präzisen Pässe, legendären Freistöße und sein besonderes Stil machten ihn zum Weltstar.", [7]),
 ("Weit über den Fußball hinaus.", [8]),
 ("Auch außerhalb des Spielfelds wurde er weltweit gefeiert.", [9]),
 ("Platz drei: Mike Tyson", [10]),
 ("Er wurde zum jüngsten Schwergewichts-Weltmeister der Boxgeschichte.", [11]),
 ("Seine enorme Schlagkraft und sein explosiver Kampfstil machten ihn zur Legende des Rings.", [12]),
 ("Platz zwei: Lionel Messi", [13]),
 ("Der Argentinier begeisterte Millionen mit seiner außergewöhnlichen Technik.", [14]),
 ("Er gewann mehrfach den Ballon d'Or und krönte seine Karriere 2022 mit dem Weltmeistertitel.", [15]),
 ("Seine Spielweise begeistert Fans bis heute.", [16]),
 ("Platz eins: Cristiano Ronaldo", [17]),
 ("Seine Karriere steht für Ehrgeiz, Disziplin und Siegeswillen.", [18]),
 ("Rekorde, Titel und Millionen Fans machten ihn zu einer der größten Sportikonen unserer Zeit.", [19]),
 ("Sein Erfolg inspiriert Menschen auf der ganzen Welt.", [20]),
 ("Wer ist euer Favorit?", [21]),
]
_raw = json.load(open(SP + "/words_ath.json"))
segs = []; TEXTS = []
for text, idxs in SCRIPT:
    ws = [(w["w"].strip(), w["s"], w["e"]) for i in idxs for w in _raw[i]["words"]]
    segs.append({"w": ws, "s": ws[0][1]}); TEXTS.append(text)
SCRIPT = TEXTS

def wgt(w):
    d = len(re.findall(r"\d", w)); l = len(re.findall(r"[^\W\d_]", w))
    return max(1, l + 7 * d)

def tw(s):
    return font.getlength(s)

def vt(t):  # audio time -> video time
    return HOOK + (t - A0)

def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

events = []
for si, (seg, text) in enumerate(zip(segs, SCRIPT)):
    if text is None:
        continue
    words = text.upper().split()
    # map script words to whisper word timing by character fraction
    ww = seg["w"]
    lens = [wgt(w[0]) for w in ww]
    tot = sum(lens)
    marks = []  # (frac_start, time_start), final (1.0, end)
    c = 0
    for (wd, s, e), l in zip(ww, lens):
        marks.append((c / tot, s)); c += l
    marks.append((1.0, ww[-1][2]))
    def at(f):
        for (f0, t0), (f1, t1) in zip(marks, marks[1:]):
            if f <= f1:
                return t0 + (t1 - t0) * (f - f0) / max(1e-9, f1 - f0)
        return marks[-1][1]
    sl = [wgt(w) for w in words]
    st = sum(sl)
    wt = []
    c = 0
    for l in sl:
        wt.append(at(c / st)); c += l
    wend = ww[-1][2]
    # chunking
    chunks, cur = [], []
    for i, w in enumerate(words):
        cand = cur + [i]
        line = " ".join(words[j] for j in cand)
        if cur and (len(cand) > 3 or tw(line) > MAXW):
            chunks.append(cur); cur = [i]
        else:
            cur = cand
        if re.search(r"[,;:.]$", w):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    nxt = segs[si + 1]["s"] if si + 1 < len(segs) else wend + 0.3
    for ch in chunks:
        for k, wi in enumerate(ch):
            s = wt[wi]
            e = wt[ch[k + 1]] if k + 1 < len(ch) else (wt[wi + 1] if wi + 1 < len(words) else min(wend + 0.12, nxt))
            if s < A0:
                continue
            parts = []
            for j in ch:
                w = re.sub(r"(?<!\d)[.,;:!?„“”\"]|[.,;:!?„“”\"](?!\d)", "", words[j].replace("{", "").replace("}", ""))
                if j == wi:
                    parts.append(r"{\c&H2828F0&}" + w + r"{\c&HFFFFFF&}")
                else:
                    parts.append(w)
            txt = " ".join(parts); plain = re.sub(r"\{[^}]*\}", "", txt); wpx = tw(plain)
            if wpx > 1040 and "-" in plain:
                txt = txt.replace("-", "-\\N"); wpx = max(tw(p_) for p_ in (plain.split("-")[0] + "-", plain.split("-")[1]))
            if wpx > 1040: txt = r"{\fs%d}" % int(FONT_PX * 1040 / wpx) + txt
            events.append((vt(s), vt(e), txt))

# close gaps inside a chunk is handled by using next word start; ensure no overlap
events.sort()
hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Sub,Inter ExtraBold,{FONT_PX},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,9,3,5,60,60,60,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
with open(SP + "/subs_ath.ass", "w") as f:
    f.write(hdr)
    for s, e, t in events:
        f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Sub,,0,0,0,,{{\\pos(540,1450)}}{t}\n")
print(len(events), "events; first:", events[0], "last:", events[-1])
