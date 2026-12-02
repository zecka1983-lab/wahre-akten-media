"""timeline (draft or final) -> data.js : image segments, subtitles, chapter cards, labels"""
import json, sys, re
tl = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "timeline_draft.json"))
sc = json.load(open("script.json")); P = json.load(open("prompts.json"))
MAP = {"b4": ["footprints"], "b7": ["lantern_stairs", "attic"], "m2": ["h1"], "e4": ["hellseher"], "e5": ["hellseher"],
       "z2": ["memorial"], "v4": ["v2"], "h4": ["h4", "farm_snow"], "b5": ["b5", "footprints"], "m3": ["chimney"], "m5": ["m5", "door_knock"], "b2": ["fig_bedroom"], "b3": ["fig_corridor"], "b7": ["lantern_stairs", "fig_attic"], "a6": ["fig_forest"], "n4": ["n4", "fig_barn"], "m8": ["fig_window"], "b7": ["lantern_stairs", "attic"], "b7b": ["fig_attic"], "a2b": ["n6"], "a5b": ["v2"], "e1b": ["det"], "e2b": ["h1"], "e5b": ["funeral"], "v9": ["woman1951"], "v10": ["arrest"], "v11": ["grave_old"], "v12": ["v8"], "z2b": ["book"], "q1": ["h3"], "q2": ["m4"], "q3": ["e2"], "q4": ["n1", "fig_forest"], "q5": ["footprints", "attic"], "q6": ["fig_corridor"]}
LABEL = {"h4": ["HINTERKAIFECK", "Der Mörder, der blieb", "title"], "a1": ["OBERBAYERN", "Frühjahr 1922"], "a3": ["ANDREAS GRUBER", "63 Jahre · Bauer"],
         "a4": ["VIKTORIA GABRIEL", "35 · mit Cäzilia (7) und Josef (2)"], "b1": ["HERBST 1921", "Die Magd kündigt"], "b4": ["ENDE MÄRZ 1922", "Spuren im Schnee"],
         "n1": ["31. MÄRZ 1922", "Maria Baumgartner, die neue Magd"], "m5": ["SAMSTAG, 1. APRIL", ""], "m6": ["MONTAG, 3. APRIL", ""], "m7": ["DIENSTAG, 4. APRIL", ""],
         "e3": ["DIE TATWAFFE", "Eine Reuthaue"], "v2": ["VERDÄCHTIGER 1", "Lorenz Schlittenbauer · der Nachbar"],
         "v5": ["VERDÄCHTIGER 2", "Karl Gabriel · Viktorias Ehemann"], "z1": ["1923", "Der Hof wird abgerissen"], "z3": ["2007", "Polizeischüler rollen den Fall neu auf"], "e1b": ["GEORG REINGRUBER", "Oberinspektor · München"], "v8": ["VERDÄCHTIGE 3", "Die Brüder Gump"], "v9": ["1951", "Ein Geständnis auf dem Sterbebett"], "z2b": ["2006", "Roman „Tannöd“"]}
segs, subs, chap, labels = [], [], [], []
L = tl["lines"]
for i, l in enumerate(L):
    t0 = 0 if i == 0 else segs[-1]["t1"]; t1 = L[i + 1]["start"] - 0.25 if i + 1 < len(L) else tl["duration"]
    imgs = MAP.get(l["id"], [l["id"]]); imgs = [x for x in imgs if x in P] or ["farm_snow"]
    step = (t1 - t0) / len(imgs)
    for k, im in enumerate(imgs): segs.append({"t0": round(t0 + k * step, 3), "t1": round(t0 + (k + 1) * step, 3), "img": im})
    # subtitles: split into sentences/chunks <= 9 words, time by chars (or by words if available)
    words = l.get("words")
    parts = re.findall(r"[^.!?–:]+[.!?–:]?", l["text"])
    chunks = []
    for p in parts:
        w = p.split()
        while w: chunks.append(" ".join(w[:9])); w = w[9:]
    tot = sum(len(c) for c in chunks); t = l["start"]; dur = l["end"] - l["start"]
    for c in chunks:
        d = dur * len(c) / tot; subs.append({"t0": round(t, 3), "t1": round(t + d, 3), "text": c.strip()}); t += d
    if l["id"] in LABEL: labels.append({"t": l["start"], "a": LABEL[l["id"]][0], "b": LABEL[l["id"]][1], "kind": LABEL[l["id"]][2] if len(LABEL[l["id"]]) > 2 else "lab"})
ci = {c["id"]: (k, c["name"]) for k, c in enumerate(sc["chapters"])}
seen = set()
for l in L:
    if l["chapter"] not in seen and l["chapter"] != "c0":
        seen.add(l["chapter"]); k, n = ci[l["chapter"]]; chap.append({"t": round(l["start"] - 1.4, 3), "n": k, "name": n})
    seen.add(l["chapter"])
for lb in labels:
    for ch in chap:
        if ch["t"] - 0.5 <= lb["t"] < ch["t"] + 3.2: lb["t"] = round(ch["t"] + 3.0, 3)
STING = ["b5", "b9", "m2", "m8", "n6", "z5", "h1", "b7b", "q6"]
sting = [l["start"] for l in L if l["id"] in STING]
steps = [[l["start"], l["end"]] for l in L if l["id"] in ("b2", "b7", "b7b", "m8")]
open("data.js", "w").write("window.D=" + json.dumps({"sting": sting, "steps": steps, "duration": tl["duration"], "segs": segs, "subs": subs, "chap": chap, "labels": labels}, ensure_ascii=False) + ";")
print(len(segs), "segs", len(subs), "subs", tl["duration"])
