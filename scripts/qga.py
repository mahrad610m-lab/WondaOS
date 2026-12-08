#!/usr/bin/env python3
"""Drive a WondaOS test VM step by step (each call returns quickly, VM keeps running daemonized).
  qga.py boot  TAG MEM [--uefi]        start qemu (TCG, BIOS default) with QMP + guest agent sockets in /tmp/qt-TAG
  qga.py shot  TAG NAME                 screendump -> /workspace/wondaos/screens/TAG-NAME.png (prints mean/sd)
  qga.py ping  TAG                      guest agent alive?
  qga.py exec  TAG 'shell cmd' [TMO]    run as root in guest, print rc + output
  qga.py xrun  TAG 'cmd'                run detached as user wonda on DISPLAY=:0
  qga.py key   TAG KEY...               send keys via QMP (e.g. ret, esc, meta_l)
  qga.py push  TAG LOCAL REMOTE         copy a host file into the guest
  qga.py quit  TAG                      power off"""
import json, os, socket, subprocess, sys, time, base64
ISO = os.environ.get("ISO", "/workspace/wondaos/WondaOS-Everest-amd64.iso")
SC = os.environ.get("SC", "/workspace/wondaos/screens")
act, tag = sys.argv[1], sys.argv[2]
W = f"/tmp/qt-{tag}"; os.makedirs(W, exist_ok=True); os.makedirs(SC, exist_ok=True)
QMP, QGA = f"{W}/qmp.sock", f"{W}/qga.sock"


def qmp(cmd, **a):
    s = socket.socket(socket.AF_UNIX); s.settimeout(30); s.connect(QMP); f = s.makefile("rw")
    f.readline(); f.write(json.dumps({"execute": "qmp_capabilities"}) + "\n"); f.flush(); f.readline()
    f.write(json.dumps({"execute": cmd, "arguments": a}) + "\n"); f.flush()
    while True:
        r = json.loads(f.readline())
        if "return" in r or "error" in r:
            s.close(); return r


def qga(obj, timeout=30):
    s = socket.socket(socket.AF_UNIX); s.settimeout(timeout); s.connect(QGA); f = s.makefile("rw")
    f.write(json.dumps({"execute": "guest-sync", "arguments": {"id": 4242}}) + "\n"); f.flush()
    while True:
        l = json.loads(f.readline())
        if l.get("return") == 4242: break
    f.write(json.dumps(obj) + "\n"); f.flush(); r = json.loads(f.readline()); s.close(); return r


def gexec(sh, timeout=100):
    r = qga({"execute": "guest-exec", "arguments": {"path": "/bin/sh", "arg": ["-c", sh], "capture-output": True}})
    pid = r["return"]["pid"]; t0 = time.time()
    while time.time() - t0 < timeout:
        st = qga({"execute": "guest-exec-status", "arguments": {"pid": pid}})["return"]
        if st.get("exited"):
            out = base64.b64decode(st.get("out-data", "")).decode(errors="replace")
            err = base64.b64decode(st.get("err-data", "")).decode(errors="replace")
            return st.get("exitcode"), out + err
        time.sleep(1)
    return None, "timeout (still running in guest)"


if act == "boot":
    mem = sys.argv[3]; uefi = "--uefi" in sys.argv
    for p in (QMP, QGA):
        if os.path.exists(p): os.remove(p)
    cmd = ["qemu-system-x86_64", "-accel", "tcg,thread=multi", "-cpu", "max", "-smp", "2", "-m", mem,
           "-cdrom", ISO, "-boot", "d", "-vga", "std", "-display", "none", "-daemonize", "-pidfile", f"{W}/pid",
           "-qmp", f"unix:{QMP},server=on,wait=off",
           "-device", "virtio-serial", "-chardev", f"socket,path={QGA},server=on,wait=off,id=qga0",
           "-device", "virtserialport,chardev=qga0,name=org.qemu.guest_agent.0",
           "-nic", "user,model=virtio-net-pci", "-serial", f"file:{W}/serial.log", "-usb", "-device", "usb-tablet",
           "-audiodev", "none,id=snd0", "-device", "intel-hda", "-device", "hda-duplex,audiodev=snd0"]
    if os.environ.get("DISK"): cmd += ["-drive", "file=" + os.environ["DISK"] + ",if=virtio,format=qcow2"]
    if os.environ.get("HDBOOT"): cmd = [c for c in cmd]; i = cmd.index("-cdrom"); del cmd[i:i+2]; cmd[cmd.index("d")] = "c"
    if uefi:
        subprocess.run(["cp", "/usr/share/OVMF/OVMF_VARS_4M.fd", f"{W}/vars.fd"])
        cmd += ["-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd",
                "-drive", f"if=pflash,format=raw,file={W}/vars.fd"]
    print(" ".join(cmd)); print(subprocess.run(cmd).returncode)
elif act == "shot":
    ppm = f"{W}/{sys.argv[3]}.ppm"; png = f"{SC}/{tag}-{sys.argv[3]}.png"
    qmp("screendump", filename=ppm); time.sleep(0.4)
    subprocess.run(["convert", ppm, png])
    o = subprocess.run(["convert", png, "-colorspace", "gray", "-format", "%[fx:mean] %[fx:standard_deviation]", "info:"],
                       capture_output=True, text=True).stdout
    print(png, o)
elif act == "ping":
    try: print(qga({"execute": "guest-ping"}, 5))
    except Exception as e: print("noagent", e)
elif act == "exec":
    rc, out = gexec(sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 100); print("rc", rc); print(out)
elif act == "xrun":
    c = sys.argv[3].replace("'", "'\\''")
    rc, out = gexec(f"su - wonda -c 'export DISPLAY=:0 XAUTHORITY=/home/wonda/.Xauthority; setsid sh -c '\\''{c}'\\'' >/tmp/xrun.log 2>&1 &'", 20)
    print("rc", rc, out)
elif act == "key":
    print(qmp("send-key", keys=[{"type": "qcode", "data": k} for k in sys.argv[3:]]))
elif act == "push":     # qga.py push TAG LOCAL REMOTE  (copy a host file into the guest)
    data = open(sys.argv[3], "rb").read()
    h = qga({"execute": "guest-file-open", "arguments": {"path": sys.argv[4], "mode": "wb"}})["return"]
    for i in range(0, len(data), 48000):
        qga({"execute": "guest-file-write", "arguments": {"handle": h, "buf-b64": base64.b64encode(data[i:i + 48000]).decode()}})
    qga({"execute": "guest-file-close", "arguments": {"handle": h}}); print("pushed", len(data), sys.argv[4])
elif act == "click":   # qga.py click TAG X Y [W H]  (absolute click via usb-tablet; screen size default 1280x800)
    x, y = int(sys.argv[3]), int(sys.argv[4]); w = int(sys.argv[5]) if len(sys.argv) > 5 else 1280; h = int(sys.argv[6]) if len(sys.argv) > 6 else 800
    ev = lambda t, d: {"type": t, "data": d}
    qmp("input-send-event", events=[ev("abs", {"axis": "x", "value": x * 32767 // w}), ev("abs", {"axis": "y", "value": y * 32767 // h})])
    time.sleep(0.2); qmp("input-send-event", events=[ev("btn", {"down": True, "button": "left"})])
    time.sleep(0.1); print(qmp("input-send-event", events=[ev("btn", {"down": False, "button": "left"})]))
elif act == "quit":
    try: print(qmp("quit"))
    except Exception as e: print(e)
