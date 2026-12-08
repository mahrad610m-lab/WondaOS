#!/bin/bash
# Everest boot manager theme: original navy "Choose an operating system" screen (look-alike of the Win11/LiberNT boot manager,
# no Microsoft art). Fonts = Selawik (OFL) converted with the chroot's grub-mkfont. Usage: gen-grub-theme.sh CHROOT OUTDIR
set -e
C=$1; T=$2; A=/workspace/wondaos/assets
mkdir -p $T/icons
cp $A/fonts/selawik/selawk.ttf $A/fonts/selawik/selawksl.ttf $C/tmp/
for s in 14 20; do chroot $C grub-mkfont -s $s -n "Selawik" -o /tmp/selawik-$s.pf2 /tmp/selawk.ttf; mv $C/tmp/selawik-$s.pf2 $T/; done
chroot $C grub-mkfont -s 28 -n "Selawik Light" -o /tmp/selawik-28.pf2 /tmp/selawksl.ttf; mv $C/tmp/selawik-28.pf2 $T/
rm -f $C/tmp/selawk.ttf $C/tmp/selawksl.ttf
python3 - $T $A <<'PY'
import sys
from PIL import Image, ImageDraw, ImageFilter
T, A = sys.argv[1], sys.argv[2]
W, H = 1024, 768
# background: deep navy with a soft blue glow bottom-right (original)
bg = Image.new("RGB", (W, H), (10, 36, 84))
glow = Image.new("L", (W, H), 0); d = ImageDraw.Draw(glow)
d.ellipse((560, 380, 1300, 1000), fill=150); d.ellipse((-300, -350, 420, 260), fill=70)
glow = glow.filter(ImageFilter.GaussianBlur(140))
bg = Image.composite(Image.new("RGB", (W, H), (22, 92, 178)), bg, glow)
bg.save(f"{T}/background.png")
# selection tile (9-slice): translucent white
def tile(name, size, rgba):
    Image.new("RGBA", size, rgba).save(f"{T}/{name}.png")
for k in "nw n ne w e sw s se".split():
    tile("sel_" + k, (2, 2), (255, 255, 255, 60))
tile("sel_c", (8, 8), (255, 255, 255, 60))
# icons 48px
S = 48
def canvas():
    im = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def save(im, n): im.resize((S, S), Image.LANCZOS).save(f"{T}/icons/{n}.png")
logo = Image.open(f"{A}/flat/wonda-flat-256.png").convert("RGBA").resize((S, S), Image.LANCZOS)
im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); im.alpha_composite(logo); im.save(f"{T}/icons/wonda.png")
im, d = canvas()  # install: rounded square + down arrow
d.rounded_rectangle((16, 16, 176, 176), 34, fill=(0, 120, 212, 255))
d.polygon([(96, 150), (52, 100), (80, 100), (80, 44), (112, 44), (112, 100), (140, 100)], fill="white"); save(im, "install")
im, d = canvas()  # options: gear (ring + teeth)
import math
for i in range(8):
    a = i * math.pi / 4; x, y = 96 + 64 * math.cos(a), 96 + 64 * math.sin(a)
    d.ellipse((x - 17, y - 17, x + 17, y + 17), fill="white")
d.ellipse((40, 40, 152, 152), fill="white"); d.ellipse((72, 72, 120, 120), fill=(0, 0, 0, 0)); save(im, "options")
im, d = canvas()  # memtest: chip
d.rounded_rectangle((52, 52, 140, 140), 12, fill="white")
for i in range(4):
    o = 62 + i * 22
    for r in ((o, 28, o + 10, 52), (o, 140, o + 10, 164), (28, o, 52, o + 10), (140, o, 164, o + 10)): d.rectangle(r, fill="white")
save(im, "memtest")
PY
cat > $T/theme.txt <<'TH'
title-text: ""
desktop-image: "background.png"
desktop-color: "#0a2454"
terminal-font: "Selawik Regular 14"
+ label { left = 12% top = 13% width = 80% height = 40 text = "Choose an operating system" font = "Selawik Light Regular 28" color = "#ffffff" }
+ boot_menu {
  left = 12% top = 26% width = 60% height = 56%
  item_font = "Selawik Regular 20" item_color = "#ffffff"
  selected_item_font = "Selawik Regular 20" selected_item_color = "#ffffff"
  icon_width = 40 icon_height = 40 item_icon_space = 18
  item_height = 56 item_padding = 8 item_spacing = 10
  selected_item_pixmap_style = "sel_*.png"
  scrollbar = false
}
+ label { left = 12% top = 88% width = 80% height = 24 id = "__timeout__" text = "Starting WondaOS Everest in %d seconds" font = "Selawik Regular 14" color = "#cfe0ff" }
+ label { left = 12% top = 92% width = 80% height = 24 text = "Arrow keys to choose  ·  Enter to start  ·  Startup options for safe mode and the memory test" font = "Selawik Regular 14" color = "#9fb6e0" }
TH
echo GRUB_THEME_OK
