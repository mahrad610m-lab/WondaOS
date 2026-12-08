#!/usr/bin/env python3
"""WondaOS Everest first-boot "installing" screen assets for the Plymouth theme (original art, Selawik OFL font).
Writes into overlay/usr/share/plymouth/themes/wonda/: fb-title.png, fb-sub.png, fb-d0..9.png, fb-pct.png,
fb-foot.png, fb-dot.png. Plymouth needs no font/label plugin this way (works in any initramfs, BIOS + UEFI).
Usage: gen-firstboot.py [OUTDIR]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "/workspace/wondaos/overlay/usr/share/plymouth/themes/wonda"
F = "/workspace/wondaos/assets/fonts/selawik/"
os.makedirs(OUT, exist_ok=True)


def text_png(name, s, font, size, alpha=255):
    f = ImageFont.truetype(F + font, size)
    l, t, r, b = f.getbbox(s)
    asc, desc = f.getmetrics()
    w, h = r - l + 4, asc + desc + 4
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - l, 2), s, font=f, fill=(255, 255, 255, alpha))
    im.save(os.path.join(OUT, name))


text_png("fb-title.png", "Installing WondaOS", "selawksl.ttf", 26)
text_png("fb-sub.png", "Getting things ready", "selawksl.ttf", 18, 230)
for d in range(10):
    text_png(f"fb-d{d}.png", str(d), "selawksl.ttf", 18, 230)
text_png("fb-pct.png", "%", "selawksl.ttf", 18, 230)
text_png("fb-foot.png", "Don't turn off your computer", "selawksl.ttf", 14, 190)
# small anti-aliased white dot (drawn 8x and downsampled)
s = 8; big = Image.new("RGBA", (7 * s, 7 * s), (0, 0, 0, 0))
ImageDraw.Draw(big).ellipse((0, 0, 7 * s - 1, 7 * s - 1), fill=(255, 255, 255, 255))
big.resize((7, 7), Image.LANCZOS).save(os.path.join(OUT, "fb-dot.png"))
print("firstboot assets ->", OUT)
