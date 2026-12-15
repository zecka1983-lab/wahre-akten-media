import json, re, sys
from PIL import ImageFont
SP = "/tmp/claude-0/s/159616377518/scratchpad"; MIL = SP + "/yen"
FONT_PX = 96; MAXW = 960
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", FONT_PX)
# (text as the narrator says it, segment start, segment end) — spans from whisper segments
SEGS = [
 ("Sieben Stars, die Donnie Yen besiegt hat, aber nur im Film.", 0.00, 3.72),
 ("Platz sieben Michael Woods", 3.72, 5.64),
 ("Woods setzt auf Akrobatik, schnelle Tritte und überraschende Angriffe.", 5.64, 9.92),
 ("Er wechselt ständig seine Position und versucht, Donnie Yen zu überraschen.", 9.92, 13.60),
 ("Doch Yen durchschaut seine Bewegungen und kontert mit präzisen Schlagkombinationen.", 13.60, 18.16),
 ("Platz sechs Hiroyuki Ikeuchi", 18.16, 20.60),
 ("Er spielt den japanischen General Miura, der es gewohnt ist, mit seiner Stärke zu gewinnen.", 20.60, 25.40),
 ("Doch gegen Ip Man funktioniert diese Taktik nicht.", 25.40, 27.92),
 ("Donnie Yen weicht den kraftvollen Angriffen aus, kontert blitzschnell und gewinnt schließlich den entscheidenden Kampf.", 27.96, 34.36),
 ("Platz fünf Wu Jing", 34.36, 36.24),
 ("Messer gegen Polizeischlagstock.", 36.24, 38.44),
 ("Wu Jing versucht, möglichst nah an seinen Gegner heranzukommen und einen entscheidenden Treffer zu landen.", 38.44, 43.80),
 ("Doch Donnie Yen kontrolliert die Distanz, blockt die Angriffe und lässt seinem Gegner kaum eine Chance.", 43.80, 49.20),
 ("Einer der spannendsten Kämpfe dieser Auswahl.", 49.20, 51.48),
 ("Platz vier Wang Bao Qiang", 51.48, 53.48),
 ("Seine Figur ist vor allem durch ihre Geschwindigkeit und Unberechenbarkeit gefährlich.", 53.48, 57.88),
 ("Er greift aus verschiedenen Richtungen an und lässt seinem Gegner kaum Zeit zum Durchatmen.", 57.88, 62.48),
 ("Doch Donnie Yen hält dem Druckstand und gewinnt schließlich das entscheidende Duell.", 62.48, 66.72),
 ("Platz drei Scott Adkins", 66.72, 68.88),
 ("Der amerikanische Soldat setzt auf rohe Kraft, militärisches Training und harte Schläge.", 68.88, 74.24),
 ("Doch Ip Man lässt sich nicht auf einen reinen Kraftkampf ein.", 74.24, 77.24),
 ("Er weicht aus, fängt die Angriffe ab und nutzt den Schwung seines Gegners gegen ihn selbst.", 77.24, 82.20),
 ("Am Ende gewinnt Donnie Yen.", 82.20, 84.00),
 ("Platz zwei Darren Shalavi", 84.00, 86.12),
 ("Er spielt den Boxer Twister, der für seine kraftvollen Schläge bekannt ist.", 86.12, 90.08),
 ("Seine Strategie, den Gegner auf Abstand halten und ihn gar nicht erst herankommen lassen.", 90.08, 94.36),
 ("Doch Ip Man hält dem Druckstand, verkürzt die Distanz und landet entscheidende Treffer.", 94.36, 99.20),
 ("Twister muss sich geschlagen geben.", 99.20, 100.92),
 ("Platz eins Sammo Hung", 100.92, 102.76),
 ("Doch hier gibt es keinen Sieger.", 102.76, 104.48),
 ("Ihr berühmter Kampf findet auf einem runden Tisch statt.", 104.48, 107.12),
 ("Jeder Angriff kann das Gleichgewicht zerstören und auf den Beinen zu bleiben wird zur eigenen Herausforderung.", 107.12, 112.64),
 ("Beide zeigen ihr Können.", 112.64, 113.92),
 ("Am Ende endet der Kampf unentschieden.", 113.92, 116.24),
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
with open(MIL + "/subs_yen.ass", "w") as f:
    f.write(hdr)
    for s, e, t in events: f.write(f"Dialogue: 0,{ts(s)},{ts(e)},Sub,,0,0,0,,{{\\pos(540,1450)}}{t}\n")
print(len(events), "events")
