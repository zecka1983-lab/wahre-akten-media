import json, base64, os, subprocess, concurrent.futures as cf
ACC = "3b091f6fdd71db745f5d0c98e8178368"
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-2-dev"
PH = "photorealistic cinematic photo, shallow depth of field, dramatic lighting, 35mm film look, high detail, no people, no text, no logos"
J = {
 "money": f"close-up of thick stacks of US hundred dollar bills on a dark table with banknotes falling through the air, {PH}",
 "gold": f"gold bars stacked high in a dark bank vault with warm spotlights, {PH}",
 "garage": f"a small 1990s American suburban garage turned into an office, wooden door desk, old beige computer with CRT monitor, stacks of cardboard book boxes, warm lamp light, {PH}",
 "dorm": f"a cramped early 2000s American university dorm room at night, laptop glowing on a messy desk, posters, bunk bed, {PH}",
 "campus": f"a sunny university campus with sandstone arcades, red tile roofs and palm trees at golden hour, {PH}",
 "server": f"long corridor of data center server racks with blue and white lights, {PH}",
 "rocket": f"a large rocket lifting off at night with enormous bright flames and clouds of smoke, {PH}",
 "ev": f"a sleek white modern electric sedan in a dark studio with dramatic rim lighting, {PH}",
 "moscow": f"a snowy Moscow street in the late 1970s with old Soviet cars and grey apartment blocks, winter dusk, {PH}",
 "skyline": f"a luxury penthouse living room at night with floor-to-ceiling windows overlooking a glittering city skyline, {PH}",
}
def run(k):
    out = f"broll/{k}.jpg"
    if os.path.exists(out) and os.path.getsize(out) > 1000: return
    cmd = ["curl", "-s", "-m", "200", "-X", "POST", URL, "--form-string", f"prompt={J[k]}", "-F", "width=768", "-F", "height=1344", "-F", "seed=5"]
    for a in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True)
        try: d = json.loads(r.stdout); open(out, "wb").write(base64.b64decode(d["result"]["image"])); print("ok", k, flush=True); return
        except Exception: err = r.stdout[:200]
    print("FAIL", k, err)
with cf.ThreadPoolExecutor(5) as ex: list(ex.map(run, J))
