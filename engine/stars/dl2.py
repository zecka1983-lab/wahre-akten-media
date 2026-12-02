import json, time, urllib.parse, urllib.request, re, os, hashlib
d = json.load(open("cand.json")); UA = {"User-Agent": "history-shorts-research/1.0 (educational video project)"}
os.makedirs("more", exist_ok=True); cred = []
bad = re.compile(r"&| and |,.*,|with |Pritzker|Redeem|medalists|Liukin|Phelps|volleyball|Obama|Pelosi|Schultz|Rowling|Busia|Poitier|School|toilet|Holzfigur|Expendab|Tessa|Schwarzenegger|Bryce|Zoe|Hands|Star on|Walk of Fame|Grauman|horton|Once Bitten|\.gif|\.png", re.I)
for k, L in d.items():
    n = 0
    for r in L:
        if n >= 9: break
        t = r["title"][5:]
        if bad.search(t): continue
        name = t.replace(" ", "_"); q = urllib.parse.quote(name); h = hashlib.md5(name.encode()).hexdigest()
        tw = 1280 if r["w"] >= 1280 else None
        if not tw: continue
        url = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{tw}px-{q}"
        out = f"more/{k}_{n}.jpg"
        if not os.path.exists(out):
            ok = False
            for a in range(3):
                try:
                    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
                    if len(data) > 20000: open(out, "wb").write(data); ok = True; break
                except Exception as e: err = str(e)
                time.sleep(10)
            if not ok: print("FAIL", t, err, flush=True); continue
            time.sleep(5)
        cred.append(f"{t} – {r['artist']} ({r['lic']})"); print("ok", out, t[:60], flush=True); n += 1
open("credits_more.txt", "w").write("\n".join(cred))
