"""collect photos (stars/photos + stars/more) -> img/*.jpg, cutouts cut/*.png (rembg), faces.json"""
import glob, os, json, shutil, cv2, numpy as np
from PIL import Image
from rembg import remove, new_session
os.makedirs("img", exist_ok=True); os.makedirs("cut", exist_ok=True)
src = sorted(glob.glob("../stars/photos/*.jpg")) + sorted(glob.glob("../stars/more/*.jpg"))
seen = set()
for f in src:
    b = os.path.basename(f)[:-4]
    if f.startswith("../stars/more"): b = "m_" + b
    if b in seen: continue
    seen.add(b); dst = f"img/{b}.jpg"
    if not os.path.exists(dst):
        im = Image.open(f).convert("RGB"); im.thumbnail((1400, 1400)); im.save(dst, quality=92)
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
sess = new_session("u2net_human_seg"); faces = json.load(open("faces.json")) if os.path.exists("faces.json") else {}
for dst in sorted(glob.glob("img/*.jpg")):
    b = os.path.basename(dst)[:-4]
    if not any(b.startswith(p) or b.startswith("m_" + p) for p in ("pratt", "swank", "carrey", "stallone", "oprah")): continue
    if b not in faces:
        im = cv2.imread(dst); h, w = im.shape[:2]; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        fs = casc.detectMultiScale(g, 1.08, 6, minSize=(40, 40))
        if len(fs): x, y, fw, fh = max(fs, key=lambda r: r[2] * r[3]); faces[b] = [round((x + fw / 2) / w, 3), round((y + fh / 2) / h, 3), round(fw / w, 3), round(fh / h, 3)]
        else: faces[b] = None
    out = f"cut/{b}.png"
    if not os.path.exists(out): remove(Image.open(dst), session=sess).save(out)
    print(b, faces[b], flush=True)
json.dump(faces, open("faces.json", "w"), indent=0)
