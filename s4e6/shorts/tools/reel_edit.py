#!/usr/bin/env python3
"""S4E6 Reel 1 re-edit in the stacked split-screen style (no HyperFrames): PIL draws every frame, ffmpeg encodes.

    python3 -I reel_edit.py panels            # cut + crop the two faces from the episode, stacked (REEL_WORK/panels.mp4)
    python3 -I reel_edit.py still 5.2 14.5 .. # write PNG stills of the finished frames at those times
    python3 -I reel_edit.py video             # compose every frame -> REEL_WORK/video.mp4
    python3 -I reel_edit.py audio             # voice + ElevenLabs music (ducked) + sfx -> REEL_WORK/mix.wav, loudnorm -14 LUFS
    python3 -I reel_edit.py mux OUT.mp4       # put them together
    python3 -I reel_edit.py all OUT.mp4

Layout (1080x1920, Shorts/Reels safe zone x 64-950, y 250-1520): host panel on top, guest panel below, each
1080x636, black word pills, and full-frame / half-frame "cutaway" cards. Felicia's tile freezes for the whole third
take (30.09 s to the end), so that stretch is covered by cards (the host stays live on the half cards).
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHORTS = os.path.dirname(HERE)
S1 = os.path.join(SHORTS, "short1")
EPISODE = os.environ.get("EPISODE", os.path.join(os.path.dirname(SHORTS), ".cache", "episode.mp4"))
WORK = os.environ.get("REEL_WORK", "/tmp/reel1")
MUSIC = os.environ.get("REEL_MUSIC", os.path.join(WORK, "music_a.mp3"))   # ElevenLabs Music v2.5 (via Higgsfield), 45 s instrumental
FONTS = os.path.join(HERE, "fonts")
os.makedirs(WORK, exist_ok=True)

W, H, FPS = 1080, 1920, 30
PANEL_W, PANEL_H, PANEL_Y = 1080, 636, 250          # two panels: y 250-886 (host) and 886-1522 (guest)
TAIL = 0.9                                           # held end card after the last word
TAKES = json.load(open(os.path.join(S1, "takes.json")))
VOICE_DUR = TAKES["dur"]
DUR = VOICE_DUR + TAIL
WORDS = json.load(open(os.path.join(S1, "words.json")))
# crops from the 1280x720 Zoom frame (host tile origin 26,191; guest tile 653,191); 287 px tall stops above the name label
HOST_CROP = (93, 191, 487, 287)
GUEST_CROP = (709, 191, 487, 287)

CREAM, PLUM, DEEP, MAGENTA = (246, 243, 233), (91, 19, 78), (40, 8, 36), (185, 55, 141)
ROSE, GOLD, INK, WHITE = (222, 99, 132), (226, 168, 58), (22, 12, 24), (255, 255, 255)


# ----------------------------------------------------------------------------------------------- text and sprites
_fonts = {}


def F(kind, size, weight=800):
    key = (kind, size, weight)
    if key not in _fonts:
        fn = {"m": "Montserrat-var.ttf", "p": "PlayfairDisplay-var.ttf", "pi": "PlayfairDisplay-Italic-var.ttf"}[kind]
        f = ImageFont.truetype(os.path.join(FONTS, fn), size)
        f.set_variation_by_axes([weight])
        _fonts[key] = f
    return _fonts[key]


def T(text, kind, size, fill, weight=800, spacing=0):
    """tight RGBA sprite of a line of text"""
    f = F(kind, size, weight)
    if spacing:
        wd = sum(f.getlength(c) + spacing for c in text) - spacing
        l, t, r, b = f.getbbox(text)
        im = Image.new("RGBA", (int(wd) + 8, b - t + 8), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        x = 4
        for c in text:
            d.text((x, 4 - t), c, font=f, fill=fill)
            x += f.getlength(c) + spacing
        return im
    l, t, r, b = f.getbbox(text)
    im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), text, font=f, fill=fill)
    return im


def TF(text, kind, size, fill, max_w, weight=800):
    """the same, shrunk until it fits max_w"""
    while True:
        im = T(text, kind, size, fill, weight)
        if im.width <= max_w or size <= 24:
            return im
        size -= 4


def put(cv, spr, cx, cy, s=1.0, a=1.0, sy=None):
    """paste a sprite centred on (cx, cy) with optional scale / vertical scale / opacity"""
    if s != 1.0 or sy is not None:
        w, h = spr.size
        spr = spr.resize((max(1, int(w * s)), max(1, int(h * (s if sy is None else sy)))), Image.BICUBIC)
    if a < 1.0:
        al = spr.getchannel("A").point(lambda v: int(v * a))
        spr = spr.copy()
        spr.putalpha(al)
    cv.paste(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)), spr)


def clip01(x):
    return max(0.0, min(1.0, x))


def ease_out(u):
    return 1 - (1 - clip01(u)) ** 3


def back(u):
    u = clip01(u)
    c1 = 1.70158
    return 1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2


def pop(t, t0, d=0.22):
    """(scale, alpha) of an element that pops in at t0; None before"""
    if t < t0:
        return None
    u = (t - t0) / d
    return 0.55 + 0.45 * back(u), min(1.0, u * 4)


def popput(cv, spr, t, t0, cx, cy, s=1.0, d=0.22, rise=0):
    p = pop(t, t0, d)
    if p:
        put(cv, spr, cx, cy + (1 - ease_out((t - t0) / d)) * rise, s * p[0], p[1])


SS = 3


def new(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def fin(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def rr(d, box, r, fill=None, outline=None, width=0):
    d.rounded_rectangle([c * SS for c in box], radius=r * SS, fill=fill, outline=outline, width=width * SS)


def shadow(w, h, box, r, blur=18, off=(0, 14), alpha=70):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([box[0] + off[0], box[1] + off[1], box[2] + off[0], box[3] + off[1]], radius=r, fill=(0, 0, 0, alpha))
    return im.filter(ImageFilter.GaussianBlur(blur))


# ----------------------------------------------------------------------------------------------- icons (sprites)
def icon_calendar(n):
    w, h = 560, 600
    sh = shadow(w, h, (40, 30, 520, 540), 40)
    big = new(w, h)
    d = ImageDraw.Draw(big)
    mask = Image.new("L", big.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([c * SS for c in (40, 40, 520, 540)], radius=40 * SS, fill=255)
    body = Image.new("RGBA", big.size, (255, 255, 255, 255))
    ImageDraw.Draw(body).rectangle([0, 0, big.width, 190 * SS], fill=MAGENTA + (255,))
    body.putalpha(mask)
    big.alpha_composite(body)
    d = ImageDraw.Draw(big)
    for x in (170, 390):
        rr(d, (x - 20, 6, x + 20, 84), 20, fill=INK)
        d.ellipse([(x - 10) * SS, 52 * SS, (x + 10) * SS, 72 * SS], fill=(255, 255, 255, 255))
    d.text((280 * SS, 140 * SS), "YEAR", font=F("m", 62 * SS, 800), fill=WHITE, anchor="mm")
    d.text((280 * SS, 380 * SS), str(n), font=F("m", 300 * SS, 900), fill=INK, anchor="mm")
    im = fin(big)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(sh)
    out.alpha_composite(im)
    return out


def icon_triangle(size=330):
    big = new(size, size)
    d = ImageDraw.Draw(big)
    pts = [(size / 2, 28), (size - 18, size - 40), (18, size - 40)]
    pts = [(x * SS, y * SS) for x, y in pts]
    d.polygon(pts, fill=GOLD + (255,))
    d.line(pts + [pts[0]], fill=INK + (255,), width=26 * SS, joint="curve")
    d.text((size / 2 * SS, (size * 0.64) * SS), "!", font=F("m", int(size * 0.5) * SS, 900), fill=INK, anchor="mm")
    return fin(big)


def icon_walker(size=260, col=INK):
    big = new(size, size)
    d = ImageDraw.Draw(big)
    S = size * SS
    lw = int(S * 0.085)

    def L(*pts):
        pts = [(x * S, y * S) for x, y in pts]
        d.line(pts, fill=col + (255,), width=lw, joint="curve")
        for x, y in (pts[0], pts[-1]):
            d.ellipse([x - lw / 2, y - lw / 2, x + lw / 2, y + lw / 2], fill=col + (255,))
    d.ellipse([0.50 * S - 0.1 * S, 0.06 * S, 0.50 * S + 0.1 * S, 0.06 * S + 0.2 * S], fill=col + (255,))
    L((0.47, 0.30), (0.43, 0.60))
    L((0.46, 0.36), (0.60, 0.48), (0.72, 0.44))
    L((0.46, 0.36), (0.32, 0.47), (0.24, 0.58))
    L((0.43, 0.60), (0.60, 0.74), (0.56, 0.93))
    L((0.43, 0.60), (0.34, 0.78), (0.24, 0.92))
    return fin(big)


def icon_bubble(size=260, col=INK):
    big = new(size, size)
    d = ImageDraw.Draw(big)
    S = SS
    rr(d, (14, 26, size - 14, size * 0.72), 54, fill=col + (255,))
    d.polygon([(54 * S, size * 0.66 * S), (46 * S, size * 0.93 * S), (112 * S, size * 0.68 * S)], fill=col + (255,))
    for k in range(3):
        x = size * (0.30 + 0.20 * k)
        d.ellipse([(x - 15) * S, (size * 0.38 - 15) * S, (x + 15) * S, (size * 0.38 + 15) * S], fill=(255, 255, 255, 255))
    return fin(big)


def icon_pencil(size=260):
    big = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    S = SS
    L, Wd = 230, 52
    x0, y0 = (size - L) / 2, (size - Wd) / 2
    d.rectangle([(x0 + 28) * S, y0 * S, (x0 + L - 62) * S, (y0 + Wd) * S], fill=MAGENTA + (255,))
    d.rectangle([(x0 + 28) * S, (y0 + Wd * 0.36) * S, (x0 + L - 62) * S, (y0 + Wd * 0.50) * S], fill=ROSE + (255,))
    d.rounded_rectangle([x0 * S, y0 * S, (x0 + 40) * S, (y0 + Wd) * S], radius=12 * S, fill=(236, 190, 186, 255))
    d.rectangle([(x0 + 44) * S, y0 * S, (x0 + 52) * S, (y0 + Wd) * S], fill=(190, 190, 195, 255))
    d.polygon([((x0 + L - 62) * S, y0 * S), ((x0 + L - 62) * S, (y0 + Wd) * S), ((x0 + L) * S, (y0 + Wd / 2) * S)], fill=(240, 205, 160, 255))
    d.polygon([((x0 + L - 20) * S, (y0 + Wd * 0.30) * S), ((x0 + L - 20) * S, (y0 + Wd * 0.70) * S), ((x0 + L) * S, (y0 + Wd / 2) * S)], fill=INK + (255,))
    big = big.rotate(35, resample=Image.BICUBIC)
    return fin(big)


def icon_cross(size=330):
    big = new(size, size)
    d = ImageDraw.Draw(big)
    d.ellipse([10 * SS, 10 * SS, (size - 10) * SS, (size - 10) * SS], fill=MAGENTA + (255,))
    c = size / 2
    rr(d, (c - 24, c - 88, c + 24, c + 88), 12, fill=WHITE + (255,))
    rr(d, (c - 88, c - 24, c + 88, c + 24), 12, fill=WHITE + (255,))
    return fin(big)


def icon_bars(size=260, col=WHITE):
    big = new(size, size)
    d = ImageDraw.Draw(big)
    for k in range(4):
        x0 = 20 + k * 58
        hgt = 60 + k * 50
        rr(d, (x0, size - 20 - hgt, x0 + 40, size - 20), 12, fill=col + (255,))
    return fin(big)


def icon_sign(size=260):
    big = new(size, size)
    d = ImageDraw.Draw(big)
    S = SS
    c = size / 2
    r = size * 0.47
    pts = [(c * S, (c - r) * S), ((c + r) * S, c * S), (c * S, (c + r) * S), ((c - r) * S, c * S)]
    d.polygon(pts, fill=GOLD + (255,))
    d.line(pts + [pts[0]], fill=INK + (255,), width=18 * S, joint="curve")
    d.text((c * S, (c + 6) * S), "!", font=F("m", int(size * 0.5) * S, 900), fill=INK, anchor="mm")
    return fin(big)


def icon_eye(size=420, t=0.0):
    w, h = size, int(size * 0.7)
    big = new(w, h)
    d = ImageDraw.Draw(big)
    S = SS
    cx, cy, a, b = w / 2, h / 2, w * 0.46, h * 0.36
    xs = np.linspace(-1, 1, 60)
    up = [((cx + x * a) * S, (cy - b * (1 - x * x) ** 0.8) * S) for x in xs]
    dn = [((cx + x * a) * S, (cy + b * (1 - x * x) ** 0.8) * S) for x in xs[::-1]]
    d.polygon(up + dn, fill=WHITE + (255,))
    d.line(up + dn + [up[0]], fill=INK + (255,), width=12 * S, joint="curve")
    d.ellipse([(cx - 62) * S, (cy - 62) * S, (cx + 62) * S, (cy + 62) * S], fill=PLUM + (255,))
    d.ellipse([(cx - 24) * S, (cy - 24) * S, (cx + 24) * S, (cy + 24) * S], fill=INK + (255,))
    d.line([(cx - a * 0.95) * S, (cy + b * 1.15) * S, (cx + a * 0.95) * S, (cy - b * 1.15) * S], fill=GOLD + (255,), width=26 * S)
    return fin(big)


def icon_hourglass(f, size=(300, 470)):
    """f 0..1 = how much of the sand has run through"""
    w, h = size
    big = new(w, h)
    S = SS
    d = ImageDraw.Draw(big)
    cx = w / 2
    top, bot, neck = 52, h - 52, h / 2
    half = 112
    nk = 12
    gl = [(cx - half, top), (cx + half, top), (cx + nk, neck), (cx + half, bot), (cx - half, bot), (cx - nk, neck)]
    glass = Image.new("L", big.size, 0)
    ImageDraw.Draw(glass).polygon([(x * S, y * S) for x, y in gl], fill=255)
    d.polygon([(x * S, y * S) for x, y in gl], fill=(255, 255, 255, 90))
    sand = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sand)
    top_level = top + (neck - top) * (f * 0.92)
    sd.rectangle([0, top_level * S, w * S, (neck - 4) * S], fill=GOLD + (255,))
    bot_level = bot - (bot - neck) * (f * 0.92 + 0.04)
    sd.rectangle([0, bot_level * S, w * S, bot * S], fill=GOLD + (255,))
    if 0.02 < f < 0.98:
        sd.rectangle([(cx - 3) * S, neck * S, (cx + 3) * S, bot_level * S], fill=GOLD + (255,))
    sand.putalpha(ImageChops.multiply(sand.getchannel("A"), glass))
    big.alpha_composite(sand)
    d = ImageDraw.Draw(big)
    d.line([(x * S, y * S) for x, y in gl + [gl[0]]], fill=(255, 255, 255, 255), width=9 * S, joint="curve")
    for y in (top - 20, bot + 4):
        rr(d, (cx - half - 22, y, cx + half + 22, y + 34), 14, fill=(120, 70, 50, 255))
    return fin(big)


def ecg_sprite(width, t, col, lw=9, reveal=1.0):
    h = 190
    big = new(width, h)
    d = ImageDraw.Draw(big)
    S = SS
    kp = [(0, 0), (25, 0), (36, -12), (48, 0), (70, 0), (78, 10), (90, -86), (102, 46), (110, 0), (135, 0), (152, -20), (168, 0), (210, 0)]
    xs, ys = zip(*kp)
    n = int(width * reveal)
    pts = []
    for x in range(0, max(n, 2), 3):
        y = float(np.interp((x + t * 320) % 210, xs, ys))
        pts.append((x * S, (h / 2 + y) * S))
    if len(pts) > 1:
        d.line(pts, fill=col + (255,), width=lw * S, joint="curve")
        x, y = pts[-1]
        d.ellipse([x - lw * S, y - lw * S, x + lw * S, y + lw * S], fill=col + (255,))
    return fin(big)


# ----------------------------------------------------------------------------------------------- backgrounds
_bgs = {}


def paper(w, h, kind):
    key = (w, h, kind)
    if key in _bgs:
        return _bgs[key].copy()
    base = {"cream": CREAM, "dark": DEEP, "magenta": MAGENTA, "plum": PLUM}[kind]
    im = Image.new("RGB", (w, h), base)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    blob = {"cream": (120, 110, 120, 60), "dark": (185, 55, 141, 70), "magenta": (60, 5, 50, 70), "plum": (185, 55, 141, 60)}[kind]
    gd.ellipse([-w * 0.35, -h * 0.1, w * 0.45, h * 0.30], fill=blob)
    gd.ellipse([w * 0.62, h * 0.82, w * 1.35, h * 1.2], fill=blob)
    glow = glow.filter(ImageFilter.GaussianBlur(70))
    im.paste(glow, (0, 0), glow)
    arr = np.asarray(im).astype(np.float32)
    line = {"cream": (-14, -14, -14), "dark": (16, 16, 16), "magenta": (20, 20, 20), "plum": (14, 14, 14)}[kind]
    step = 60
    for x in range(0, w, step):
        arr[:, x:x + 1] += line
    for y in range(0, h, step):
        arr[y:y + 1, :] += line
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    _bgs[key] = out
    return out.copy()


def background():
    if "bg" in _bgs:
        return _bgs["bg"].copy()
    ys = np.linspace(0, 1, H)[:, None]
    top, bot = np.array(DEEP, np.float32), np.array(PLUM, np.float32)
    arr = (top[None, None, :] * (1 - ys[:, :, None]) + bot[None, None, :] * ys[:, :, None]) * np.ones((1, W, 1), np.float32)
    im = Image.fromarray(arr.astype(np.uint8))
    _bgs["bg"] = im
    return im.copy()


# ----------------------------------------------------------------------------------------------- the cards
def card_A(cv, t, t0):
    """cream: ONE MORE YEAR with a calendar that flips on each "year" """
    flips = [5.28, 5.92]
    n = 1 + sum(t >= f for f in flips)
    sy = 1.0
    for f in flips:
        if f <= t < f + 0.16:
            sy = abs(math.cos((t - f) / 0.16 * math.pi / 2 * 1.0)) * 0.9 + 0.1
    if t >= t0 + 0.10:
        pp = pop(t, t0 + 0.10, 0.3)
        put(cv, icon_calendar(n), 540, 600, pp[0], pp[1], sy=pp[0] * sy)
    words = [("ONE", 4.80), ("MORE", 5.04), ("YEAR.", 5.28)]
    sprs = [T(w, "m", 190, INK, 900) if k < 2 else T(w, "m", 230, MAGENTA, 900) for k, (w, _) in enumerate(words)]
    popput(cv, TF("ONE MORE", "m", 168, INK, 860, 900), t, 4.80, 540, 1090, d=0.26, rise=50)
    popput(cv, T("YEAR.", "m", 250, MAGENTA, 900), t, 5.28, 540, 1290, d=0.26, rise=50)
    popput(cv, T("right?", "pi", 150, PLUM, 700), t, 6.24, 540, 1470, d=0.3)


def card_B(cv, t, t0):
    """dark: 2 STRESS-INDUCED STROKES"""
    popput(cv, T("2", "m", 640, GOLD, 900), t, 13.76, 420, 640, d=0.3)
    p = pop(t, 14.96, 0.3)
    if p:
        wob = 1 + 0.06 * math.sin((t - 14.96) * 18) * math.exp(-(t - 14.96) * 3)
        put(cv, icon_triangle(), 790, 520, p[0] * wob, p[1])
    popput(cv, T("stress-induced", "pi", 128, CREAM, 700), t, 14.00, 540, 1010, d=0.3, rise=40)
    if t >= 14.96:
        u = ease_out((t - 14.96) / 0.25)
        bar = Image.new("RGBA", (int(800 * u) + 1, 190), MAGENTA + (255,))
        put(cv, bar, 540 - 400 + bar.width / 2, 1200)
    popput(cv, T("STROKES.", "m", 160, WHITE, 900), t, 14.96, 540, 1200, d=0.25)


def card_C(cv, t, t0):
    """cream: WALK. TALK. WRITE."""
    rows = [("WALK.", 27.32, icon_walker(280)), ("TALK.", 27.64, icon_bubble(280)), ("WRITE.", 27.96, icon_pencil(280))]
    for k, (txt, tt, ic) in enumerate(rows):
        y = 540 + k * 330
        popput(cv, ic, t, tt - 0.06, 190, y, s=0.85, d=0.26)
        p = pop(t, tt, 0.26)
        if p:
            spr = TF(txt, "m", 170, INK, 610, 900)
            put(cv, spr, 320 + spr.width / 2, y + (1 - ease_out((t - tt) / 0.26)) * 40, p[0], p[1])
    popput(cv, T("all over again.", "pi", 112, PLUM, 700), t, 29.40, 540, 1500, d=0.3, rise=30)
    if t < 27.24:
        popput(cv, T("had to learn to...", "pi", 96, PLUM, 700), t, t0 + 0.2, 540, 330, d=0.3)


def half_K1(cv, t, t0):
    """cream half panel: IN THE HOSPITAL"""
    w, h = PANEL_W, PANEL_H
    popput(cv, icon_cross(300), t, t0 + 0.05, 230, 270, d=0.3)
    popput(cv, T("IN THE", "pi", 84, PLUM, 700), t, 30.76, 700, 150, d=0.25, rise=20)
    sp = T("HOSPITAL", "m", 120, INK, 900)
    sp = TF("HOSPITAL", "m", 120, INK, 520, 900)
    popput(cv, sp, t, 31.24, 400 + 40 + sp.width / 2 + 120 - 120 + 0, 268, d=0.25, rise=20)
    popput(cv, T("EVERY YEAR.", "m", 66, MAGENTA, 900), t, 32.68, 700, 372, d=0.25, rise=20)
    u = clip01((t - t0) / 0.6)
    if u > 0:
        cv.paste(ecg_sprite(w, t, MAGENTA, 9, reveal=u), (0, h - 215), ecg_sprite(w, t, MAGENTA, 9, reveal=u))


def card_K2(cv, t, t0):
    """magenta: SIGNALS. SIGNS."""
    popput(cv, T("there were", "pi", 120, CREAM, 700), t, 33.56, 540, 520, d=0.3, rise=30)
    popput(cv, icon_bars(260), t, 33.80, 195, 820, s=0.85, d=0.28)
    p = pop(t, 33.96, 0.26)
    if p:
        sp = TF("SIGNALS.", "m", 150, WHITE, 630, 900)
        put(cv, sp, 320 + sp.width / 2, 820, p[0], p[1])
    if t >= 34.60:
        popput(cv, T("there were", "pi", 120, CREAM, 700), t, 34.60, 540, 1100, d=0.3, rise=30)
    popput(cv, icon_sign(260), t, 34.80, 195, 1400, s=0.85, d=0.28)
    p = pop(t, 34.92, 0.26)
    if p:
        sp = TF("SIGNS.", "m", 150, WHITE, 630, 900)
        put(cv, sp, 320 + sp.width / 2, 1400, p[0], p[1])


def half_K3(cv, t, t0):
    """plum half panel: SO BUSY BEING BUSY with a running hourglass"""
    f = clip01((t - 35.6) / (38.3 - 35.6))
    popput(cv, icon_hourglass(f), t, t0, 230, 318, d=0.3)
    popput(cv, T("SO", "pi", 92, CREAM, 700), t, 35.96, 520, 140, d=0.25)
    popput(cv, T("BUSY", "m", 150, WHITE, 900), t, 36.20, 640, 255, d=0.25, rise=24)
    popput(cv, T("being", "pi", 92, GOLD, 700), t, 36.92, 540, 395, d=0.25)
    popput(cv, T("BUSY.", "m", 150, WHITE, 900), t, 37.24, 660, 505, d=0.25, rise=24)


def card_K4(cv, t, t0):
    """dark: NOT NOTICING THEM. + sign-off"""
    popput(cv, icon_eye(480), t, t0 + 0.25, 540, 560, d=0.35)
    popput(cv, T("I wasn't", "pi", 120, CREAM, 700), t, 38.84, 540, 960, d=0.3, rise=30)
    popput(cv, T("NOTICING", "m", 150, WHITE, 900), t, 39.24, 540, 1120, d=0.25, rise=30)
    popput(cv, T("THEM.", "m", 200, GOLD, 900), t, 39.80, 540, 1320, d=0.3)
    if t >= 40.35:
        a = ease_out((t - 40.35) / 0.3)
        put(cv, T("HOPE CHAT LIVE  ·  SEASON 4 · EPISODE 6", "m", 30, CREAM, 800, spacing=4), 540, 1458, 1.0, a)


# id: (mode, background, t0, t1, draw fn, v0 for half cards)
CARDS = [
    ("A", "full", "cream", 4.60, 7.05, card_A),
    ("B", "full", "dark", 13.40, 16.10, card_B),
    ("C", "full", "cream", 26.85, 30.09, card_C),
    ("K1", "half", "cream", 30.09, 33.55, half_K1),
    ("K2", "full", "magenta", 33.30, 35.60, card_K2),
    ("K3", "half", "plum", 35.55, 38.60, half_K3),
    ("K4", "full", "dark", 38.30, DUR + 0.5, card_K4),
]
SLIDE = 0.23


def render_card(c, t):
    cid, mode, bgk, t0, t1, fn = c
    size = (W, H) if mode == "full" else (PANEL_W, PANEL_H)
    cv = paper(size[0], size[1], bgk)
    fn(cv, t, t0)
    return cv


# ----------------------------------------------------------------------------------------------- captions
def caption_groups():
    out, cur = [], []
    for w in WORDS:
        if cur:
            gap = w["start"] - cur[-1]["end"]
            chars = sum(len(x["text"]) + 1 for x in cur)
            if gap > 0.3 or len(cur) >= 3 or chars + len(w["text"]) > 22 or cur[-1]["text"][-1] in ",.?!":
                out.append(cur)
                cur = []
        cur.append(w)
    out.append(cur)
    res = []
    for k, g in enumerate(out):
        t0 = g[0]["start"]
        nxt = out[k + 1][0]["start"] if k + 1 < len(out) else VOICE_DUR
        t1 = min(nxt, g[-1]["end"] + 0.25) if nxt - g[-1]["end"] > 0.3 else nxt
        txt = " ".join(x["text"] for x in g).strip().rstrip(",.").lower() if False else " ".join(x["text"] for x in g)
        txt = txt.rstrip(",.")
        res.append((t0, t1, txt))
    return res


CAPS = caption_groups()
_pill = {}


def pill(txt):
    if txt not in _pill:
        sp = T(txt, "p", 54, WHITE, 700)
        w, h = sp.width + 56, 86
        big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
        ImageDraw.Draw(big).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=h * SS // 2, fill=(0, 0, 0, 235))
        im = big.resize((w, h), Image.LANCZOS)
        im.alpha_composite(sp, ((w - sp.width) // 2, (h - sp.height) // 2 - 2))
        _pill[txt] = im
    return _pill[txt]


# ----------------------------------------------------------------------------------------------- frame composition
def hook_block():
    a, b = T("SHE KEPT SAYING", "m", 50, WHITE, 900), T("“ONE MORE YEAR”...", "m", 62, GOLD, 900)
    w = max(a.width, b.width) + 70
    h = a.height + b.height + 34
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(big).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=26 * SS, fill=MAGENTA + (255,))
    im = big.resize((w, h), Image.LANCZOS)
    im.alpha_composite(a, ((w - a.width) // 2, 14))
    im.alpha_composite(b, ((w - b.width) // 2, 14 + a.height + 6))
    return im


_hook = None
_tag = None
_logo = None


def logo():
    global _logo
    if _logo is None:
        im = Image.open(os.path.join(S1, "assets", "logo.png")).convert("RGBA")
        _logo = im.resize((460, int(im.height * 460 / im.width)), Image.LANCZOS)
    return _logo


def underlying(t, panel, half):
    """split-screen (host top, guest bottom), or the guest half replaced by a card; pills, names, hook"""
    global _hook, _tag
    cv = background()
    cv.paste(Image.fromarray(panel), (0, PANEL_Y))
    put(cv, logo(), 540, 1700, 1.0, 0.9)
    if half:
        cv.paste(render_card(half, t), (0, PANEL_Y + PANEL_H))
    # name chips
    for name, y in (("CHERYL PULLINS · HOST", PANEL_Y + 18), ("FELICIA DAVIS", PANEL_Y + PANEL_H + 18)):
        if half and y > PANEL_Y + PANEL_H:
            continue
        sp = T(name, "m", 27, WHITE, 800, spacing=2)
        w, h = sp.width + 34, sp.height + 18
        chip = Image.new("RGBA", (w, h), PLUM + (225,))
        chip = Image.composite(chip, Image.new("RGBA", (w, h), (0, 0, 0, 0)), Image.new("L", (w, h), 255))
        chip.alpha_composite(sp, (17, 7))
        cv.paste(chip, (64, y), chip)
    # word pill at the foot of the host panel
    for t0, t1, txt in CAPS:
        if t0 <= t < t1:
            p = pop(t, t0, 0.12)
            put(cv, pill(txt), 540, PANEL_Y + PANEL_H - 70, 0.9 + 0.1 * back((t - t0) / 0.12), 1.0)
            break
    # top band: hook, then the show tag
    if t < 4.6:
        if _hook is None:
            _hook = hook_block()
        a = ease_out(t / 0.25) * (1 - clip01((t - 4.3) / 0.3))
        put(cv, _hook, 540, 150, 1.0, max(0.0, a))
    else:
        if _tag is None:
            _tag = T("HOPE CHAT LIVE  ·  S4 E6", "m", 30, CREAM, 800, spacing=5)
        put(cv, _tag, 540, 150, 1.0, 0.8)
    return cv


def frame(t, panel):
    half = next((c for c in CARDS if c[1] == "half" and c[3] <= t < c[4]), None)
    cv = underlying(t, panel, half)
    full = next((c for c in CARDS if c[1] == "full" and c[3] <= t < c[4]), None)
    if full:
        card = render_card(full, t)
        u = ease_out((t - full[3]) / SLIDE)
        cv.paste(card, (0, int((1 - u) * H)))
        if u < 1:                                      # a thin magenta edge rides the slide
            y = int((1 - u) * H)
            ImageDraw.Draw(cv).rectangle([0, y - 10, W, y], fill=MAGENTA)
    return cv


# ----------------------------------------------------------------------------------------------- pipeline
def run(cmd, **kw):
    r = subprocess.run(cmd, **kw)
    if r.returncode:
        raise SystemExit(f"failed: {' '.join(map(str, cmd))[:300]}")
    return r


def cmd_panels():
    ins, fc = [], []
    for k, tk in enumerate(TAKES["takes"]):
        ins += ["-ss", f"{tk['g0']:.3f}", "-t", f"{tk['g1'] - tk['g0']:.3f}", "-i", EPISODE]
        hx, hy, hw, hh = HOST_CROP
        gx, gy, gw, gh = GUEST_CROP
        fc.append(f"[{k}:v]split[a{k}][b{k}];"
                  f"[a{k}]crop={hw}:{hh}:{hx}:{hy},scale={PANEL_W}:{PANEL_H}:flags=lanczos,unsharp=5:5:0.45[h{k}];"
                  f"[b{k}]crop={gw}:{gh}:{gx}:{gy},scale={PANEL_W}:{PANEL_H}:flags=lanczos,unsharp=5:5:0.45[g{k}];"
                  f"[h{k}][g{k}]vstack,fps={FPS},setpts=PTS-STARTPTS[v{k}]")
    n = len(TAKES["takes"])
    fc.append("".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0[out]")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-an", "-c:v", "libx264", "-crf", "11",
         "-preset", "fast", "-pix_fmt", "yuv420p", os.path.join(WORK, "panels.mp4")])


def panel_at(t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{min(t, VOICE_DUR - 0.15):.3f}", "-i", os.path.join(WORK, "panels.mp4"), "-frames:v", "1",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(PANEL_H * 2, PANEL_W, 3)


def cmd_still(times):
    for t in times:
        out = os.path.join(WORK, f"still_{t:05.2f}.png")
        frame(t, panel_at(t)).save(out)
        print(out)


def cmd_video():
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", os.path.join(WORK, "panels.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                            os.path.join(WORK, "video.mp4")], stdin=subprocess.PIPE)
    fsz = PANEL_W * PANEL_H * 2 * 3
    n = int(round(DUR * FPS))
    last = None
    for i in range(n):
        buf = dec.stdout.read(fsz)
        if len(buf) == fsz:
            last = np.frombuffer(buf, np.uint8).reshape(PANEL_H * 2, PANEL_W, 3)
        elif last is None:
            raise SystemExit("no panel frames")
        t = i / FPS
        enc.stdin.write(np.asarray(frame(t, last), np.uint8).tobytes())
        if i % 120 == 0:
            print(f"{i}/{n}", flush=True)
    enc.stdin.close()
    enc.wait()
    dec.stdout.close()
    dec.terminate()
    print("video ok")


# ---- audio ---------------------------------------------------------------------------------------------------------
SR = 48000


def decode(path, ac=2):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", str(ac), "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ac)


def lufs(path, af=""):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", (af + "," if af else "") + "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    tail = r.stderr[r.stderr.rindex("Summary"):]
    return float(tail.split("I:")[1].split("LUFS")[0])


SFX_EVENTS = [
    (4.60, "swipe", 0.9), (4.80, "pop", 0.8), (5.04, "pop", 0.8), (5.28, "pop", 1.0), (5.28, "tick", 0.9), (5.92, "tick", 0.9), (6.24, "bloop", 0.7),
    (13.40, "swipe", 0.9), (13.76, "pop", 0.8), (14.00, "pop", 0.8), (14.96, "boom", 0.75),
    (26.85, "swipe", 0.9), (27.32, "bloop", 0.8), (27.64, "bloop", 0.8), (27.96, "bloop", 0.8), (29.40, "ding", 0.5),
    (30.09, "swipe_down", 0.8), (31.24, "pop", 0.8), (32.68, "pop", 0.6),
    (33.30, "swipe", 0.9), (33.96, "pop", 0.9), (34.92, "pop", 0.9),
    (35.55, "swipe_down", 0.8), (36.20, "pop", 0.8), (37.24, "pop", 0.9),
    (38.30, "swipe", 0.9), (39.80, "boom", 0.6), (40.40, "ding", 0.45),
]


def cmd_audio():
    sys.path.insert(0, HERE)
    import sfx_pro
    n = int(DUR * SR)
    voice = decode(os.path.join(S1, "assets", "voice.m4a"))
    voice = np.pad(voice, ((0, max(0, n - len(voice))), (0, 0)))[:n]
    sfx_wav = os.path.join(WORK, "sfx.wav")
    sfx_pro.write_wav(sfx_wav, sfx_pro.render(DUR, SFX_EVENTS, seed=7))
    sfx = decode(sfx_wav)
    sfx = np.pad(sfx, ((0, max(0, n - len(sfx))), (0, 0)))[:n]
    music = decode(MUSIC)
    music = np.pad(music, ((0, max(0, n - len(music))), (0, 0)))[:n]
    # music level: 18 LU under the voice (integrated), a few dB louder in the quiet intro of the track, faded out at the end
    wv = os.path.join(WORK, "voice.wav")
    wm = os.path.join(WORK, "music_cut.wav")
    for p, a in ((wv, voice), (wm, music)):
        run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", p], input=a.tobytes())
    lv, lm = lufs(wv), lufs(wm)
    gain = 10 ** ((lv - 18.0 - lm) / 20)
    tt = np.arange(n) / SR
    intro = 1 + 0.55 * (1 - np.clip((tt - 9.2) / 1.2, 0, 1))                  # +4.8 dB while the track is still sparse
    # duck under the voice (fast attack, slow release)
    env = np.abs(voice).max(1)
    k = int(SR * 0.02)
    env = np.convolve(env, np.ones(k) / k, "same")
    sm = np.zeros_like(env)
    a_att, a_rel = math.exp(-1 / (SR * 0.04)), math.exp(-1 / (SR * 0.45))
    acc = 0.0
    step = 48
    for i in range(0, n, step):
        x = env[i]
        acc = x + (acc - x) * (a_att if x > acc else a_rel)
        sm[i:i + step] = acc
    duck = 1 - 0.28 * np.clip(sm / 0.12, 0, 1)
    fade = np.clip((DUR - tt) / 1.6, 0, 1) ** 1.5
    bed = music * (gain * intro * duck * fade)[:, None]
    sfx_g = 10 ** (-9 / 20)
    mix = voice + bed + sfx * sfx_g
    print(f"voice {lv:.1f} LUFS, music {lm:.1f}, music gain {20 * math.log10(gain):+.1f} dB, peak {np.abs(mix).max():.2f}")
    raw = os.path.join(WORK, "mix_raw.wav")
    run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=mix.astype(np.float32).tobytes())
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", af, "-ar", "48000", os.path.join(WORK, "mix.wav")])
    print("audio ok", lufs(os.path.join(WORK, "mix.wav")), "LUFS")


def cmd_mux(out):
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(WORK, "video.mp4"), "-i", os.path.join(WORK, "mix.wav"), "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out])
    print("wrote", out)


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "all"
    if c == "panels":
        cmd_panels()
    elif c == "still":
        cmd_still([float(x) for x in sys.argv[2:]])
    elif c == "video":
        cmd_video()
    elif c == "audio":
        cmd_audio()
    elif c == "mux":
        cmd_mux(sys.argv[2])
    elif c == "all":
        cmd_panels()
        cmd_video()
        cmd_audio()
        cmd_mux(sys.argv[2])
