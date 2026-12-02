import json, base64, os, subprocess, concurrent.futures as cf
ACC = "3b091f6fdd71db745f5d0c98e8178368"
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-2-dev"
PH = "photorealistic cinematic photo, shallow depth of field, dramatic lighting, 35mm film look, high detail, no people, no text, no logos"
J = {
 "van": f"an old rusty camper van parked at a tropical beach in Maui at sunset, surfboard leaning on it, palm trees, {PH}",
 "diner": f"a busy tropical beach restaurant on Hawaii with wooden tables, waiter apron and notepad on the counter, warm evening light, {PH}",
 "car_night": f"an old 1990s car parked on a Los Angeles street at night, blankets and pillows visible on the back seat, city lights, lonely, {PH}",
 "hollywood": f"the hills of Los Angeles at dusk with the city glowing below, palm trees silhouettes, dreamy, {PH}",
 "vwbus": f"an old 1970s Volkswagen camper bus parked at the edge of a field in Canada in autumn, grey sky, melancholic, {PH}",
 "factory": f"an empty factory hall at night with a mop and bucket on the concrete floor, harsh fluorescent lights, {PH}",
 "dog": f"a sad bullmastiff dog sitting alone in an empty small apartment in 1970s New York, window light, {PH}",
 "script": f"an old typewriter on a cluttered desk with a typed screenplay titled ROCKY on the paper, cigarette smoke, lamp light, {PH}",
 "sacks": f"rough burlap potato sacks piled in a poor wooden shack in rural Mississippi in the 1950s, dusty light through gaps in the wall, {PH}",
 "money": f"close-up of thick stacks of US hundred dollar bills on a dark table with banknotes falling through the air, {PH}",
 "spotlight": f"an empty theater stage with a single bright spotlight and red velvet curtains, dust in the light beam, {PH}",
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
