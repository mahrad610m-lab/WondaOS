#!/usr/bin/env python3
"""Wonda Glass icon theme (original art, 2026-12-07 Everest).
Soft gradients, translucent glass panes, inner highlights and a soft drop shadow, in the spirit of modern Windows 11 /
Fluent app icons, but every shape here is drawn from scratch: no Microsoft artwork is copied or traced.
Usage: gen-glass-icons.py OUTDIR   -> OUTDIR/Wonda-Glass/scalable/{apps,places,devices,mimetypes}/*.svg + index.theme
                                       OUTDIR/Wonda-Glass-Dark (same art, Inherits Fluent-dark)"""
import os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/wonda-glass"
uid = [0]


def nid(p):
    uid[0] += 1
    return f"{p}{uid[0]}"


def lg(c1, c2, x1=0, y1=0, x2=0, y2=1, stops=None):
    i = nid("g")
    st = stops or [(0, c1, 1), (1, c2, 1)]
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in st)
    return i, f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rg(c1, c2, cx=0.35, cy=0.25, r=0.9, a1=1, a2=1):
    i = nid("r")
    return i, (f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{c1}" stop-opacity="{a1}"/>'
               f'<stop offset="1" stop-color="{c2}" stop-opacity="{a2}"/></radialGradient>')


class Icon:
    def __init__(self):
        self.defs = []; self.body = []

    def grad(self, *a, **k):
        i, d = lg(*a, **k); self.defs.append(d); return f"url(#{i})"

    def rad(self, *a, **k):
        i, d = rg(*a, **k); self.defs.append(d); return f"url(#{i})"

    def add(self, s):
        self.body.append(s)

    def svg(self, shadow=True):
        f = nid("sh")
        defs = "".join(self.defs)
        defs += (f'<filter id="{f}" x="-20%" y="-20%" width="140%" height="150%">'
                 f'<feGaussianBlur in="SourceAlpha" stdDeviation="7"/><feOffset dy="8" result="b"/>'
                 f'<feComponentTransfer><feFuncA type="linear" slope="0.28"/></feComponentTransfer>'
                 f'<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
        g = f'<g filter="url(#{f})">' if shadow else "<g>"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">'
                f'<defs>{defs}</defs>{g}{"".join(self.body)}</g></svg>')


def gloss(ic, x, y, w, h, rx, a=0.55):
    """glass highlight on the top half of a rounded shape"""
    gid = ic.grad("#fff", "#fff", stops=[(0, "#ffffff", a), (0.55, "#ffffff", 0.06), (1, "#ffffff", 0)])
    ic.add(f'<rect x="{x+3}" y="{y+3}" width="{w-6}" height="{h*0.55}" rx="{max(rx-3,2)}" fill="{gid}"/>')


def rim(ic, x, y, w, h, rx, a=0.7):
    ic.add(f'<rect x="{x+1.5}" y="{y+1.5}" width="{w-3}" height="{h-3}" rx="{rx}" fill="none" stroke="#fff" stroke-opacity="{a*0.6}" stroke-width="3"/>')


def tile(ic, c1, c2, x=28, y=28, w=200, h=200, rx=44):
    ic.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{ic.grad(c1, c2, 0, 0, 0.6, 1)}"/>')
    gloss(ic, x, y, w, h, rx); rim(ic, x, y, w, h, rx)


# ---------------- folders ----------------
def folder(glyph=None, band=None):
    ic = Icon()
    ic.add(f'<path d="M24 64 a16 16 0 0 1 16 -16 h58 a14 14 0 0 1 11 5 l14 15 h93 a16 16 0 0 1 16 16 v112 h-208 z" '
           f'fill="{ic.grad("#f2b01e", "#d98a0b")}"/>')                             # back pane
    ic.add(f'<rect x="38" y="78" width="180" height="40" rx="8" fill="#fffaf0" opacity="0.92"/>')   # paper peeking out
    front = ic.grad("#ffe27a", "#ffc531", 0, 0, 0.3, 1)
    ic.add(f'<path d="M24 98 a14 14 0 0 1 14 -14 h180 a14 14 0 0 1 14 14 v100 a16 16 0 0 1 -16 16 h-190 a16 16 0 0 1 -16 -16 z" fill="{front}" opacity="0.97"/>')
    gl = ic.grad("#fff", "#fff", stops=[(0, "#ffffff", 0.75), (0.45, "#ffffff", 0.12), (1, "#ffffff", 0)])
    ic.add(f'<path d="M28 100 a12 12 0 0 1 12 -12 h176 a12 12 0 0 1 12 12 v44 h-200 z" fill="{gl}"/>')
    ic.add('<path d="M25.5 98 a12.5 12.5 0 0 1 12.5 -12.5 h180" fill="none" stroke="#fff" stroke-opacity="0.8" stroke-width="3"/>')
    if band:
        ic.add(f'<rect x="24" y="182" width="208" height="16" fill="{ic.grad(band[0], band[1], 0, 0, 1, 0)}"/>')
    if glyph:
        ic.add(f'<g transform="translate(128 152)" fill="#b86e00" fill-opacity="0.55" stroke="none">{glyph}</g>')
    return ic.svg()


G_DOC = '<path d="M-20 -30 h26 l14 14 v46 h-40 z"/><path d="M6 -30 v14 h14" fill="#ffe9a8"/><rect x="-12" y="-4" width="24" height="5" fill="#ffe9a8"/><rect x="-12" y="8" width="24" height="5" fill="#ffe9a8"/>'
G_DL = '<path d="M-8 -32 h16 v28 h16 l-24 26 l-24 -26 h16 z"/><rect x="-28" y="26" width="56" height="8" rx="4"/>'
G_PIC = '<rect x="-32" y="-26" width="64" height="52" rx="8"/><path d="M-26 20 l18 -22 l12 14 l8 -9 l16 17 z" fill="#ffe9a8"/><circle cx="14" cy="-10" r="7" fill="#ffe9a8"/>'
G_MUS = '<path d="M-4 -32 l28 -6 v44 a11 9 0 1 1 -8 -9 v-24 l-12 3 v34 a11 9 0 1 1 -8 -9 z"/>'
G_VID = '<rect x="-34" y="-24" width="68" height="48" rx="10"/><path d="M-8 -12 l22 12 l-22 12 z" fill="#ffe9a8"/>'
G_DESK = '<rect x="-34" y="-30" width="68" height="44" rx="6"/><rect x="-6" y="14" width="12" height="10"/><rect x="-20" y="24" width="40" height="6" rx="3"/>'
G_HOME = '<path d="M0 -34 l36 30 h-10 v32 h-18 v-20 h-16 v20 h-18 v-32 h-10 z"/>'
G_TPL = '<rect x="-26" y="-30" width="52" height="60" rx="6" fill="none" stroke="#b86e00" stroke-width="7" stroke-dasharray="10 7"/>'
G_PUB = '<circle cx="-14" cy="-12" r="11"/><circle cx="16" cy="-12" r="11"/><path d="M-36 28 a22 20 0 0 1 44 0 z M-6 28 a22 20 0 0 1 44 0 z"/>'


# ---------------- apps ----------------
def files_app():
    return folder(band=("#2b88d8", "#5fb4ff"))


def settings():
    ic = Icon()
    import math
    teeth = []
    for k in range(8):
        a = math.radians(k * 45)
        cx, cy = 128 + 86 * math.cos(a), 128 + 86 * math.sin(a)
        teeth.append(f'<rect x="{cx-17}" y="{cy-17}" width="34" height="34" rx="9" transform="rotate({k*45} {cx} {cy})"/>')
    body = ic.grad("#9aa7b8", "#56637a", 0, 0, 0.7, 1)
    ic.add(f'<g fill="{body}">{"".join(teeth)}<circle cx="128" cy="128" r="82"/></g>')
    ic.add(f'<circle cx="128" cy="128" r="82" fill="{ic.grad("#fff","#fff",stops=[(0,"#ffffff",0.55),(0.5,"#ffffff",0.05),(1,"#ffffff",0)])}"/>')
    ic.add(f'<circle cx="128" cy="128" r="40" fill="{ic.grad("#1f6fd1", "#59b6ff", 0, 1, 1, 0)}"/>')
    ic.add('<circle cx="128" cy="128" r="40" fill="none" stroke="#fff" stroke-opacity="0.75" stroke-width="4"/>')
    ic.add('<ellipse cx="118" cy="112" rx="18" ry="10" fill="#fff" opacity="0.45"/>')
    return ic.svg()


def terminal():
    ic = Icon()
    tile(ic, "#3a3f4b", "#16181d", 24, 40, 208, 176, 30)
    ic.add('<rect x="24" y="40" width="208" height="34" rx="30" fill="#ffffff" opacity="0.10"/>')
    ic.add('<path d="M60 108 l36 26 l-36 26" fill="none" stroke="#7fd3ff" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>')
    ic.add('<rect x="108" y="152" width="64" height="14" rx="7" fill="#e8f2ff"/>')
    return ic.svg()


def notepad():
    ic = Icon()
    ic.add(f'<rect x="46" y="26" width="164" height="206" rx="22" fill="{ic.grad("#ffffff", "#dde7f3")}"/>')
    ic.add(f'<rect x="46" y="26" width="164" height="46" rx="22" fill="{ic.grad("#3aa0ff", "#0b63c9")}"/>')
    ic.add('<rect x="46" y="54" width="164" height="18" fill="#0b63c9" opacity="0.9"/>')
    for y in (104, 136, 168, 200):
        ic.add(f'<rect x="72" y="{y}" width="{112 if y < 200 else 70}" height="10" rx="5" fill="#9bb3cf"/>')
    ic.add('<rect x="48" y="28" width="160" height="202" rx="20" fill="none" stroke="#fff" stroke-opacity="0.6" stroke-width="3"/>')
    ic.add(f'<path d="M150 214 l56 -76 l20 14 l-56 76 l-26 10 z" fill="{ic.grad("#ffcf4d", "#f08a00")}"/><path d="M144 238 l6 -24 l20 14 z" fill="#3b3b3b"/>')
    return ic.svg()


def calculator():
    ic = Icon()
    tile(ic, "#5b6576", "#2b313c", 44, 24, 168, 208, 30)
    ic.add(f'<rect x="64" y="44" width="128" height="44" rx="10" fill="{ic.grad("#d9f1ff", "#9fd2f5")}"/>')
    cols = ["#e6ebf2", "#e6ebf2", "#ffffff"]
    for r in range(3):
        for c in range(3):
            fill = "#3d9bff" if (r, c) == (2, 2) else ("#f4f7fb" if c < 2 else "#c9d4e3")
            ic.add(f'<rect x="{64+c*45}" y="{102+r*40}" width="36" height="30" rx="8" fill="{fill}"/>')
    return ic.svg()


def taskmgr():
    ic = Icon()
    tile(ic, "#e9f2ff", "#bcd3f0")
    ic.add('<path d="M52 170 L92 150 L118 168 L150 104 L176 132 L204 84" fill="none" stroke="#0b63c9" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>')
    ic.add(f'<path d="M52 170 L92 150 L118 168 L150 104 L176 132 L204 84 V204 H52 Z" fill="{ic.grad("#3aa0ff", "#3aa0ff", stops=[(0,"#3aa0ff",0.45),(1,"#3aa0ff",0.02)])}"/>')
    return ic.svg()


def store():
    ic = Icon()
    ic.add('<path d="M96 76 v-12 a32 32 0 0 1 64 0 v12" fill="none" stroke="#2f3a4a" stroke-width="12" stroke-linecap="round"/>')
    ic.add(f'<path d="M44 76 h168 l-10 132 a22 22 0 0 1 -22 20 h-104 a22 22 0 0 1 -22 -20 z" fill="{ic.grad("#4fb0ff", "#1060d0", 0, 0, 0.5, 1)}"/>')
    ic.add(f'<path d="M48 80 h160 l-3 40 h-154 z" fill="{ic.grad("#fff","#fff",stops=[(0,"#ffffff",0.55),(1,"#ffffff",0)])}"/>')
    ic.add('<path d="M128 116 l11 24 l26 3 l-19 18 l5 26 l-23 -13 l-23 13 l5 -26 l-19 -18 l26 -3 z" fill="#fff" stroke="#fff" stroke-width="6" stroke-linejoin="round"/>')
    return ic.svg()


def photos():
    ic = Icon()
    tile(ic, "#5fc6ff", "#1a73d9")
    ic.add(f'<path d="M28 172 l58 -56 l44 40 l28 -24 l70 58 v12 a44 44 0 0 1 -44 26 h-112 a44 44 0 0 1 -44 -44 z" fill="{ic.grad("#7ee0a6", "#1d9a64")}"/>')
    ic.add(f'<circle cx="176" cy="82" r="22" fill="{ic.rad("#fff7c2", "#ffc531")}"/>')
    gloss(ic, 28, 28, 200, 200, 44, 0.35)
    return ic.svg()


def media():
    ic = Icon()
    ic.add(f'<circle cx="128" cy="128" r="102" fill="{ic.grad("#ff9a3c", "#e8461b", 0, 0, 0.6, 1)}"/>')
    ic.add(f'<circle cx="128" cy="128" r="102" fill="{ic.grad("#fff","#fff",stops=[(0,"#ffffff",0.55),(0.5,"#ffffff",0.05),(1,"#ffffff",0)])}"/>')
    ic.add('<circle cx="128" cy="128" r="100" fill="none" stroke="#fff" stroke-opacity="0.5" stroke-width="3"/>')
    ic.add('<path d="M104 84 l64 44 l-64 44 z" fill="#fff" stroke="#fff" stroke-width="10" stroke-linejoin="round"/>')
    return ic.svg()


def mail():
    ic = Icon()
    ic.add(f'<rect x="24" y="56" width="208" height="148" rx="24" fill="{ic.grad("#5bb8ff", "#0f5fc6")}"/>')
    ic.add(f'<path d="M30 70 l98 72 l98 -72" fill="none" stroke="{ic.grad("#ffffff", "#d7ecff")}" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"/>')
    gloss(ic, 24, 56, 208, 148, 24, 0.45); rim(ic, 24, 56, 208, 148, 24)
    return ic.svg()


def clean():
    ic = Icon()
    tile(ic, "#8fe3c5", "#1a9f86")
    ic.add('<path d="M150 46 l-44 92" stroke="#6b4a2b" stroke-width="14" stroke-linecap="round"/>')
    ic.add(f'<path d="M80 126 l58 26 l-18 56 c-26 -2 -56 -16 -76 -36 z" fill="{ic.grad("#ffd36b", "#f29a0c")}"/>')
    for x, y, r in ((178, 152, 14), (196, 110, 9), (160, 196, 8)):
        ic.add(f'<path d="M{x} {y-r} q3 {r-3} {r} {r} q{-r+3} 3 {-r} {r} q-3 {-r+3} {-r} {-r} q{r-3} -3 {r} {-r} z" fill="#fff"/>')
    return ic.svg()


def install():
    ic = Icon()
    tile(ic, "#4fb0ff", "#0b54b8")
    ic.add('<rect x="58" y="160" width="140" height="40" rx="12" fill="#e9f4ff" opacity="0.95"/><circle cx="174" cy="180" r="7" fill="#20c070"/>')
    ic.add('<path d="M116 52 h24 v58 h26 l-38 40 l-38 -40 h26 z" fill="#fff"/>')
    return ic.svg()


def trash(full=False):
    ic = Icon()
    if full:
        ic.add(f'<path d="M82 72 l18 -34 l36 16 l-14 30 z" fill="{ic.grad("#ffffff", "#c7d6ea")}"/>')
        ic.add('<path d="M126 70 l40 -30 l22 26 l-30 18 z" fill="#8fd0ff"/><path d="M104 64 l24 -22 l20 12 z" fill="#ffd36b"/>')
    ic.add(f'<path d="M52 76 h152 l-14 136 a20 20 0 0 1 -20 18 h-84 a20 20 0 0 1 -20 -18 z" fill="{ic.grad("#cfe6ff", "#7fb3e6", 0, 0, 0.4, 1)}" opacity="0.92"/>')
    for x in (98, 128, 158):
        ic.add(f'<rect x="{x-5}" y="100" width="10" height="104" rx="5" fill="#ffffff" opacity="0.55"/>')
    ic.add(f'<rect x="40" y="62" width="176" height="24" rx="12" fill="{ic.grad("#e9f3ff", "#9cc2ea")}"/>')
    ic.add('<path d="M58 90 h140 l-2 30 h-136 z" fill="#fff" opacity="0.35"/>')
    ic.add('<rect x="42" y="64" width="172" height="20" rx="10" fill="none" stroke="#fff" stroke-opacity="0.8" stroke-width="3"/>')
    return ic.svg()


def computer():
    ic = Icon()
    ic.add(f'<rect x="20" y="36" width="216" height="146" rx="18" fill="{ic.grad("#3b4352", "#1d222b")}"/>')
    ic.add(f'<rect x="30" y="46" width="196" height="124" rx="10" fill="{ic.grad("#63c1ff", "#1a5fd0", 0, 0, 1, 1)}"/>')
    ic.add(f'<path d="M30 140 c50 -30 110 -50 196 -60 v80 a10 10 0 0 1 -10 10 h-176 a10 10 0 0 1 -10 -10 z" fill="#ffffff" opacity="0.18"/>')
    gloss(ic, 30, 46, 196, 124, 10, 0.4)
    ic.add(f'<path d="M106 182 h44 l8 28 h-60 z" fill="{ic.grad("#aab4c3", "#6c7788")}"/><rect x="74" y="206" width="108" height="14" rx="7" fill="#7d889a"/>')
    return ic.svg()


def drive(kind="hdd"):
    ic = Icon()
    ic.add(f'<rect x="24" y="92" width="208" height="88" rx="18" fill="{ic.grad("#dfe5ee", "#9aa6b8")}"/>')
    gloss(ic, 24, 92, 208, 88, 18, 0.7); rim(ic, 24, 92, 208, 88, 18)
    ic.add('<rect x="44" y="150" width="120" height="8" rx="4" fill="#7d889a" opacity="0.6"/>')
    ic.add(f'<circle cx="196" cy="154" r="8" fill="{"#20c070" if kind != "usb" else "#3aa0ff"}"/>')
    if kind == "system":   # system badge: small blue glass ring (no OS logo)
        ic.add(f'<circle cx="64" cy="126" r="16" fill="{ic.grad("#63c1ff", "#1a5fd0")}"/><circle cx="64" cy="126" r="6" fill="#fff"/>')
    if kind == "usb":
        ic.add(f'<rect x="88" y="52" width="80" height="44" rx="6" fill="{ic.grad("#c9d2de", "#8d99ab")}"/>'
               '<rect x="104" y="64" width="14" height="10" fill="#4b5566"/><rect x="138" y="64" width="14" height="10" fill="#4b5566"/>')
    if kind == "optical":
        ic.svg  # same body, disc on top
        ic.add(f'<circle cx="128" cy="84" r="58" fill="{ic.grad("#f4f7ff", "#b8c4e8", 0, 0, 1, 1)}"/><circle cx="128" cy="84" r="58" fill="{ic.grad("#ffb3f0","#8fd0ff",stops=[(0,"#ffb3f0",0.35),(0.5,"#fff7a8",0.25),(1,"#8fd0ff",0.35)])}"/><circle cx="128" cy="84" r="12" fill="#6c7788"/>')
    if kind == "network":
        ic.add('<path d="M128 92 v-30 M80 62 h96 M80 62 v-10 M176 62 v-10" stroke="#4b5566" stroke-width="8" fill="none" stroke-linecap="round"/>'
               f'<rect x="56" y="26" width="48" height="30" rx="6" fill="{ic.grad("#63c1ff","#1a5fd0")}"/><rect x="152" y="26" width="48" height="30" rx="6" fill="{ic.grad("#63c1ff","#1a5fd0")}"/>')
    return ic.svg()


def exe():
    ic = Icon()
    ic.add(f'<rect x="28" y="40" width="200" height="176" rx="22" fill="{ic.grad("#f7f9fc", "#d3dceb")}"/>')
    ic.add(f'<rect x="28" y="40" width="200" height="36" rx="22" fill="{ic.grad("#8a5cff", "#5a2fd6")}"/><rect x="28" y="60" width="200" height="16" fill="#5a2fd6"/>')
    for i, c in enumerate(("#ff6b6b", "#ffc531", "#3ddc84")):
        ic.add(f'<circle cx="{52+i*20}" cy="58" r="6" fill="{c}"/>')
    ic.add('<path d="M92 112 l-26 24 l26 24 M164 112 l26 24 l-26 24 M140 102 l-24 68" fill="none" stroke="#5a2fd6" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>')
    rim(ic, 28, 40, 200, 176, 22, 0.8)
    return ic.svg()


def widgets():
    ic = Icon()
    tile(ic, "#6dd3ff", "#2a62e0")
    ic.add('<rect x="54" y="54" width="68" height="68" rx="14" fill="#fff" opacity="0.92"/><rect x="134" y="54" width="68" height="148" rx="14" fill="#fff" opacity="0.7"/><rect x="54" y="134" width="68" height="68" rx="14" fill="#fff" opacity="0.8"/>')
    return ic.svg()


def clipboard():
    ic = Icon()
    ic.add(f'<rect x="52" y="40" width="152" height="192" rx="22" fill="{ic.grad("#5bb8ff", "#0f5fc6")}"/>')
    ic.add('<rect x="72" y="70" width="112" height="140" rx="10" fill="#fff"/><rect x="96" y="28" width="64" height="32" rx="12" fill="#3b4352"/>')
    for y in (98, 124, 150, 176): ic.add(f'<rect x="88" y="{y}" width="{80 if y < 176 else 50}" height="9" rx="4.5" fill="#9bb3cf"/>')
    return ic.svg()


def emoji():
    ic = Icon()
    ic.add(f'<circle cx="128" cy="128" r="100" fill="{ic.rad("#fff1a6", "#f7b500", 0.38, 0.3, 0.85)}"/>')
    ic.add('<circle cx="94" cy="108" r="13" fill="#5b3a00"/><circle cx="162" cy="108" r="13" fill="#5b3a00"/><path d="M80 146 q48 50 96 0" fill="none" stroke="#5b3a00" stroke-width="13" stroke-linecap="round"/>')
    ic.add('<ellipse cx="104" cy="66" rx="40" ry="18" fill="#fff" opacity="0.5"/>')
    return ic.svg()


def focus():
    ic = Icon()
    tile(ic, "#b7a4ff", "#5a2fd6")
    ic.add('<circle cx="128" cy="128" r="62" fill="none" stroke="#fff" stroke-width="14"/><circle cx="128" cy="128" r="22" fill="#fff"/>')
    return ic.svg()


ICONS = {
    "places": {
        "folder": folder(), "inode-directory": None,
        "folder-documents": folder(G_DOC), "folder-download": folder(G_DL), "folder-downloads": None,
        "folder-pictures": folder(G_PIC), "folder-images": None, "folder-music": folder(G_MUS), "folder-videos": folder(G_VID),
        "user-desktop": folder(G_DESK), "folder-desktop": None, "user-home": folder(G_HOME), "folder-home": None,
        "folder-templates": folder(G_TPL), "folder-publicshare": folder(G_PUB),
        "user-trash": trash(False), "user-trash-full": trash(True), "trashcan_empty": None, "trashcan_full": None,
        "network-workgroup": drive("network"), "network-server": None,
    },
    "apps": {
        "org.xfce.thunar": files_app(), "thunar": None, "system-file-manager": None, "file-manager": None, "org.xfce.filemanager": None,
        "gnome-settings": settings(), "preferences-system": None, "org.xfce.settings.manager": None, "wonda-settings": None,
        "preferences-desktop": None, "xfce4-settings": None,
        "org.xfce.terminal": terminal(), "utilities-terminal": None, "terminal": None, "xfce-terminal": None, "wonda-terminal": None,
        "org.xfce.mousepad": notepad(), "accessories-text-editor": None, "mousepad": None, "text-editor": None,
        "galculator": calculator(), "accessories-calculator": None, "org.gnome.Calculator": None,
        "utilities-system-monitor": taskmgr(), "wonda-taskmgr": None, "org.xfce.taskmanager": None,
        "wonda-store": store(), "system-software-install": None, "software-store": None, "gnome-software": None,
        "org.xfce.ristretto": photos(), "ristretto": None, "image-viewer": None, "multimedia-photo-viewer": None, "eog": None,
        "multimedia-video-player": media(), "org.xfce.parole": None, "parole": None, "multimedia-audio-player": None, "totem": None,
        "mail-client": mail(), "internet-mail": None, "evolution": None, "thunderbird": None,
        "wonda-clean": clean(), "bleachbit": None,
        "wonda-install": install(), "calamares": None, "system-installer": None,
        "computer": computer(), "wonda-thispc": None,
        "wonda-widgets": widgets(), "wonda-clipboard": clipboard(), "xfce4-clipman-plugin": None, "edit-paste-app": None,
        "wonda-emoji": emoji(), "wonda-focus": focus(),
    },
    "devices": {
        "drive-harddisk": drive("hdd"), "drive-harddisk-system": drive("system"), "drive-removable-media": drive("usb"),
        "drive-removable-media-usb": None, "media-removable": None, "drive-optical": drive("optical"), "media-optical": None,
        "computer": computer(), "drive-harddisk-root": None, "drive-multidisk": None, "drive-harddisk-usb": None,
    },
    "mimetypes": {
        "application-x-ms-dos-executable": exe(), "application-x-msdownload": None, "application-x-msi": None,
        "application-x-executable": None, "application-vnd.microsoft.portable-executable": None, "application-x-ms-shortcut": None,
        "inode-directory": folder(),
    },
}


# ---------------- web-app launchers (generic glass art: NO Microsoft logos or letters)
def web_doc():          # blue document with text lines
    ic = Icon()
    ic.add(f'<path d="M64 24 h88 l48 48 v138 a22 22 0 0 1 -22 22 h-114 a22 22 0 0 1 -22 -22 v-164 a22 22 0 0 1 22 -22 z" fill="{ic.grad("#5aa9ff", "#1356c8", 0, 0, 0.5, 1)}"/>')
    ic.add('<path d="M152 24 v34 a14 14 0 0 0 14 14 h34 z" fill="#bfe0ff"/>')
    for y in (104, 134, 164, 194): ic.add(f'<rect x="72" y="{y}" width="{112 if y < 194 else 70}" height="12" rx="6" fill="#fff" opacity="0.9"/>')
    gloss(ic, 42, 24, 160, 208, 22, 0.35)
    return ic.svg()


def web_grid():         # green spreadsheet grid
    ic = Icon(); tile(ic, "#5fd38d", "#13854a")
    for r in range(3):
        for c in range(3):
            ic.add(f'<rect x="{58 + c * 50}" y="{62 + r * 46}" width="40" height="36" rx="6" fill="#fff" opacity="{0.95 if r == 0 or c == 0 else 0.7}"/>')
    return ic.svg()


def web_slides():       # orange slides with a pie chart
    ic = Icon()
    ic.add(f'<rect x="58" y="40" width="170" height="124" rx="18" fill="#ffd2b0" opacity="0.8"/>')
    ic.add(f'<rect x="28" y="70" width="180" height="136" rx="20" fill="{ic.grad("#ffa15c", "#d9480f", 0, 0, 0.5, 1)}"/>')
    ic.add('<path d="M100 104 a36 36 0 1 0 36 36 h-36 z" fill="#fff"/><path d="M110 94 a36 36 0 0 1 36 36 h-36 z" fill="#ffe3cc"/>')
    gloss(ic, 28, 70, 180, 136, 20, 0.35)
    return ic.svg()


def web_mail():
    ic = Icon(); tile(ic, "#4cc3ff", "#0f62c9")
    ic.add('<rect x="58" y="82" width="140" height="96" rx="12" fill="#fff"/><path d="M62 88 l66 50 l66 -50" fill="none" stroke="#2f7fe0" stroke-width="10" stroke-linejoin="round"/>')
    return ic.svg()


def web_cloud():
    ic = Icon()
    ic.add(f'<path d="M76 196 a52 52 0 0 1 -6 -104 a66 66 0 0 1 124 18 a44 44 0 0 1 -4 86 z" fill="{ic.grad("#7cc8ff", "#1f6fdc", 0, 0, 0.4, 1)}"/>')
    ic.add('<path d="M84 120 a50 50 0 0 1 98 -6" fill="none" stroke="#fff" stroke-opacity="0.6" stroke-width="8" stroke-linecap="round"/>')
    return ic.svg()


def web_chat():
    ic = Icon()
    ic.add(f'<path d="M92 40 h120 a20 20 0 0 1 20 20 v72 a20 20 0 0 1 -20 20 h-14 l-22 24 v-24 h-84 a20 20 0 0 1 -20 -20 v-72 a20 20 0 0 1 20 -20 z" fill="#b9a6ff" opacity="0.9"/>')
    ic.add(f'<path d="M44 84 h120 a20 20 0 0 1 20 20 v68 a20 20 0 0 1 -20 20 h-78 l-26 26 v-26 h-16 a20 20 0 0 1 -20 -20 v-68 a20 20 0 0 1 20 -20 z" fill="{ic.grad("#8a6cff", "#4b2fc9", 0, 0, 0.5, 1)}"/>')
    for x in (78, 104, 130): ic.add(f'<circle cx="{x}" cy="138" r="9" fill="#fff"/>')
    return ic.svg()


def web_notebook():
    ic = Icon()
    ic.add(f'<rect x="52" y="26" width="160" height="206" rx="20" fill="{ic.grad("#c07bff", "#6a1fb8", 0, 0, 0.5, 1)}"/>')
    for y in (58, 98, 138, 178): ic.add(f'<rect x="36" y="{y}" width="34" height="14" rx="7" fill="#e9dbff"/>')
    ic.add('<rect x="96" y="70" width="90" height="10" rx="5" fill="#fff" opacity="0.85"/><rect x="96" y="96" width="70" height="10" rx="5" fill="#fff" opacity="0.6"/>')
    gloss(ic, 52, 26, 160, 206, 20, 0.35)
    return ic.svg()


def web_check():
    ic = Icon()
    ic.add(f'<circle cx="128" cy="128" r="100" fill="{ic.grad("#5ab8ff", "#1450c8", 0, 0, 0.5, 1)}"/>')
    ic.add('<path d="M78 132 l34 34 l70 -76" fill="none" stroke="#fff" stroke-width="20" stroke-linecap="round" stroke-linejoin="round"/>')
    ic.add(f'<circle cx="128" cy="128" r="100" fill="{ic.grad("#fff","#fff",stops=[(0,"#ffffff",0.45),(0.5,"#ffffff",0.03),(1,"#ffffff",0)])}"/>')
    return ic.svg()


def web_sparkle():
    ic = Icon()
    g = ic.grad("#4fd1ff", "#a855f7", 0, 0, 1, 1)
    ic.add(f'<path d="M128 22 C138 92 164 118 234 128 C164 138 138 164 128 234 C118 164 92 138 22 128 C92 118 118 92 128 22 Z" fill="{g}"/>')
    ic.add(f'<path d="M196 30 C199 50 206 57 226 60 C206 63 199 70 196 90 C193 70 186 63 166 60 C186 57 193 50 196 30 Z" fill="{ic.grad("#ffd36b","#ff7ab6")}"/>')
    ic.add('<path d="M128 46 C134 96 150 112 200 120" fill="none" stroke="#fff" stroke-opacity="0.55" stroke-width="6" stroke-linecap="round"/>')
    return ic.svg()


def web_folder():       # Start folder tile for the web apps: frosted tile with four mini tiles
    ic = Icon(); tile(ic, "#eef3fb", "#c9d6ea")
    # a fan of three mini "app cards" (blue, green, orange); deliberately not a 2x2 grid
    for ang, c in ((-16, "#e8641b"), (0, "#1d9a5b"), (16, "#2f7fe0")):
        ic.add(f'<g transform="rotate({ang} 128 196)"><rect x="92" y="70" width="72" height="96" rx="14" fill="{c}"/>'
               f'<rect x="104" y="96" width="48" height="8" rx="4" fill="#fff" opacity="0.8"/><rect x="104" y="114" width="36" height="8" rx="4" fill="#fff" opacity="0.6"/></g>')
    return ic.svg()


ICONS["apps"].update({"wonda-web-docs": web_doc(), "wonda-web-sheets": web_grid(), "wonda-web-slides": web_slides(),
                      "wonda-web-mail": web_mail(), "wonda-web-cloud": web_cloud(), "wonda-web-chat": web_chat(),
                      "wonda-web-notes": web_notebook(), "wonda-web-todo": web_check(), "wonda-web-assistant": web_sparkle(),
                      "wonda-msapps": web_folder()})


def main():
    base = os.path.join(OUT, "Wonda-Glass")
    dirs = []
    for ctx, items in ICONS.items():
        d = os.path.join(base, "scalable", ctx); os.makedirs(d, exist_ok=True); dirs.append(f"scalable/{ctx}")
        last = None
        for name, svg in items.items():
            p = os.path.join(d, name + ".svg")
            if os.path.lexists(p): os.remove(p)
            if svg is None:
                os.symlink(last + ".svg", p)
            else:
                open(p, "w").write(svg); last = name
    ctxname = {"apps": "Applications", "places": "Places", "devices": "Devices", "mimetypes": "MimeTypes"}
    def index(name, inherits):
        s = f"[Icon Theme]\nName={name}\nComment=WondaOS glass icons (original art) over Fluent\nInherits={inherits}\nDirectories={','.join(dirs)}\n\n"
        for d in dirs:
            s += f"[{d}]\nSize=256\nMinSize=8\nMaxSize=512\nType=Scalable\nContext={ctxname[d.split('/')[1]]}\n\n"
        return s
    open(os.path.join(base, "index.theme"), "w").write(index("Wonda-Glass", "Fluent,Papirus,hicolor"))
    dk = os.path.join(OUT, "Wonda-Glass-Dark"); os.makedirs(dk, exist_ok=True)
    if os.path.lexists(os.path.join(dk, "scalable")): os.remove(os.path.join(dk, "scalable"))
    os.symlink("../Wonda-Glass/scalable", os.path.join(dk, "scalable"))
    open(os.path.join(dk, "index.theme"), "w").write(index("Wonda-Glass-Dark", "Fluent-dark,Fluent,Papirus-Dark,Papirus,hicolor"))
    n = sum(1 for c in ICONS.values() for v in c.values() if v)
    print("icons drawn:", n, "->", OUT)


main()
