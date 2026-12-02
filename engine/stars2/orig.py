"""download full-resolution originals for kept photos (slow pace to avoid 429)"""
import json, os, time, hashlib, urllib.parse, urllib.request
def lines(f): return [l.split(" – ")[0] for l in open(f).read().split("\n") if l.strip()]
m = lines("../stars/credits_more.txt"); p = lines("../stars/credits.txt")
order = {"pratt": 9, "swank": 9, "carrey": 5, "stallone": 8, "oprah": 2}
T = {}; i = 0
for k, n in order.items():
    for j in range(n): T[f"m_{k}_{j}"] = m[i]; i += 1
po = {"pratt": 3, "swank": 4, "carrey": 3, "stallone": 3, "oprah": 2}; i = 0
for k, n in po.items():
    for j in range(n): T[f"{k}_{j}"] = p[i]; i += 1
T["m_oprah_x0"] = "Oprah Winfrey close-up (cropped).jpg"; T["m_oprah_x3"] = "Oprah Winfrey.jpg"
keep = ['carrey_0', 'carrey_1', 'm_carrey_3', 'm_oprah_x0', 'm_oprah_x3', 'm_pratt_0', 'm_pratt_3', 'm_pratt_4', 'm_pratt_5', 'm_pratt_7', 'm_pratt_8', 'm_stallone_0', 'm_stallone_4', 'm_stallone_5', 'm_swank_0', 'm_swank_1', 'm_swank_7', 'm_swank_8', 'oprah_0', 'pratt_0', 'pratt_1', 'pratt_2', 'stallone_0', 'stallone_1', 'swank_0', 'swank_2']
UA = {"User-Agent": "history-shorts-research/1.0 (educational video project)"}
os.makedirs("orig", exist_ok=True); json.dump({k: T[k] for k in keep}, open("orig_titles.json", "w"), indent=0, ensure_ascii=False)
for k in keep:
    out = f"orig/{k}.jpg"
    if os.path.exists(out): continue
    name = T[k].replace(" ", "_"); h = hashlib.md5(name.encode()).hexdigest()
    url = f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(name)}"
    for a in range(5):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read(); open(out, "wb").write(data); print("ok", k, len(data) // 1024, "KB", T[k], flush=True); break
        except Exception as e: print("retry", k, str(e)[:60], flush=True); time.sleep(30 + a * 30)
    time.sleep(15)
