"""Generate character sprites with Cloudflare Workers AI (FLUX.2-dev). Base pose first, then expression variants using the base as reference."""
import json, base64, os, subprocess, sys, concurrent.futures as cf
P = os.path.dirname(os.path.abspath(__file__)); OUT = f"{P}/gen/chars"; os.makedirs(OUT, exist_ok=True)
ACC = "3b091f6fdd71db745f5d0c98e8178368"
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACC}/ai/run/@cf/black-forest-labs/flux-2-dev"
STYLE = ("cute glossy round ball character, perfectly spherical body, no arms, no legs, big expressive cartoon eyes, "
         "thick clean dark outline, soft 3D shading with a shiny specular highlight, vibrant saturated colors, centered, "
         "full body, front view, isolated on a plain pure white background, no shadow, no ground, no text, mobile game sticker art")
CH = {
 "us": "the ball body is dark navy blue like an 1859 United States infantry uniform with a vertical row of small brass buttons, "
       "wearing a blue American Civil War style kepi cap with a flat slanted top, short black visor and a brass bugle badge",
 "uk": "the ball body is bright scarlet red like a British redcoat infantry uniform with white crossed belts on the chest, "
       "wearing a tall black 1850s British army shako hat with a small white pompom on top",
 "farmer": "the ball is warm peach skin color with brown stubble, wearing a wide straw farmer hat with a red band "
           "and blue denim overall straps with brass buckles, an 1850s American frontier farmer",
 "irish": "the ball body is green like an Irish farmhand's wool jacket, wearing a grey tweed flat cap, bushy ginger sideburns",
 "gov": "the whole character is a single round ball with no body and no legs, the ball is black like a Victorian gentleman's frock coat with a white shirt collar and black cravat, "
        "wearing a tall black top hat, grey mutton-chop sideburns, a stern colonial governor",
 "adm": "the ball body is dark navy blue like a Royal Navy admiral's uniform with gold epaulettes and gold buttons, "
        "wearing a black bicorne hat with gold trim, a white bushy moustache, a dignified old admiral, two eyes",
 "kaiser": "the ball body is grey-blue like a Prussian uniform with gold medals, wearing a black spiked pickelhaube helmet "
           "with a gold eagle plate, a huge upturned white handlebar moustache",
}
PIG = ("cute chubby round black Berkshire pig character, almost spherical body, pink snout, white feet, a white blaze on the face, "
       "curly tail, tiny legs, big expressive cartoon eyes, thick clean dark outline, soft 3D shading with a shiny specular highlight, "
       "vibrant colors, side three-quarter view, isolated on a plain pure white background, no shadow, no ground, no text, mobile game sticker art")
EXPR = {
 "neutral": "with a calm neutral expression",
 "angry": "with a furious angry expression, frowning eyebrows, gritted teeth, a little red anger vein mark",
 "happy": "with a huge happy grin and joyful closed eyes, wearing a colorful striped party hat",
 "shock": "with a shocked surprised expression, wide eyes, tiny pupils, open mouth, sweat drops",
 "smug": "with a smug confident smirk and half-closed eyes",
 "yell": "shouting angrily with a wide open mouth, furious eyebrows",
}
JOBS = {  # name -> expressions (first one is the base)
 "us": ["neutral", "angry", "happy", "shock"], "uk": ["neutral", "angry", "happy"], "farmer": ["neutral", "angry", "smug", "shock"],
 "irish": ["neutral", "shock", "angry"], "gov": ["neutral", "yell"], "adm": ["neutral", "smug"], "kaiser": ["neutral", "smug"],
}
PIGS = {"pig_eat": "happily munching a potato with a happy face",
        "pig_dead": "lying upside down on its back with legs in the air, X shaped cartoon eyes, tongue out, knocked out",
        "pig_angel": "as a cute angel with a golden glowing halo above its head and small white feathered wings, peaceful smile, floating"}
PROPS = {"ship": "cartoon 1850s British wooden sailing warship side view facing left, three masts with white sails, black hull with a yellow stripe and a row of cannon ports, red ensign flag, thick clean dark outline, soft 3D shading, vibrant colors, isolated on a plain pure white background, no water, no shadow, no text, mobile game sticker art",
         "cannon": "cartoon 1850s field cannon on two wooden wheels, side view facing right, black iron barrel, thick clean dark outline, soft 3D shading, vibrant colors, isolated on a plain pure white background, no shadow, no text, mobile game sticker art",
         "field": "cartoon top-down potato field patch, rounded rectangle of brown tilled soil with neat rows of green potato plants and a few potatoes, thick clean dark outline, soft 3D shading, vibrant colors, isolated on a plain pure white background, no shadow, no text, mobile game asset"}

def run(prompt, out, ref=None, seed=7):
    seed = 23 if any(k in out for k in ('adm_','gov_')) else seed
    if os.path.exists(out): return out
    cmd = ["curl", "-s", "-m", "180", "-X", "POST", URL, "--form-string", f"prompt={prompt}", "-F", "width=1024", "-F", "height=1024", "-F", f"seed={seed}"]
    if ref: cmd += ["-F", f"input_image_0=@{ref};type=image/jpeg"]
    for attempt in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True)
        try:
            d = json.loads(r.stdout); open(out, "wb").write(base64.b64decode(d["result"]["image"])); return out
        except Exception:
            err = r.stdout[:300]
    print("FAIL", out, err); return None

def char(name):
    exprs = JOBS[name]; base = f"{OUT}/{name}_{exprs[0]}.jpg"
    run(f"{STYLE}, {CH[name]}, {EXPR[exprs[0]]}", base)
    res = [base]
    for e in exprs[1:]:
        res.append(run(f"The exact same character as in the reference image, same colors, same hat, same outfit details and same art style, but now {EXPR[e]}. {STYLE}", f"{OUT}/{name}_{e}.jpg", ref=base))
    return res

with cf.ThreadPoolExecutor(6) as ex:
    futs = [ex.submit(char, n) for n in JOBS]
    futs += [ex.submit(run, PROPS[k], f"{OUT}/{k}.jpg") for k in PROPS]
    base_pig = f"{OUT}/pig_eat.jpg"
    run(f"{PIG}, {PIGS['pig_eat']}", base_pig)
    futs += [ex.submit(run, f"The exact same pig character as in the reference image, same colors and art style, but now {PIGS[k]}. {PIG}", f"{OUT}/{k}.jpg", base_pig) for k in ("pig_dead", "pig_angel")]
    for f in futs: f.result()
print(sorted(os.listdir(OUT)))
