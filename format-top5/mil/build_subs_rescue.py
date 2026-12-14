import json, re, sys
from PIL import ImageFont
SP = "/tmp/claude-0/s/159616377518/scratchpad"; MIL = SP + "/rescue"
FONT_PX = 96; MAXW = 960
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", FONT_PX)
# (text as the narrator says it, segment start, segment end) — spans from whisper segments
SEGS = [
 ("Fünf Prominente, die im echten Leben Menschen das Leben gerettet haben.", 0.00, 4.16),
 ("Platz fünf Clint Eastwood", 4.16, 5.84),
 ("Während eines Abendessens begann plötzlich ein Mann zu ersticken.", 5.84, 9.24),
 ("Ein Stück Käse steckte ihm im Hals.", 9.24, 11.04),
 ("Clint erkannte sofort, was los war, stellte sich hinter ihn und führte das Heimlichmanöver durch.", 11.04, 15.96),
 ("Der Mann bekam wieder Luft und sagte später, Clint hat mir das Leben gerettet.", 15.96, 19.80),
 ("Platz vier Patrick Dempsey", 19.80, 21.40),
 ("Der Schauspieler bemerkte, wie in der Nähe seines Hauses ein Auto verunglückte und auf dem Dach landete.", 21.40, 26.80),
 ("Im Wagen saß ein Jugendlicher, der zwischen den Trümmern feststeckte.", 26.80, 30.12),
 ("Dempsey holte ein Brecheisen, half dabei, die Tür zu öffnen, befreite den Jungen und rief den Rettungsdienst.", 30.12, 36.04),
 ("Der Jugendliche konnte später kaum glauben, wer ihn gerettet hatte.", 36.04, 39.32),
 ("Platz drei Kate Winslet", 39.32, 40.88),
 ("Während ihres Aufenthalts auf der Insel des Milliardärs Richard Branson brach nach einem Blitzeinschlag ein schweres Feuer aus.", 40.88, 47.64),
 ("In dem brennenden Haus befand sich Bransons 90-jährige Mutter.", 47.64, 50.96),
 ("Kate half dabei, die ältere Frau aus dem Gebäude zu bringen und auch anderen Gästen bei der Flucht zu helfen.", 50.96, 56.16),
 ("Platz zwei Harrison Ford", 56.20, 57.88),
 ("Der Schauspieler beteiligte sich mit seinem eigenen Hubschrauber an der Suche nach einem vermissten 13-jährigen Pfadfinder in der Nähe des Yellowstone-Nationalparks.", 57.88, 66.68),
 ("Der Junge hatte eine Nacht allein im kalten Wald verbracht.", 66.68, 69.64),
 ("Nach stundenlanger Suche entdeckte Ford ihn und brachte ihn persönlich in Sicherheit.", 69.64, 74.08),
 ("Und Platz eins Jamie Foxx", 74.08, 76.20),
 ("Als er einen schweren Unfall in der Nähe seines Hauses hörte, rannte der Schauspieler sofort nach draußen.", 76.20, 81.56),
 ("In einem umgestürzten, brennenden Auto war der Fahrer eingeklemmt.", 81.56, 85.16),
 ("Gemeinsam mit einem Augenzeugen, der Rettungssanitäter war, half Foxx, den Mann aus dem Wagen zu ziehen.", 85.16, 90.44),
 ("Nur Sekunden, bevor das Auto vollständig in Flammen aufging.", 90.44, 93.84),
]
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 1e9
def wgt(w):
    d = len(re.findall(r"\d", w)); l = len(re.findall(r"[^\W\d_]", w)); return max(1, l + 7 * d)
def tw(s): return font.getlength(s)
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
events = []
for si, (text, s0, s1) in enumerate(SEGS):
    if s0 >= LIMIT: break
    words = text.upper().split(); lens = [wgt(w) for w in words]; tot = sum(lens)
    wt = []; c = 0
    for l in lens: wt.append(s0 + (s1 - s0) * c / tot); c += l
    chunks, cur = [], []
    for i, w in enumerate(words):
        cand = cur + [i]; line = " ".join(words[j] for j in cand)
        if cur and (len(cand) > 3 or tw(line) > MAXW): chunks.append(cur); cur = [i]
        else: cur = cand
        if re.search(r"[,;:.]$", w): chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for ch in chunks:
        for k, wi in enumerate(ch):
            s = wt[wi]; e = wt[ch[k + 1]] if k + 1 < len(ch) else (wt[wi + 1] if wi + 1 < len(words) else s1 + 0.1)
            parts = []
            for j in ch:
                w = re.sub(r"(?<!\d)[.,;:!?„“”\"]|[.,;:!?„“”\"](?!\d)", "", words[j])
                parts.append(r"{\c&H2828F0&}" + w + r"{\c&HFFFFFF&}" if j == wi else w)
            txt = " ".join(parts); plain = re.sub(r"\{[^}]*\}", "", txt)
            if tw(plain) > 1040 and "-" in plain:
                i_ = txt.rfind("-"); txt = txt[:i_ + 1] + "\\N" + txt[i_ + 1:]; plain = max(plain[:plain.rfind("-") + 1], plain[plain.rfind("-") + 1:], key=tw)
            if tw(plain) > 1040: txt = r"{\fs%d}" % int(FONT_PX * 1040 / tw(plain)) + txt
            events.append((s, e, txt))
events.sort()
for i_ in range(len(events) - 1):
    if events[i_][1] > events[i_ + 1][0]: events[i_] = (events[i_][0], events[i_ + 1][0], events[i_][2])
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
with open(MIL + "/subs_rescue.ass", "w") as f:
    f.write(hdr)
    for s, e, t in events: f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Sub,,0,0,0,,{{\\pos(540,1450)}}{t}\n")
print(len(events), "events")
