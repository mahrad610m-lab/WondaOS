#!/usr/bin/env python3
"""Wonda sound theme (original, synthesised here with numpy; no recorded or third-party audio, no Windows sounds).
Soft marimba (wood bar: fundamental + 4x and 9.9x partials, fast decay) and glass (fundamental + 2.76x/5.4x, slow decay)
tones, light sox reverb, quiet levels (quiet-chimes rule: startup -12 dBFS peak, everything else -16..-20).
Usage: gen-sounds.py OUTDIR   -> OUTDIR/*.oga (XDG sound-naming-spec names)"""
import os, sys, wave, subprocess
import numpy as np

SR = 48000
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def note(f, dur, kind="marimba", amp=1.0):
    t = np.arange(int(SR * dur)) / SR
    if kind == "marimba":
        parts = [(1, 1.0, 3.2), (3.93, 0.28, 9.0), (9.9, 0.08, 16.0)]
    elif kind == "glass":
        parts = [(1, 1.0, 1.6), (2.76, 0.35, 3.0), (5.40, 0.12, 5.0), (2.0, 0.10, 2.2)]
    else:  # soft sine pad
        parts = [(1, 1.0, 1.2), (2, 0.15, 2.0)]
    y = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-d * t) for m, a, d in parts)
    att = np.minimum(1, t / 0.004)  # 4 ms attack: no click
    return amp * y * att


def mix(events, total):
    buf = np.zeros(int(SR * total))
    for start, sig in events:
        i = int(SR * start); n = min(len(sig), len(buf) - i)
        buf[i:i + n] += sig[:n]
    return buf


def save(name, buf, peak_db, reverb=40):
    buf = buf / (np.max(np.abs(buf)) + 1e-9)
    fade = int(SR * 0.08); buf[-fade:] *= np.linspace(1, 0, fade)
    st = np.stack([buf, np.roll(buf, 24) * 0.96], 1)  # tiny stereo offset
    pcm = (st * 32767 * 0.9).astype(np.int16)
    tmp = os.path.join(OUT, name + ".wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(["sox", tmp, "-C", "4", "-t", "ogg", os.path.join(OUT, name + ".oga"), "reverb", str(reverb), "50", "70",
                    "gain", "-n", str(peak_db)], check=True)
    os.remove(tmp)


hz = lambda n: 440 * 2 ** ((n - 69) / 12)  # midi -> Hz
C5, D5, E5, G5, A5, B5, C6, D6, E6, G6 = (hz(n) for n in (72, 74, 76, 79, 81, 83, 84, 86, 88, 91))

# startup: rising marimba arpeggio, glass shimmer on top
save("desktop-login", mix([(0.00, note(C5, 2.2)), (0.16, note(G5, 2.0)), (0.32, note(D6, 2.0, amp=0.8)),
                           (0.48, note(E6, 2.6, "glass", 0.55)), (0.50, note(G5 / 2, 2.6, "pad", 0.35))], 3.2), -12, 55)
save("system-ready", mix([(0.0, note(G5, 1.2)), (0.12, note(C6, 1.4, "glass", 0.6))], 1.6), -16)
save("desktop-logout", mix([(0.0, note(E6, 1.4, "glass", 0.6)), (0.14, note(G5, 1.6)), (0.30, note(C5, 2.0))], 2.4), -14, 55)
# notification: two soft glass taps
save("message-new-instant", mix([(0.0, note(E6, 1.0, "glass", 0.8)), (0.11, note(B5, 1.2, "glass", 0.7))], 1.4), -18)
save("complete", mix([(0.0, note(G5, 0.9)), (0.09, note(D6, 1.1, "glass", 0.7))], 1.2), -18)
# device connect (rising) / disconnect (falling)
save("device-added", mix([(0.0, note(D5, 0.6)), (0.10, note(A5, 0.9))], 1.1), -18, 25)
save("device-removed", mix([(0.0, note(A5, 0.6)), (0.10, note(D5, 0.9))], 1.1), -18, 25)
# error: low soft double marimba knock, warning: single mid knock
save("dialog-error", mix([(0.0, note(hz(62), 0.5)), (0.14, note(hz(61), 0.7))], 0.9), -16, 20)
save("dialog-warning", mix([(0.0, note(hz(69), 0.7))], 0.8), -18, 20)
# lock / unlock
save("desktop-screen-lock", mix([(0.0, note(G5, 0.7)), (0.08, note(C5, 0.9))], 1.0), -18, 30)
save("desktop-screen-unlock", mix([(0.0, note(C5, 0.6)), (0.08, note(G5, 0.7)), (0.16, note(C6, 1.0, "glass", 0.6))], 1.2), -16, 35)
# volume tick, screenshot, trash
save("audio-volume-change", mix([(0.0, note(C6, 0.12, "marimba", 1.0))], 0.15), -20, 5)
save("screen-capture", mix([(0.0, note(E6, 0.25, "glass")), (0.05, note(A5, 0.3, "glass", 0.6))], 0.45), -20, 15)
save("trash-empty", mix([(0.0, note(E5, 0.4)), (0.07, note(C5, 0.4)), (0.14, note(G5 / 2, 0.6))], 0.8), -20, 20)
for alias, src in (("dialog-information", "message-new-instant"), ("bell", "dialog-warning"),
                   ("message", "message-new-instant"), ("service-login", "desktop-screen-unlock"),
                   ("service-logout", "desktop-logout"), ("power-plug", "device-added"), ("power-unplug", "device-removed")):
    subprocess.run(["cp", os.path.join(OUT, src + ".oga"), os.path.join(OUT, alias + ".oga")], check=True)
print("sounds:", sorted(os.listdir(OUT)))
