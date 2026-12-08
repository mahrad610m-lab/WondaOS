"""Mica-like backdrop for Wonda flyouts (Start, Search, Quick settings): like Windows 11's Mica, the surface is tinted
with a heavily blurred copy of the desktop wallpaper behind it (sampled from the wallpaper file, not the live screen,
so it costs no compositor work). Blurred copy is cached in ~/.cache/wonda/mica-*.png. Original code.
Use: wondamica.attach(widget, radius) on the rounded panel box; give that box a translucent CSS background (~0.80)."""
import os, hashlib
from gi.repository import Gdk, GdkPixbuf

CACHE = os.path.expanduser("~/.cache/wonda")


def wallpaper():
    try:
        f = open(os.path.expanduser("~/.config/wonda/wallpaper")).read().strip()
        if os.path.isfile(f): return f
    except OSError:
        pass
    try:
        mode = open(os.path.expanduser("~/.config/wonda/mode")).read().strip()
    except OSError:
        mode = "light"
    f = f"/usr/share/backgrounds/wonda/wonda-bloom-{'dark' if mode == 'dark' else 'light'}.jpg"
    return f if os.path.isfile(f) else None


def blurred(sw, sh):
    f = wallpaper()
    if not f: return None
    st = os.stat(f)
    key = hashlib.md5(f"{f}{st.st_mtime}{sw}x{sh}".encode()).hexdigest()[:12]
    c = os.path.join(CACHE, f"mica-{key}.png")
    try:
        return GdkPixbuf.Pixbuf.new_from_file(c)
    except Exception:
        pass
    try:
        src = GdkPixbuf.Pixbuf.new_from_file_at_scale(f, sw, sh, False)
        tiny = src.scale_simple(max(8, sw // 40), max(6, sh // 40), GdkPixbuf.InterpType.BILINEAR)
        mid = tiny.scale_simple(max(16, sw // 8), max(12, sh // 8), GdkPixbuf.InterpType.BILINEAR)
        out = mid.scale_simple(sw, sh, GdkPixbuf.InterpType.BILINEAR)
        os.makedirs(CACHE, exist_ok=True)
        for old in os.listdir(CACHE):
            if old.startswith("mica-"):
                try: os.remove(os.path.join(CACHE, old))
                except OSError: pass
        out.savev(c, "png", [], [])
        return out
    except Exception:
        return None


def attach(widget, radius=10):
    if os.environ.get("WONDA_MICA", "1") == "0": return
    scr = Gdk.Screen.get_default()
    if not scr.is_composited(): return          # solid fallback without a compositor
    mon = Gdk.Display.get_default().get_primary_monitor() or Gdk.Display.get_default().get_monitor(0)
    g = mon.get_geometry()
    state = {"pb": None, "tried": False}

    def draw(w, cr):
        if not state["tried"]:
            state["tried"] = True; state["pb"] = blurred(g.width, g.height)
        pb = state["pb"]
        if pb is None: return False
        top = w.get_toplevel(); win = top.get_window()
        if win is None: return False
        ox, oy = win.get_origin()[1:3]
        ax, ay = w.translate_coordinates(top, 0, 0) or (0, 0)
        aw, ah = w.get_allocated_width(), w.get_allocated_height()
        import math
        cr.save()
        r = radius
        cr.new_sub_path(); cr.arc(aw - r, r, r, -math.pi / 2, 0); cr.arc(aw - r, ah - r, r, 0, math.pi / 2)
        cr.arc(r, ah - r, r, math.pi / 2, math.pi); cr.arc(r, r, r, math.pi, 1.5 * math.pi); cr.close_path(); cr.clip()
        Gdk.cairo_set_source_pixbuf(cr, pb, -(ox + ax - g.x), -(oy + ay - g.y)); cr.paint()
        cr.restore()
        return False

    widget.connect("draw", draw)
