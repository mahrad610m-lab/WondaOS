"""WondaOS first-boot setup pages (original code + art; layout modelled on the Windows 11 25H2 OOBE: dark
full-screen backdrop, one large rounded card with an illustration pane on the left and the question on the right).
Choices are applied for real through /usr/local/sbin/wonda-oobe-apply (one-shot sudo rule, removed at the end).
Page transitions: 333 ms slide + fade with the Fluent decelerate curve cubic-bezier(0,0,0,1) (wondamotion)."""
import math, os, subprocess, threading, time
import cairo
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib, Pango

try:
    import wondamotion as M
    EASE = M.FAST_INVOKE
except Exception:
    EASE = lambda t: 1 - (1 - t) ** 3
ACCENT = "#0067C0"
APPLY = "/usr/local/sbin/wonda-oobe-apply"
DEMO = os.environ.get("WONDA_OOBE_DEMO") == "1"          # screenshots/GIF on a build host: never touch the system

REGIONS = [("Iran", "Asia/Tehran"), ("Afghanistan", "Asia/Kabul"), ("Argentina", "America/Argentina/Buenos_Aires"),
           ("Armenia", "Asia/Yerevan"), ("Australia", "Australia/Sydney"), ("Austria", "Europe/Vienna"),
           ("Azerbaijan", "Asia/Baku"), ("Bahrain", "Asia/Bahrain"), ("Belgium", "Europe/Brussels"), ("Brazil", "America/Sao_Paulo"),
           ("Canada", "America/Toronto"), ("China", "Asia/Shanghai"), ("Denmark", "Europe/Copenhagen"), ("Egypt", "Africa/Cairo"),
           ("Finland", "Europe/Helsinki"), ("France", "Europe/Paris"), ("Georgia", "Asia/Tbilisi"), ("Germany", "Europe/Berlin"),
           ("Greece", "Europe/Athens"), ("India", "Asia/Kolkata"), ("Iraq", "Asia/Baghdad"), ("Ireland", "Europe/Dublin"),
           ("Italy", "Europe/Rome"), ("Japan", "Asia/Tokyo"), ("Kuwait", "Asia/Kuwait"), ("Mexico", "America/Mexico_City"),
           ("Netherlands", "Europe/Amsterdam"), ("Norway", "Europe/Oslo"), ("Oman", "Asia/Muscat"), ("Pakistan", "Asia/Karachi"),
           ("Poland", "Europe/Warsaw"), ("Portugal", "Europe/Lisbon"), ("Qatar", "Asia/Qatar"), ("Russia", "Europe/Moscow"),
           ("Saudi Arabia", "Asia/Riyadh"), ("Spain", "Europe/Madrid"), ("Sweden", "Europe/Stockholm"), ("Switzerland", "Europe/Zurich"),
           ("Turkey", "Europe/Istanbul"), ("United Arab Emirates", "Asia/Dubai"), ("United Kingdom", "Europe/London"),
           ("United States", "America/New_York")]
KEYBOARDS = [("US", "us"), ("Persian", "ir"), ("United Kingdom", "gb"), ("German", "de"), ("French", "fr"), ("Arabic", "ara"),
             ("Turkish", "tr"), ("Spanish", "es"), ("Italian", "it"), ("Russian", "ru"), ("Kurdish (Iran)", "ir(ku)"),
             ("Azerbaijani", "az"), ("Armenian", "am"), ("Portuguese (Brazil)", "br"), ("Japanese", "jp"), ("Chinese", "cn")]

CSS = b"""
* { font-family: "Selawik", "Noto Sans"; }
window.oobe { background: #0B1424; }
.content { background: #FFFFFF; border-top-right-radius: 8px; border-bottom-right-radius: 8px; }
.title { font-family: "Selawik Light"; font-size: 24pt; color: #1B1B1B; }
.sub { font-size: 10.5pt; color: #5F5F5F; }
.small { font-size: 9pt; color: #6B6B6B; }
list.choices { background: #FFFFFF; border: 1px solid #E5E5E5; border-radius: 6px; }
list.choices row { padding: 9px 14px; border-radius: 4px; color: #1B1B1B; font-size: 10.5pt; }
list.choices row:selected { background: #E5F1FB; color: #1B1B1B; box-shadow: inset 3px 0 0 #0067C0; }
button.primary { background: #0067C0; color: #FFFFFF; border: 1px solid #005AA8; border-bottom-color: #003E73; border-radius: 4px;
                 padding: 6px 28px; min-height: 22px; min-width: 96px; box-shadow: none; background-image: none; }
button.primary:hover { background: #1975C5; }
button.primary label { color: #FFFFFF; }
button.secondary { background: #FBFBFB; color: #1B1B1B; border: 1px solid #E0E0E0; border-bottom-color: #C8C8C8; border-radius: 4px;
                   padding: 6px 22px; min-height: 22px; min-width: 96px; box-shadow: none; background-image: none; }
button.secondary:hover { background: #F3F3F3; }
button.back { background: transparent; border: none; border-radius: 4px; padding: 4px 8px; box-shadow: none; background-image: none;
              color: #1B1B1B; font-size: 14pt; }
button.back:hover { background: rgba(0,0,0,0.05); }
button.link { background: transparent; border: none; box-shadow: none; background-image: none; color: #0067C0; padding: 4px 0; }
button.link label { color: #0067C0; }
entry { background: #FBFBFB; border: 1px solid #E5E5E5; border-bottom: 1px solid #8A8A8A; border-radius: 4px; padding: 7px 10px;
        min-height: 20px; font-size: 11pt; color: #1B1B1B; box-shadow: none; }
entry:focus { border-bottom: 2px solid #0067C0; background: #FFFFFF; }
switch { border-radius: 12px; }
switch:checked { background: #0067C0; border-color: #0067C0; }
.privrow { border-bottom: 1px solid #EDEDED; padding: 10px 0; }
.privname { font-size: 11pt; color: #1B1B1B; }
"""


def apply(*args, inp=None):
    """Run the one-shot root helper (sudo rule shipped for the sudo group). Returns (ok, output)."""
    if DEMO:
        return True, "demo"
    cmd = [APPLY] + list(args)
    if os.getuid() != 0:
        cmd = ["sudo", "-n"] + cmd
    try:
        r = subprocess.run(cmd, input=inp, capture_output=True, text=True, timeout=60)
        return r.returncode == 0, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, str(e)


# ---------------------------------------------------------------- illustrations (original vector art, cairo)
def art(cr, w, h, kind, t):
    g = cairo.LinearGradient(0, 0, w, h)
    g.add_color_stop_rgb(0, 0.05, 0.22, 0.52); g.add_color_stop_rgb(1, 0.02, 0.10, 0.30)
    cr.set_source(g); cr.paint()
    for cx, cy, r, a in ((0.30, 0.30, 0.55, 0.30), (0.75, 0.80, 0.50, 0.22)):        # soft glows that breathe
        rg = cairo.RadialGradient(w * cx, h * cy, 0, w * cx, h * cy, w * r)
        k = a * (0.85 + 0.15 * math.sin(t * 0.9 + cx * 7))
        rg.add_color_stop_rgba(0, 0.30, 0.62, 1.0, k); rg.add_color_stop_rgba(1, 0.30, 0.62, 1.0, 0)
        cr.set_source(rg); cr.paint()
    cx, cy, s = w / 2, h / 2, min(w, h) * 0.22
    bob = math.sin(t * 1.4) * 4
    cr.translate(cx, cy + bob)
    white = (1, 1, 1, 0.95); soft = (0.75, 0.88, 1, 0.55)
    cr.set_line_width(max(3, s * 0.06)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == "globe":
        cr.set_source_rgba(*white); cr.arc(0, 0, s, 0, 2 * math.pi); cr.stroke()
        cr.set_source_rgba(*soft)
        for k in (-0.5, 0, 0.5):
            cr.save(); cr.scale(1, 1); cr.move_to(-s * math.cos(math.asin(k)), s * k); cr.line_to(s * math.cos(math.asin(k)), s * k); cr.stroke(); cr.restore()
        ph = (t * 0.25) % 1.0
        for k in range(3):
            x = math.cos((ph + k / 3) * math.pi)
            cr.save(); cr.scale(max(0.05, abs(x)), 1); cr.arc(0, 0, s, 0, 2 * math.pi); cr.restore(); cr.stroke()
    elif kind == "keyboard":
        cr.set_source_rgba(*white); rr(cr, -s * 1.3, -s * 0.6, s * 2.6, s * 1.2, s * 0.12); cr.stroke()
        for row in range(3):
            n = 10 - row
            for i in range(n):
                lit = int(t * 3) % n == i and row == 1
                cr.set_source_rgba(*((0.45, 0.75, 1, 1) if lit else soft))
                kx = -s * 1.15 + i * (s * 2.3 / 10) + row * s * 0.1
                rr(cr, kx, -s * 0.45 + row * s * 0.3, s * 0.18, s * 0.2, s * 0.04); cr.fill()
        cr.set_source_rgba(*soft); rr(cr, -s * 0.6, s * 0.38, s * 1.2, s * 0.14, s * 0.05); cr.fill()
    elif kind == "keyboard2":
        for d, a in ((-0.25, 0.5), (0.25, 0.95)):
            cr.save(); cr.translate(s * d * 1.4, -s * d * 0.8); cr.set_source_rgba(1, 1, 1, a)
            rr(cr, -s * 1.1, -s * 0.5, s * 2.2, s * 1.0, s * 0.12); cr.stroke(); cr.restore()
        cr.set_source_rgba(0.45, 0.75, 1, 1); cr.move_to(s * 1.2, s * 0.9); cr.line_to(s * 1.6, s * 0.9); cr.move_to(s * 1.4, s * 0.7); cr.line_to(s * 1.4, s * 1.1); cr.stroke()
    elif kind == "wifi":
        cr.set_source_rgba(*white); cr.arc(0, s * 0.7, s * 0.1, 0, 2 * math.pi); cr.fill()
        for k in range(3):
            on = (int(t * 2.2) % 4) > k
            cr.set_source_rgba(*(white if on else soft))
            cr.arc(0, s * 0.7, s * (0.45 + 0.42 * k), math.pi * 1.25, math.pi * 1.75); cr.stroke()
    elif kind == "device":
        cr.set_source_rgba(*white); rr(cr, -s * 1.2, -s * 0.8, s * 2.4, s * 1.5, s * 0.08); cr.stroke()
        cr.move_to(-s * 0.4, s * 1.0); cr.line_to(s * 0.4, s * 1.0); cr.stroke()
        cr.set_source_rgba(*soft); cr.move_to(0, s * 0.7); cr.line_to(0, s * 1.0); cr.stroke()
        cr.set_source_rgba(0.45, 0.75, 1, 0.5 + 0.5 * abs(math.sin(t))); rr(cr, -s * 0.9, -s * 0.5, s * 1.8, s * 0.9, s * 0.05); cr.fill()
    elif kind == "person":
        cr.set_source_rgba(*white); cr.arc(0, -s * 0.45, s * 0.42, 0, 2 * math.pi); cr.fill()
        cr.move_to(-s * 0.95, s * 1.0); cr.curve_to(-s * 0.95, s * 0.2, -s * 0.5, s * 0.1, 0, s * 0.1)
        cr.curve_to(s * 0.5, s * 0.1, s * 0.95, s * 0.2, s * 0.95, s * 1.0); cr.close_path(); cr.fill()
    elif kind == "lock":
        cr.set_source_rgba(*white); cr.arc(0, -s * 0.2, s * 0.5, math.pi, 0); cr.stroke()
        rr(cr, -s * 0.8, -s * 0.2, s * 1.6, s * 1.2, s * 0.15); cr.fill()
        cr.set_source_rgba(0.05, 0.22, 0.52, 1)
        for i in range(4):
            if (t * 2) % 5 > i: cr.arc(-s * 0.45 + i * s * 0.3, s * 0.4, s * 0.07, 0, 2 * math.pi); cr.fill()
    elif kind == "apps":
        cols = ((0.30, 0.62, 1.0), (1.0, 0.55, 0.25), (0.45, 0.85, 0.55), (1.0, 0.80, 0.25))
        for i in range(4):
            x, y = (i % 2 - 1) * s * 1.05 + s * 0.05, (i // 2 - 1) * s * 1.05 + s * 0.05
            lift = math.sin(t * 1.6 + i * 1.3) * 3
            cr.set_source_rgba(*cols[i], 0.92); rr(cr, x, y + lift, s * 0.9, s * 0.9, s * 0.2); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.35); rr(cr, x + 3, y + lift + 3, s * 0.9 - 6, s * 0.38, s * 0.16); cr.fill()
    elif kind == "shield":
        cr.set_source_rgba(*white)
        cr.move_to(0, -s); cr.curve_to(s * 0.5, -s * 0.75, s * 0.9, -s * 0.8, s * 0.9, -s * 0.8)
        cr.line_to(s * 0.9, 0); cr.curve_to(s * 0.9, s * 0.6, 0, s * 1.05, 0, s * 1.05)
        cr.curve_to(0, s * 1.05, -s * 0.9, s * 0.6, -s * 0.9, 0); cr.line_to(-s * 0.9, -s * 0.8)
        cr.curve_to(-s * 0.9, -s * 0.8, -s * 0.5, -s * 0.75, 0, -s); cr.close_path(); cr.stroke()
        cr.set_source_rgba(0.45, 0.75, 1, 1); cr.move_to(-s * 0.35, 0); cr.line_to(-s * 0.05, s * 0.3); cr.line_to(s * 0.4, -s * 0.25); cr.stroke()


def rr(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


# ---------------------------------------------------------------- the wizard
class Wizard(Gtk.Overlay):
    """Full-screen setup pages. done_cb() is called after the last page."""

    def __init__(self, done_cb, start_page=0):
        super().__init__()
        p = Gtk.CssProvider(); p.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), p, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
        self.done_cb = done_cb; self.t0 = time.monotonic()
        self.choice = {"tz": "Asia/Tehran", "region": "Iran", "kbd": "us", "kbd2": None, "host": "wonda-pc", "name": "", "pw": ""}
        bg = Gtk.DrawingArea(); bg.connect("draw", self.draw_bg); self.add(bg)
        # card = illustration pane + content pane
        self.card = Gtk.Box(halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        self.card.set_size_request(1040, 620)
        self.art = Gtk.DrawingArea(); self.art.set_size_request(420, 620); self.art.connect("draw", self.draw_art)
        self.card.pack_start(self.art, False, False, 0)
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL); right.get_style_context().add_class("content")
        self.card.pack_start(right, True, True, 0)
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.NONE)
        right.pack_start(self.stack, True, True, 0)
        self.pages = []
        for build in (self.p_region, self.p_keyboard, self.p_keyboard2, self.p_network, self.p_name_device,
                      self.p_user, self.p_password, self.p_apps, self.p_privacy):
            kind, widget = build()
            self.stack.add_named(widget, str(len(self.pages))); self.pages.append((kind, widget))
        self.add_overlay(self.card)
        self.idx = 0; self.anim = None
        self.card.connect("draw", self.clip_card)
        GLib.timeout_add(50, lambda: (self.art.queue_draw(), True)[1])
        self.go(min(start_page, len(self.pages) - 1), instant=True)
        auto = float(os.environ.get("WONDA_OOBE_AUTOPLAY", "0") or 0)     # demo capture: walk through every page
        if auto and DEMO:
            GLib.timeout_add(int(auto * 1000), self.autoplay)

    # drawing
    def draw_bg(self, w, cr):
        a = w.get_allocation()
        g = cairo.LinearGradient(0, 0, 0, a.height); g.add_color_stop_rgb(0, 0.04, 0.08, 0.15); g.add_color_stop_rgb(1, 0.02, 0.04, 0.09)
        cr.set_source(g); cr.paint()
        return True

    def clip_card(self, w, cr):
        a = w.get_allocation(); rr(cr, 0, 0, a.width, a.height, 8); cr.clip()
        return False

    def draw_art(self, w, cr):
        a = w.get_allocation(); cr.save(); rr(cr, 0, 0, a.width + 12, a.height, 8); cr.clip()
        art(cr, a.width, a.height, self.pages[self.idx][0], time.monotonic() - self.t0); cr.restore()
        return True

    # page skeleton
    def page(self, title, sub=None, back=True):
        v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_start=48, margin_end=44, margin_top=26, margin_bottom=28)
        top = Gtk.Box()
        if back:
            b = Gtk.Button(label="\u2190"); b.get_style_context().add_class("back"); b.set_tooltip_text("Back")
            b.connect("clicked", lambda *_: self.go(self.idx - 1)); top.pack_start(b, False, False, 0)
        else:
            top.pack_start(Gtk.Label(label=" "), False, False, 0)
        v.pack_start(top, False, False, 0)
        t = Gtk.Label(label=title, xalign=0, wrap=True, max_width_chars=34); t.get_style_context().add_class("title"); v.pack_start(t, False, False, 6)
        if sub:
            s = Gtk.Label(label=sub, xalign=0, wrap=True, max_width_chars=64); s.get_style_context().add_class("sub"); v.pack_start(s, False, False, 0)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); v.pack_start(body, True, True, 8)
        bar = Gtk.Box(spacing=8); v.pack_end(bar, False, False, 0)
        return v, body, bar

    def btn(self, bar, label, cb, primary=True, left=False):
        b = Gtk.Button(label=label); b.get_style_context().add_class("primary" if primary else "secondary"); b.connect("clicked", cb)
        (bar.pack_start if left else bar.pack_end)(b, False, False, 0); return b

    def choices(self, items, default):
        lb = Gtk.ListBox(); lb.get_style_context().add_class("choices"); lb.set_selection_mode(Gtk.SelectionMode.SINGLE)
        sel = None
        for name, val in items:
            r = Gtk.ListBoxRow(); r.add(Gtk.Label(label=name, xalign=0)); r.val = val; r.name = name; lb.add(r)
            if val == default: sel = r
        if sel: lb.select_row(sel)
        sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); sw.set_size_request(-1, 300); sw.add(lb)
        return sw, lb

    # pages
    def p_region(self):
        v, body, bar = self.page("Is this the right country or region?", back=False)
        sw, self.lb_region = self.choices(REGIONS, "Asia/Tehran"); body.pack_start(sw, True, True, 0)
        self.btn(bar, "Yes", self.ok_region); return "globe", v

    def p_keyboard(self):
        v, body, bar = self.page("Is this the right keyboard layout or input method?",
                                 "If you also use another keyboard layout, you can add that next.")
        sw, self.lb_kbd = self.choices(KEYBOARDS, "us"); body.pack_start(sw, True, True, 0)
        self.btn(bar, "Yes", self.ok_kbd); return "keyboard", v

    def p_keyboard2(self):
        v, body, bar = self.page("Want to add a second keyboard layout?")
        sw, self.lb_kbd2 = self.choices([k for k in KEYBOARDS if k[1] != "us"], "ir"); body.pack_start(sw, True, True, 0)
        self.btn(bar, "Add layout", self.ok_kbd2); self.btn(bar, "Skip", lambda *_: self.go(self.idx + 1), primary=False)
        return "keyboard2", v

    def p_network(self):
        v, body, bar = self.page("Let's connect you to a network", "You'll need an internet connection to get updates and apps.")
        self.netlist = Gtk.ListBox(); self.netlist.get_style_context().add_class("choices")
        sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); sw.set_size_request(-1, 220); sw.add(self.netlist)
        body.pack_start(sw, True, True, 0)
        self.pwrow = Gtk.Box(spacing=8)
        self.netpw = Gtk.Entry(placeholder_text="Network security key", visibility=False, hexpand=True)
        self.pwrow.pack_start(self.netpw, True, True, 0)
        cb = Gtk.Button(label="Connect"); cb.get_style_context().add_class("secondary"); cb.connect("clicked", self.connect_wifi)
        self.pwrow.pack_start(cb, False, False, 0); body.pack_start(self.pwrow, False, False, 0)
        self.netstate = Gtk.Label(xalign=0); self.netstate.get_style_context().add_class("small"); body.pack_start(self.netstate, False, False, 0)
        nb = Gtk.Button(label="I don't have internet"); nb.get_style_context().add_class("link"); nb.set_halign(Gtk.Align.START)
        nb.connect("clicked", lambda *_: self.go(self.idx + 1)); body.pack_start(nb, False, False, 0)
        self.btn(bar, "Next", lambda *_: self.go(self.idx + 1))
        return "wifi", v

    def p_name_device(self):
        v, body, bar = self.page("Let's name your device", "Make it yours by giving it a unique name that's easy to recognise when "
                                 "connecting from other devices. Up to 15 characters: letters, numbers and hyphens.")
        self.e_host = Gtk.Entry(text="wonda-pc", max_length=15); self.e_host.set_size_request(360, -1); self.e_host.set_halign(Gtk.Align.START)
        body.pack_start(self.e_host, False, False, 8)
        self.hoststate = Gtk.Label(xalign=0); self.hoststate.get_style_context().add_class("small"); body.pack_start(self.hoststate, False, False, 0)
        self.btn(bar, "Next", self.ok_host); self.btn(bar, "Skip for now", lambda *_: self.go(self.idx + 1), primary=False)
        return "device", v

    def p_user(self):
        v, body, bar = self.page("Who's going to use this device?", "What name do you want to use? It's shown on Start and the sign-in screen.")
        self.e_name = Gtk.Entry(placeholder_text="Name"); self.e_name.set_size_request(360, -1); self.e_name.set_halign(Gtk.Align.START)
        try:
            import pwd
            self.e_name.set_text(pwd.getpwuid(os.getuid()).pw_gecos.split(",")[0])
        except Exception:
            pass
        body.pack_start(self.e_name, False, False, 8)
        self.btn(bar, "Next", self.ok_name); return "person", v

    def p_password(self):
        v, body, bar = self.page("Create a memorable password", "Leave both boxes empty to keep the password you chose in Setup.")
        self.e_pw = Gtk.Entry(placeholder_text="Password", visibility=False); self.e_pw2 = Gtk.Entry(placeholder_text="Confirm password", visibility=False)
        for e in (self.e_pw, self.e_pw2):
            e.set_size_request(360, -1); e.set_halign(Gtk.Align.START); body.pack_start(e, False, False, 2)
        self.pwstate = Gtk.Label(xalign=0); self.pwstate.get_style_context().add_class("small"); body.pack_start(self.pwstate, False, False, 0)
        self.btn(bar, "Next", self.ok_pw); return "lock", v

    APPS = (("chrome", "Google Chrome", "Web browser from Google (becomes your default browser)", True),
            ("vlc", "VLC media player", "Plays almost any video or music file", False),
            ("libreoffice", "LibreOffice", "Documents, spreadsheets and presentations", False),
            ("steam", "Steam", "Games store and launcher", False),
            ("discord", "Discord", "Voice, video and text chat", False),
            ("vscode", "Visual Studio Code", "Code editor", False),
            ("msweb", "Microsoft 365 web apps", "Word, Excel, PowerPoint, Outlook, OneDrive, Teams and more in Start", True),
            ("edge", "Microsoft Edge", "Microsoft's web browser for Linux", False),
            ("pwsh", "PowerShell", "Microsoft's command shell", False))

    def p_apps(self):
        v, body, bar = self.page("Get your favourite apps", "Pick what you'd like. WondaOS downloads them from each app's official "
                                 "source once you're online, in the background, after setup.")
        self.appchk = {}
        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER); sw.set_size_request(-1, 360); sw.add(inner)
        body.pack_start(sw, True, True, 0)
        for key, name, desc, on in self.APPS:
            r = Gtk.Box(spacing=12); r.get_style_context().add_class("privrow")
            c = Gtk.CheckButton(active=on, valign=Gtk.Align.CENTER); r.pack_start(c, False, False, 0)
            t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
            n = Gtk.Label(label=name, xalign=0); n.get_style_context().add_class("privname"); t.pack_start(n, False, False, 0)
            d = Gtk.Label(label=desc, xalign=0); d.get_style_context().add_class("small"); t.pack_start(d, False, False, 0)
            r.pack_start(t, True, True, 0); self.appchk[key] = c; inner.pack_start(r, False, False, 0)
        self.btn(bar, "Next", self.ok_apps); self.btn(bar, "Skip", lambda *_: (apply("apps", "none"), self.go(self.idx + 1)), primary=False)
        return "apps", v

    def ok_apps(self, *_):
        picks = [k for k, c in self.appchk.items() if c.get_active()]
        apply("apps", ",".join(picks) or "none")
        self.go(self.idx + 1)

    def p_privacy(self):
        v, body, bar = self.page("Choose privacy settings for your device", "Everything starts off. Turn on only what you want.")
        self.privsw = {}
        for key, name, desc in (("location", "Location", "Lets apps use your location, e.g. to set the time zone automatically."),
                                ("finddevice", "Find my device", "Not available on WondaOS yet; stays off."),
                                ("diagnostics", "Diagnostic data", "WondaOS has no telemetry, so nothing is ever sent."),
                                ("tailored", "Tailored experiences", "No ads, no tips, no suggestions based on your data.")):
            r = Gtk.Box(spacing=12); r.get_style_context().add_class("privrow")
            t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            n = Gtk.Label(label=name, xalign=0); n.get_style_context().add_class("privname"); t.pack_start(n, False, False, 0)
            d = Gtk.Label(label=desc, xalign=0, wrap=True, max_width_chars=60); d.get_style_context().add_class("small"); t.pack_start(d, False, False, 0)
            r.pack_start(t, True, True, 0)
            sw = Gtk.Switch(active=False, valign=Gtk.Align.CENTER); sw.set_sensitive(key == "location"); r.pack_end(sw, False, False, 0)
            self.privsw[key] = sw; body.pack_start(r, False, False, 0)
        note = Gtk.Label(label="WondaOS collects no telemetry and sends no usage data anywhere. These choices are stored only on this PC.",
                         xalign=0, wrap=True, max_width_chars=64); note.get_style_context().add_class("small"); body.pack_start(note, False, False, 6)
        self.btn(bar, "Accept", self.ok_privacy); return "shield", v

    def autoplay(self):
        if self.idx == len(self.pages) - 1:
            self.ok_privacy(); return False
        self.go(self.idx + 1); return True

    # actions
    def ok_region(self, *_):
        r = self.lb_region.get_selected_row()
        if r: self.choice.update(tz=r.val, region=r.name); apply("timezone", r.val)
        self.go(self.idx + 1)

    def ok_kbd(self, *_):
        r = self.lb_kbd.get_selected_row()
        if r: self.choice["kbd"] = r.val; self.set_kbd()
        self.go(self.idx + 1)

    def ok_kbd2(self, *_):
        r = self.lb_kbd2.get_selected_row()
        if r: self.choice["kbd2"] = r.val; self.set_kbd()
        self.go(self.idx + 1)

    def set_kbd(self):
        lay = [self.choice["kbd"]] + ([self.choice["kbd2"]] if self.choice["kbd2"] else [])
        layouts = ",".join(l.split("(")[0] for l in lay); variants = ",".join(l[l.find("(") + 1:-1] if "(" in l else "" for l in lay)
        if not DEMO:
            subprocess.run(["setxkbmap", "-layout", layouts, "-variant", variants, "-option", "grp:alt_shift_toggle"], capture_output=True)
        apply("keyboard", layouts, variants)

    def scan_wifi(self):
        def run():
            out = "" if DEMO else subprocess.run(["nmcli", "-t", "-f", "SSID,SIGNAL,SECURITY", "dev", "wifi", "list", "--rescan", "yes"],
                                                 capture_output=True, text=True).stdout
            nets = []
            for line in out.splitlines():
                p = line.split(":")
                if len(p) >= 3 and p[0] and p[0] not in [n[0] for n in nets]: nets.append((p[0], p[1], p[2]))
            if DEMO: nets = [("Wonda-Home", "82", "WPA2"), ("Cafe Guest", "55", ""), ("Neighbour-5G", "31", "WPA2")]
            GLib.idle_add(self.fill_wifi, nets)
        threading.Thread(target=run, daemon=True).start()

    def fill_wifi(self, nets):
        for c in self.netlist.get_children(): self.netlist.remove(c)
        if not nets:
            wired = not DEMO and "ethernet:connected" in subprocess.run(["nmcli", "-t", "-f", "TYPE,STATE", "dev"], capture_output=True, text=True).stdout
            self.netstate.set_text("You're connected by cable." if wired else "No Wi-Fi networks found.")
        for ssid, sig, sec in nets:
            r = Gtk.ListBoxRow(); h = Gtk.Box(spacing=10)
            h.pack_start(Gtk.Label(label=ssid, xalign=0), True, True, 0)
            s = Gtk.Label(label=("Secured" if sec else "Open") + f"  \u2022  {sig}%"); s.get_style_context().add_class("small"); h.pack_end(s, False, False, 0)
            r.add(h); r.ssid = ssid; r.secure = bool(sec); self.netlist.add(r)
        self.netlist.show_all(); return False

    def connect_wifi(self, *_):
        r = self.netlist.get_selected_row()
        if not r: self.netstate.set_text("Choose a network first."); return
        self.netstate.set_text(f"Connecting to {r.ssid}\u2026")
        def run():
            cmd = ["nmcli", "dev", "wifi", "connect", r.ssid] + (["password", self.netpw.get_text()] if r.secure else [])
            ok = DEMO or subprocess.run(cmd, capture_output=True, text=True).returncode == 0
            GLib.idle_add(self.netstate.set_text, f"Connected to {r.ssid}." if ok else "Couldn't connect. Check the security key.")
        threading.Thread(target=run, daemon=True).start()

    def ok_host(self, *_):
        h = self.e_host.get_text().strip()
        import re
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,14}", h):
            self.hoststate.set_text("Use up to 15 letters, numbers or hyphens."); return
        ok, out = apply("hostname", h)
        if not ok: self.hoststate.set_text("Couldn't rename the device: " + out[:80]); return
        self.go(self.idx + 1)

    def ok_name(self, *_):
        n = self.e_name.get_text().strip()
        if n: apply("fullname", n)
        self.go(self.idx + 1)

    def ok_pw(self, *_):
        a, b = self.e_pw.get_text(), self.e_pw2.get_text()
        if a != b: self.pwstate.set_text("The passwords don't match."); return
        if a:
            ok, out = apply("password", inp=a + "\n")
            if not ok: self.pwstate.set_text("Couldn't set the password."); return
        self.go(self.idx + 1)

    def ok_privacy(self, *_):
        try:
            d = os.path.expanduser("~/.config/wonda"); os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "privacy"), "w") as f:
                for k, sw in self.privsw.items(): f.write(f"{k}={'on' if sw.get_active() else 'off'}\n")
        except OSError:
            pass
        apply("finish")
        self.done_cb()

    # navigation with Fluent motion: incoming page slides in 40 px + fades over 333 ms, cubic-bezier(0,0,0,1)
    def go(self, i, instant=False):
        if i < 0 or i >= len(self.pages): return
        fwd = i >= self.idx; self.idx = i
        w = self.pages[i][1]; w.show_all(); self.stack.set_visible_child(w)
        if i == 3: self.scan_wifi()
        self.art.queue_draw()
        if instant: return
        start = time.monotonic(); dur = 0.333 * (M.SCALE if "M" in globals() else 1)
        def step():
            p = min(1.0, (time.monotonic() - start) / dur); e = EASE(p)
            w.set_opacity(min(1.0, p / 0.25 if p < 0.25 else 1.0))
            off = int((1 - e) * 40) * (1 if fwd else -1)
            w.set_margin_start(48 + off); w.set_margin_end(44 - off)      # base margins 48/44, offset |off| <= 40
            return p < 1.0
        w.set_opacity(0.0); GLib.timeout_add(16, step)
