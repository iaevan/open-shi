"""Thumbnail (1280x720) for Episode Seven (Ms. Pat), built in code from one supplied portrait + the brand kit + the HOPE logo.  No generated imagery.
Same layout as the series' approved thumbnails (plum text panel on the left: HOPE logo, name, headline, episode chip, ICONIC logo, magenta base bar), refreshed with this episode's
print language on the right: the portrait is pulled like a print, and the plum panel's colour reaches into it as a halftone screen whose dots grow toward the seam; a registration target
sits in the corner, and the gold lines of the headline carry a misregistered magenta plate.  Composited in float, quantised once with a TPDF dither (16-bit PNG master, 8-bit PNG and JPEG).
  python3 make_thumb7.py <out.jpg>
Photo: H10, one of "Pam's approved magazine headshots" (Dropbox link in the brief); photographer credit not stated, rights per the brief: permission pending for the documentary."""
import json, os, subprocess, sys, math
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from e7common import EP, PH, FONTS, KIT, REPO
out = sys.argv[1]; Wc, Hc = 1280, 720
work = f"{EP}/thumb"; os.makedirs(work, exist_ok=True)
HOPE = json.load(open(os.path.join(REPO, "brand", "hope_wordmark.json")))
HB = HOPE["bbox"]; HVB = f"{HB[0]} {HB[1]} {HB[2] - HB[0]} {HOPE['tag_bbox'][3] - HB[1]}"; HOPE_W = 244; HOPE_H = round(HOPE_W * (HOPE["tag_bbox"][3] - HB[1]) / (HB[2] - HB[0])); MAG = "#B2206F"
ss = lambda x: np.clip(x, 0, 1) ** 3 * (np.clip(x, 0, 1) * (np.clip(x, 0, 1) * 6 - 15) + 10)

# ---------------------------------------------------------------- the text layer (transparent page)
css = f"""@font-face{{font-family:PF;src:url('file://{FONTS}/PlayfairDisplay_700Bold.ttf');font-weight:700}}
@font-face{{font-family:PFI;src:url('file://{FONTS}/PlayfairDisplay_500Medium_Italic.ttf')}}
@font-face{{font-family:MS;src:url('file://{FONTS}/Montserrat_600SemiBold.ttf');font-weight:600}}
html,body{{margin:0;padding:0;background:transparent !important}} body{{position:relative;overflow:hidden;width:{Wc}px;height:{Hc}px}} .abs{{position:absolute}}
.kick{{font-family:MS;font-weight:600;color:#D6B060;white-space:nowrap;letter-spacing:8px;font-size:30px}}
.chip{{font-family:MS;font-weight:600;color:#FAEED6;background:#9F2278;font-size:22px;letter-spacing:5px;padding:12px 20px 11px 24px;white-space:nowrap;border-radius:2px}}
.head{{font-family:PF;font-weight:700;color:#FAEED6;font-size:57px;line-height:66px;white-space:nowrap;text-shadow:0 2px 20px rgba(20,10,22,.55)}}
.seen{{font-family:PFI;color:#D6B060;font-size:92px;line-height:90px;display:block;margin-top:4px;margin-left:-4px;text-shadow:4px 4px 0 rgba(178,32,111,.92),0 2px 22px rgba(20,10,22,.5)}}"""
y_k = 36 + HOPE_H + 38
body = f"""<svg class="abs" style="left:60px;top:36px" width="{HOPE_W}" height="{HOPE_H}" viewBox="{HVB}"><g fill="#FAEED6"><path d="{HOPE['word']}"/><path d="{HOPE['tag']}"/></g></svg>
<div class="abs" style="left:60px;top:{36 + HOPE_H + 14}px;width:{HOPE_W}px;height:4px;background:{MAG}"></div>
<div class="abs kick" style="left:60px;top:{y_k}px">MS. PAT</div>
<div class="abs head" id="head" style="left:58px;top:{y_k + 50}px">Finding Joy in<span class="seen">the Life</span><span class="seen" style="margin-top:0">She Built</span></div>
<div class="abs chip" style="left:60px;top:556px">EPISODE SEVEN</div>
<img class="abs" src="file://{KIT}/logos-png/ICONIC_logo_horizontal_for-dark-bg.png" style="left:60px;top:618px;width:340px">
<div class="abs" style="left:0;bottom:0;width:{Wc}px;height:10px;background:{MAG}"></div>"""
html_t = f"{work}/thumb_text.html"; open(html_t, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>")
text_png = f"{work}/thumb_text.png"; json.dump([dict(src=html_t, out=text_png, w=Wc, h=Hc, type="html", format="png")], open(f"{work}/jobs_t.json", "w"))
env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
subprocess.run(["node", os.path.join(REPO, "brand", "raster.js"), f"{work}/jobs_t.json"], check=True, env=env)

# ---------------------------------------------------------------- the portrait, pulled like a print
X0 = 600; PW = Wc - X0                                                       # photo region (bleeds off the right, top and bottom)
ph = cv2.cvtColor(cv2.imread(f"{PH}/H10.jpg"), cv2.COLOR_BGR2RGB).astype(np.float64) / 255
sc = PW / 1290.0; cx0 = 40; cy0 = 215; cw = 1290; chh = int(round(Hc / sc))
crop = ph[cy0:cy0 + chh, cx0:cx0 + cw]; tab = cv2.resize(crop, (PW, Hc), interpolation=cv2.INTER_AREA)
tab = np.clip((tab - .5) * 1.06 + .5, 0, 1)                                  # a touch of contrast, as the ink would give
plum = np.asarray(Image.open(os.path.join(KIT, "video", "background_plum_1920x1080.jpg")).convert("RGB")).astype(np.float64) / 255
plum = cv2.resize(cv2.resize(plum, (48, 27), interpolation=cv2.INTER_AREA), (Wc, Hc), interpolation=cv2.INTER_CUBIC)
base = plum.copy(); base[:, X0:] = tab
# the plum's wash across the panel (as in the series' thumbnails), then the halftone seam: plum dots grow toward the panel, 45 degree screen, drawn at 4x and reduced
xs = np.arange(Wc, dtype=np.float64); wa = (0.93 * (1 - ss((xs - 250) / (900 - 250))))[None, :, None]
panel = plum * (1 - wa) + np.array([38, 16, 40], np.float64)[None, None, :] / 255 * wa
S = 4; P = 17.0 * S; SW = 860                                                 # the screen is drawn at 4x over the left 860 px only
yy, xx = np.mgrid[0:Hc * S, 0:SW * S].astype(np.float32)
a = (xx + yy) / math.sqrt(2) / P; b = (xx - yy) / math.sqrt(2) / P
ia, ib = np.floor(a) + .5, np.floor(b) + .5                                   # cell centres in the rotated lattice
cxs = (ia + ib) * P / math.sqrt(2) / S                                        # that centre's x in output pixels
u = ss((790 - cxs) / (790 - 575))                                             # 0 over the photo (x >= 790), 1 at full plum (x <= 575)
r = u * P * .76; d = np.hypot(a - ia, b - ib) * P
cov = np.clip((r - d) / (1.2 * S) + .5, 0, 1); cov = cv2.resize(cov, (SW, Hc), interpolation=cv2.INTER_AREA).astype(np.float64)
M = np.zeros((Hc, Wc)); M[:, :SW] = cov; M[:, :575] = 1.0
img = base * (1 - M[..., None]) + panel * M[..., None]
# registration target, top right of the print
def target(im, c, rad, th, col, al):
    big = np.zeros((Hc * 2, Wc * 2), np.float32); cv2.circle(big, (int(c[0] * 2), int(c[1] * 2)), int(rad * 2), 1.0, int(th * 2), cv2.LINE_AA)
    cv2.line(big, (int((c[0] - rad * 1.7) * 2), int(c[1] * 2)), (int((c[0] + rad * 1.7) * 2), int(c[1] * 2)), 1.0, int(th * 2), cv2.LINE_AA)
    cv2.line(big, (int(c[0] * 2), int((c[1] - rad * 1.7) * 2)), (int(c[0] * 2), int((c[1] + rad * 1.7) * 2)), 1.0, int(th * 2), cv2.LINE_AA)
    m = cv2.resize(big, (Wc, Hc), interpolation=cv2.INTER_AREA)[..., None] * al; return im * (1 - m) + np.array(col, np.float64)[None, None, :] / 255 * m
img = target(img, (1226, 56), 15, 2.2, (250, 238, 214), .92)
img = np.clip(img, 0, 1)
yy1 = np.arange(Hc, dtype=np.float64)[:, None, None]; img = img * (1 - .10 * ss((yy1 - 520) / 200) * (np.arange(Wc)[None, :, None] < 575))
# ---------------------------------------------------------------- type on top, then quantise once
t = np.asarray(Image.open(text_png).convert("RGBA")).astype(np.float64) / 255; ta = t[..., 3:4]
img = np.clip(img * (1 - ta) + t[..., :3] * ta, 0, 1)
stem = os.path.splitext(out)[0]
cv2.imwrite(stem + "_16bit.png", np.round(img[..., ::-1] * 65535).astype(np.uint16))
rng2 = np.random.default_rng(11); dth = (rng2.random(img.shape) - rng2.random(img.shape))
img8 = np.clip(np.round(img * 255 + dth), 0, 255).astype(np.uint8)
Image.fromarray(img8).save(stem + ".png", optimize=True); Image.fromarray(img8).save(out, quality=97, subsampling=0, optimize=True)
print("wrote", out, "+", stem + ".png", "+", stem + "_16bit.png")
