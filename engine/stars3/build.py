"""timeline (stars) + photo pools -> data.js (fast-cut shots, ranks, names, labels, money, captions)"""
import json, glob, os, re
tl = json.load(open("../stars/timeline.json")); L = {l["id"]: l for l in tl["lines"]}; F = json.load(open("faces.json"))
norm = lambda w: re.sub(r"[^a-zäöüß0-9]", "", w.lower())
def Wt(i, w, n=0):
    k = 0
    for x in L[i]["words"]:
        if norm(x[0]).startswith(norm(w)):
            if k == n: return x[1]
            k += 1
    raise KeyError(i + " " + w)
S = lambda i: L[i]["start"]; E = lambda i: L[i]["end"]
STARS = ["pratt", "swank", "carrey", "stallone", "oprah"]
pool = {s: [os.path.basename(f)[:-4] for f in sorted(glob.glob(f"img/{s}_*.jpg")) if F.get(os.path.basename(f)[:-4])] for s in STARS}
BAD = set(json.load(open("bad.json"))) if os.path.exists("bad.json") else set()
for s in STARS: pool[s] = [p for p in pool[s] if p not in BAD]
cur = {s: 0 for s in STARS}
def star(s):
    p = pool[s][cur[s] % len(pool[s])]; cur[s] += 1; return p
plan = []  # (t0, visual)
def add(t, v): plan.append((round(t - 0.05, 3), v))
add(0.05, "hk_leash"); add(1.05, "hk_wallet"); add(1.6, "hk_carsleep"); add(2.15, "SPLIT"); add(Wt("h1", "hund") - 0.1, "dog"); add(Wt("h1", "verkaufen") + 0.3, "hk_leash"); add(Wt("h1", "geld") - 0.1, "money")
add(S("h2"), "car_night"); add(Wt("h2", "platz"), "sacks")
add(S("p5"), "S:pratt"); add(Wt("p5", "hawaii"), "van"); add(Wt("p5", "kellner"), "diner"); add(Wt("p5", "genau"), "S:pratt"); add(Wt("p5", "heute"), "S:pratt")
add(S("p4"), "S:swank"); add(Wt("p4", "los"), "hollywood"); add(Wt("p4", "anfang"), "car_night"); add(Wt("p4", "später"), "S:swank")
add(S("p3"), "S:carrey"); add(Wt("p3", "lebte"), "vwbus"); add(Wt("p3", "fünfzehn"), "factory"); add(Wt("p3", "fabrik"), "S:carrey")
add(S("p2"), "S:stallone"); add(Wt("p2", "pleite"), "dog"); add(Wt("p2", "fünfzig"), "money"); add(Wt("p2", "dann"), "script"); add(Wt("p2", "rocky"), "S:stallone"); add(Wt("p2", "den"), "dog"); add(Wt("p2", "fünfzehntausend"), "S:stallone")
add(S("p1"), "S:oprah"); add(Wt("p1", "armut"), "sacks"); add(Wt("p1", "kind"), "S:oprah"); add(Wt("p1", "kleider"), "sacks"); add(Wt("p1", "heute"), "S:oprah")
add(S("cta"), "hollywood")
plan.sort(); END = tl["duration"]
# split long person shots into ~2s sub-shots with the next photo of the same star
shots = []
for k, (t0, v) in enumerate(plan):
    t1 = plan[k + 1][0] if k + 1 < len(plan) else END
    n = max(1, round((t1 - t0) / 3.5)) if v.startswith("S:") else 1
    for j in range(n):
        fr = [0] + [ (j2 + (0.12 if j2 % 2 else -0.12)) / n for j2 in range(1, n)] + [1]; a = t0 + (t1 - t0) * fr[j]; b = t0 + (t1 - t0) * fr[j + 1]
        if v.startswith("S:"): img = star(v[2:]); kind = "person"
        elif v == "SPLIT": img = "hk_van"; kind = "split"
        else: img = v; kind = "broll"
        shots.append({"t0": round(a, 3), "t1": round(b, 3), "img": img, "kind": kind, "face": F.get(img)})
ranks = [{"t": S(f"p{n}") - 0.05, "n": n} for n in (5, 4, 3, 2, 1)]
NM = [("p5", "chris", "Chris Pratt", "Guardians of the Galaxy · Jurassic World"), ("p4", "hilary", "Hilary Swank", "Zwei Oscars"), ("p3", "jim", "Jim Carrey", "Die Maske · Der Grinch"),
      ("p2", "sylvester", "Sylvester Stallone", "Rocky · Rambo"), ("p1", "oprah", "Oprah Winfrey", "TV-Legende · Milliardärin")]
def nxt(t): return min([s["t0"] for s in shots if s["t0"] > t + 0.3] + [END])
names = [{"t": Wt(i, w) - 0.1, "t1": min(Wt(i, w) + 2.4, nxt(Wt(i, w))) - 0.05, "name": n, "role": r} for i, w, n, r in NM]
lab = lambda a, b, t0, t1: {"a": a, "b": b, "t": t0, "t1": t1}
labels = [lab("MIT 19 IM VAN", "Hawaii", Wt("p5", "hawaii") - .05, Wt("p5", "kellner") - .1), lab("KELLNER", "Hier wurde er entdeckt", Wt("p5", "kellner") - .05, Wt("p5", "heute") - .1),
          lab("SCHLAFEN IM AUTO", "Los Angeles", Wt("p4", "anfang") - .05, Wt("p4", "später") - .1), lab("2× OSCAR", "Boys Don't Cry · Million Dollar Baby", Wt("p4", "später") - .05, E("p4") + .2),
          lab("LEBEN IM VW-BUS", "Kanada", Wt("p3", "lebte") - .05, Wt("p3", "fünfzehn") - .1), lab("MIT 15 · PUTZKRAFT", "Nach der Schule in der Fabrik", Wt("p3", "fünfzehn") - .05, E("p3") + .2),
          lab("„ROCKY“", "Sein Drehbuch", Wt("p2", "rocky") - .1, Wt("p2", "den") - .1), lab("KLEIDER AUS", "Kartoffelsäcken", Wt("p1", "kleider") - .05, Wt("p1", "heute") - .1)]
money = [{"label": "KONTOSTAND", "fmt": "$0", "val": 0, "t": 1.0, "t1": 1.58}, {"label": "KONTOSTAND", "fmt": "$0", "val": 0, "t": Wt("h1", "weil") - .1, "t1": E("h1") + .15},
         {"label": "HUND VERKAUFT FÜR", "fmt": "$#", "val": 50, "t": Wt("p2", "fünfzig") - .1, "t1": Wt("p2", "dann") - .1},
         {"label": "ZURÜCKGEKAUFT FÜR", "fmt": "$#", "val": 15000, "t": Wt("p2", "fünfzehntausend") - .1, "t1": E("p2") + .05},
         {"label": "HEUTE", "fmt": "MILLIARDÄRIN", "val": 0, "t": Wt("p1", "milliardärin") - .1, "t1": E("p1") + .05}]
stamps = [{"a": "VERKAUFT!", "t": 0.05, "t1": 1.02}, {"a": "VERKAUFT!", "t": Wt("h1", "verkaufen") + 0.3, "t1": Wt("h1", "geld") - 0.12}]
heads = [{"a": "5 STARS", "b": "die ganz unten waren", "t": S("h2") - .05, "t1": Wt("h2", "platz") - .1},
         {"a": "ÜBERRASCHT?", "b": "Schreib's in die Kommentare", "t": S("cta") - .05, "t1": END}]
caps = []
for l in tl["lines"]:
    w = l["words"]
    for k in range(0, len(w), 3):
        g = w[k:k + 3]; caps.append({"t0": g[0][1] - .05, "t1": (w[k + 3][1] - .05) if k + 3 < len(w) else g[-1][2] + .3, "w": g})
cred = "Fotos: Gage Skidmore u.a. via Flickr/Wikimedia (CC BY / CC BY-SA) · Illustrationen: KI"
open("data.js", "w").write("window.D=" + json.dumps({"stamps": stamps, "duration": END, "shots": shots, "ranks": ranks, "names": names, "labels": labels, "money": money, "heads": heads, "caps": caps, "credit": cred}, ensure_ascii=False) + ";")
print(len(shots), "shots", END, {s: len(pool[s]) for s in STARS})
