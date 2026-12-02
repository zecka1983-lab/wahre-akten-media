import json, sys, time, urllib.parse, urllib.request, re
UA = {"User-Agent": "history-shorts-research/1.0 (educational video project)"}
def get(url):
    for a in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read().decode()
            if r.startswith('{'): return json.loads(r)
        except Exception as e: pass
        time.sleep(10 + a * 10)
    return None
people = {"pratt": "Chris Pratt", "swank": "Hilary Swank", "carrey": "Jim Carrey", "stallone": "Sylvester Stallone", "oprah": "Oprah Winfrey"}
out = {}
for k, name in people.items():
    q = urllib.parse.quote(f'intitle:"{name}" filetype:bitmap')
    d = get(f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srnamespace=6&srlimit=30&format=json&srsearch={q}")
    titles = [r["title"] for r in (d or {}).get("query", {}).get("search", [])]
    time.sleep(8)
    t = "|".join(titles[:30])
    d = get("https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=960&format=json&titles=" + urllib.parse.quote(t))
    res = []
    for p in (d or {}).get("query", {}).get("pages", {}).values():
        if "imageinfo" not in p: continue
        ii = p["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = m.get("LicenseShortName", {}).get("value", "")
        art = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", ""))[:60].strip()
        if not re.search(r"CC BY|CC0|Public domain|PD", lic, re.I) or "NC" in lic or "ND" in lic: continue
        if min(ii["width"], ii["height"]) < 700: continue
        res.append({"title": p["title"], "w": ii["width"], "h": ii["height"], "lic": lic, "artist": art, "thumb": ii.get("thumburl")})
    out[k] = res; print(k, len(res), flush=True)
    time.sleep(8)
json.dump(out, open("cand.json", "w"), indent=1, ensure_ascii=False)
