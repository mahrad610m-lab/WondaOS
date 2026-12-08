#!/bin/bash
# WondaOS Everest (2026-12-07): Wonda Glass icons, Chromium default (+ Chrome first-network helper), Files restyle,
# lock screen, sound theme wiring, picom window animations, widgets/emoji/clipboard/store/winget, snap + desktop keys.
# Run as root after 03c-win11.sh (re-runnable). Calamares / Setup files are NOT touched here (user rule 2026-12-07).
set -e
C=/build/chroot; O=/workspace/wondaos/overlay; A=/workspace/wondaos/assets; G=/build/gen
X=$C/etc/xdg/xfce4/xfconf/xfce-perchannel-xml
for d in proc sys dev dev/pts; do mountpoint -q $C/$d || mount --bind /$d $C/$d; done
rm -f $C/etc/resolv.conf; cp /etc/resolv.conf $C/etc/resolv.conf
printf '#!/bin/sh\nexit 101\n' > $C/usr/sbin/policy-rc.d; chmod +x $C/usr/sbin/policy-rc.d
cp -a --no-preserve=ownership $O/. $C/
find $C/usr/local -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true
chmod 0755 $C/usr/local/bin/* $C/usr/local/sbin/* $C/etc/NetworkManager/dispatcher.d/90-wonda-firstnet
chmod 0440 $C/etc/sudoers.d/*
cp $O/etc/os-release $C/usr/lib/os-release
# taskbar: Task View button removed (Super+Tab only) - drop its launcher config everywhere
rm -rf $C/etc/skel/.config/xfce4/panel/launcher-22 $C/home/wonda/.config/xfce4/panel/launcher-22
cp $O/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml $C/etc/xdg/xfce4/panel/default.xml
# sounds (re-copy: 02 regenerated them)
mkdir -p $C/usr/share/sounds/wonda/stereo; rm -f $C/usr/share/sounds/wonda/stereo/*; cp $G/sounds/*.oga $C/usr/share/sounds/wonda/stereo/
# ---- Wonda Glass icon theme (original art) layered over Fluent / Fluent-dark
/usr/bin/python3 /workspace/wondaos/scripts/gen-glass-icons.py $G/icon-themes >/dev/null   # always fresh (02 may be stale)
rm -rf $C/usr/share/icons/Wonda-Glass $C/usr/share/icons/Wonda-Glass-Dark
cp -a $G/icon-themes/Wonda-Glass $G/icon-themes/Wonda-Glass-Dark $C/usr/share/icons/
chown -R root:root $C/usr/share/icons/Wonda-Glass $C/usr/share/icons/Wonda-Glass-Dark
# Chromium / Chrome keep their own packaged icons: drop look-alike browser icons from the icon themes
find $C/usr/share/icons/.Fluent-base $C/usr/share/icons/.Fluent-dark-base $C/usr/share/icons/Papirus $C/usr/share/icons/Papirus-Dark \
  \( -iname 'chromium*' -o -iname 'google-chrome*' -o -iname 'chrome*' \) \( -type f -o -type l \) -delete 2>/dev/null || true
sed -i 's/"Fluent"/"Wonda-Glass"/' $X/xsettings.xml
grep -q Wonda-Glass $X/xsettings.xml || sed -i 's#<property name="IconThemeName" type="string" value="[^"]*"/>#<property name="IconThemeName" type="string" value="Wonda-Glass"/>#' $X/xsettings.xml
sed -i 's/^gtk-icon-theme-name=.*/gtk-icon-theme-name=Wonda-Glass/' $C/etc/gtk-3.0/settings.ini
sed -i 's/^icon-theme-name=.*/icon-theme-name=Wonda-Glass/' $C/etc/lightdm/lightdm-gtk-greeter.conf
sed -i 's/"Fluent", (0.953/"Wonda-Glass", (0.953/; s/"Fluent-dark", (0.125/"Wonda-Glass-Dark", (0.125/' $C/usr/local/bin/wonda-theme
# ---- event sounds: XDG sound theme "wonda"
python3 - $X/xsettings.xml <<'PY'
import sys, re
p = sys.argv[1]; s = open(p).read()
for k, t, v in (("SoundThemeName", "string", "wonda"), ("EnableEventSounds", "bool", "true"), ("EnableInputFeedbackSounds", "bool", "false")):
    s = re.sub(rf'\s*<property name="{k}"[^>]*/>', "", s)
    s = s.replace('<property name="Net" type="empty">', f'<property name="Net" type="empty">\n    <property name="{k}" type="{t}" value="{v}"/>', 1)
open(p, "w").write(s); print("xsettings sound ok")
PY
grep -q mute-sounds $X/xfce4-notifyd.xml || sed -i 's#</channel>#  <property name="mute-sounds" type="bool" value="false"/>\n</channel>#' $X/xfce4-notifyd.xml
# ---- Files: Win11 Explorer-like CSS inside both GTK themes
# gtk.css = theme's own variant; gtk-dark.css is what the panel loads when xfce4-panel dark-mode=true (Dark mode):
# it never had the taskbar CSS before -> Win10-style full-width bar in Dark mode (fixed 2026-12-07)
for f in Light:gtk Dark:gtk Light:gtk-dark Dark:gtk-dark; do v=${f%%:*}; t=$C/usr/share/themes/Fluent-round-$v/gtk-3.0/${f#*:}.css; [ -f $t ] || continue
  sed -i '/WONDA-FILES-BEGIN/,/WONDA-FILES-END/d; /WONDA-TASKBAR-BEGIN/,/WONDA-TASKBAR-END/d' $t
  lv=$(echo $v | tr A-Z a-z); [ "${f#*:}" = gtk-dark ] && lv=dark
  { echo '/* WONDA-TASKBAR-BEGIN */'; cat $O/usr/share/wonda/taskbar/taskbar-$lv.css; echo '/* WONDA-TASKBAR-END */';
    echo '/* WONDA-FILES-BEGIN */'; cat $O/usr/share/wonda/files/files-$lv.css; echo '/* WONDA-FILES-END */'; } >> $t
done
# ---- keyboard: Win11 shortcuts (lock, widgets, clipboard, emoji, snap, virtual desktops)
python3 - $X/xfce4-keyboard-shortcuts.xml <<'PY'
import sys, re
p = sys.argv[1]; s = open(p).read()
cmds = {"&lt;Super&gt;l": "/usr/local/bin/wonda-lock", "&lt;Super&gt;w": "/usr/local/bin/wonda-widgets",
        "&lt;Super&gt;v": "xfce4-clipman-history", "&lt;Super&gt;period": "/usr/local/bin/wonda-emoji",
        "&lt;Super&gt;semicolon": "/usr/local/bin/wonda-emoji", "&lt;Super&gt;&lt;Shift&gt;f": "/usr/local/bin/wonda-focus toggle"}
wm = {"&lt;Super&gt;Left": "tile_left_key", "&lt;Super&gt;Right": "tile_right_key", "&lt;Super&gt;Up": "maximize_window_key",
      "&lt;Super&gt;Down": "hide_window_key", "&lt;Primary&gt;&lt;Super&gt;Left": "left_workspace_key",
      "&lt;Primary&gt;&lt;Super&gt;Right": "right_workspace_key", "&lt;Super&gt;d": "show_desktop_key"}
for k in list(cmds) + list(wm):
    s = re.sub(rf'\s*<property name="{re.escape(k)}" type="string" value="[^"]*"/>', "", s)
m = re.search(r'<property name="&lt;Super&gt;e" type="string" value="thunar"/>', s)
s = s[:m.end()] + "".join(f'\n      <property name="{k}" type="string" value="{v}"/>' for k, v in cmds.items()) + s[m.end():]
m = re.search(r'<property name="&lt;Super&gt;KP_Left" type="string" value="tile_left_key"/>', s)
s = s[:m.end()] + "".join(f'\n      <property name="{k}" type="string" value="{v}"/>' for k, v in wm.items()) + s[m.end():]
open(p, "w").write(s); print("shortcuts ok")
PY
# ---- xfwm4: 2 virtual desktops, Alt+Tab with previews, drag-to-edge snap; lock command for xflock4
python3 - $X/xfwm4.xml <<'PY'
import sys, re
p = sys.argv[1]; s = open(p).read()
for k, t, v in (("workspace_count", "int", "2"), ("cycle_preview", "bool", "true"), ("tile_on_move", "bool", "true"),
                ("snap_to_border", "bool", "true"), ("wrap_workspaces", "bool", "false"), ("cycle_workspaces", "bool", "false"),
                ("workspace_names", None, None)):
    s = re.sub(rf'\s*<property name="{k}" type="[^"]*" value="[^"]*"/>', "", s)
    if t: s = s.replace('<property name="general" type="empty">', f'<property name="general" type="empty">\n    <property name="{k}" type="{t}" value="{v}"/>', 1)
open(p, "w").write(s); print("xfwm4 ok")
PY
python3 - $X/xfce4-session.xml <<'PY'
import sys, re
p = sys.argv[1]; s = open(p).read()
s = re.sub(r'\s*<property name="LockCommand"[^>]*/>', "", s)
if '<property name="general" type="empty">' in s:
    s = s.replace('<property name="general" type="empty">', '<property name="general" type="empty">\n    <property name="LockCommand" type="string" value="/usr/local/bin/wonda-lock"/>', 1)
else:
    s = s.replace("</channel>", '  <property name="general" type="empty">\n    <property name="LockCommand" type="string" value="/usr/local/bin/wonda-lock"/>\n  </property>\n</channel>', 1)
open(p, "w").write(s); print("session lock ok")
PY
sed -i 's/("Lock", \["xflock4"\])/("Lock", ["\/usr\/local\/bin\/wonda-lock"])/' $C/usr/local/bin/wonda-start
# ---- desktop entries
D=$C/usr/share/applications
sed -i 's/^Icon=bleachbit$/Icon=wonda-clean/' $D/wonda-clean.desktop
sed -i 's/^Icon=wonda$/Icon=wonda-install/' $D/install-wonda.desktop $C/etc/skel/Desktop/install-wonda.desktop 2>/dev/null || true
sed -i 's/^Name=Xfce Terminal$/Name=Terminal/; s/^Exec=xfce4-terminal$/Exec=xfce4-terminal --tab/' $D/xfce4-terminal.desktop
sed -i 's/^Name=Mousepad$/Name=Notepad/' $D/org.xfce.mousepad.desktop
sed -i 's/^Name=Ristretto Image Viewer$/Name=Photos/; s/^Name=Ristretto$/Name=Photos/' $D/org.xfce.ristretto.desktop
sed -i 's/^Name=Thunar File Manager$/Name=File Explorer/; s/^Name=File Manager$/Name=File Explorer/' $D/thunar.desktop
cat > $D/wonda-store.desktop <<E
[Desktop Entry]
Type=Application
Name=Wonda Store
Comment=Get apps (Chrome, VLC, LibreOffice, Steam, Discord, VS Code and more)
Exec=/usr/local/bin/wonda-store
Icon=wonda-store
Categories=System;PackageManager;
Keywords=store;apps;install;winget;software;
E
cat > $D/wonda-widgets.desktop <<E
[Desktop Entry]
Type=Application
Name=Widgets
Comment=Clock, weather, calendar and this PC (Super+W)
Exec=/usr/local/bin/wonda-widgets
Icon=wonda-widgets
Categories=Utility;
E
cat > $D/wonda-emoji.desktop <<E
[Desktop Entry]
Type=Application
Name=Emoji
Comment=Emoji panel (Super+.)
Exec=/usr/local/bin/wonda-emoji
Icon=wonda-emoji
Categories=Utility;
E
cat > $D/wonda-focus.desktop <<E
[Desktop Entry]
Type=Application
Name=Wonda Focus
Comment=Pause notifications and sounds for 25 minutes
Exec=/usr/local/bin/wonda-focus on 25
Icon=wonda-focus
Categories=Utility;
E
# Start pins: Chromium first, Store added
grep -q '"wonda-store.desktop", "wonda-msapps.desktop"' $C/usr/local/bin/wonda-start || \
  sed -i 's/"wineplus.desktop", "wonda-clean.desktop"/"wonda-store.desktop", "wineplus.desktop", "wonda-clean.desktop"/' $C/usr/local/bin/wonda-start   # only when the overlay list lacks Store (was pinning Store twice)
grep -q '"wonda-store.desktop": "Store"' $C/usr/local/bin/wonda-start || sed -i 's/SHORT = {"chromium.desktop": "Chromium"/SHORT = {"wonda-store.desktop": "Store", "chromium.desktop": "Chromium"/' $C/usr/local/bin/wonda-start
# Terminal: tabs, Wonda colour scheme (original palette), Selawik-free monospace
mkdir -p $C/etc/xdg/xfce4/terminal
cat > $C/etc/xdg/xfce4/terminal/terminalrc <<E
[Configuration]
FontName=DejaVu Sans Mono 10.5
MiscAlwaysShowTabs=TRUE
MiscMenubarDefault=FALSE
MiscToolbarDefault=FALSE
MiscBordersDefault=TRUE
MiscDefaultGeometry=100x28
ScrollingBar=TERMINAL_SCROLLBAR_NONE
ColorForeground=#E6E8EE
ColorBackground=#1A1C23
ColorCursor=#7FD3FF
ColorPalette=#1A1C23;#E5534B;#57C785;#E6B450;#3B8EEA;#B07BE8;#3BC1C9;#D6D9E0;#5C6370;#FF6E66;#7EE0A6;#FFD173;#6CB6FF;#D2A8FF;#76E3EA;#FFFFFF
TitleMode=TERMINAL_TITLE_REPLACE
E
# bash: Windows-style friendly aliases + a gentle "PS"-like prompt option (opt-in: WONDA_PS_PROMPT=1)
cat > $C/etc/profile.d/wonda-terminal.sh <<'E'
# WondaOS Terminal helpers (cmd / PowerShell-style aliases on bash; pwsh is not shipped)
case $- in *i*) ;; *) return ;; esac
alias cls='clear' dir='ls -la' copy='cp -i' move='mv -i' del='rm -i' ren='mv -i' type='cat' ipconfig='ip -br a' tasklist='ps aux' \
      Get-ChildItem='ls -la' Get-Content='cat' Get-Process='ps aux' Set-Location='cd' Clear-Host='clear' 2>/dev/null
[ -n "$WONDA_PS_PROMPT" ] && PS1='PS \w> '
E
# ---- first boot after Setup: "Installing WondaOS" (Plymouth wonda-install:NN + wonda-oobe --installing stage)
python3 /workspace/wondaos/scripts/gen-firstboot.py $C/usr/share/plymouth/themes/wonda >/dev/null
chmod 0755 $C/usr/local/sbin/wonda-firstboot
mkdir -p $C/var/lib/wonda; touch $C/var/lib/wonda/firstboot-pending      # live session skips it (boot=live); installed copy runs once
ln -sf /etc/systemd/system/wonda-firstboot.service $C/etc/systemd/system/multi-user.target.wants/wonda-firstboot.service
chroot $C update-initramfs -u > /dev/null 2>&1 || echo "initramfs update failed"
lsinitramfs $C/boot/initrd.img-* 2>/dev/null | grep -q fb-title.png && echo "plymouth install screen in initramfs" || \
  (chroot $C sh -c 'lsinitramfs /boot/initrd.img-* | grep -c fb-title' || true)
# ---- browser: Chromium is the shipped default + fallback; Google Chrome replaces it via wonda-firstnet when online
chroot $C /bin/bash -e -c '
export DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
for l in x-www-browser gnome-www-browser; do update-alternatives --set $l /usr/bin/chromium 2>/dev/null || true; done
rm -rf /usr/share/firefox-esr /etc/firefox
systemctl enable wonda-firstnet.service 2>/dev/null || ln -sf /etc/systemd/system/wonda-firstnet.service /etc/systemd/system/multi-user.target.wants/wonda-firstnet.service
for t in Wonda-Glass Wonda-Glass-Dark Fluent Fluent-dark Papirus Papirus-Dark hicolor; do gtk-update-icon-cache -f /usr/share/icons/$t >/dev/null 2>&1 || true; done
update-desktop-database /usr/share/applications 2>/dev/null || true
fc-cache -f >/dev/null 2>&1 || true
usermod -aG video wonda 2>/dev/null || true    # quick settings brightness (udev 90-wonda-backlight.rules)
cp -rT /etc/skel /home/wonda; chown -R wonda:wonda /home/wonda
'
rm -f $C/usr/sbin/policy-rc.d $C/etc/resolv.conf; ln -sf /run/NetworkManager/resolv.conf $C/etc/resolv.conf
for d in dev/pts dev sys proc; do mountpoint -q $C/$d && umount -l $C/$d; done
echo STEP03E_DONE
