#!/usr/bin/env python3
"""Boot the WondaOS ISO in qemu-system-x86_64 (TCG, headless) with QMP + guest agent.
usage: 05-test.py <tag> <mem_mb> [--uefi] [--calamares] [--wine] [--maxwait S]
Screendumps -> /workspace/wondaos/screens/<tag>-*.png ; log -> /workspace/wondaos/logs/test-<tag>.log"""
import json, os, socket, subprocess, sys, time, base64
ISO = "/workspace/wondaos/WondaOS-Everest-amd64.iso"
SC = "/workspace/wondaos/screens"; LOGD = "/workspace/wondaos/logs"
tag, mem = sys.argv[1], sys.argv[2]
uefi = "--uefi" in sys.argv; do_cal = "--calamares" in sys.argv; do_wine = "--wine" in sys.argv
maxwait = int(sys.argv[sys.argv.index("--maxwait") + 1]) if "--maxwait" in sys.argv else 900
W = f"/tmp/qt-{tag}"; os.makedirs(W, exist_ok=True); os.makedirs(SC, exist_ok=True)
log = open(f"{LOGD}/test-{tag}.log", "w")
def L(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()
qmp_p, qga_p = f"{W}/qmp.sock", f"{W}/qga.sock"
for p in (qmp_p, qga_p):
    if os.path.exists(p): os.remove(p)
cmd = ["qemu-system-x86_64", "-accel", "tcg,thread=multi", "-cpu", "max", "-smp", "2", "-m", mem,
       "-cdrom", ISO, "-boot", "d", "-vga", "std", "-display", "none",
       "-qmp", f"unix:{qmp_p},server=on,wait=off",
       "-device", "virtio-serial", "-chardev", f"socket,path={qga_p},server=on,wait=off,id=qga0",
       "-device", "virtserialport,chardev=qga0,name=org.qemu.guest_agent.0",
       "-nic", "user,model=virtio-net-pci", "-serial", f"file:{W}/serial.log", "-usb", "-device", "usb-tablet"]
if uefi:
    subprocess.run(["cp", "/usr/share/OVMF/OVMF_VARS_4M.fd", f"{W}/vars.fd"])
    cmd += ["-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd",
            "-drive", f"if=pflash,format=raw,file={W}/vars.fd"]
L("cmd:", " ".join(cmd))
q = subprocess.Popen(cmd, stdout=log, stderr=log)
time.sleep(1.5)
class Q:
    def __init__(s):
        s.s = socket.socket(socket.AF_UNIX); s.s.connect(qmp_p); s.f = s.s.makefile("rw")
        s.f.readline(); s.cmd("qmp_capabilities")
    def cmd(s, c, **a):
        s.f.write(json.dumps({"execute": c, "arguments": a}) + "\n"); s.f.flush()
        while True:
            r = json.loads(s.f.readline())
            if "return" in r or "error" in r: return r
qmp = Q()
def shot(name):
    ppm = f"{W}/{name}.ppm"; png = f"{SC}/{tag}-{name}.png"
    qmp.cmd("screendump", filename=ppm); time.sleep(0.5)
    subprocess.run(["convert", ppm, png], stderr=subprocess.DEVNULL); return png
def stats(png):
    # mean brightness + std via ImageMagick
    o = subprocess.run(["convert", png, "-colorspace", "gray", "-format", "%[fx:mean] %[fx:standard_deviation]", "info:"],
                       capture_output=True, text=True).stdout.split()
    return [float(x) for x in o] if len(o) == 2 else [0, 0]
def qga(cmdobj, timeout=60):
    try:
        s = socket.socket(socket.AF_UNIX); s.settimeout(timeout); s.connect(qga_p); f = s.makefile("rw")
        f.write(json.dumps({"execute": "guest-sync", "arguments": {"id": 4242}}) + "\n"); f.flush()
        f.readline()
        f.write(json.dumps(cmdobj) + "\n"); f.flush(); r = json.loads(f.readline()); s.close(); return r
    except Exception as e:
        return {"error": str(e)}
def gexec(sh, wait=True, timeout=120):
    r = qga({"execute": "guest-exec", "arguments": {"path": "/bin/sh", "arg": ["-c", sh], "capture-output": True}}, 30)
    if "return" not in r: return None, str(r)
    pid = r["return"]["pid"]
    if not wait: return 0, ""
    t0 = time.time()
    while time.time() - t0 < timeout:
        st = qga({"execute": "guest-exec-status", "arguments": {"pid": pid}}, 30)
        if st.get("return", {}).get("exited"):
            out = base64.b64decode(st["return"].get("out-data", "")).decode(errors="replace")
            err = base64.b64decode(st["return"].get("err-data", "")).decode(errors="replace")
            return st["return"].get("exitcode"), out + err
        time.sleep(2)
    return None, "timeout"
t0 = time.time(); seen_splash = False; agent = False; desktop = False; i = 0
while time.time() - t0 < maxwait:
    time.sleep(8 if not seen_splash else 15); i += 1
    if q.poll() is not None: L("qemu exited", q.returncode); break
    el = int(time.time() - t0)
    png = shot(f"t{el:04d}"); m, sd = stats(png)
    L(f"t={el}s shot mean={m:.3f} sd={sd:.3f}")
    if not seen_splash and m < 0.08 and sd > 0.02 and el > 20:
        seen_splash = True; subprocess.run(["cp", png, f"{SC}/{tag}-splash.png"]); L("splash candidate", png)
    if not agent:
        r = qga({"execute": "guest-ping"}, 5)
        if "return" in r: agent = True; L("guest agent up at", el, "s")
    if agent and not desktop:
        rc, out = gexec("pgrep -x xfdesktop >/dev/null && pgrep -f xfce4-panel >/dev/null && echo UP")
        if out and "UP" in out:
            desktop = True; L("desktop processes up at", el, "s"); time.sleep(45)
            png = shot("desktop"); L("desktop shot", png, stats(png)); break
if not desktop:
    L("DESKTOP NOT REACHED within", maxwait); shot("final")
else:
    for c in ["cat /etc/os-release | head -3", "hostname", "free -m", "cat /proc/swaps", "systemctl is-active lightdm NetworkManager zramswap",
              "systemctl --failed --no-legend | head", "ls /usr/share/plymouth/themes/; cat /proc/cmdline"]:
        rc, out = gexec(c); L(f"$ {c}\n{out}")
    if do_wine:
        rc, out = gexec("wine --version; ls /proc/sys/fs/binfmt_misc/; xdg-mime query default application/x-ms-dos-executable 2>&1 || true; su - wonda -c 'xdg-mime query default application/x-msdownload' 2>&1", timeout=120)
        L("$ wine checks\n" + str(out))
        # Fix (2026-11-22): the first wine call builds the prefix (wineboot), which takes several minutes under TCG.
        # Build it first and wait for wineserver to exit, then start notepad and wait for its X window.
        gexec("su - wonda -c 'DISPLAY=:0 XAUTHORITY=/home/wonda/.Xauthority WINEDEBUG=-all wineboot -i >/tmp/wineboot.log 2>&1; wineserver -w; echo PREFIX_DONE >>/tmp/wineboot.log' &", wait=False)
        for k in range(60):                      # up to 20 min
            time.sleep(20)
            rc, out = gexec("grep -c PREFIX_DONE /tmp/wineboot.log 2>/dev/null")
            if out and out.strip().startswith("1"): L("wine prefix ready after", (k + 1) * 20, "s"); break
        gexec("su - wonda -c 'DISPLAY=:0 XAUTHORITY=/home/wonda/.Xauthority wine notepad >/tmp/wine.log 2>&1 &'", wait=False)
        for k in range(30):                      # up to 10 min for the window to map
            time.sleep(20)
            rc, out = gexec("su - wonda -c 'DISPLAY=:0 XAUTHORITY=/home/wonda/.Xauthority xdotool search --onlyvisible --name Notepad' 2>/dev/null | head -1")
            L("notepad window?", (out or "").strip())
            if out and out.strip().isdigit():
                time.sleep(10); break
        p = shot("wine-notepad"); L("wine shot", p)
        rc, out = gexec("tail -20 /tmp/wine.log"); L("wine.log\n" + str(out))
        gexec("pkill -f notepad.exe; su - wonda -c 'wineserver -k' 2>/dev/null")
    if do_cal:
        gexec("su - wonda -c 'DISPLAY=:0 XAUTHORITY=/home/wonda/.Xauthority /usr/local/bin/install-wonda &'", wait=False)
        for k in range(12):
            time.sleep(20)
            rc, out = gexec("pgrep -x calamares")
            if out and out.strip(): L("calamares pid", out.strip()); time.sleep(60); break
        p = shot("calamares"); L("calamares shot", p, stats(p))
        rc, out = gexec("free -m; tail -15 /tmp/calamares.log"); L("calamares mem/log\n" + str(out))
    rc, out = gexec("free -m"); L("final free -m\n" + str(out))
qmp.cmd("quit"); time.sleep(2)
try: q.kill()
except Exception: pass
L("serial tail:\n" + open(f"{W}/serial.log", errors="replace").read()[-1500:])
L("DONE")
