"""Openverse (CC, commercial ok) -> single-person, recent, high-res originals from Flickr/Wikimedia"""
import json, re, os, sys, time, urllib.parse, urllib.request, subprocess
UA = {"User-Agent": "Mozilla/5.0 (video-research)"}
def get(url, raw=False):
    for a in range(5):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25).read(); return r if raw else r.decode("utf-8", "ignore")
        except Exception as e: time.sleep(20 + a * 20)
    return None
STARS = {k: v for k, v in {"stallone": "Sylvester Stallone", "oprah": "Oprah Winfrey", "swank": "Hilary Swank", "pratt": "Chris Pratt"}.items() if k in sys.argv[1:]}
os.makedirs("cand", exist_ok=True); meta = json.load(open("meta.json")) if os.path.exists("meta.json") else {}
for k, name in STARS.items():
    res = []
    for page in (1, 2, 3, 4, 5, 6):
        d = get(f"https://api.openverse.org/v1/images/?q={urllib.parse.quote(name)}&license_type=commercial&page_size=20&page={page}")
        if not d: break
        res += json.loads(d).get("results", [])
        time.sleep(8)
    single = [r for r in res if re.fullmatch(rf"\s*{re.escape(name)}(\s*[-–(].*|\s+\d.*|\s+by .*)?\s*", r["title"], re.I) and not re.search(r"&| and |,", r["title"])]
    def fid(r):
        m = re.search(r"/(\d{6,})_", r["url"]); return int(m.group(1)) if m else 0
    single.sort(key=lambda r: (-(r["source"] == "flickr" and fid(r) > 40_000_000_000), -fid(r)))
    n = 0
    for r in single:
        if n >= 12: break
        out = f"cand/{k}_{n:02d}.jpg"
        if os.path.exists(out): n += 1; continue
        url = r["url"]
        if r["source"] == "flickr":
            page = get(r["foreign_landing_url"].rstrip("/") + "/sizes/k/") or ""
            m = re.search(r'https://live\.staticflickr\.com/[^"]*_k\.jpg', page) or re.search(r'https://live\.staticflickr\.com/[^"]*_h\.jpg', page)
            if m: url = m.group(0)
        data = get(url, raw=True)
        if not data or len(data) < 50000: continue
        open(out, "wb").write(data); meta[os.path.basename(out)[:-4]] = {"title": r["title"], "creator": r.get("creator"), "license": f"CC {r['license'].upper()} {r.get('license_version','')}", "src": r["foreign_landing_url"]}
        print(k, n, r["title"][:50], r.get("creator"), flush=True); n += 1; time.sleep(1.5)
json.dump(meta, open("meta.json", "w"), indent=0, ensure_ascii=False)
