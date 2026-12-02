import json, base64, os, subprocess, concurrent.futures as cf
P = os.path.dirname(os.path.abspath(__file__)); OUT = f"{P}/gen/chars"
ACC = "3b091f6fdd71db745f5d0c98e8178368"
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-2-dev"
ST = ("cute glossy round ball character, perfectly spherical body, no arms, no legs, big expressive cartoon eyes, thick clean dark outline, "
      "soft 3D shading with a shiny specular highlight, vibrant saturated colors, centered, full body, front view, isolated on a plain pure white background, "
      "no shadow, no ground, no text, mobile game sticker art")
PROP = "thick clean dark outline, soft 3D shading, vibrant colors, cartoon mobile game asset, isolated on a plain pure white background, no shadow, no ground, no text"
FF = "the ball is light blue like an Austrian general's tunic with gold buttons and a gold collar, wearing a dark green-black general's hat with a tall plume of bright green feathers on top, a big upturned dark moustache, an aristocratic archduke"
J = [
 ("sa_ff", None, f"{ST}, {FF}, proud dignified expression"),
 ("sa_ff_shock", "sa_ff", f"The exact same character as in the reference image, same colors, same plumed hat and moustache, same art style, but now shocked and angry with wide eyes and raised eyebrows. {ST}"),
 ("sa_sophie", None, f"{ST}, the ball is white like an elegant 1914 white lace dress, wearing a big wide white hat with ostrich feathers and flowers, a pearl necklace, gentle kind expression, a duchess"),
 ("sa_princip", None, f"{ST}, the ball is dark charcoal grey like a shabby 1914 suit with a white shirt collar, messy dark hair on top, thin young face, small sparse moustache, intense determined serious eyes, a nineteen year old student"),
 ("sa_bomber", None, f"{ST}, the ball is dark brown like a 1914 coat, wearing a black bowler hat, small moustache, sneaky nervous expression"),
 ("sa_car", None, f"cartoon 1910 open-top luxury touring car side view facing right, dark green and black body, big spoked wheels, brass headlamps, folded-down roof, two small Austrian flags on the front fenders, empty seats, {PROP}"),
 ("sa_bomb", None, f"cartoon round black bomb with a lit sparkling fuse, {PROP}"),
 ("sa_pistol", None, f"cartoon small black 1910 semi-automatic pistol side view pointing right, {PROP}"),
 ("cb_ah", None, f"{ST}, the ball is painted with two horizontal halves, black on top and golden yellow at the bottom, wearing a small golden imperial crown, stern expression"),
 ("cb_serbia", None, f"{ST}, the ball is painted as three horizontal stripes red on top, blue in the middle, white at the bottom, determined brave expression"),
 ("cb_russia", None, f"{ST}, the ball is painted as three horizontal stripes white on top, blue in the middle, red at the bottom, wearing a grey fur ushanka hat, angry expression"),
 ("cb_france", None, f"{ST}, the ball is painted as three vertical stripes blue on the left, white in the middle, red on the right, wearing a red and blue French kepi cap, angry expression"),
 ("cb_uk", None, f"{ST}, the ball is painted as the Union Jack flag, wearing a black top hat, angry expression"),
 ("cb_germany_gray", None, f"{ST}, the ball is plain field grey like a 1914 German army uniform, wearing a black spiked Pickelhaube helmet, upturned moustache, angry expression, no flag"),
]
def run(name, ref, prompt, seed=11):
    out = f"{OUT}/{name}.jpg"
    if os.path.exists(out) and os.path.getsize(out) > 1000: return out
    cmd = ["curl", "-s", "-m", "180", "-X", "POST", URL, "--form-string", f"prompt={prompt}", "-F", "width=1024", "-F", "height=1024", "-F", f"seed={seed}"]
    if ref: cmd += ["-F", f"input_image_0=@{OUT}/{ref}.jpg;type=image/jpeg"]
    err = ""
    for a in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True)
        try: d = json.loads(r.stdout); open(out, "wb").write(base64.b64decode(d["result"]["image"])); print("ok", name, flush=True); return out
        except Exception: err = r.stdout[:200]
    print("FAIL", name, err, flush=True)
run(*J[0])
with cf.ThreadPoolExecutor(6) as ex: list(ex.map(lambda j: run(*j), J[1:]))
