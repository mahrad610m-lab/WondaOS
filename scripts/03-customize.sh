#!/bin/bash
# Apply WondaOS branding/config to /build/chroot. Run as root after 01, 01b and 02.
set -e
C=/build/chroot; O=/workspace/wondaos/overlay; G=/build/gen; A=/workspace/wondaos/assets
for d in proc sys dev dev/pts; do mountpoint -q $C/$d || mount --bind /$d $C/$d; done
# DNS + package lists for the apt steps (also works on a chroot restored from a squashfs, whose lists were cleaned)
rm -f $C/etc/resolv.conf; cp /etc/resolv.conf $C/etc/resolv.conf
printf '#!/bin/sh\nexit 101\n' > $C/usr/sbin/policy-rc.d; chmod +x $C/usr/sbin/policy-rc.d
chroot $C apt-get update -qq || true
# overlay tree
rm -f $C/etc/os-release
cp -a --no-preserve=ownership $O/. $C/
cp $O/etc/os-release $C/usr/lib/os-release
chmod 0440 $C/etc/sudoers.d/wonda-live
chmod 0755 $C/usr/local/bin/* $C/usr/local/sbin/*
# generated assets
mkdir -p $C/usr/share/backgrounds/wonda $C/usr/share/sounds/wonda/stereo $C/usr/share/pixmaps
# v8 wallpapers: original Wonda Bloom pair (light = default, dark = dark mode). assets/user-refs are references only: never shipped.
cp $A/wallpapers/wonda-bloom-light.jpg $A/wallpapers/wonda-bloom-dark.jpg $C/usr/share/backgrounds/wonda/
rm -f $C/usr/share/backgrounds/wonda/wallpaper.jpg; ln -s wonda-bloom-light.jpg $C/usr/share/backgrounds/wonda/wallpaper.jpg
# make stock xfce/desktop-base defaults point at our wallpaper as well
for f in $C/usr/share/backgrounds/xfce/*; do [ -e "$f" ] && ln -sf /usr/share/backgrounds/wonda/wonda-bloom-light.jpg "$f"; done
cp $G/sounds/*.oga $C/usr/share/sounds/wonda/stereo/
cp $G/plymouth/logo.png $G/plymouth/dot.png $C/usr/share/plymouth/themes/wonda/
for s in 16 22 24 32 48 64 128 256 512; do
  for th in hicolor; do
    mkdir -p $C/usr/share/icons/$th/${s}x${s}/apps
    cp $G/icons/${s}x${s}/wonda.png $C/usr/share/icons/$th/${s}x${s}/apps/wonda.png
    cp $G/icons/${s}x${s}/wonda.png $C/usr/share/icons/$th/${s}x${s}/apps/distributor-logo.png
  done
done
cp $G/icons/256x256/wonda.png $C/usr/share/pixmaps/wonda.png
cp $G/icons/256x256/wonda.png $C/usr/share/pixmaps/distributor-logo.png
cp $G/wonda-start.png $C/usr/share/pixmaps/wonda-start.png
# Selawik UI font (Microsoft, SIL OFL 1.1; Segoe UI metric-compatible open font - Segoe UI itself is NOT shipped)
mkdir -p $C/usr/share/fonts/truetype/selawik $C/usr/share/doc/fonts-selawik
cp $A/fonts/selawik/*.ttf $C/usr/share/fonts/truetype/selawik/
cp $A/fonts/selawik/LICENSE.txt $C/usr/share/doc/fonts-selawik/copyright
# OOBE nebula
mkdir -p $C/usr/share/wonda/oobe; cp $G/oobe/nebula-*.jpg $G/oobe/layer-arms-*.png $C/usr/share/wonda/oobe/
# Wine+: DXVK + VKD3D-Proton release DLLs (installed into prefixes by wineplus-prefix)
W=$A/wineplus; rm -rf $C/usr/share/wineplus; mkdir -p $C/usr/share/wineplus
tar xzf $W/dxvk-*.tar.gz -C $C/usr/share/wineplus && mv $C/usr/share/wineplus/dxvk-* $C/usr/share/wineplus/dxvk
if [ -z "$NO_VKD3D" ]; then tar --zstd -xf $W/vkd3d-proton-*.tar.zst -C $C/usr/share/wineplus && mv $C/usr/share/wineplus/vkd3d-proton-* $C/usr/share/wineplus/vkd3d-proton; fi
chmod -R a+rX $C/usr/share/wineplus
# only "Install WondaOS" as installer launcher: drop Debian's calamares launchers
rm -f $C/usr/share/applications/install-debian.desktop $C/usr/share/applications/calamares.desktop $C/usr/share/applications/calamares-install-debian.desktop
find $C/etc/skel $C/usr/share/applications $C/etc/xdg/autostart -name '*install-debian*' -delete 2>/dev/null || true
# calm defaults: no stray installer icon, tips, screensaver nags, crash reporters or telemetry autostarts
for f in calamares-desktop-icon xfce4-tips-autostart xscreensaver light-locker print-applet geoclue-demo-agent \
         apport-gtk update-notifier org.gnome.Evolution-alarm-notify blueman xiccd; do rm -f $C/etc/xdg/autostart/$f.desktop; done
# panel fallback layout == our layout (so a fresh panel never loads stock plugins such as power-manager-plugin)
mkdir -p $C/etc/xdg/xfce4/panel; cp $O/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml $C/etc/xdg/xfce4/panel/default.xml
cp $G/calamares/*.png $G/calamares/*.jpg $C/etc/calamares/branding/wonda/
# --- 2026-11-22 15:30 low-RAM + Win11 tweaks ---
# Super key opens the start menu (Win11 behaviour)
K=$C/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml
grep -q "wonda-start\|xfce4-popup-whiskermenu" $K || sed -i '0,/&lt;Super&gt;e" type="string" value="thunar"\/>/s//&\n      <property name="Super_L" type="string" value="\/usr\/local\/bin\/wonda-start"\/>/' $K
# failsafe session without the resident Thunar daemon (Thunar starts on demand)
python3 - $C/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-session.xml <<'PY'
import sys, xml.etree.ElementTree as ET
p = sys.argv[1]; t = ET.parse(p); fs = t.getroot().find(".//property[@name='Failsafe']")
n = int(fs.find("property[@name='Count']").get("value")); clients = []
for i in range(n):
    props = [fs.find(f"property[@name='Client{i}_{k}']") for k in ("Command", "Priority", "PerScreen")]
    clients.append(props)
    for x in props:
        if x is not None: fs.remove(x)
keep = [c for c in clients if not any(v.get("value", "").lower() == "thunar" for v in c[0].iter("value"))]
for j, c in enumerate(keep):
    for x, k in zip(c, ("Command", "Priority", "PerScreen")):
        if x is not None: x.set("name", f"Client{j}_{k}"); fs.append(x)
fs.find("property[@name='Count']").set("value", str(len(keep)))
t.write(p, encoding="UTF-8", xml_declaration=True); print("failsafe clients:", len(keep))
PY
# lazy daemons: notifyd + accessibility bus start on demand (D-Bus activation) instead of at login
rm -f $C/etc/xdg/autostart/xfce4-notifyd.desktop $C/etc/xdg/autostart/at-spi-dbus-bus.desktop
# power manager only on machines with a battery (laptops); desktops/VMs skip the daemon
sed -i 's|^Exec=xfce4-power-manager.*|Exec=sh -c "ls -d /sys/class/power_supply/BAT* >/dev/null 2>\&1 \&\& exec xfce4-power-manager"|' $C/etc/xdg/autostart/xfce4-power-manager.desktop 2>/dev/null || true
# Wine as handler for Windows executables
mkdir -p $C/usr/local/share/applications
cat > $C/usr/local/share/applications/wine.desktop <<D
[Desktop Entry]
Type=Application
Name=Wine Windows Program Loader
Comment=Run Windows programs
Exec=wine start /unix %f
Icon=wine
Terminal=false
NoDisplay=true
MimeType=application/x-ms-dos-executable;application/x-msdownload;application/x-msi;application/x-ms-shortcut;application/x-wine-extension-msp;application/vnd.microsoft.portable-executable;
D
cat > $C/etc/xdg/mimeapps.list <<D
[Default Applications]
application/x-ms-dos-executable=wine.desktop
application/x-msdownload=wine.desktop
application/x-msi=wine.desktop
application/vnd.microsoft.portable-executable=wine.desktop
x-scheme-handler/http=chromium.desktop
x-scheme-handler/https=chromium.desktop
text/html=chromium.desktop

[Added Associations]
application/x-ms-dos-executable=wine.desktop;
application/x-msdownload=wine.desktop;
application/vnd.microsoft.portable-executable=wine.desktop;
D
mkdir -p $C/etc/binfmt.d
echo ':windows:M::MZ::/usr/bin/wine:' > $C/etc/binfmt.d/wine.conf

chroot $C /bin/bash -e -c '
export DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
apt-get install -y zstd >/dev/null || true
apt-get install -y xfce4-power-manager-plugins >/dev/null 2>&1 || echo NO_PM_PLUGINS_PKG
for p in e2fsprogs dosfstools rsync squashfs-tools librsvg2-common qml6-module-qtquick qml6-module-qtquick-window qml6-module-qtqml-workerscript libxcb-cursor0; do apt-get install -y $p >/dev/null 2>&1 || echo "NO_PKG $p"; done
apt-get clean
sed -i "s/^# *en_US.UTF-8/en_US.UTF-8/" /etc/locale.gen; locale-gen >/dev/null
echo "LANG=en_US.UTF-8" > /etc/default/locale
# live user
id wonda >/dev/null 2>&1 || useradd -m -s /bin/bash -c "Wonda" -G sudo,audio,video,plugdev,netdev,cdrom wonda
passwd -d wonda
# refresh live home from skel (new skel files on re-runs)
cp -rT /etc/skel /home/wonda; chown -R wonda:wonda /home/wonda
groupadd -f autologin; usermod -aG autologin wonda
# services
systemctl enable lightdm NetworkManager zramswap wonda-vm-xorg 2>/dev/null || true
systemctl set-default graphical.target
systemctl mask apt-daily.timer apt-daily-upgrade.timer man-db.timer e2scrub_reap.service dpkg-db-backup.timer 2>/dev/null || true
systemctl disable NetworkManager-wait-online.service 2>/dev/null || true
for u in apport.service whoopsie.service popularity-contest.timer; do systemctl mask $u 2>/dev/null || true; done
dpkg -l popularity-contest apport whoopsie 2>/dev/null | grep ^ii && apt-get purge -y popularity-contest apport whoopsie || true
# plymouth + initramfs
plymouth-set-default-theme wonda
sed -i "s/^#\?COMPRESS=.*/COMPRESS=zstd/" /etc/initramfs-tools/initramfs.conf
echo "FRAMEBUFFER=y" > /etc/initramfs-tools/conf.d/splash
update-initramfs -u -k all
fc-cache -f >/dev/null 2>&1 || true
gtk-update-icon-cache -f /usr/share/icons/hicolor >/dev/null 2>&1 || true
update-desktop-database /usr/local/share/applications /usr/share/applications 2>/dev/null || true
: > /etc/machine-id
rm -f /var/lib/dbus/machine-id
'
# installed-system grub defaults (black, quick, quiet splash)
sed -i 's/^GRUB_DISTRIBUTOR=.*/GRUB_DISTRIBUTOR="WondaOS"/; s/^GRUB_TIMEOUT=.*/GRUB_TIMEOUT=1/; s/^GRUB_CMDLINE_LINUX_DEFAULT=.*/GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"/' $C/etc/default/grub 2>/dev/null || true
rm -f $C/usr/sbin/policy-rc.d $C/etc/resolv.conf; ln -sf /run/NetworkManager/resolv.conf $C/etc/resolv.conf
for d in dev/pts dev sys proc; do mountpoint -q $C/$d && umount -l $C/$d; done
echo STEP03_DONE
