"""timeline (draft or final) -> data.js : image segments, subtitles, chapter cards, labels"""
import json, sys, re, os
tl = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "timeline_draft.json"))
sc = json.load(open(os.environ.get("SCRIPT", "script.json")))
LABEL = {"h1": ["JULI 2015", "Südwestkirchhof Stahnsdorf"], "f3": ["FRATERNITAS SATURNI", "Okkulte Loge"], "f4": ["1931", "Murnau stirbt mit 42"], "f6": ["JULI 2015", "Die Gruft wird geöffnet"], "s5b": ["2000", "Shadow of the Vampire"], "h4": ["NOSFERATU", "Der geklaute Dracula", "title"], "a1": ["BERLIN", "1921"], "a2": ["PRANA FILM", "Enrico Dieckmann & Albin Grau"],
 "a3": ["ALBIN GRAU", "Produzent · Okkultist"], "b1": ["BRAM STOKER", "„Dracula“ · 1897"], "b3": ["DRACULA → ORLOK", "Harker → Hutter · London → Wisborg"],
 "d1": ["F. W. MURNAU", "Regisseur"], "s2": ["MAX SCHRECK", "als Graf Orlok"], "p1": ["4. MÄRZ 1922", "Premiere in Berlin"], "p3": ["PLEITE", "Prana Film · nur ein Film"],
 "w1": ["FLORENCE STOKER", "Witwe von Bram Stoker"], "w4": ["1925 · DAS URTEIL", "Alle Kopien vernichten"], "x4": ["1979 · 2024", "Herzog · Eggers"], "y3": ["DIE NEUE REGEL", "Tod im Sonnenlicht"]}
segs, subs, chap, labels = [], [], [], []
L = tl["lines"]
import os
segs = json.load(open(os.environ.get("SEGS", "segs.json")))
SHORT = os.environ.get("SHORT")
for i, l in enumerate(L):
    # subtitles: split into sentences/chunks <= 9 words, time by chars (or by words if available)
    words = l.get("words")
    if SHORT and words:
        for k in range(0, len(words), 3):
            g = words[k:k + 3]; subs.append({"t0": g[0][1] - 0.05, "t1": (words[k + 3][1] - 0.05) if k + 3 < len(words) else g[-1][2] + 0.25, "text": " ".join(x[0] for x in g), "w": g})
        chunks = []
    parts = re.findall(r"[^.!?–:]+[.!?–:]?", l["text"])
    chunks = []
    for p in parts:
        w = p.split()
        while w: chunks.append(" ".join(w[:9])); w = w[9:]
    if SHORT and words: pass
    tot = sum(len(c) for c in chunks) or 1; t = l["start"]; dur = l["end"] - l["start"]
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
if SHORT: chap = []; labels = []
STING = ["h1", "h3", "w4", "x1", "f6", "f8", "y3", "m8", "b5", "b7b", "b9"]
sting = [l["start"] for l in L if l["id"] in STING]
open(os.environ.get("OUT", "data.js"), "w").write("window.D=" + json.dumps({"foot": os.environ.get("FOOT"), "top": os.environ["TOP"].split("|") if os.environ.get("TOP") else None, "sting": sting, "steps": [], "film": 1, "duration": tl["duration"], "segs": segs, "subs": subs, "chap": chap, "labels": labels}, ensure_ascii=False) + ";")
print(len(segs), "segs", len(subs), "subs", tl["duration"])
