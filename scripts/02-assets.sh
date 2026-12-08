#!/bin/bash
# Generate derived assets on the host (ImageMagick + sox) into /build/gen.
set -e
A=/workspace/wondaos/assets
G=/build/gen
rm -rf $G; mkdir -p $G/plymouth $G/sounds $G/icons $G/calamares $G/oobe
# --- OOBE background: original procedural blue nebula (needs python3 numpy+PIL on host)
/usr/bin/python3 -c 'import numpy' 2>/dev/null || apt-get install -y python3-numpy python3-pil
/usr/bin/python3 /workspace/wondaos/scripts/gen-nebula.py $G/oobe 1600 1000
# --- Plymouth: logo (from user's flat logo) + spinner dot
convert $A/flat/wonda-flat-src.png -trim +repage -resize 150x150 -background none -gravity center -extent 150x150 $G/plymouth/logo.png
convert -size 16x16 xc:none -fill white -draw "circle 7.5,7.5 7.5,2" $G/plymouth/dot.png
# --- Distributor icons (flat logo)
for s in 16 22 24 32 48 64 128 256 512; do mkdir -p $G/icons/${s}x${s}; cp $A/flat/wonda-flat-$s.png $G/icons/${s}x${s}/wonda.png; done
# Start-button icon: logo on transparent square
cp $A/flat/wonda-flat-48.png $G/wonda-start.png
# --- Calamares branding images
cp $A/flat/wonda-flat-256.png $G/calamares/logo.png
cp $A/flat/wonda-flat-48.png  $G/calamares/icon.png
cp $A/flat/wonda-wordmark-flat.png $G/calamares/wordmark.png
# dark-text copy of the wordmark for light pages (white letters -> #1b1b1b)
convert $A/flat/wonda-wordmark-flat.png -fuzz 12% -fill '#1b1b1b' -opaque white $G/calamares/wordmark-dark.png
convert $A/wallpapers/wonda-bloom-light.jpg -resize 1280x800^ -gravity center -extent 1280x800 $G/calamares/background.jpg
# --- Everest: original Wonda sound theme (numpy-synthesised marimba/glass tones; no Windows or third-party audio)
/usr/bin/python3 /workspace/wondaos/scripts/gen-sounds.py $G/sounds
# --- Everest: Wonda Glass icon theme (original SVG art) + GRUB not here (04 renders its theme)
/usr/bin/python3 /workspace/wondaos/scripts/gen-glass-icons.py $G/icon-themes
ls -la $G $G/*
echo ASSETS_DONE
