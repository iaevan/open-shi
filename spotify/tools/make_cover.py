"""Episode cover for Spotify: the season art with a second pill under "SEASON 4" that carries the episode name.

    python3 -I spotify/tools/make_cover.py "The Art of Healing" spotify/S4E1/S4E1_cover

Writes <out>_3000.jpg (Spotify's recommended 3000 x 3000) and <out>_1400.jpg (the minimum size).

The supplied art is 1254 x 1254, so the pill is drawn at that size (8x supersampled, so its edges are as clean as
the SEASON 4 pill next to it) and the whole picture is scaled up afterwards. Needs Pillow and numpy.
Font: Inter Bold (OFL), the closest installed match to the SEASON 4 lettering (same cap height and overall width).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "assets", "cover-source-s4.webp")
FONT = os.environ.get("COVER_FONT", "/usr/share/fonts/opentype/inter/Inter-Bold.otf")

# measured on the supplied art: the SEASON 4 pill
PILL1 = dict(x0=905, x1=1205, y0=57, y1=127)       # inclusive pixel box, fully rounded ends
PILL_RGB = (228, 3, 105)
TEXT_RGB = (255, 255, 255)
SS = 8                                              # supersampling for the new pill


def measure_title_top(im, x0, x1):
    """Top row of the dark plum title letters between x0 and x1 (so the pill never touches the headline)."""
    a = np.asarray(im.convert("RGB")).astype(int)[150:400, x0:x1]
    dark = (a[:, :, 0] < 140) & (a[:, :, 1] < 60) & (a[:, :, 2] < 110)
    ys = np.where(dark.any(1))[0]
    return 150 + int(ys.min())


def fit_text(text, max_w, cap_target):
    """Largest Inter Bold size (<= the size that gives cap_target px caps) whose text fits max_w px."""
    size = 60
    while size > 24:     # below this the caps are under ~17 px: too small to read on a phone-sized cover
        f = ImageFont.truetype(FONT, size * SS)
        box = f.getbbox("H")
        cap = (box[3] - box[1]) / SS
        if cap <= cap_target:
            w = f.getlength(text) / SS
            if w <= max_w:
                return f, cap, w
        size -= 1
    raise SystemExit("episode name too long for the pill: use a shorter name (e.g. leave off the subtitle)")


def make(text, out_prefix, gap=14, height=52):
    base = Image.open(SRC).convert("RGB")
    W, H = base.size
    text = text.upper()
    p1_h = PILL1["y1"] - PILL1["y0"] + 1
    scale = height / p1_h
    cap_target = 32 * scale
    right = PILL1["x1"]
    top = PILL1["y1"] + 1 + gap
    pad = round(42 * scale)
    max_w = 520 - 2 * pad
    f, cap, tw = fit_text(text, max_w, cap_target)
    width = round(tw + 2 * pad)
    left = right - width + 1
    # headline clearance
    title_top = measure_title_top(base, max(left, 700), right)
    clearance = title_top - (top + height)
    print(f"pill {width}x{height} at x {left}-{right}, y {top}-{top + height - 1}; "
          f"cap {cap:.1f}px; headline starts at y {title_top} (clearance {clearance}px)")
    assert clearance >= 8, "pill would crowd the headline"
    # draw supersampled on a transparent layer
    pw, ph = width * SS, height * SS
    layer = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=ph // 2, fill=PILL_RGB + (255,))
    box = f.getbbox("H")
    cap_px = box[3] - box[1]
    x = (pw - f.getlength(text)) / 2
    y = (ph - cap_px) / 2 - box[1]
    d.text((x, y), text, font=f, fill=TEXT_RGB + (255,))
    layer = layer.resize((width, height), Image.LANCZOS)
    comp = base.copy()
    comp.paste(layer, (left, top), layer)
    comp.save(out_prefix + "_native.png")
    for size in (3000, 1400):
        im = comp.resize((size, size), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.6 * size / 3000, percent=70, threshold=2))
        path = f"{out_prefix}_{size}.jpg"
        im.save(path, quality=92, subsampling=0, optimize=True, dpi=(72, 72))
        print(path, os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2])
