#!/bin/bash
# Wine: 64-bit + 32-bit Windows .exe support. Falls back to wine64 only if i386 fails.
set -e
C=/build/chroot
for d in proc sys dev dev/pts; do mountpoint -q $C/$d || mount --bind /$d $C/$d; done
# keep downloaded debs off the small / (juicefs)
mkdir -p /workspace/work/aptcache/partial; mountpoint -q $C/var/cache/apt/archives || mount --bind /workspace/work/aptcache $C/var/cache/apt/archives
chroot $C /bin/bash -c '
export DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
dpkg --add-architecture i386
apt-get update -qq
if apt-get install -y --no-install-recommends wine wine64 wine32:i386 libwine libwine:i386 fonts-wine mesa-vulkan-drivers:i386 libvulkan1:i386; then
  echo WINE_MODE=full
else
  echo "WINE32 FAILED - fallback to wine64 only"
  apt-get install -y --no-install-recommends wine wine64 libwine fonts-wine
  echo WINE_MODE=wine64-only
fi
for p in winetricks dxvk dxvk-wine64 dxvk-wine32 vkd3d-proton; do apt-cache policy $p | head -3; done
apt-get install -y --no-install-recommends winetricks || echo WINETRICKS_FAIL
apt-get install -y --no-install-recommends dxvk dxvk-wine64 dxvk-wine32:i386 || apt-get install -y --no-install-recommends dxvk || echo DXVK_DEB_FAIL
apt-get clean
wine --version || true
ls /usr/share/applications/ | grep -i wine || true
'
umount $C/var/cache/apt/archives 2>/dev/null || true
echo WINE_DONE
