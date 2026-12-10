import json, re
from PIL import ImageFont

SP = "/tmp/claude-0/s/159616377518/scratchpad"
A0 = 0.0
HOOK = 0.0
FONT_PX = 96
MAXW = 960
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", FONT_PX)

SCRIPT = [
 "Fünf Prominente, die unglaubliche Familiengeheimnisse hatten.",
 "Jack Nicholson erfuhr mit 37 Jahren die Wahrheit.",
 "June, die er für seine Schwester hielt, war seine leibliche Mutter.",
 "Ethel May, die er Mutter nannte, war seine Großmutter.",
 "1974 deckten Journalisten des Magazins „Time“ das Geheimnis öffentlich auf.",
 "Liv Tyler glaubte, Todd Rundgren sei ihr Vater.",
 "Doch sie bemerkte die Ähnlichkeit mit Steven Tyler von Aerosmith.",
 "Später erfuhr sie: Er ist ihr leiblicher Vater.",
 "Ihre Mutter Bebe Buell hatte ihr die Wahrheit verschwiegen.",
 "2010 entdeckte Oprah Winfrey, dass sie eine Halbschwester namens Patricia hatte.",
 "Ihre Mutter hatte Patricia 1963 zur Adoption freigegeben.",
 "Oprah wusste nichts von ihr.",
 "Jahrzehnte später fanden die Schwestern zueinander.",
 "Michael Caine erfuhr als Erwachsener von seinem älteren Halbbruder David.",
 "Dieser lebte in einer Pflegeeinrichtung.",
 "Ihre Mutter besuchte ihn jahrelang heimlich.",
 "Woody Harrelsons Vater Charles wurde wegen Mordes an einem Bundesrichter verurteilt.",
 "Woody wuchs ohne ihn auf, nahm später Kontakt zu ihm auf und besuchte ihn im Gefängnis.",
 "Manche Familiengeheimnisse bleiben jahrzehntelang verborgen.",
]

segs = json.load(open(SP + "/words_s3.json"))
assert len(segs) == len(SCRIPT), (len(segs), len(SCRIPT))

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
                w = re.sub(r"[.,;:!?„“”\"]", "", words[j].replace("{", "").replace("}", ""))
                if j == wi:
                    parts.append(r"{\c&H2828F0&}" + w + r"{\c&HFFFFFF&}")
                else:
                    parts.append(w)
            events.append((vt(s), vt(e), " ".join(parts)))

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
Style: Sub,Inter,{FONT_PX},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,6,3,5,60,60,60,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
with open(SP + "/subs_s3b.ass", "w") as f:
    f.write(hdr)
    for s, e, t in events:
        f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Sub,,0,0,0,,{{\\pos(540,1450)}}{t}\n")
print(len(events), "events; first:", events[0], "last:", events[-1])
