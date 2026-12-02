import json, time, urllib.parse, urllib.request, re, os
d = json.load(open("cand.json"))
pick = {
 "pratt": ["Chris Pratt (28045470154) (cropped)", "Chris Pratt (43672959202) (cropped)", "Chris Pratt 2009.jpg", "Chris Pratt (28046106184) (cropped)"],
 "swank": ["Hilary Swank at 28th Tokyo International Film Festival (cropped)", "Hilary Swank at 2008 Oscars", "Hilary Swank 2011 AA", "Hilary Swank at 2007 Golden Globe"],
 "carrey": ["Jim Carrey 2020 cropped", "Jim-Carrey-2008 (cropped)", "Jim Carrey, 2010 (cropped)", "Jim Carrey horton hears a who 2008-crop"],
 "stallone": ["Sylvester Stallone (210610105) (cropped)", "Sylvester Stallone (1984) 2", "Sylvester-Stallone-2014-3", "Sylvester Stallone (4971502072)"],
 "oprah": ["Oprah Winfrey October 2014", "Oprah Winfrey close-up (cropped)", "Oprah Winfrey at 2011 TCA", "Oprah Winfrey 2016 (cropped)"],
}
UA = {"User-Agent": "history-shorts-research/1.0 (educational video project)"}
credits = []
for k, keys in pick.items():
    n = 0
    for key in keys:
        r = next((r for r in d[k] if key in r["title"]), None)
        if not r: print("miss", k, key); continue
        tw = 1920 if r["w"] >= 1920 else (1280 if r["w"] >= 1280 else 960)
        if r["w"] <= 960: tw = None
        name = r["title"][5:].replace(" ", "_"); q = urllib.parse.quote(name)
        h = __import__("hashlib").md5(name.encode()).hexdigest()
        url = f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{tw}px-{q}" if tw else f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{r['w']}px-{q}"
        if name.lower().endswith(".png") and tw: url += ""
        out = f"cand/{k}_{n}.jpg"
        for a in range(4):
            try:
                data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
                if len(data) > 20000: open(out, "wb").write(data); break
            except Exception as e: err = str(e)
            time.sleep(12)
        else: print("FAIL", k, key, err); continue
        credits.append(f"{r['title'][5:]} – {r['artist']} ({r['lic']})"); print("ok", out, tw, flush=True); n += 1
        time.sleep(7)
open("credits.txt", "w").write("\n".join(credits))
