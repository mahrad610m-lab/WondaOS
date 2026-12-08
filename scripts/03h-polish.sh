#!/bin/bash
# WondaOS Everest polish (2026-12-08 evening, after the user's VMware test): run as root after 03g (re-runnable).
#  - Chromium really installed (the v5 chroot base never had it -> Microsoft web apps/Copilot did nothing) + picom
#    (window animations/rounded corners on >= 1 GB PCs); Firefox ESR removed
#  - taskbar search BAR (genmon-25 pill, original art) opening its own Wonda Search flyout (not Start); Super+S
#  - Windows-style names everywhere (wonda-brand-apps: File Explorer only once, Notepad title, Photos, Calculator ...)
#    kept after updates by an apt hook
#  - six extra original wallpapers (Everest collection), Bloom light/dark stay the default
#  - Mica-like flyouts (wondamica.py: blurred wallpaper under Start / Search / Quick settings)
#  - Alt+Tab / menu / search-bar CSS appended to the Fluent themes
# Copies only the files it owns: re-copying the whole overlay here would undo edits 03c/03e make in the chroot.
set -e
C=/build/chroot; O=/workspace/wondaos/overlay; A=/workspace/wondaos/assets; S=/workspace/wondaos/scripts
X=$C/etc/xdg/xfce4/xfconf/xfce-perchannel-xml
for d in proc sys dev dev/pts; do mountpoint -q $C/$d || mount --bind /$d $C/$d; done
rm -f $C/etc/resolv.conf; cp /etc/resolv.conf $C/etc/resolv.conf
printf '#!/bin/sh\nexit 101\n' > $C/usr/sbin/policy-rc.d; chmod +x $C/usr/sbin/policy-rc.d

# ---- packages: Chromium (default browser + web-app host), picom; Firefox ESR out
chroot $C /bin/bash -e -c '
export DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
apt-get update -qq
apt-get install -y --no-install-recommends chromium chromium-sandbox picom >/dev/null 2>&1 || apt-get install -y --no-install-recommends chromium picom >/dev/null
apt-get purge -y firefox-esr >/dev/null 2>&1 || true
apt-get autoremove -y --purge >/dev/null 2>&1 || true
apt-get clean
for l in x-www-browser gnome-www-browser; do update-alternatives --set $l /usr/bin/chromium 2>/dev/null || true; done
'
test -x $C/usr/bin/chromium || { echo "chromium missing"; exit 1; }
mkdir -p $C/etc/chromium.d $C/etc/chromium/policies/managed
cat > $C/etc/chromium.d/90-wonda <<'E'
# WondaOS: quiet first start, no keyring prompt in the live session
export CHROMIUM_FLAGS="$CHROMIUM_FLAGS --no-first-run --no-default-browser-check --password-store=basic"
E
cat > $C/etc/chromium/policies/managed/wonda.json <<'E'
{ "MetricsReportingEnabled": false, "PromotionalTabsEnabled": false, "DefaultBrowserSettingEnabled": false,
  "BrowserSignin": 1, "SpellcheckEnabled": true, "BackgroundModeEnabled": false }
E

# ---- files this stage owns (overlay -> chroot)
for f in usr/local/bin/wonda-search usr/local/bin/wonda-searchbar usr/local/bin/wonda-webapp usr/local/bin/wonda-settings \
         usr/local/sbin/wonda-brand-apps usr/share/applications/wonda-search.desktop etc/apt/apt.conf.d/99wonda-brand \
         etc/skel/.config/xfce4/panel/genmon-25.rc etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml usr/local/bin/wonda-start usr/local/bin/wonda-qs usr/local/lib/wonda/wondamica.py \
         etc/xdg/xfce4/xfconf/xfce-perchannel-xml/thunar.xml usr/local/bin/wonda-compositor usr/local/bin/wonda-store \
         usr/share/wonda/taskbar/extra-light.css usr/share/wonda/taskbar/extra-dark.css usr/local/bin/wonda-theme; do
  install -D -m 0644 $O/$f $C/$f
done
chmod 0755 $C/usr/local/bin/wonda-search $C/usr/local/bin/wonda-searchbar $C/usr/local/bin/wonda-webapp $C/usr/local/bin/wonda-settings \
           $C/usr/local/sbin/wonda-brand-apps $C/usr/local/bin/wonda-theme $C/usr/local/bin/wonda-start $C/usr/local/bin/wonda-qs \
           $C/usr/local/bin/wonda-compositor $C/usr/local/bin/wonda-store
sed -i 's/"Fluent", (0.953/"Wonda-Glass", (0.953/; s/"Fluent-dark", (0.125/"Wonda-Glass-Dark", (0.125/' $C/usr/local/bin/wonda-theme  # = 03e
cp $O/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml $C/etc/xdg/xfce4/panel/default.xml
rm -rf $C/etc/skel/.config/xfce4/panel/launcher-21 $C/home/wonda/.config/xfce4/panel/launcher-21

# ---- search bar pill art (original, Selawik OFL)
SELAWIK=$A/fonts/selawik/selawksl.ttf /usr/bin/python3 $S/gen-searchbar.py $C/usr/share/wonda/searchbar

# ---- theme CSS: search pill, Alt+Tab, menus (all four Fluent css files, like 03e's taskbar block)
for f in Light:gtk Dark:gtk Light:gtk-dark Dark:gtk-dark; do v=${f%%:*}; t=$C/usr/share/themes/Fluent-round-$v/gtk-3.0/${f#*:}.css; [ -f $t ] || continue
  lv=$(echo $v | tr A-Z a-z); [ "${f#*:}" = gtk-dark ] && lv=dark
  sed -i '/WONDA-EXTRA-BEGIN/,/WONDA-EXTRA-END/d' $t
  { echo '/* WONDA-EXTRA-BEGIN */'; cat $O/usr/share/wonda/taskbar/extra-$lv.css; echo '/* WONDA-EXTRA-END */'; } >> $t
done

# ---- Super+S = search flyout
python3 - $X/xfce4-keyboard-shortcuts.xml <<'PY'
import sys, re
p = sys.argv[1]; s = open(p).read()
k = "&lt;Super&gt;s"
s = re.sub(rf'\s*<property name="{re.escape(k)}" type="string" value="[^"]*"/>', "", s)
m = re.search(r'<property name="&lt;Super&gt;e" type="string" value="thunar"/>', s)
s = s[:m.end()] + f'\n      <property name="{k}" type="string" value="/usr/local/bin/wonda-search"/>' + s[m.end():]
open(p, "w").write(s); print("super+s ok")
PY

# ---- wallpapers: Everest collection (original, AI-generated 2026-12-08); Bloom pair stays the default
for n in everest-aurora liquid-chrome neon-horizon crystal-prism orbital-dawn data-stream; do
  install -m 0644 $A/wallpapers/wonda-$n.jpg $C/usr/share/backgrounds/wonda/wonda-$n.jpg
done

# ---- Windows-style names + titles (also re-run by the apt hook after every package change)
/usr/bin/python3 $C/usr/local/sbin/wonda-brand-apps $C
chroot $C /bin/bash -c 'update-desktop-database /usr/share/applications 2>/dev/null; cp -rT /etc/skel /home/wonda; chown -R wonda:wonda /home/wonda' || true

rm -f $C/usr/sbin/policy-rc.d $C/etc/resolv.conf; ln -sf /run/NetworkManager/resolv.conf $C/etc/resolv.conf
for d in dev/pts dev sys proc; do mountpoint -q $C/$d && umount -l $C/$d; done
echo STEP03H_DONE
