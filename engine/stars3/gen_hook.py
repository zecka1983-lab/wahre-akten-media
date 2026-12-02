import json, base64, os, subprocess, concurrent.futures as cf
ACC = "3b091f6fdd71db745f5d0c98e8178368"
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-2-dev"
PH = "photorealistic cinematic photo, shallow depth of field, dramatic lighting, 35mm film look, high detail, no people, no text, no logos"
J = {
 "hk_leash": f"close-up of two pairs of hands on a dark street at night: one hand gives the leash of a big sad bullmastiff dog, the other hand gives a few crumpled dollar bills, dramatic harsh light, emotional, no faces visible, {PH}",
 "hk_wallet": f"extreme close-up of an empty open worn leather wallet on a dirty kitchen table with three small coins, dramatic side light, {PH}",
 "hk_carsleep": f"a man sleeping curled up on the back seat of an old car at night, seen through a foggy car window with rain drops, face not visible, streetlight glow, lonely, {PH}",
 "hk_van": f"an old rusty camper van parked on an empty beach parking lot at dusk, {PH}",
 "hk_villa": f"a luxurious modern Hollywood hills mansion with infinity pool at golden hour, supercar in front, {PH}",
}
def run(k):
    out = f"hook/{k}.jpg"
    if os.path.exists(out) and os.path.getsize(out) > 1000: return
    cmd = ["curl", "-s", "-m", "200", "-X", "POST", URL, "--form-string", f"prompt={J[k]}", "-F", "width=768", "-F", "height=1344", "-F", "seed=5"]
    for a in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True)
        try: d = json.loads(r.stdout); open(out, "wb").write(base64.b64decode(d["result"]["image"])); print("ok", k, flush=True); return
        except Exception: err = r.stdout[:200]
    print("FAIL", k, err)
with cf.ThreadPoolExecutor(5) as ex: list(ex.map(run, J))
