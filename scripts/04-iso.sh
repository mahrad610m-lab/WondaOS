#!/bin/bash
# Stage ISO tree: offline grub repo, GRUB BIOS/EFI images, kernel/initrd, squashfs xz. Then runs 04b-mkiso.sh. Scratch: /build (chroot) ; staging + output on /workspace (/ is too small for both).
set -e
# safety (2026-12-07): the final ISO is only written when the user says "make the ISO" -> needs MAKE_FINAL=1
if [ -z "$OUT" ] && [ -z "$MAKE_FINAL" ]; then echo "04-iso: refusing to write the final ISO without MAKE_FINAL=1 (set OUT= for a test image)"; exit 3; fi
C=/build/chroot
S=${STAGING:-/workspace/work/wonda-staging}
OUT=${OUT:-/workspace/wondaos/WondaOS-Everest-amd64.iso}
rm -rf $S; mkdir -p $S/live $S/boot/grub $S/EFI/BOOT
# re-runnable: (re)mount API fs + DNS for the chroot apt step
for d in proc sys dev dev/pts; do mountpoint -q $C/$d || mount --bind /$d $C/$d; done
rm -f $C/etc/resolv.conf; cp /etc/resolv.conf $C/etc/resolv.conf
# offline repo with grub-pc / grub-efi for the installer's bootloader step (calamares sources-media uses file:/run/live/medium trixie main)
mkdir -p /build/pool
chroot $C /bin/bash -c 'cd /tmp && rm -rf debs && mkdir debs && cd debs && apt-get update -qq && apt-get download grub-pc grub-efi grub-efi-amd64 grub-efi-amd64-unsigned 2>&1 | tail -2; ls'
mkdir -p $S/pool/main $S/dists/trixie/main/binary-amd64
cp $C/tmp/debs/*.deb $S/pool/main/ 2>/dev/null || true
rm -rf $C/tmp/debs
( cd $S && apt-ftparchive packages pool > dists/trixie/main/binary-amd64/Packages && gzip -k dists/trixie/main/binary-amd64/Packages && \
  apt-ftparchive -o APT::FTPArchive::Release::Suite=trixie -o APT::FTPArchive::Release::Codename=trixie -o APT::FTPArchive::Release::Components=main -o APT::FTPArchive::Release::Architectures=amd64 release dists/trixie > /tmp/Release && mv /tmp/Release dists/trixie/Release )
# GRUB images built with the chroot's (amd64) grub tools via qemu-user
cat > $C/tmp/early.cfg <<G
search --no-floppy --set=root --file /live/wondaos.id
set prefix=(\$root)/boot/grub
configfile (\$root)/boot/grub/grub.cfg
G
MODS="iso9660 part_msdos part_gpt fat normal search search_fs_file configfile linux echo test ls cat sleep all_video gfxterm font loopback"
chroot $C grub-mkimage -O i386-pc-eltorito -c /tmp/early.cfg -p /boot/grub -o /tmp/eltorito.img biosdisk $MODS
chroot $C grub-mkimage -O x86_64-efi -c /tmp/early.cfg -p /boot/grub -o /tmp/bootx64.efi $MODS efi_gop efi_uga
mkdir -p $S/boot/grub/i386-pc
mv $C/tmp/eltorito.img $S/boot/grub/i386-pc/eltorito.img
cp $C/usr/lib/grub/i386-pc/boot_hybrid.img /build/boot_hybrid.img
mv $C/tmp/bootx64.efi $S/EFI/BOOT/BOOTX64.EFI
cp -r $C/usr/lib/grub/x86_64-efi $S/boot/grub/ ; cp -r $C/usr/lib/grub/i386-pc/*.mod $C/usr/lib/grub/i386-pc/*.lst $S/boot/grub/i386-pc/
rm -f $S/boot/grub/x86_64-efi/*.module $C/tmp/early.cfg
touch $S/live/wondaos.id
# Everest boot manager (Win11/LiberNT-style "Choose an operating system" screen; original art, Selawik font made with grub-mkfont)
bash /workspace/wondaos/scripts/gen-grub-theme.sh $C $S/boot/grub/themes/wonda || echo "GRUB theme failed: text menu only"
cp $C/boot/memtest86+x64.bin $S/boot/memtest.bin 2>/dev/null || true
cp $C/boot/memtest86+x64.efi $S/boot/memtest.efi 2>/dev/null || true
cat > $S/boot/grub/grub.cfg <<'G'
set default=0
set timeout=5
set timeout_style=menu
insmod all_video
set color_normal=white/blue
set color_highlight=blue/white
set menu_color_normal=white/blue
set menu_color_highlight=blue/white
if loadfont /boot/grub/themes/wonda/selawik-20.pf2 ; then
  loadfont /boot/grub/themes/wonda/selawik-28.pf2
  loadfont /boot/grub/themes/wonda/selawik-14.pf2
  set gfxmode=1024x768,auto
  insmod gfxterm
  insmod png
  terminal_output gfxterm
  set theme=/boot/grub/themes/wonda/theme.txt
fi
menuentry "WondaOS Everest" --class wonda {
    linux /live/vmlinuz boot=live quiet splash loglevel=3 vt.global_cursor_default=0 hostname=wonda-pc
    initrd /live/initrd.img
}
menuentry "Install WondaOS" --class install {
    linux /live/vmlinuz boot=live quiet splash loglevel=3 vt.global_cursor_default=0 hostname=wonda-pc wonda.install
    initrd /live/initrd.img
}
submenu "Startup options" --class options {
  menuentry "Safe mode (basic graphics)" --class wonda {
      linux /live/vmlinuz boot=live nomodeset hostname=wonda-pc wonda.safe
      initrd /live/initrd.img
  }
  menuentry "Safe mode with no animations or compositor" --class wonda {
      linux /live/vmlinuz boot=live nomodeset hostname=wonda-pc wonda.safe wonda.noanim
      initrd /live/initrd.img
  }
  menuentry "Start in text mode (console)" --class wonda {
      linux /live/vmlinuz boot=live hostname=wonda-pc systemd.unit=multi-user.target
      initrd /live/initrd.img
  }
  if [ "$grub_platform" = "pc" -a -f /boot/memtest.bin ]; then
    menuentry "Memory diagnostic (RAM test)" --class memtest { linux16 /boot/memtest.bin }
  fi
  if [ "$grub_platform" = "efi" -a -f /boot/memtest.efi ]; then
    menuentry "Memory diagnostic (RAM test)" --class memtest { chainloader /boot/memtest.efi }
  fi
  if [ "$grub_platform" = "efi" ]; then
    menuentry "UEFI firmware settings" --class options { fwsetup }
  fi
  menuentry "Restart" { reboot }
  menuentry "Turn off" { halt }
}
G
# EFI system partition image
dd if=/dev/zero of=$S/boot/grub/efi.img bs=1M count=10 status=none
mkfs.vfat -n WONDAEFI $S/boot/grub/efi.img >/dev/null
mmd -i $S/boot/grub/efi.img ::/EFI ::/EFI/BOOT
mcopy -i $S/boot/grub/efi.img $S/EFI/BOOT/BOOTX64.EFI ::/EFI/BOOT/BOOTX64.EFI
# kernel/initrd
cp -L $C/vmlinuz $S/live/vmlinuz 2>/dev/null || cp $(ls $C/boot/vmlinuz-* | tail -1) $S/live/vmlinuz
cp -L $C/initrd.img $S/live/initrd.img 2>/dev/null || cp $(ls $C/boot/initrd.img-* | tail -1) $S/live/initrd.img
# clean chroot, then squash
for d in dev/pts dev sys proc; do mountpoint -q $C/$d && umount -l $C/$d; done
rm -f $C/usr/sbin/policy-rc.d $C/etc/resolv.conf
ln -sf /run/NetworkManager/resolv.conf $C/etc/resolv.conf 2>/dev/null || true
rm -rf $C/var/lib/apt/lists/* $C/var/cache/apt/*.bin $C/tmp/* $C/var/tmp/* $C/root/.bash_history
mkdir -p $C/var/lib/apt/lists/partial
# Installer "Test Wonda" button: TEST ISO ONLY (WONDA_TEST=1). Without the flag the stock overlay sidebar is
# (re)installed, so a final ISO never carries it even if the chroot was used for a test build before.
SB=/etc/calamares/branding/wonda/calamares-sidebar.qml
cp /workspace/wondaos/overlay$SB $C$SB
if [ "$WONDA_TEST" = 1 ]; then
  [ -z "$MAKE_FINAL" ] || { echo "04-iso: WONDA_TEST=1 together with MAKE_FINAL=1 is not allowed"; exit 4; }
  python3 - $C$SB /workspace/wondaos/overlay-test/testwonda-button.qml <<'PY'
import sys
q, b = sys.argv[1], open(sys.argv[2]).read()
s = open(q).read().rstrip(); assert s.endswith("}")
open(q, "w").write(s[:-1] + b + "}\n")
PY
  echo "04-iso: TEST build: Test Wonda button added"
fi
mksquashfs $C $S/live/filesystem.squashfs -noappend ${SQUASH_OPTS:--comp xz -b 1M -Xbcj x86} -processors 2 -no-progress -e boot/grub
du -sh $S/live/*
[ -n "$SKIP_MKISO" ] || bash /workspace/wondaos/scripts/04b-mkiso.sh
