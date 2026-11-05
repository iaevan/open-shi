"""YouTube thumbnail (1280x720) for Episode One: the 2026 portrait + series typography.   usage: python3 make_thumb.py <out.jpg>"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

W_, H_ = 1280, 720
im = Image.open(f"{IMG}/f51d30aa.jpg").convert("RGB")            # 1280x853 portrait on dusty rose
s = 1250 / im.width; im = im.resize((1250, int(im.height * s)), Image.LANCZOS)      # photo spans the frame; its left edge sits inside the solid wash
wash_rgb = tuple(int(c * .55) for c in PLUM)
canvas = Image.new("RGB", (W_, H_), wash_rgb)
x0 = 300; canvas.paste(im, (x0, -int((im.height - H_) * .30)))              # face lands right of centre, clear of the type
# plum wash from the left so the type sits on solid colour, soft edge into the photo
g = np.zeros((H_, W_), np.float32)
xs = np.linspace(0, 1, W_)[None, :]; g[:] = np.clip(1.38 - xs * 1.5, 0, 1) ** 1.2
wash = Image.new("RGB", (W_, H_), tuple(int(c * .55) for c in PLUM))
canvas = Image.composite(wash, canvas, Image.fromarray((g * 255).astype(np.uint8)))
d = ImageDraw.Draw(canvas)
draw_tracked(d, (70, 112), "ICONIC", PF(150), GOLD, tracking=16)
draw_tracked(d, (74, 275), "HER STORY", PFI(98), CREAM, tracking=6)
d.line((74, 410, 74 + 250, 410), fill=GOLD, width=3)
draw_tracked(d, (74, 440), "EPISODE ONE", MS(26), GOLD, tracking=12)
draw_tracked(d, (72, 482), "CeCe Winans", PF(84), CREAM)
draw_tracked(d, (74, 600), "Before the world knew her", PFI(36), CREAM)
# subtle vignette
y, x = np.mgrid[0:H_, 0:W_].astype(np.float32); r = np.sqrt(((x - W_ / 2) / (W_ / 2)) ** 2 + ((y - H_ / 2) / (H_ / 2)) ** 2)
v = np.clip(1 - .22 * np.clip(r - .5, 0, 1) ** 1.5, 0, 1)[..., None]
out = Image.fromarray((np.array(canvas).astype(np.float32) * v).astype(np.uint8))
out.save(sys.argv[1], quality=92); print("thumbnail ->", sys.argv[1], os.path.getsize(sys.argv[1]) // 1024, "KB")
