#!/usr/bin/env python3
"""Original procedural 'bloom' nebula for the WondaOS OOBE (no third-party imagery).
Domain-warped fractal value noise shaped into soft swirling petals of light on dark navy.
usage: gen-nebula.py OUTDIR [W H]  -> nebula-a.jpg (deep blue), nebula-b.jpg (blue-violet shift)"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

out = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 1600; H = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(1987)

def vnoise(w, h, cells, seed):
    r = np.random.default_rng(seed)
    g = r.random((cells + 2, int(cells * h / w) + 3))
    xs = np.linspace(0, cells, w, endpoint=False); ys = np.linspace(0, g.shape[1] - 3, h, endpoint=False)
    X, Y = np.meshgrid(xs, ys)
    x0 = X.astype(int); y0 = Y.astype(int); fx = X - x0; fy = Y - y0
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    a = g[x0, y0]; b = g[x0 + 1, y0]; c = g[x0, y0 + 1]; d = g[x0 + 1, y0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def fbm(w, h, base, octaves, seed):
    s = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(octaves):
        s += amp * vnoise(w, h, base * 2 ** o, seed + o); tot += amp; amp *= 0.5
    return s / tot

def render(hue_shift, seed):
    w, h = W // 2, H // 2           # render half-res then upscale + blur: smooth and fast
    y, x = np.mgrid[0:h, 0:w].astype(float)
    cx, cy = w * 0.5, h * 0.58
    dx, dy = (x - cx) / w, (y - cy) / w
    r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
    n1 = fbm(w, h, 3, 5, seed); n2 = fbm(w, h, 5, 4, seed + 50)
    # swirl: angle grows toward the centre, warped by noise
    sw = th + 2.2 * np.exp(-r * 3.2) + 1.4 * (n1 - 0.5)
    petals = 0.5 + 0.5 * np.cos(sw * 5 + 6 * r)       # five soft bloom petals
    petals2 = 0.5 + 0.5 * np.cos(sw * 3 - 4 * r + 1.1)  # broader overlapping layer
    ring = np.exp(-((r - 0.20 - 0.05 * (n2 - 0.5)) / 0.16) ** 2)
    core = np.exp(-(r / 0.10) ** 2)
    glow = np.exp(-(r / 0.42) ** 2)
    wisps = np.clip(fbm(w, h, 8, 4, seed + 99) * 1.6 - 0.55, 0, 1)
    I = 0.62 * ring * (0.30 + 0.40 * petals ** 3 + 0.30 * petals2 ** 2) + 0.45 * core + 0.30 * glow + 0.18 * wisps * glow
    I = np.clip(I, 0, 1.4)
    # palette: navy -> royal blue -> azure -> near-white core
    navy = np.array([0.020, 0.035, 0.11]); royal = np.array([0.05, 0.22, 0.62])
    azure = np.array([0.20, 0.55, 1.00]); white = np.array([0.85, 0.93, 1.0])
    if hue_shift:
        royal = np.array([0.20, 0.16, 0.62]); azure = np.array([0.35, 0.50, 1.0])
    t = I[..., None]
    col = navy + (royal - navy) * np.clip(t / 0.45, 0, 1)
    col = col + (azure - royal) * np.clip((t - 0.45) / 0.45, 0, 1)
    col = col + (white - azure) * np.clip((t - 0.95) / 0.45, 0, 1)
    # vignette
    v = np.clip(1.15 - 0.9 * np.hypot((x - w / 2) / w, (y - h / 2) / h), 0, 1)[..., None]
    col = col * (0.55 + 0.45 * v)
    img = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
    img = img.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    # fine dither against banding
    a = np.asarray(img).astype(float) + rng.normal(0, 1.2, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

render(False, 11).save(f"{out}/nebula-a.jpg", quality=90)
render(True, 23).save(f"{out}/nebula-b.jpg", quality=90)
print("NEBULA_DONE", out)

# ---- animated OOBE layers: smooth "silky ribbon" petals as white RGBA alpha masks (no noise texture);
# wonda-oobe colours them and rotates each layer at its own speed, so the bloom swirls.
def ribbon_layer(size, n, width, twist, reach, gloss, phase=0.0):
    h = w = size
    y, x = np.mgrid[0:h, 0:w].astype(float)
    dx, dy = (x - w / 2) / w, (y - h / 2) / w
    r = np.hypot(dx, dy) + 1e-6; th = np.arctan2(dy, dx)
    a = np.zeros((h, w))
    for k in range(n):
        c = phase + 2 * np.pi * k / n
        d = np.angle(np.exp(1j * (th - c - twist * r)))            # curved ribbon centre line
        body = np.exp(-(d / width) ** 2)                            # broad smooth petal
        edge = np.exp(-((d - width * 0.75) / (width * 0.18)) ** 2)  # glossy rim on one side
        radial = (r / reach) ** 0.6 * np.exp(-(r / reach) ** 2.2)   # grows out of the core, fades softly
        a = np.maximum(a, (0.75 * body + gloss * edge) * radial / 0.55)
    win = np.clip((0.47 - r) / 0.12, 0, 1) ** 2
    a = np.clip(a * win, 0, 1)
    img = Image.fromarray((a * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(size / 160))
    rgba = Image.new("RGBA", (w, h), (255, 255, 255, 0)); rgba.putalpha(img)
    return rgba

ribbon_layer(720, 5, 0.42, 3.4, 0.30, 0.55).save(f"{out}/layer-arms-a.png")
ribbon_layer(720, 4, 0.30, -2.6, 0.24, 0.45, 0.6).save(f"{out}/layer-arms-b.png")
ribbon_layer(720, 6, 0.55, 4.2, 0.38, 0.25, 1.1).save(f"{out}/layer-arms-c.png")
print("LAYERS_DONE")
