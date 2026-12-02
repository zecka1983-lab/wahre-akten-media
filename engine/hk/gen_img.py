import json, base64, os, sys, subprocess, concurrent.futures as cf
ACC = "3b091f6fdd71db745f5d0c98e8178368"
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-2-dev"
ST = "dark cinematic film still, 1920s rural Bavaria, desaturated cold blue-grey palette with faint warm lantern light, heavy film grain, volumetric fog, moody chiaroscuro, wide 35mm lens, photorealistic, highly detailed, no text, no gore"
J = json.load(open("prompts.json"))
os.makedirs("img", exist_ok=True)
def run(k):
    out = f"img/{k}.jpg"
    if os.path.exists(out) and os.path.getsize(out) > 1000: return
    cmd = ["curl", "-s", "-m", "200", "-X", "POST", URL, "--form-string", f"prompt={J[k]}, {ST}", "-F", "width=1344", "-F", "height=768", "-F", f"seed={os.environ.get('SEED','11')}"]
    err = ""
    for a in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True)
        try: d = json.loads(r.stdout); open(out, "wb").write(base64.b64decode(d["result"]["image"])); print("ok", k, flush=True); return
        except Exception: err = r.stdout[:200]
    print("FAIL", k, err, flush=True)
keys = sys.argv[1:] or list(J)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(run, keys))
