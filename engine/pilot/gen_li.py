"""Liechtenstein video sprites via Cloudflare FLUX.2-dev (reference-based for consistency)."""
import json, base64, os, subprocess, concurrent.futures as cf
P = os.path.dirname(os.path.abspath(__file__)); OUT = f"{P}/gen/chars"
ACC = "3b091f6fdd71db745f5d0c98e8178368"
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-2-dev"
ST = ("cute glossy round ball character, perfectly spherical body, no arms, no legs, big expressive cartoon eyes, thick clean dark outline, "
      "soft 3D shading with a shiny specular highlight, vibrant saturated colors, centered, full body, front view, isolated on a plain pure white background, "
      "no shadow, no ground, no text, mobile game sticker art")
PROP = "thick clean dark outline, soft 3D shading, vibrant colors, cartoon mobile game asset, isolated on a plain pure white background, no shadow, no ground, no text"
SAME = "The exact same character as in the reference image, same green camouflage ball body, same art style and colors, but now "
J = [
 ("ch_lamp", "ch_soldier", SAME + "wearing the same green helmet with a bright white headlamp mounted on the front of the helmet, holding an assault rifle at its side, determined marching expression, rain drops on the helmet. " + ST),
 ("ch_confused", "ch_soldier", SAME + "looking around very confused with one raised eyebrow and a question-mark expression, sweating, wearing the same green helmet with a headlamp. " + ST),
 ("ch_captain_shrug", "ch_captain", "The exact same character as in the reference image, same green camouflage officer ball, same peaked cap with Swiss cross badge, same art style, but now with a clueless overconfident grin and eyes looking up to the side, no idea where he is. " + ST),
 ("ch_binoc", "ch_soldier", SAME + "holding big black binoculars in front of its eyes, wearing the same green helmet, looking through the binoculars curiously. " + ST),
 ("li_police", "li_ball", "The exact same character as in the reference image, same blue and red ball with the same small gold crown, same art style, but now wearing a dark blue police cap instead, eyes closed, sleeping peacefully with a small snot bubble, relaxed smile. " + ST),
 ("li_spokes", "li_ball", "The exact same character as in the reference image, same blue and red ball with the same small gold crown, same art style, but now wearing round glasses and a small black necktie, holding an old red telephone receiver next to its face with one small white cartoon glove hand, relaxed amused smile. " + ST),
 ("ch_ball", None, "cute glossy round ball character painted entirely as the Swiss flag: bright red ball with a big white Swiss cross on the front, big expressive cartoon eyes looking embarrassed with an awkward sheepish smile and blushing cheeks. " + ST),
 ("horse", None, "cute cartoon brown pack horse side view facing right, chubby round body, carrying two green military saddle bags, big friendly cartoon eye, " + PROP),
 ("rocket", None, "cartoon military anti-aircraft missile side view pointing right, white and red body with fins, bright orange flame exhaust at the back, " + PROP),
 ("chair", None, "cartoon wooden outdoor restaurant chair, three-quarter view, light brown wood, " + PROP),
 ("phone", None, "cartoon old red rotary telephone, three-quarter view, " + PROP),
]
def run(name, ref, prompt, seed=11):
    out = f"{OUT}/{name}.jpg"
    if os.path.exists(out) and os.path.getsize(out) > 1000: return out
    cmd = ["curl", "-s", "-m", "180", "-X", "POST", URL, "--form-string", f"prompt={prompt}", "-F", "width=1024", "-F", "height=1024", "-F", f"seed={seed}"]
    if ref: cmd += ["-F", f"input_image_0=@{OUT}/{ref}.jpg;type=image/jpeg"]
    err = ""
    for attempt in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True)
        try:
            d = json.loads(r.stdout); open(out, "wb").write(base64.b64decode(d["result"]["image"])); print("ok", name, flush=True); return out
        except Exception: err = r.stdout[:300]
    print("FAIL", name, err, flush=True)
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(lambda j: run(*j), J))
