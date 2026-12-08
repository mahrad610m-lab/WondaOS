"""Wonda motion: Windows 11-style (Fluent) flyout motion for the Wonda GTK3 apps. Original code.
Timings/easing follow Microsoft's published Fluent motion values (no Microsoft code or assets):
  enter  = "Fast Out, Slow In"  cubic-bezier(0,0,0,1)  (Fast Invoke)  333 ms position, 83 ms linear fade-in
  exit   = "Slow Out, Fast In"  cubic-bezier(1,0,1,1)  (Soft Dismiss) 167 ms position, 83 ms linear fade-out
  sources: learn.microsoft.com/windows/apps/design/motion/timing-and-easing, albertyih.com/windows_11
Taskbar flyouts slide up from the taskbar edge when invoked and slide back down when dismissed.

How: the window stays put; its child is painted into a cairo group translated by the current offset, clipped
at the window bottom (= just above the taskbar) and painted with the current opacity. Only the flyout area
is repainted, from a GTK frame-clock tick callback, so a slow VM drops frames but still finishes on time.
Needs a compositor (RGBA visual); without one the flyout simply appears/disappears.
WONDA_MOTION_SCALE=N slows every animation N times (used for slow-motion screen captures);
WONDA_MOTION=0 turns motion off (accessibility: 'Animation effects' off in Settings writes ~/.config/wonda/motion)."""
import os
import cairo
from gi.repository import Gtk, GLib

SCALE = float(os.environ.get("WONDA_MOTION_SCALE", "1") or 1)
try:
    _OFF = open(os.path.expanduser("~/.config/wonda/motion")).read().strip() == "off"
except OSError:
    _OFF = False
ENABLED = os.environ.get("WONDA_MOTION", "1") != "0" and not _OFF

ENTER_MS, EXIT_MS, FADE_MS = 333, 167, 83


def cubic_bezier(x1, y1, x2, y2):
    """CSS-style cubic-bezier easing: returns f(t) for t in [0,1]."""
    def bx(s): return 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3
    def by(s): return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3
    def f(t):
        if t <= 0: return 0.0
        if t >= 1: return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(40):                 # bisection on x(s) = t (monotonic for these curves)
            mid = (lo + hi) / 2
            if bx(mid) < t: lo = mid
            else: hi = mid
        return by((lo + hi) / 2)
    return f


FAST_INVOKE = cubic_bezier(0, 0, 0, 1)      # decelerate (enter)
SOFT_DISMISS = cubic_bezier(1, 0, 1, 1)     # accelerate (exit)
POINT_TO_POINT = cubic_bezier(0.55, 0, 0, 1)


def composited(win):
    scr = win.get_screen()
    return scr.get_rgba_visual() is not None and scr.is_composited()


class Flyout:
    """Attach to a borderless RGBA Gtk.Window that is already positioned where it should rest.
    travel = pixels the content rises (from below); dx for sideways flyouts."""

    def __init__(self, win, travel=96, dx=0, enter_ms=ENTER_MS, exit_ms=EXIT_MS):
        self.win, self.travel, self.dx = win, travel, dx
        self.enter_ms, self.exit_ms = enter_ms * SCALE, exit_ms * SCALE
        self.fade_ms = FADE_MS * SCALE
        self.on = ENABLED and composited(win)
        self.state = "idle"          # idle | enter | rest | exit
        self.t0 = None; self.done_cb = None; self.tick_id = None
        self.off = 1.0; self.alpha = 0.0 if self.on else 1.0
        if self.on:
            win.connect("draw", self._draw)
            win.connect("map-event", lambda *_: self.enter())

    # --- drawing -------------------------------------------------------------------------------
    def _draw(self, w, cr):
        child = w.get_child()
        if child is None or self.state == "rest":
            return False                       # normal GTK painting
        a = w.get_allocation()
        cr.save()
        cr.set_operator(cairo.OPERATOR_SOURCE); cr.set_source_rgba(0, 0, 0, 0); cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        cr.rectangle(0, 0, a.width, a.height); cr.clip()
        cr.push_group()
        cr.translate(self.dx * self.off, self.travel * self.off)
        w.propagate_draw(child, cr)
        cr.pop_group_to_source()
        cr.paint_with_alpha(max(0.0, min(1.0, self.alpha)))
        cr.restore()
        return True

    # --- timeline ------------------------------------------------------------------------------
    def _start(self, state):
        self.state = state; self.t0 = None
        if self.tick_id is None:
            self.tick_id = self.win.add_tick_callback(self._tick)

    def _tick(self, w, clock):
        now = clock.get_frame_time() / 1000.0
        if self.t0 is None: self.t0 = now
        el = now - self.t0
        if self.state == "enter":
            p = min(1.0, el / self.enter_ms)
            self.off = 1.0 - FAST_INVOKE(p)
            self.alpha = min(1.0, el / self.fade_ms)          # linear 83 ms fade-in
            if p >= 1.0:
                self.state = "rest"; self.off = 0.0; self.alpha = 1.0
        elif self.state == "exit":
            p = min(1.0, el / self.exit_ms)
            self.off = SOFT_DISMISS(p)
            self.alpha = min(1.0, max(0.0, (self.exit_ms - el) / self.fade_ms))   # fade over the last 83 ms
            if p >= 1.0:
                self.state = "idle"; self.tick_id = None; self.alpha = 0.0
                w.queue_draw()
                cb, self.done_cb = self.done_cb, None
                if cb: GLib.idle_add(cb)
                return False
        w.queue_draw()
        if self.state == "rest":
            self.tick_id = None; return False
        return True

    def enter(self):
        if self.on and self.state == "idle":
            self.off, self.alpha = 1.0, 0.0
            self._start("enter")
        return False

    def leave(self, done):
        """Play the dismiss motion, then call done() (usually window.destroy / Gtk.main_quit)."""
        if not self.on:
            done(); return
        if self.state == "exit":
            return
        self.done_cb = done
        if self.state == "enter":             # reverse from where we are: keep continuity
            pass
        self._start("exit")
