#!/bin/bash
# 2026-12-08: real hypervisor guest tools replace the removed "Wonda VM Tools" app. Everything is gated so nothing
# runs on real hardware: systemd units by ConditionVirtualization / device BindsTo, session agents by a device test.
#  VMware: open-vm-tools(+desktop)  (units: ConditionVirtualization=vmware, shipped)
#  QEMU/UTM/virt-manager: qemu-guest-agent (BindsTo the virtio guest_agent port, shipped) + spice-vdagent (drop-in below)
#  Hyper-V: hyperv-daemons (hv-kvp/hv-vss BindsTo the vmbus device, shipped)
#  VirtualBox: virtualbox-guest-utils/x11 are NOT in Debian 13 (main/contrib); in-kernel vboxguest + vboxsf + vboxvideo
#  (and vmwgfx for VMSVGA) are used instead.
set -e
C=/build/chroot
for d in proc sys dev; do mountpoint -q $C/$d || mount --bind /$d $C/$d; done
rm -f $C/etc/resolv.conf; cp /etc/resolv.conf $C/etc/resolv.conf
chroot $C bash -c 'export DEBIAN_FRONTEND=noninteractive; apt-get update -qq; apt-get install -y --no-install-recommends open-vm-tools open-vm-tools-desktop qemu-guest-agent spice-vdagent hyperv-daemons >/dev/null; apt-get clean'
# the old Wonda VM Tools app is gone (moved to /workspace/work/wonda-removed/vmtools)
rm -f $C/usr/local/bin/wonda-vm-tools $C/usr/local/sbin/wonda-vmtools-helper $C/usr/share/applications/wonda-vm-tools.desktop
for u in spice-vdagentd.service spice-vdagentd.socket; do
  mkdir -p $C/etc/systemd/system/$u.d
  printf '[Unit]\nConditionVirtualization=vm\nConditionPathExists=/dev/virtio-ports/com.redhat.spice.0\n' > $C/etc/systemd/system/$u.d/wonda-vm-only.conf
done
install -m755 /workspace/wondaos/overlay/usr/local/bin/wonda-guest-session $C/usr/local/bin/wonda-guest-session
sed -i -E 's#^Exec=.*spice-vdagent.*$#Exec=/usr/local/bin/wonda-guest-session spice#' $C/etc/xdg/autostart/spice-vdagent.desktop
sed -i -E 's#^Exec=.*vmware-user-suid-wrapper.*$#Exec=/usr/local/bin/wonda-guest-session vmware#' $C/etc/xdg/autostart/vmware-user.desktop
grep -h "^Exec" $C/etc/xdg/autostart/spice-vdagent.desktop $C/etc/xdg/autostart/vmware-user.desktop
rm -f $C/etc/resolv.conf; ln -sf /run/NetworkManager/resolv.conf $C/etc/resolv.conf
for d in dev sys proc; do mountpoint -q $C/$d && umount -l $C/$d; done
echo STEP03G_DONE
