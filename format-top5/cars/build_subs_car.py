import json, re
from PIL import ImageFont

SP = "/tmp/claude-0/s/159616377518/scratchpad"
A0 = 0.0
HOOK = 0.0
FONT_PX = 96
MAXW = 960
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", FONT_PX)

SCRIPT = [
 ("Die fünf verrücktesten Autos der Welt!", [0]),
 ("Platz fünf der Peel P50", [1]),
 ("Das ist kein Spielzeug, sondern ein echtes Mini-Auto mit nur einem Sitz und drei Rädern.", [2]),
 ("Neben einem normalen Auto wirkt er winzig.", [3]),
 ("Er gilt sogar als eines der kleinsten Serienautos der Geschichte.", [4]),
 ("Und das Verrückteste: Das Original hatte keinen Rückwärtsgang!", [5]),
 ("Platz vier der Lamborghini Egoista", [6]),
 ("Stell dir einen Lamborghini vor, in dem nur eine Person Platz hat.", [7]),
 ("Sein Design erinnert an einen Kampfjet, und das Cockpit sieht aus wie in einem Flugzeug.", [8]),
 ("Das ist eines der außergewöhnlichsten Konzeptautos der italienischen Marke.", [9]),
 ("Platz drei der BMW GINA", [10]),
 ("Das Unglaublichste an diesem Auto ist seine Karosserie!", [11]),
 ("Statt herkömmlicher Metallteile besteht die Außenhaut aus einem speziellen, flexiblen Stoff.", [12]),
 ("Ein bewegliches Gerüst darunter kann ihre Form verändern.", [13]),
 ("So etwas sieht man wirklich nicht alle Tage.", [14]),
 ("Platz zwei der Mercedes-Benz VISION AVTR", [15]),
 ("Dieses Konzeptauto hat ungewöhnliche Kugelräder und bewegliche Elemente am Heck, die an Schuppen erinnern.", [16]),
 ("Es sieht aus, als wäre es direkt aus einem Science-Fiction-Film gekommen.", [17]),
 ("Platz eins der Bugatti Bolide", [18]),
 ("Ein echter Rennstrecken-Monsterwagen mit W16-Motor und extremer Aerodynamik.", [19]),
 ("Dieses Auto wurde für die Rennstrecke entwickelt,", [20]),
 ("nicht für normale Straßen in der Stadt.", [21]),
 ("Welches dieser Autos würdet ihr gerne einmal live sehen?", [22]),
]
_raw = json.load(open(SP + "/car/words_car2.json"))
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
with open(SP + "/car/subs_car.ass", "w") as f:
    f.write(hdr)
    for s, e, t in events:
        f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Sub,,0,0,0,,{{\\pos(540,1450)}}{t}\n")
print(len(events), "events; first:", events[0], "last:", events[-1])
