"""Real-ESRGAN x4 (RRDBNet) upscaler for archival photos, CPU, tiled. usage: python upscale.py in.jpg out.jpg [max_side]"""
import sys, os, torch, torch.nn as nn, torch.nn.functional as F, numpy as np
from PIL import Image, ImageFilter
class RDB(nn.Module):
    def __init__(s, nf=64, gc=32):
        super().__init__()
        s.conv1 = nn.Conv2d(nf, gc, 3, 1, 1); s.conv2 = nn.Conv2d(nf + gc, gc, 3, 1, 1); s.conv3 = nn.Conv2d(nf + 2 * gc, gc, 3, 1, 1)
        s.conv4 = nn.Conv2d(nf + 3 * gc, gc, 3, 1, 1); s.conv5 = nn.Conv2d(nf + 4 * gc, nf, 3, 1, 1); s.l = nn.LeakyReLU(0.2, True)
    def forward(s, x):
        x1 = s.l(s.conv1(x)); x2 = s.l(s.conv2(torch.cat((x, x1), 1))); x3 = s.l(s.conv3(torch.cat((x, x1, x2), 1)))
        x4 = s.l(s.conv4(torch.cat((x, x1, x2, x3), 1))); x5 = s.conv5(torch.cat((x, x1, x2, x3, x4), 1)); return x5 * 0.2 + x
class RRDB(nn.Module):
    def __init__(s, nf, gc=32):
        super().__init__(); s.rdb1 = RDB(nf, gc); s.rdb2 = RDB(nf, gc); s.rdb3 = RDB(nf, gc)
    def forward(s, x): return s.rdb3(s.rdb2(s.rdb1(x))) * 0.2 + x
class RRDBNet(nn.Module):
    def __init__(s, nb=23, nf=64):
        super().__init__()
        s.conv_first = nn.Conv2d(3, nf, 3, 1, 1); s.body = nn.Sequential(*[RRDB(nf) for _ in range(nb)]); s.conv_body = nn.Conv2d(nf, nf, 3, 1, 1)
        s.conv_up1 = nn.Conv2d(nf, nf, 3, 1, 1); s.conv_up2 = nn.Conv2d(nf, nf, 3, 1, 1); s.conv_hr = nn.Conv2d(nf, nf, 3, 1, 1); s.conv_last = nn.Conv2d(nf, 3, 3, 1, 1)
        s.l = nn.LeakyReLU(0.2, True)
    def forward(s, x):
        f = s.conv_first(x); f = f + s.conv_body(s.body(f))
        f = s.l(s.conv_up1(F.interpolate(f, scale_factor=2, mode='nearest'))); f = s.l(s.conv_up2(F.interpolate(f, scale_factor=2, mode='nearest')))
        return s.conv_last(s.l(s.conv_hr(f)))
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "RealESRGAN_x4plus.pth")
def load():
    net = RRDBNet(); sd = torch.load(M, map_location="cpu"); sd = sd.get("params_ema", sd.get("params", sd)); net.load_state_dict(sd, strict=True); net.eval(); return net
def run(net, img, tile=192, pad=12):
    a = torch.from_numpy(np.asarray(img).astype(np.float32) / 255).permute(2, 0, 1)[None]
    _, _, h, w = a.shape; out = torch.zeros(1, 3, h * 4, w * 4)
    torch.set_num_threads(4)
    with torch.no_grad():
        for y in range(0, h, tile):
            for x in range(0, w, tile):
                y0, y1 = max(0, y - pad), min(h, y + tile + pad); x0, x1 = max(0, x - pad), min(w, x + tile + pad)
                o = net(a[:, :, y0:y1, x0:x1])
                oy, ox = (y - y0) * 4, (x - x0) * 4; th, tw = min(tile, h - y) * 4, min(tile, w - x) * 4
                out[:, :, y * 4:y * 4 + th, x * 4:x * 4 + tw] = o[:, :, oy:oy + th, ox:ox + tw]
    return Image.fromarray((out[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255).round().astype(np.uint8))
if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]; mx = int(sys.argv[3]) if len(sys.argv) > 3 else 1400
    img = Image.open(src).convert("RGB")
    # work at a size where x4 lands near the target (keeps CPU time sane)
    s = min(1.0, (mx / 4) / max(img.size)) if max(img.size) * 4 > mx else 1.0
    s = max(s, min(1.0, 600 / max(img.size)))
    if s < 1: img = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    up = run(load(), img)
    if max(up.size) > mx: up.thumbnail((mx, mx), Image.LANCZOS)
    up = up.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
    up.save(dst, quality=93); print(dst, up.size)
