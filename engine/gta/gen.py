import json, base64, os, sys, subprocess, concurrent.futures as cf
ACC = "3b091f6fdd71db745f5d0c98e8178368"
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-2-dev"
STY = "Grand Theft Auto loading screen art style, bold black ink outlines, cel-shaded comic illustration, saturated warm Vice City colors, highly detailed, no text, no logos"
KEEP = "Restyle the reference photo as Grand Theft Auto loading screen art. Keep the exact same person: identical face shape, eyes, nose, mouth, hairstyle, beard and expression, warm natural skin tone, same clothes. Bold black ink outlines, cel-shaded comic illustration. Upper body portrait isolated on a plain pure white background, no text, no logos"
J = {
 "bg_room": (f"an empty shabby small apartment room with peeling green wallpaper, a wooden chair, a window with evening light, no people, {STY}", None, 11),
 "l_dog": (f"a sad bullmastiff dog sitting, full body, isolated on a plain pure white background, {STY}", None, 4),
 "bg_money": (f"dollar bills raining down in front of a neon-lit Miami street at night, no people, {STY}", None, 5),
 "bg_alley": (f"a dark back alley in a neon-lit Miami-like city at night, cardboard boxes, an old blanket, a shopping cart, puddles reflecting pink neon, no people, {STY}", None, 6),
 "bg_beach": (f"a tropical Hawaii beach at sunset with palm trees, ocean waves and golden sky, wide empty sand, no people, {STY}", None, 7),
 "l_van": (f"an old rusty camper van with a surfboard leaning on it, three-quarter side view, isolated on a plain pure white background, {STY}", None, 8),
 "bg_diner": (f"a beach restaurant on Hawaii at sunset with wooden tables and tiki torches, no people, {STY}", None, 9),
 "bg_city": (f"Vice City style Miami skyline at golden hour seen from a rooftop, palm trees, pink and orange sky, no people, {STY}", None, 10),
 "l_pratt_young": (KEEP, "in_pratt_young.jpg", 3),
 "l_pratt_now": (KEEP, "in_pratt_now.jpg", 3),
}
def run(k):
    out = f"raw/{k}.jpg"
    if os.path.exists(out): return
    p, ref, seed = J[k]
    cmd = ["curl", "-s", "-m", "200", "-X", "POST", URL, "--form-string", f"prompt={p}", "-F", "width=768", "-F", "height=1344", "-F", f"seed={seed}"]
    if ref: cmd += ["-F", f"input_image_0=@{ref}"]
    for a in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True)
        try: d = json.loads(r.stdout); open(out, "wb").write(base64.b64decode(d["result"]["image"])); print("ok", k, flush=True); return
        except Exception: err = r.stdout[:200]
    print("FAIL", k, err, flush=True)
os.makedirs("raw", exist_ok=True)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(run, sys.argv[1:] or list(J)))
