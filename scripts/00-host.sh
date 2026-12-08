#!/bin/bash
# Host prep on Debian 13 aarch64: tools, binfmt for qemu-x86_64, debootstrap amd64 trixie minbase.
set -x
grep -q '(none)' /etc/hosts || echo "127.0.0.1 $(hostname)" | sudo tee -a /etc/hosts
export DEBIAN_FRONTEND=noninteractive
sudo apt-get update -qq
sudo -E apt-get install -y --no-install-recommends qemu-user-static binfmt-support debootstrap xorriso squashfs-tools mtools dosfstools imagemagick librsvg2-bin python3-numpy python3-pil xvfb python3-gi python3-gi-cairo gir1.2-gtk-3.0 x11-apps sox libsox-fmt-all python3 ca-certificates qemu-system-x86 qemu-utils socat ovmf apt-utils
sudo -E apt-get install -y --no-install-recommends grub-pc-bin grub-efi-amd64-bin grub-common || echo "GRUB_AMD64_HOST_FAIL"
mountpoint -q /proc/sys/fs/binfmt_misc || sudo mount -t binfmt_misc binfmt_misc /proc/sys/fs/binfmt_misc
for a in x86_64 i386; do
  if [ ! -e /proc/sys/fs/binfmt_misc/qemu-$a ]; then
    f=$(ls /usr/lib/binfmt.d/qemu-$a*.conf | head -1)
    sudo sh -c "cat $f > /proc/sys/fs/binfmt_misc/register"
  fi
done
cat /proc/sys/fs/binfmt_misc/qemu-x86_64
echo HOST_DONE
sudo mkdir -p /build
if [ -z "$SKIP_DEBOOTSTRAP" ] && [ ! -x /build/chroot/bin/bash ]; then
  sudo debootstrap --arch=amd64 --variant=minbase --components=main,contrib,non-free,non-free-firmware trixie /build/chroot http://deb.debian.org/debian
fi
echo DEBOOTSTRAP_DONE
