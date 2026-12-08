#!/bin/bash
# Write the hybrid BIOS/UEFI ISO (label WONDAOS_EVEREST) from the staged tree made by 04-iso.sh, plus .sha256.
# Needs /build/boot_hybrid.img (copied from the chroot's grub-pc-bin by 04-iso.sh).
set -e
if [ -z "$OUT" ] && [ -z "$MAKE_FINAL" ]; then echo "04b: refusing to write the final ISO without MAKE_FINAL=1"; exit 3; fi
S=${STAGING:-/workspace/work/wonda-staging}
OUT=${OUT:-/workspace/wondaos/WondaOS-Everest-amd64.iso}
[ -f /build/boot_hybrid.img ] || cp /build/chroot/usr/lib/grub/i386-pc/boot_hybrid.img /build/boot_hybrid.img
rm -f $OUT
xorriso -as mkisofs -iso-level 3 -r -J -joliet-long -V ${VOLID:-WONDAOS_EVEREST} -o $OUT \
  --grub2-mbr /build/boot_hybrid.img -partition_offset 16 \
  -b boot/grub/i386-pc/eltorito.img -c boot/grub/boot.cat -no-emul-boot -boot-load-size 4 -boot-info-table --grub2-boot-info \
  -eltorito-alt-boot -e boot/grub/efi.img -no-emul-boot -isohybrid-gpt-basdat \
  $S
cd $(dirname $OUT) && sha256sum $(basename $OUT) > $(basename $OUT).sha256
ls -la $OUT; cat $OUT.sha256
echo ISO_DONE
