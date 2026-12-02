import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
A = "fonts2/1Ptgg87LROyAm0K0.ttf"
def thumb(src, out, l1, l2, red, box=None, gray=False, fx=0.5):
    im = Image.open(src).convert("RGB")
    if box: im = im.crop(box)
    W, H = 1280, 720; r = max(W / im.width, H / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - W) * fx); im = im.crop((x, (im.height - H) // 2, x + W, (im.height - H) // 2 + H))
    if gray: im = Image.merge("RGB", [c.point(lambda v: v * k) for c, k in zip(im.convert("L").convert("RGB").split(), (0.85, 0.95, 1.0))])
    im = ImageEnhance.Contrast(im).enhance(1.25)
    # left dark gradient for text
    g = Image.linear_gradient("L").rotate(90).resize((W, H)); g = g.point(lambda v: int(v * 0.85))
    im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, g)
    d = ImageDraw.Draw(im)
    def txt(s, y, size, col):
        f = ImageFont.truetype(A, size)
        while d.textlength(s, font=f) > 600: size -= 4; f = ImageFont.truetype(A, size)
        d.text((48, y), s, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
    txt(l1, 60, 130, (240, 232, 218)); txt(l2, 200, 150, red)
    im.save(out, quality=92)
