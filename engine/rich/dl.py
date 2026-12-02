import json, time, urllib.parse, urllib.request, re, os
d = json.load(open("cand.json"))
pick = {
 "musk": ["Elon Musk (54348704457)", "Elon Musk 2011 Shankbone", "Elon Musk, Tesla Factory, Fremont", "Bloomberg Risk Takers Elon Musk", "Elon Musk (12271217906)"],
 "bezos": ["Jeff Bezos' iconic laugh", "Jeff Bezos Unveils Blue Origin Lunar Lander", "Jeff Bezos at Amazon Spheres Grand Opening in Seattle - 2018 (390", "Jeff Bezos-171027-F-DC888001"],
 "page": ["Larry Page in the European Parliament, 17.06.2009.jpg", "Charlie Rose, Larry Page,TED 2014", "Larry Page (362236268)", "Larry Page (2829464907)"],
 "brin": ["Sergey Brin Ted 2010.jpg", "Sergey Brin (50910682)", "Sergey Brin at Google Developer Day", "Google Co-Founder Sergey Brin Watches"],
 "zuck": ["Facebook CEO Mark Zuckerberg (34719563482)", "Facebook F8 2017 San Jose Mark Zuckerberg", "Mark Zuckerberg (16756454409)", "Mark Zuckerberg (7985194652)"],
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
