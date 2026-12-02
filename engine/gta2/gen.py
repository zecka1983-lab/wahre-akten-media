import json, base64, os, sys, subprocess, concurrent.futures as cf
ACC = "3b091f6fdd71db745f5d0c98e8178368"
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-2-dev"
STY = "Grand Theft Auto loading screen art style, bold black ink outlines, cel-shaded comic illustration, saturated warm Vice City colors, highly detailed, no text, no logos"
CH = "The man from the reference image (exact same face, eyes, nose, beard, hairstyle and skin tone, same identity)"
J = {
 "f1_van": f"{CH}, around 19 years old, in a worn t-shirt and shorts, sitting on the bumper of an old rusty camper van on a Hawaii beach at sunset, palm trees, full body visible, {STY}",
 "f2_waiter": f"{CH}, young, wearing a waiter apron, carrying a tray with drinks at a beach restaurant with tiki torches at sunset, full body visible, smiling, {STY}",
 "f3_sidekick": f"{CH}, a bit heavier and softer, friendly goofy smile, wearing a casual flannel shirt, sitting on a couch in a colorful TV sitcom living room set with studio lights and cameras around, full body visible, {STY}",
 "f4_hero": f"{CH}, very fit and muscular action hero in a red-brown leather jacket, confident pose on a rooftop with a neon city at night behind him, full body visible, {STY}",
 "f5_jungle": f"{CH}, fit, wearing a khaki safari vest, standing heroically in a dense jungle with big dinosaur silhouettes in the mist behind him, full body visible, {STY}",
 "f6_wedding": f"{CH}, in an elegant black tuxedo, standing under a flower wedding arch at sunset in California, happy, upper body with shoulders, a bride seen only from behind, {STY}",
 "f7_rich": f"{CH}, in a sharp designer suit and sunglasses, leaning on a luxury sports car in front of a modern Hollywood hills mansion with a pool at golden hour, full body visible, {STY}",
}
def run(k):
    out = f"raw/{k}.jpg"
    if os.path.exists(out): return
    cmd = ["curl", "-s", "-m", "200", "-X", "POST", URL, "--form-string", f"prompt={J[k]}", "-F", "input_image_0=@master_ref.jpg", "-F", "width=768", "-F", "height=1344", "-F", f"seed={os.environ.get('SEED','21')}"]
    for a in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True)
        try: d = json.loads(r.stdout); open(out, "wb").write(base64.b64decode(d["result"]["image"])); print("ok", k, flush=True); return
        except Exception: err = r.stdout[:200]
    print("FAIL", k, err, flush=True)
os.makedirs("raw", exist_ok=True)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(run, sys.argv[1:] or list(J)))
