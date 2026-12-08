#!/bin/bash
# Render the grouped taskbar status icons (network + volume [+ battery]) and the taskbar glyphs
# from Fluent's panel icons. usage: gen-qs-icons.sh <Fluent icon dir> <out dir>
set -e
F=$1; O=$2; COL=${3:-#1b1b1b}; mkdir -p $O; T=$(mktemp -d)
g(){ f=$(find -L $F/24/panel $F/22/panel $F/symbolic -name "$1.svg" 2>/dev/null | head -1); [ -n "$f" ] || { echo "missing $1" >&2; exit 1; }
     sed -E "s/#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b/$COL/g; s/currentColor/$COL/g" "$f" > $T/$1.svg; rsvg-convert -w ${2:-20} -h ${2:-20} $T/$1.svg -o $T/$1.png; echo $T/$1.png; }
declare -A NET=([wifi]=network-wireless-signal-excellent-symbolic [wired]=network-wired-symbolic [nonet]=network-wireless-offline-symbolic)
declare -A VOL=([high]=audio-volume-high-symbolic [low]=audio-volume-low-symbolic [mute]=audio-volume-muted-symbolic)
declare -A BAT=([bat]=battery-good-symbolic [batlow]=battery-low-symbolic [batchg]=battery-good-charging-symbolic)
for n in "${!NET[@]}"; do for v in "${!VOL[@]}"; do
  a=$(g ${NET[$n]}); b=$(g ${VOL[$v]})
  convert -size 60x32 xc:none $a -geometry +6+6 -composite $b -geometry +34+6 -composite $O/qs-$n-$v.png
  for k in "${!BAT[@]}"; do c=$(g ${BAT[$k]})
    convert -size 88x32 xc:none $a -geometry +6+6 -composite $b -geometry +34+6 -composite $c -geometry +62+6 -composite $O/qs-$n-$v-$k.png
  done
done; done
ls $O | wc -l; rm -rf $T
