#!/bin/bash
# Install all chroot packages (skipping unavailable ones). Run as root.
set -e
C=/build/chroot
for d in proc sys dev dev/pts; do mountpoint -q $C/$d || mount --bind /$d $C/$d; done
cat > $C/etc/apt/sources.list <<S
deb http://deb.debian.org/debian trixie main contrib non-free non-free-firmware
deb http://deb.debian.org/debian trixie-updates main contrib non-free non-free-firmware
deb http://security.debian.org/debian-security trixie-security main contrib non-free non-free-firmware
S
echo wonda-pc > $C/etc/hostname
printf '127.0.0.1 localhost\n127.0.1.1 wonda-pc\n::1 localhost ip6-localhost ip6-loopback\n' > $C/etc/hosts
rm -f $C/etc/resolv.conf; cp /etc/resolv.conf $C/etc/resolv.conf
printf '#!/bin/sh\nexit 101\n' > $C/usr/sbin/policy-rc.d; chmod +x $C/usr/sbin/policy-rc.d
cat > $C/etc/apt/apt.conf.d/99wonda <<A
APT::Install-Recommends "false";
APT::Install-Suggests "false";
Acquire::Languages "none";
A
PKGS="linux-image-amd64 live-boot live-boot-initramfs-tools systemd-sysv sudo dbus dbus-x11 libpam-systemd locales console-setup keyboard-configuration
 xserver-xorg-core xserver-xorg-video-fbdev xserver-xorg-video-vesa xserver-xorg-video-qxl xserver-xorg-video-amdgpu xserver-xorg-video-ati xserver-xorg-input-libinput xinit x11-xserver-utils
 xfce4-session xfwm4 xfce4-panel xfdesktop4 xfce4-settings xfconf thunar xfce4-terminal xfce4-notifyd xfce4-power-manager xfce4-whiskermenu-plugin xfce4-docklike-plugin xfce4-pulseaudio-plugin libxfce4ui-utils
 lightdm lightdm-gtk-greeter
 network-manager network-manager-gnome wpasupplicant wireless-regdb iw rfkill
 firmware-linux-free firmware-iwlwifi firmware-realtek firmware-atheros firmware-misc-nonfree
 chromium picom ntfs-3g exfatprogs xfce4-clipman gir1.2-lightdm-1 memtest86+ pulseaudio-utils abiword gnumeric mousepad ristretto galculator
 pipewire pipewire-pulse wireplumber pavucontrol alsa-utils libcanberra-gtk3-module gnome-session-canberra sound-theme-freedesktop
 mate-polkit polkitd pkexec udisks2 gvfs at-spi2-core papirus-icon-theme orchis-gtk-theme adwaita-icon-theme fonts-noto-core fonts-dejavu-core zram-tools
 plymouth plymouth-label calamares calamares-settings-debian grub-pc-bin grub-efi-amd64-bin grub2-common efibootmgr os-prober
 spice-vdagent open-vm-tools open-vm-tools-desktop qemu-guest-agent mesa-vulkan-drivers libvulkan1 vulkan-tools xdotool x11-utils cabextract unzip curl
 librsvg2-common python3-gi gir1.2-gtk-3.0 python3-gi-cairo
 ca-certificates nano less procps e2fsprogs dosfstools rsync squashfs-tools"
PKGS=$(echo $PKGS)
chroot $C /bin/bash -c "export DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
echo 'keyboard-configuration keyboard-configuration/layoutcode string us' | debconf-set-selections
echo 'locales locales/default_environment_locale select en_US.UTF-8' | debconf-set-selections
echo 'locales locales/locales_to_be_generated multiselect en_US.UTF-8 UTF-8' | debconf-set-selections
apt-get update -qq
OK=''; MISS=''
for p in $PKGS; do if apt-cache show \$p >/dev/null 2>&1; then OK=\"\$OK \$p\"; else MISS=\"\$MISS \$p\"; fi; done
echo MISSING:\$MISS
apt-get install -y \$OK
apt-get clean
"
du -sh -x $C 2>/dev/null || true
echo PKGS_DONE
