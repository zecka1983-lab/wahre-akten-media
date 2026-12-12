import json, re
from PIL import ImageFont

SP = "/tmp/claude-0/s/159616377518/scratchpad"
A0 = 0.0
HOOK = 0.0
FONT_PX = 96
MAXW = 960
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", FONT_PX)

SCRIPT = [
 ("Fünf berühmte Menschen verschwanden spurlos.", [0]),
 ("Bis heute weiß niemand, was geschah.", [1]),
 ("Nummer fünf: Lord Lucan.", [2]),
 ("1974 verschwand der britische Aristokrat, nachdem das Kindermädchen ermordet und seine Frau verletzt worden war.", [3, 4]),
 ("Lucan galt als Verdächtiger, doch vor einem Prozess verschwand er.", [5]),
 ("Bis heute fehlt jede Spur.", [6]),
 ("Nummer vier: Michael Rockefeller.", [7, 8]),
 ("1961 reiste der Sohn eines US-Politikers nach Neuguinea.", [9]),
 ("Als sein Boot kenterte, schwamm er zum Ufer.", [10]),
 ("Danach sah ihn niemand wieder.", [11]),
 ("Sein Schicksal bleibt ungeklärt.", [12]),
 ("Nummer drei: Jim Thompson.", [13, 14]),
 ("Der Amerikaner machte thailändische Seide weltberühmt.", [15]),
 ("1967 ging er in Malaysia im Wald spazieren und kehrte nie zurück.", [16]),
 ("Die Suche blieb erfolglos.", [17]),
 ("Nummer zwei: Sean Flynn.", [18, 19]),
 ("Der Sohn des Schauspielers Errol Flynn arbeitete als Kriegsfotograf.", [20]),
 ("1970 verschwand er mit Dana Stone während des Krieges in Kambodscha.", [21]),
 ("Beide blieben verschollen.", [22]),
 ("Nummer eins: Percy Fawcett.", [23, 24]),
 ("1925 zog der britische Forscher mit seinem Sohn in den Amazonas, um die Stadt Z zu finden.", [25]),
 ("Die Expedition verschwand.", [26]),
 ("Niemand klärte, was geschah.", [27]),
 ("Fünf Menschen.", [28]),
 ("Fünf rätselhafte Schicksale.", [29]),
 ("Was ist wirklich passiert?", [30]),
 ("Bis heute ohne Antwort.", [31]),
]
_raw = json.load(open(SP + "/words_miss.json"))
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
Style: Sub,Inter ExtraBold,{FONT_PX},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,9,3,5,60,60,60,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
with open(SP + "/subs_miss.ass", "w") as f:
    f.write(hdr)
    for s, e, t in events:
        f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Sub,,0,0,0,,{{\\pos(540,1450)}}{t}\n")
print(len(events), "events; first:", events[0], "last:", events[-1])
