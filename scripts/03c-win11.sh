#!/bin/bash
# WondaOS Win11-style look (2026-11-22): Fluent icons + Fluent round GTK/xfwm4 theme (vinceliuice, GPL-3.0; NO Microsoft assets),
# Wonda Start / quick settings / task view (overlay scripts), centred taskbar with genmon status button.
# Run as root after 03-customize.sh (re-runnable). Falls back to Papirus / Orchis if the Fluent archives are missing.
set -e
C=/build/chroot; O=/workspace/wondaos/overlay; A=/workspace/wondaos/assets; S=/workspace/wondaos/scripts
for d in proc sys dev dev/pts; do mountpoint -q $C/$d || mount --bind /$d $C/$d; done
rm -f $C/etc/resolv.conf; cp /etc/resolv.conf $C/etc/resolv.conf
printf '#!/bin/sh\nexit 101\n' > $C/usr/sbin/policy-rc.d; chmod +x $C/usr/sbin/policy-rc.d
# overlay again (new/changed files since 03)
cp -a --no-preserve=ownership $O/. $C/
find $C/usr/local/lib/wonda -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
chmod 0755 $C/usr/local/bin/* $C/usr/local/sbin/*
chmod 0440 $C/etc/sudoers.d/wonda-live $C/etc/sudoers.d/wonda-oobe
# stale bits from the previous panel layout
rm -rf $C/etc/skel/.config/xfce4/panel/launcher-10 $C/etc/skel/.config/xfce4/panel/launcher-11 \
       $C/home/wonda/.config/xfce4/panel/launcher-10 $C/home/wonda/.config/xfce4/panel/launcher-11
rm -f $C/usr/local/bin/wonda-dnd $C/usr/share/applications/wonda-dnd.desktop
# Fluent themes
ICON=Papirus; GTK=Orchis-Light
if [ -f $A/fluent/Fluent-icon-theme.tar.zst ]; then
  rm -rf $C/usr/share/icons/Fluent $C/usr/share/icons/.Fluent-base; tar --zstd -xf $A/fluent/Fluent-icon-theme.tar.zst -C $C/usr/share/icons/ && ICON=Fluent
fi
if [ -f $A/fluent/Fluent-round-Light-gtk.tar.zst ]; then
  rm -rf $C/usr/share/themes/Fluent-round-Light; tar --zstd -xf $A/fluent/Fluent-round-Light-gtk.tar.zst -C $C/usr/share/themes/ && GTK=Fluent-round-Light
fi
mkdir -p $C/usr/share/doc/wonda-fluent-themes; cp $A/fluent/COPYING-* $A/fluent/SOURCE.txt $C/usr/share/doc/wonda-fluent-themes/
chown -R root:root $C/usr/share/icons/Fluent $C/usr/share/icons/.Fluent-base $C/usr/share/themes/Fluent-round-Light 2>/dev/null || true
for f in $C/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml $C/etc/gtk-3.0/settings.ini $C/etc/lightdm/lightdm-gtk-greeter.conf; do
  sed -i "s/Fluent-round-Light/$GTK/; s/\"Fluent\"/\"$ICON\"/; s/=Fluent\$/=$ICON/" $f
done
sed -i "s/value=\"Fluent-round-Light\"/value=\"$GTK\"/" $C/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml
[ -f $A/fluent/Fluent-round-Dark-gtk.tar.zst ] && { rm -rf $C/usr/share/themes/Fluent-round-Dark; tar --zstd -xf $A/fluent/Fluent-round-Dark-gtk.tar.zst -C $C/usr/share/themes/; }
[ -f $A/fluent/Fluent-dark-icon-theme.tar.zst ] && { rm -rf $C/usr/share/icons/Fluent-dark $C/usr/share/icons/.Fluent-dark-base; tar --zstd -xf $A/fluent/Fluent-dark-icon-theme.tar.zst -C $C/usr/share/icons/; }
chown -R root:root $C/usr/share/themes/Fluent-round-Dark $C/usr/share/icons/Fluent-dark $C/usr/share/icons/.Fluent-dark-base 2>/dev/null || true
# no Microsoft-brand icons anywhere (Fluent/Papirus carry app icons for Edge, Teams, Windows etc.); Wine uses our own icon
find $C/usr/share/icons/.Fluent-base $C/usr/share/icons/.Fluent-dark-base $C/usr/share/icons/Papirus $C/usr/share/icons/Papirus-Dark $C/usr/share/icons/Papirus-Light \
  \( -iname '*microsoft*' -o -iname '*windows*' -o -iname 'wine*' -o -iname '*-wine*' -o -iname '*_wine*' -o -iname '*winetricks*' -o -iname '*msedge*' \
     -o -iname '*edge*' -o -iname '*teams*' -o -iname '*skype*' -o -iname '*outlook*' -o -iname '*onedrive*' -o -iname '*xbox*' -o -iname '*office365*' \
     -o -iname '*ms-office*' -o -iname '*msoffice*' -o -iname 'ms-*' \) \( -type f -o -type l \) -delete 2>/dev/null || true
for t in Fluent Fluent-dark; do for s in scalable 48 32 24 22 16; do d=$C/usr/share/icons/$t/$s/apps; [ -d $d ] || continue
  for n in wine wine-glass winecfg; do ln -sf /usr/share/icons/hicolor/scalable/apps/wonda-wineplus.svg $d/$n.svg 2>/dev/null || true; done; done; done
# v6: Fluent everywhere - apps Fluent has no icon for get a Fluent icon of the same kind (no Microsoft assets)
for b in $C/usr/share/icons/.Fluent-base $C/usr/share/icons/.Fluent-dark-base; do d=$b/scalable/apps; [ -d $d ] || continue
  for m in org.gnumeric.gnumeric:libreoffice-calc gnumeric:libreoffice-calc; do n=${m%%:*}; t=${m##*:}; [ -e $d/$t.svg ] && ln -sf $t.svg $d/$n.svg; done
  ln -sf /usr/share/icons/hicolor/scalable/apps/wonda-wineplus.svg $d/winetricks.svg
done
sed -i 's/^Icon=winetricks$/Icon=wonda-wineplus/' $C/usr/share/applications/winetricks.desktop 2>/dev/null || true
sed -i 's/^Icon=wine$/Icon=wonda-wineplus/' $C/usr/local/share/applications/wine.desktop $C/usr/share/applications/wine*.desktop 2>/dev/null || true
# slimmer icon fallback (fewer files = faster install + smaller ISO): Fluent covers panel/status sizes, Papirus is only the app-icon fallback
rm -rf $C/usr/share/icons/Papirus-Light $C/usr/share/icons/Papirus/22x22 $C/usr/share/icons/Papirus/24x24 $C/usr/share/icons/Papirus/22x22@2x $C/usr/share/icons/Papirus/24x24@2x
if [ -d $C/usr/share/icons/Fluent-dark ]; then rm -rf $C/usr/share/icons/Papirus-Dark; sed -i 's/^Inherits=.*/Inherits=Fluent,Papirus,hicolor/' $C/usr/share/icons/Fluent-dark/index.theme; fi
# Win11 taskbar buttons: rounded tile + centred pill (docklike's own indicators are switched off in docklike-3.rc)
for v in Light Dark; do t=$C/usr/share/themes/Fluent-round-$v/gtk-3.0/gtk.css; [ -f $t ] || continue
  sed -i '/WONDA-TASKBAR-BEGIN/,/WONDA-TASKBAR-END/d' $t
  { echo '/* WONDA-TASKBAR-BEGIN */'; cat $O/usr/share/wonda/taskbar/taskbar-$(echo $v | tr A-Z a-z).css; echo '/* WONDA-TASKBAR-END */'; } >> $t
done
# sign-in / lock screen: blurred wallpaper + round avatar from the flat logo
# v8: Wonda Bloom wallpapers (light default, dark for dark mode); wallpaper.jpg stays as a compat link to the light one
mkdir -p $C/usr/share/backgrounds/wonda
cp $A/wallpapers/wonda-bloom-light.jpg $A/wallpapers/wonda-bloom-dark.jpg $C/usr/share/backgrounds/wonda/
rm -f $C/usr/share/backgrounds/wonda/wallpaper.jpg; ln -s wonda-bloom-light.jpg $C/usr/share/backgrounds/wonda/wallpaper.jpg
for f in $C/usr/share/backgrounds/xfce/*; do [ -e "$f" ] && ln -sf /usr/share/backgrounds/wonda/wonda-bloom-light.jpg "$f"; done
rm -rf $C/usr/share/backgrounds/wonda/*ref* $C/usr/share/wonda/user-refs
convert $A/wallpapers/wonda-bloom-light.jpg -resize 960x540 -blur 0x18 -resize 1920x1080 -modulate 98,108 $C/usr/share/backgrounds/wonda/lock-blur.jpg
# v6: Windows 11-like default account picture (original SVG: grey disc + soft white silhouette)
rsvg-convert -w 192 -h 192 $O/usr/share/wonda/avatar.svg -o $C/usr/share/pixmaps/wonda-avatar.png
echo "themes: icons=$ICON gtk=$GTK"
# grouped status icons for the taskbar (rendered from Fluent's panel glyphs; Papirus fallback)
mkdir -p $C/usr/share/wonda/qs
bash $S/gen-qs-icons.sh $C/usr/share/icons/$ICON $C/usr/share/wonda/qs || bash $S/gen-qs-icons.sh $C/usr/share/icons/Papirus $C/usr/share/wonda/qs
bash $S/gen-qs-icons.sh $C/usr/share/icons/$ICON $C/usr/share/wonda/qs-dark "#ffffff" || bash $S/gen-qs-icons.sh $C/usr/share/icons/Papirus $C/usr/share/wonda/qs-dark "#ffffff"
# panel fallback layout == our layout
cp $O/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml $C/etc/xdg/xfce4/panel/default.xml
# keyboard: Super -> Wonda Start, volume keys -> wpctl (the pulseaudio panel plugin is gone)
python3 - $C/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml <<'PY'
import sys, re
p = sys.argv[1]; s = open(p).read()
s = re.sub(r'\s*<property name="(Super_L|&lt;Super&gt;i|&lt;Super&gt;l|&lt;Super&gt;a|&lt;Super&gt;n|&lt;Super&gt;Tab|&lt;Super&gt;&lt;Shift&gt;s|&lt;Super&gt;r|XF86AudioRaiseVolume|XF86AudioLowerVolume|XF86AudioMute|XF86MonBrightnessUp|XF86MonBrightnessDown|&lt;Primary&gt;&lt;Shift&gt;Escape)" type="string" value="[^"]*"/>', "", s)
add = ''.join(f'\n      <property name="{k}" type="string" value="{v}"/>' for k, v in (
    ("Super_L", "/usr/local/bin/wonda-start"),
    ("XF86AudioRaiseVolume", "/usr/local/bin/wonda-osd up"),
    ("XF86AudioLowerVolume", "/usr/local/bin/wonda-osd down"),
    ("XF86AudioMute", "/usr/local/bin/wonda-osd mute"),
    ("XF86MonBrightnessUp", "/usr/local/bin/wonda-osd bright-up"),
    ("XF86MonBrightnessDown", "/usr/local/bin/wonda-osd bright-down"),
    ("&lt;Primary&gt;&lt;Shift&gt;Escape", "/usr/local/bin/wonda-taskmgr"),
    # v6: Windows 10/11 shortcuts (Super_L alone opens Start on key RELEASE via xfsettingsd, so combos still work)
    ("&lt;Super&gt;i", "/usr/local/bin/wonda-settings"),
    ("&lt;Super&gt;l", "xflock4"),
    ("&lt;Super&gt;a", "/usr/local/bin/wonda-qs"),
    ("&lt;Super&gt;n", "/usr/local/bin/wonda-qs --notify"),
    ("&lt;Super&gt;Tab", "/usr/local/bin/wonda-taskview"),
    ("&lt;Super&gt;&lt;Shift&gt;s", "xfce4-screenshooter -r -c"),
    ("&lt;Super&gt;r", "xfce4-appfinder --collapsed")))
m = re.search(r'(<property name="&lt;Super&gt;e" type="string" value="thunar"/>)', s)
s = s[:m.end()] + add + s[m.end():]
open(p, "w").write(s); print("shortcuts ok")
PY
# Wi-Fi lives in quick settings now (nmcli); nm-applet would only add tray clutter + RAM
rm -f $C/etc/xdg/autostart/nm-applet.desktop
chroot $C /bin/bash -e -c '
export DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
apt-get update -qq || true
for p in xfce4-genmon-plugin gir1.2-wnck-3.0 libnotify-bin dbus-user-session python3-psutil; do apt-get install -y --no-install-recommends $p >/dev/null 2>&1 || echo "NO_PKG $p"; done
apt-get clean
cp -rT /etc/skel /home/wonda; chown -R wonda:wonda /home/wonda
for t in Fluent Fluent-dark hicolor Papirus Papirus-Dark; do gtk-update-icon-cache -f /usr/share/icons/$t >/dev/null 2>&1 || true; done
update-desktop-database /usr/share/applications 2>/dev/null || true
systemctl enable wonda-vm-xorg wonda-setup-mode 2>/dev/null || true
systemctl --global enable wonda-theme-auto.timer 2>/dev/null || mkdir -p /etc/systemd/user/timers.target.wants && ln -sf /usr/lib/systemd/user/wonda-theme-auto.timer /etc/systemd/user/timers.target.wants/wonda-theme-auto.timer
ln -sf /usr/share/zoneinfo/Asia/Tehran /etc/localtime; echo Asia/Tehran > /etc/timezone
'
# NetworkManager dispatcher: nothing needed (genmon polls every 10 s).
rm -f $C/usr/sbin/policy-rc.d $C/etc/resolv.conf; ln -sf /run/NetworkManager/resolv.conf $C/etc/resolv.conf
for d in dev/pts dev sys proc; do mountpoint -q $C/$d && umount -l $C/$d; done
echo STEP03C_DONE
