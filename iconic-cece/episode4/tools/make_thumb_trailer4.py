"""Thumbnail (1280x720) for the 30-second Episode Four TRAILER, following the episode thumbnail HOPE supplied (plum, pine garland with ornaments, stacked "A Place / at the / Table" with the gold italic,
the cut-out portrait on the right, boughs at the edge) and using the supplied photograph of B. Smith (cut out by cutout4.py, no generated pixels).  Same high-quality path as the other thumbnails:
the type is rasterised alone on a transparent page, everything else is composited in floating point and quantised once (16-bit PNG master, 8-bit PNG and JPEG with a triangular dither).
  python3 make_thumb_trailer4.py <out.jpg>"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from common import WORK, FONTS
import holiday_art as HA
out = sys.argv[1]; Wc, Hc = 1280, 720; EP = f"{WORK}/ep4"; work = f"{EP}/thumb"; os.makedirs(work, exist_ok=True)
KIT = os.path.abspath(os.path.join(HERE, "..", "..", "brand", "kit")); HOPE = json.load(open(os.path.join(HERE, "..", "..", "brand", "hope_wordmark.json")))
HB = HOPE["bbox"]; HVB = f"{HB[0]} {HB[1]} {HB[2] - HB[0]} {HOPE['tag_bbox'][3] - HB[1]}"; HOPE_W = 160; HOPE_H = round(HOPE_W * (HOPE["tag_bbox"][3] - HB[1]) / (HB[2] - HB[0])); MAG = "#B2288C"
ss = lambda x: np.clip(x, 0, 1) ** 3 * (np.clip(x, 0, 1) * (np.clip(x, 0, 1) * 6 - 15) + 10)
# ---------------------------------------------------------------- type layer (transparent page)
css = f"""@font-face{{font-family:PF;src:url('file://{FONTS}/PlayfairDisplay_700Bold.ttf');font-weight:700}}
@font-face{{font-family:PFBI;src:url('file://{FONTS}/PlayfairDisplay_700Bold_Italic.ttf')}}
@font-face{{font-family:MB;src:url('file://{FONTS}/Montserrat_700Bold.ttf');font-weight:700}}
@font-face{{font-family:MS;src:url('file://{FONTS}/Montserrat_600SemiBold.ttf');font-weight:600}}
html,body{{margin:0;padding:0;background:transparent !important}} body{{position:relative;overflow:hidden;width:{Wc}px;height:{Hc}px}} .abs{{position:absolute}}
.kick{{font-family:MB;font-weight:700;color:#E6BE62;white-space:nowrap;letter-spacing:9px;font-size:36px;line-height:40px}}
.h1{{font-family:PF;font-weight:700;color:#FBEFD8;white-space:nowrap;font-size:138px;line-height:132px;text-shadow:0 3px 22px rgba(20,6,22,.5)}}
.h2{{font-family:PFBI;font-weight:700;white-space:nowrap;font-size:220px;line-height:200px;background:linear-gradient(180deg,#F8E083 0%,#EDBF3E 55%,#CE9A22 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 4px 14px rgba(20,6,22,.45));padding-right:30px}}
.chip{{font-family:MS;font-weight:600;color:#FBEFD8;background:{MAG};font-size:26px;letter-spacing:6px;padding:14px 26px 13px 30px;white-space:nowrap;border-radius:2px}}"""
body = f"""<svg class="abs" style="left:73px;top:30px" width="{HOPE_W}" height="{HOPE_H}" viewBox="{HVB}"><g fill="#FBEFD8"><path d="{HOPE['word']}"/><path d="{HOPE['tag']}"/></g></svg>
<div class="abs" style="left:73px;top:{30 + HOPE_H + 8}px;width:{HOPE_W}px;height:5px;background:{MAG}"></div>
<div class="abs kick" style="left:73px;top:{30 + HOPE_H + 24}px">B. SMITH</div>
<div class="abs h1" style="left:70px;top:134px">A Place</div><div class="abs h1" style="left:70px;top:234px">at the</div><div class="abs h2" style="left:66px;top:352px">Table</div>
<div class="abs chip" style="left:68px;top:566px">TRAILER · EPISODE FOUR</div>
<img class="abs" src="file://{KIT}/logos-png/ICONIC_logo_horizontal_for-dark-bg.png" style="left:70px;top:634px;width:420px">"""
html_t = f"{work}/trailer_text.html"; open(html_t, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>")
text_png = f"{work}/trailer_text.png"; json.dump([dict(src=html_t, out=text_png, w=Wc, h=Hc, type="html", format="png")], open(f"{work}/jobs_tt.json", "w"))
env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
subprocess.run(["node", os.path.join(HERE, "..", "..", "brand", "raster.js"), f"{work}/jobs_tt.json"], check=True, env=env)
# ---------------------------------------------------------------- plum field, soft light behind her, boughs, the cut-out, garland (float)
plum = np.asarray(Image.open(os.path.join(KIT, "video", "background_plum_1920x1080.jpg")).convert("RGB")).astype(np.float32) / 255
plum = cv2.resize(cv2.resize(plum, (48, 27), interpolation=cv2.INTER_AREA), (Wc, Hc), interpolation=cv2.INTER_CUBIC).astype(np.float64)
yy, xx = np.mgrid[0:Hc, 0:Wc].astype(np.float64); r = np.sqrt(((xx - 930) / 430) ** 2 + ((yy - 330) / 360) ** 2); glow = np.clip(1 - r, 0, 1)[..., None] ** 1.8
img = plum * (1 - .18 * glow) + np.array([112, 30, 98], np.float64)[None, None] / 255 * .18 * glow
vig = 1 - .30 * np.clip(np.sqrt(((xx - Wc / 2) / (Wc / 2)) ** 2 + ((yy - Hc / 2) / (Hc / 2)) ** 2) - .5, 0, 1.2) ** 1.5; img *= vig[..., None]
def over(img, rgba, a=1.0):
    al = rgba[..., 3:4].astype(np.float64) / 255 * a; return img * (1 - al) + rgba[..., :3].astype(np.float64) / 255 * al
img = over(img, HA.side_boughs(Wc, Hc, k=.8, x=Wc + 30, y0=70, y1=700, reach=210))
cut = cv2.imread(os.path.join(HERE, "..", "assets", "bsmith_cutout.png"), cv2.IMREAD_UNCHANGED); cut = cv2.cvtColor(cut, cv2.COLOR_BGRA2RGBA)
s = .615; cw, ch = int(cut.shape[1] * s), int(cut.shape[0] * s); cut_s = cv2.resize(cut, (cw, ch), interpolation=cv2.INTER_AREA); ox, oy = int(952 - 700 * s), int(22 - 175 * s)
layer = np.zeros((Hc, Wc, 4), np.uint8); x0, y0 = max(ox, 0), max(oy, 0); x1, y1 = min(ox + cw, Wc), min(oy + ch, Hc); layer[y0:y1, x0:x1] = cut_s[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
sh = cv2.GaussianBlur(layer[..., 3].astype(np.float32) / 255, (0, 0), 14); shadow = np.dstack([np.full((Hc, Wc, 3), (16, 4, 20), np.uint8), (np.roll(sh, (6, -10), (0, 1))[..., None] * 150).astype(np.uint8)])
img = over(img, shadow); img = over(img, layer)
img = over(img, HA.garland(Wc, Hc, k=.78, x0=250, x1=930, sag=95, baubles=((.38, "gold", 30, 62), (.70, "ruby", 27, 108))))
t = np.asarray(Image.open(text_png).convert("RGBA")).astype(np.float64) / 255; ta = t[..., 3:4]; img = np.clip(img * (1 - ta) + t[..., :3] * ta, 0, 1)
stem = os.path.splitext(out)[0]; cv2.imwrite(stem + "_16bit.png", np.round(img[..., ::-1] * 65535).astype(np.uint16))
rng2 = np.random.default_rng(11); dth = rng2.random(img.shape) - rng2.random(img.shape); img8 = np.clip(np.round(img * 255 + dth), 0, 255).astype(np.uint8)
Image.fromarray(img8).save(stem + ".png", optimize=True); Image.fromarray(img8).save(out, quality=97, subsampling=0, optimize=True); print("wrote", out)
