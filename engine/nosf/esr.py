"""SRVGGNetCompact (realesr-general-x4v3) batch upscaler: python esr.py in_dir out_dir  (png in -> png out, x4)"""
import sys, os, glob, torch, torch.nn as nn, torch.nn.functional as F, numpy as np
from PIL import Image
class SRVGG(nn.Module):
    def __init__(s, nf=64, nc=32, up=4):
        super().__init__(); s.up = up; b = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)]
        for _ in range(nc): b += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        b += [nn.Conv2d(nf, 3 * up * up, 3, 1, 1)]; s.body = nn.ModuleList(b); s.ps = nn.PixelShuffle(up)
    def forward(s, x):
        o = x
        for m in s.body: o = m(o)
        return s.ps(o) + F.interpolate(x, scale_factor=s.up, mode="nearest")
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models", "realesr-general-x4v3.pth")
net = SRVGG(); sd = torch.load(M, map_location="cpu"); net.load_state_dict(sd.get("params", sd)); net.eval()
torch.set_num_threads(int(os.environ.get("T", "4")))
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
with torch.no_grad():
    for f in sorted(glob.glob(f"{src}/*.png")):
        o = f"{dst}/{os.path.basename(f)}"
        if os.path.exists(o): continue
        a = torch.from_numpy(np.asarray(Image.open(f).convert("RGB")).astype(np.float32) / 255).permute(2, 0, 1)[None]
        y = net(a)[0].permute(1, 2, 0).clamp(0, 1).numpy()
        Image.fromarray((y * 255).round().astype(np.uint8)).save(o)
