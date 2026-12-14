import json, re, sys
from PIL import ImageFont
SP = "/tmp/claude-0/s/159616377518/scratchpad"; MIL = SP + "/mil"
FONT_PX = 96; MAXW = 960
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", FONT_PX)
# (text as the narrator says it, segment start, segment end) — spans from whisper segments
SEGS = [
 ("Fünf Stars, die Millionen verdienen konnten, aber aus Überzeugung darauf verzichtet haben.", 0.00, 5.10),
 ("Platz fünf Michael Jordan", 5.20, 6.82),
 ("Ihm wurden fast eine Million Dollar pro Jahr für Werbung für Dosenbohnen angeboten.", 6.82, 11.46),
 ("Doch er lehnte ab.", 11.62, 12.36),
 ("Jordan wollte kein Produkt bewerben, das er selbst nicht aß.", 12.56, 15.64),
 ("Er wollte die Menschen nicht zum Kauf von etwas überreden, an das er selbst nicht glaubte.", 15.72, 19.80),
 ("Platz vier Shaquille O'Neal", 19.86, 21.62),
 ("Seiner eigenen Erzählung zufolge bot Reebok ihm einen Vertrag über 40 Millionen Dollar an.", 21.62, 27.00),
 ("Doch eines Tages erzählte ihm eine Frau, dass sie sich teure Turnschuhe für ihre Kinder nicht leisten konnte.", 27.02, 32.30),
 ("Shaq entschied sich daraufhin gegen den Deal und wollte stattdessen erschwingliche Schuhe für ganz normale Familien anbieten.", 32.42, 38.64),
 ("Platz drei ZZ Top", 38.76, 40.38),
 ("Der Band wurde eine Million Dollar für einen Werbevertrag mit Gillette angeboten.", 40.38, 44.58),
 ("Doch es gab eine ungewöhnliche Bedingung.", 44.70, 46.60),
 ("Die Musiker sollten ihre berühmten Bärte abrasieren.", 46.68, 49.52),
 ("Sie lehnten ab.", 49.64, 50.26),
 ("Ihre Bärte waren längst Teil ihrer Identität.", 50.44, 52.88),
 ("Und für Werbegeld wollten sie ihr Markenzeichen nicht aufgeben.", 53.00, 55.98),
 ("Platz zwei", 56.10, 56.80),
 ("Amitabh Bachchan", 56.80, 57.94),
 ("Der indische Schauspieler beendete seine Zusammenarbeit mit einer Pan-Massala-Marke und zahlte sein Honorar zurück,", 57.94, 64.08),
 ("nachdem er erfahren hatte, dass sein Gesicht für die Werbung für dieses Produkt verwendet wurde.", 64.32, 68.90),
 ("Er wollte nicht dabei helfen, ein Produkt zu bewerben, das er für gesundheitsschädlich hielt.", 68.98, 73.18),
 ("Platz eins", 73.26, 74.20),
 ("George Clooney", 74.20, 75.30),
 ("Ihm wurden 35 Millionen Dollar für nur einen einzigen Drehtag für eine Fluggesellschaft angeboten.", 75.30, 81.02),
 ("Doch nach einem Gespräch mit seiner Frau lehnte er ab.", 81.12, 83.56),
 ("Ihm bereitete die Verbindung des Unternehmens zu einem Land Sorgen, dessen Menschenrechtsbilanz er kritisch sah.", 83.56, 89.44),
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
with open(MIL + "/subs_mil.ass", "w") as f:
    f.write(hdr)
    for s, e, t in events: f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Sub,,0,0,0,,{{\\pos(540,1450)}}{t}\n")
print(len(events), "events")
