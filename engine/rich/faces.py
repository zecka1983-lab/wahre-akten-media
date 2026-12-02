import cv2, json, glob, os
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
prof = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
out = {}
for f in sorted(glob.glob("photos/*_[0-9].jpg")):
    im = cv2.imread(f); h, w = im.shape[:2]; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    s = 800 / max(w, h); gs = cv2.resize(g, (int(w * s), int(h * s)))
    fs = list(casc.detectMultiScale(gs, 1.08, 6, minSize=(30, 30))) or list(prof.detectMultiScale(gs, 1.08, 5, minSize=(30, 30)))
    if not fs: print(f, "NONE"); continue
    x, y, fw, fh = max(fs, key=lambda r: r[2] * r[3])
    x, y, fw, fh = [v / s for v in (x, y, fw, fh)]
    out[os.path.basename(f)[:-4]] = [round((x + fw / 2) / w, 3), round((y + fh / 2) / h, 3), round(fw / w, 3), round(fh / h, 3), w, h]
    print(f, out[os.path.basename(f)[:-4]], "n=", len(fs))
json.dump(out, open("faces.json", "w"), indent=1)
