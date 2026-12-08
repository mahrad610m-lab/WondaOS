"""Shared look for the Wonda apps: accent colour + light/dark mode (written by Settings / wonda-theme)."""
import os
CFG = os.path.expanduser("~/.config/wonda")
DEFAULT_ACCENT = "#0067C0"
ACCENTS = [("Blue", "#0067C0"), ("Teal", "#00838F"), ("Green", "#2E7D32"), ("Purple", "#6B3FA0"),
           ("Pink", "#C2185B"), ("Red", "#C42B1C"), ("Orange", "#CA5010"), ("Graphite", "#4C4A48")]


def _read(name, default):
    try:
        return open(os.path.join(CFG, name)).read().strip() or default
    except OSError:
        return default


def accent():
    return _read("accent", DEFAULT_ACCENT)


def mode():
    return "dark" if _read("mode", "light") == "dark" else "light"


def save(name, value):
    os.makedirs(CFG, exist_ok=True)
    with open(os.path.join(CFG, name), "w") as f:
        f.write(value + "\n")


def _shade(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (max(0, min(255, int(c * f))) for c in (r, g, b))
    return f"#{r:02X}{g:02X}{b:02X}"


DARK = [("rgba(243,243,243,0.94)", "rgba(36,36,40,0.94)"), ("rgba(243,243,243,0.95)", "rgba(36,36,40,0.95)"),
        ("rgba(232,232,236,0.92)", "rgba(28,28,32,0.96)"), ("rgba(255,255,255,0.85)", "rgba(255,255,255,0.07)"),
        ("rgba(255,255,255,0.9)", "rgba(255,255,255,0.08)"), ("rgba(255,255,255,0.8)", "rgba(255,255,255,0.08)"),
        ("rgba(0,0,0,0.10)", "rgba(255,255,255,0.08)"), ("rgba(0,0,0,0.07)", "rgba(255,255,255,0.06)"),
        ("rgba(0,0,0,0.05)", "rgba(255,255,255,0.08)"),
        ("#FFFFFF;", "#2C2C30;"), ("#FFFFFF ", "#2C2C30 "), ("#FBFBFB", "#2D2D31"), ("#F9F9F9", "#34343A"), ("#F6F6F6", "#34343A"),
        ("#F3F3F3", "#202024"), ("#E5E5E5", "#3A3A40"), ("#E0E0E0", "#3A3A40"), ("#E3E3E3", "#3A3A40"), ("#E8E8E8", "#3A3A40"),
        ("#CCE4F7", "#24405C"), ("#1b1b1b", "#F2F2F2"), ("#616161", "#B4B4B4"), ("#707070", "#A8A8A8"), ("#8A8A8A", "#6A6A70")]


import re as _re


def _dark_rgba(m):
    """fallback for light-palette rgba() values the exact table does not list (any alpha)"""
    r, g, b = (int(m.group(i)) for i in (1, 2, 3)); a = float(m.group(4))
    if min(r, g, b) >= 225:                       # light surface
        if (r, g, b) == (255, 255, 255):
            return m.group(0) if a < 0.5 else "rgba(255,255,255,0.06)"
        return f"rgba(36,36,40,{a})" if min(r, g, b) >= 240 else f"rgba(28,28,32,{max(a, 0.94)})"
    if (r, g, b) == (0, 0, 0) and a <= 0.10:      # hairlines / hover tints
        return f"rgba(255,255,255,{a})"
    return m.group(0)


def css(raw):
    """apply accent + mode to a CSS bytes/str block written with the light palette and #0067C0"""
    s = raw.decode() if isinstance(raw, bytes) else raw
    if mode() == "dark":
        s = s.replace("color: #FFFFFF", "color: #__WHITE__")
        for a, b in DARK:
            s = s.replace(a, b)
        s = _re.sub(r"rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([0-9.]+)\s*\)", _dark_rgba, s)
        s = s.replace("#__WHITE__", "#FFFFFF")
    a = accent()
    s = s.replace("#005AA8", _shade(a, 0.88)).replace("#0067C0", a)
    return s.encode()
