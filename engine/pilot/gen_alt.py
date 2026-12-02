"""Free fallback generation via Pollinations (FLUX), with retries. Usage: python gen_alt.py name seed1 seed2 ..."""
import os, sys, time, subprocess, urllib.parse
P = os.path.dirname(os.path.abspath(__file__)); OUT = f"{P}/gen/alt"; os.makedirs(OUT, exist_ok=True)
STYLE = ("cute glossy round ball character, a single perfectly spherical ball, no arms, no legs, no feet, no body, "
         "two big expressive cartoon eyes, thick clean dark outline, soft 3D shading with a shiny specular highlight, "
         "vibrant saturated colors, centered, front view, isolated on a plain pure white background, no shadow, no text, mobile game sticker art")
CH = {
 "adm_neutral": "the ball is dark navy blue like a Royal Navy admiral uniform with gold epaulettes on the sides and a row of gold buttons, wearing a black bicorne hat with gold trim, a white bushy moustache, calm dignified expression",
 "adm_smug": "the ball is dark navy blue like a Royal Navy admiral uniform with gold epaulettes on the sides and a row of gold buttons, wearing a black bicorne hat with gold trim, a white bushy moustache, smug confident smirk with half-closed eyes",
 "gov_neutral": "the ball is black like a Victorian frock coat with a white shirt collar and black cravat, wearing a tall black top hat, grey mutton-chop sideburns, stern expression",
 "gov_yell": "the ball is black like a Victorian frock coat with a white shirt collar and black cravat, wearing a tall black top hat, grey mutton-chop sideburns, shouting furiously with a wide open mouth and angry eyebrows",
}
name = sys.argv[1]; seeds = sys.argv[2:] or ["5"]
for seed in seeds:
    out = f"{OUT}/{name}_{seed}.jpg"
    if os.path.exists(out): continue
    url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(f"{STYLE}, {CH[name]}") + f"?width=1024&height=1024&model=flux&nologo=true&seed={seed}"
    for attempt in range(12):
        r = subprocess.run(["curl", "-s", "-m", "150", "-o", out, "-w", "%{http_code} %{content_type}", url], capture_output=True, text=True)
        if r.stdout.startswith("200") and "image" in r.stdout: print("ok", out); break
        if os.path.exists(out): os.remove(out)
        time.sleep(12 + attempt * 3)
    else:
        print("FAIL", name, seed)
