#!/usr/bin/env python3
"""WondaOS taskbar search bar (Win11-style pill: magnifier glyph + "Search"), original art drawn here.
Writes search-{light,dark}.png and search-{light,dark}-hover.png (+ @2x) into OUTDIR (default /usr/share/wonda/searchbar).
Shown by the genmon panel plugin (wonda-searchbar feed); 4x supersampled for clean edges. Font: Selawik (OFL)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/wonda/searchbar"
FONT = os.environ.get("SELAWIK", "/workspace/wondaos/assets/fonts/selawik/selawksl.ttf")
W, H = 216, 34          # pill size at 100 % (taskbar is 48 px tall)
STYLE = {  # fill rgba, border rgba, glyph rgba, text rgba
    "light":       ((255, 255, 255, 222), (0, 0, 0, 22),       (32, 32, 32, 255),    (96, 96, 96, 255)),
    "light-hover": ((255, 255, 255, 250), (0, 0, 0, 30),       (20, 20, 20, 255),    (72, 72, 72, 255)),
    "dark":        ((255, 255, 255, 22),  (255, 255, 255, 20), (240, 240, 240, 255), (196, 196, 196, 255)),
    "dark-hover":  ((255, 255, 255, 36),  (255, 255, 255, 28), (255, 255, 255, 255), (222, 222, 222, 255)),
}


def render(name, scale):
    fill, border, glyph, text = STYLE[name]
    ss = 4 * scale
    w, h = W * ss, H * ss
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = h // 2
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=border)
    b = 1 * ss
    d.rounded_rectangle((b, b, w - 1 - b, h - 1 - b), radius=r - b, fill=fill)
    # magnifier: ring + handle down-right (own design)
    cx, cy, rr, lw = 21 * ss, 15.5 * ss, 5.6 * ss, int(1.6 * ss)
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=glyph, width=lw)
    k = 0.7071
    x0, y0 = cx + rr * k, cy + rr * k
    d.line((x0, y0, x0 + 4.6 * ss, y0 + 4.6 * ss), fill=glyph, width=lw)
    d.ellipse((x0 + 4.6 * ss - lw / 2, y0 + 4.6 * ss - lw / 2, x0 + 4.6 * ss + lw / 2, y0 + 4.6 * ss + lw / 2), fill=glyph)
    f = ImageFont.truetype(FONT, int(14 * ss))
    t = "Search"
    bb = d.textbbox((0, 0), t, font=f, anchor="ls")
    d.text((36 * ss, h / 2 + (-(bb[1]) - bb[3]) / 2 + 0.5 * ss), t, font=f, fill=text, anchor="ls")
    return im.resize((W * scale, H * scale), Image.LANCZOS)


os.makedirs(OUT, exist_ok=True)
for n in STYLE:
    render(n, 1).save(f"{OUT}/search-{n}.png")
    render(n, 2).save(f"{OUT}/search-{n}@2x.png")
print("searchbar ok", OUT)
