"""Thumbnail (1280x720) for Episode Four (B. Smith, the holiday episode), built in code from a real photo (the supplied research library) + the brand kit + the
HOPE logo.  No generated imagery.  Same layout and high-quality path as Episode Three's approved thumbnail (F): plain plum text panel on the left, the photo flush right
with a smooth feathered edge, the layout's left wash, everything composited in floating point and quantised once (16-bit PNG master, 8-bit PNG and JPEG with a
triangular dither so the long gradient shows no banding).  The Christmas accents (a string of lights across the top, a few sparkles, soft snow) are drawn in code.
  python3 make_thumb4.py <out.jpg>       (photo: $ICONIC_WORK/ep4/src/photos/P14_...jpg; needs node + playwright for the type)"""
import json, os, subprocess, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from common import WORK, FONTS
out = sys.argv[1]; Wc, Hc = 1280, 720
EP = f"{WORK}/ep4"; work = f"{EP}/thumb"; os.makedirs(work, exist_ok=True)
PHOTO = f"{EP}/src/photos/P14_b_smith_memphis_cocktail_launch_vega_2011.jpg"      # Omar Tobias Vega / Getty Images, 7 Dec 2011
KIT = os.path.abspath(os.path.join(HERE, "..", "..", "brand", "kit")); HOPE = json.load(open(os.path.join(HERE, "..", "..", "brand", "hope_wordmark.json")))
HB = HOPE["bbox"]; HVB = f"{HB[0]} {HB[1]} {HB[2] - HB[0]} {HOPE['tag_bbox'][3] - HB[1]}"; HOPE_W = 244; HOPE_H = round(HOPE_W * (HOPE["tag_bbox"][3] - HB[1]) / (HB[2] - HB[0])); MAG = "#9F2278"
rng = np.random.default_rng(14)
ss = lambda x: np.clip(x, 0, 1) ** 3 * (np.clip(x, 0, 1) * (np.clip(x, 0, 1) * 6 - 15) + 10)            # smootherstep

# ---------------------------------------------------------------- the text layer (transparent page): logos, kicker, headline, chip, bar
css = f"""@font-face{{font-family:PF;src:url('file://{FONTS}/PlayfairDisplay_700Bold.ttf');font-weight:700}}
@font-face{{font-family:PFI;src:url('file://{FONTS}/PlayfairDisplay_500Medium_Italic.ttf')}}
@font-face{{font-family:MS;src:url('file://{FONTS}/Montserrat_600SemiBold.ttf');font-weight:600}}
html,body{{margin:0;padding:0;background:transparent !important}} body{{position:relative;overflow:hidden;width:{Wc}px;height:{Hc}px}} .abs{{position:absolute}}
.kick{{font-family:MS;font-weight:600;color:#D6B060;white-space:nowrap;letter-spacing:8px;font-size:30px}}
.chip{{font-family:MS;font-weight:600;color:#FAEED6;background:#9F2278;font-size:22px;letter-spacing:5px;padding:12px 20px 11px 24px;white-space:nowrap;border-radius:2px}}
.head{{font-family:PF;font-weight:700;color:#FAEED6;font-size:80px;line-height:88px;white-space:nowrap;text-shadow:0 2px 20px rgba(20,10,22,.55)}}
.seen{{font-family:PFI;color:#D6B060;font-size:132px;line-height:118px;display:block;margin-top:4px;text-shadow:0 2px 20px rgba(20,10,22,.5)}}"""
y_k = 36 + HOPE_H + 38
body = f"""<svg class="abs" style="left:60px;top:36px" width="{HOPE_W}" height="{HOPE_H}" viewBox="{HVB}"><g fill="#FAEED6"><path d="{HOPE['word']}"/><path d="{HOPE['tag']}"/></g></svg>
<div class="abs" style="left:60px;top:{36 + HOPE_H + 14}px;width:{HOPE_W}px;height:4px;background:{MAG}"></div>
<div class="abs kick" style="left:60px;top:{y_k}px">B. SMITH</div>
<div class="abs head" style="left:58px;top:{y_k + 46}px">A Place at<span class="seen">the Table</span></div>
<div class="abs chip" style="left:60px;top:556px">EPISODE FOUR</div>
<img class="abs" src="file://{KIT}/logos-png/ICONIC_logo_horizontal_for-dark-bg.png" style="left:60px;top:618px;width:340px">
<div class="abs" style="left:0;bottom:0;width:{Wc}px;height:10px;background:{MAG}"></div>"""
html_t = f"{work}/thumb_text.html"; open(html_t, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>")
text_png = f"{work}/thumb_text.png"; json.dump([dict(src=html_t, out=text_png, w=Wc, h=Hc, type="html", format="png")], open(f"{work}/jobs_t.json", "w"))
env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
subprocess.run(["node", os.path.join(HERE, "..", "..", "brand", "raster.js"), f"{work}/jobs_t.json"], check=True, env=env)

# ---------------------------------------------------------------- base: brand plum field, photo flush right, feathered into the plum
plum = np.asarray(Image.open(os.path.join(KIT, "video", "background_plum_1920x1080.jpg")).convert("RGB")).astype(np.float32) / 255
plum = cv2.resize(cv2.resize(plum, (48, 27), interpolation=cv2.INTER_AREA), (Wc, Hc), interpolation=cv2.INTER_CUBIC).astype(np.float64)
full = np.asarray(Image.open(PHOTO).convert("RGB")).astype(np.float32) / 255
PW = 650; sc = PW / full.shape[1]; PH_ = round(full.shape[0] * sc)
ph = cv2.resize(full, (PW, PH_), interpolation=cv2.INTER_AREA).astype(np.float64); cy0 = 0
ph = ph[cy0:cy0 + Hc]                                                                          # crop to the canvas height (her face stays well inside)
ph = np.asarray(Image.fromarray(np.clip(ph * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(0.8, 35, 2))).astype(np.float64) / 255
yy_ = np.arange(ph.shape[0], dtype=np.float64)[:, None, None]; xx_ = np.arange(PW, dtype=np.float64)[None, :, None]
ph = ph * (1 - .64 * ss((yy_ - 340) / 360.0)) * (1 - .36 * ss((xx_ - PW + 230) / 230.0))          # a soft burn at the bottom and right edge keeps the eye on her face
x0 = Wc - PW; base = plum.copy(); wgt = ss(np.arange(PW) / 210.0)[None, :, None]; base[:, x0:] = plum[:, x0:] * (1 - wgt) + ph * wgt
xs = np.arange(Wc, dtype=np.float64); wa = (0.93 * (1 - ss((xs - 250) / (930 - 250))))[None, :, None]                # the layout's left wash, as a continuous curve
base = base * (1 - wa) + np.array([38, 16, 40], np.float64)[None, None, :] / 255 * wa
base = np.clip(base, 0, 1)

# ---------------------------------------------------------------- Christmas accents, drawn in code (float, composited under the text)
S = 3                                                                                          # supersampling for the small shapes
def layer(): return Image.new("RGBA", (Wc * S, Hc * S), (0, 0, 0, 0))
def to_f(im): return np.asarray(im.resize((Wc, Hc), Image.LANCZOS)).astype(np.float64) / 255
def screen(dst, src_rgb, a):                                                                    # light adds to what is under it
    return 1 - (1 - dst) * (1 - src_rgb * a)

# soft snow: a few large out-of-focus flakes plus many small ones, thinner over the text panel
snow = layer(); d = ImageDraw.Draw(snow)
for _ in range(70):
    x, y = rng.uniform(0, Wc), rng.uniform(0, Hc * .96); r = rng.choice([1.2, 1.6, 2.2, 3.0], p=[.4, .3, .2, .1]); al = int(rng.uniform(.22, .62) * 255)
    d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=(255, 246, 232, al))
snow = snow.filter(ImageFilter.GaussianBlur(.7 * S)); big = layer(); d = ImageDraw.Draw(big)
for _ in range(14):
    x, y = rng.uniform(0, Wc), rng.uniform(0, Hc); r = rng.uniform(7, 14); d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=(255, 240, 215, int(rng.uniform(.08, .16) * 255)))
big = big.filter(ImageFilter.GaussianBlur(3.5 * S)); a_s = to_f(snow); a_b = to_f(big)
img = base * (1 - a_s[..., 3:4]) + a_s[..., :3] * a_s[..., 3:4]; img = img * (1 - a_b[..., 3:4]) + a_b[..., :3] * a_b[..., 3:4]

# string lights: a fine wire in swags across the top, warm bulbs (gold, cream, ruby) with a soft glow
wire = layer(); bulbs = layer(); glow = layer(); dw = ImageDraw.Draw(wire); db = ImageDraw.Draw(bulbs); dg = ImageDraw.Draw(glow)
nsw = 6; sw = (Wc + 40) / nsw; pts = []; cols = [(255, 214, 120), (255, 244, 220), (255, 120, 110), (255, 214, 120), (255, 244, 220), (150, 230, 170)]
for k in range(nsw):
    xa = -20 + k * sw
    for i in range(0, 61):
        t = i / 60; x = xa + t * sw; y = 4 + 17 * math.sin(math.pi * t) ** 1.0; pts.append((x * S, y * S))
dw.line(pts, fill=(96, 70, 40, 255), width=int(1.4 * S))
ci = 0
for k in range(nsw):
    xa = -20 + k * sw
    for j in range(1, 6):
        t = j / 6; x = xa + t * sw; y = 4 + 17 * math.sin(math.pi * t); by = y + 9; c = cols[ci % len(cols)]; ci += 1
        dw.line([(x * S, y * S), (x * S, (by - 3) * S)], fill=(96, 70, 40, 255), width=int(1.2 * S))
        db.ellipse(((x - 4.2) * S, (by - 3.5) * S, (x + 4.2) * S, (by + 6.2) * S), fill=c + (255,))
        db.ellipse(((x - 1.6) * S, (by - 1.5) * S, (x + 0.2) * S, (by + 1.5) * S), fill=(255, 255, 255, 190))
        dg.ellipse(((x - 12) * S, (by - 11) * S, (x + 12) * S, (by + 12) * S), fill=c + (150,))
glow = glow.filter(ImageFilter.GaussianBlur(9 * S)); g_f = to_f(glow); w_f = to_f(wire); b_f = to_f(bulbs)
img = screen(img, g_f[..., :3], g_f[..., 3:4] * 1.05)
img = img * (1 - w_f[..., 3:4] * .9) + w_f[..., :3] * w_f[..., 3:4] * .9; img = img * (1 - b_f[..., 3:4]) + b_f[..., :3] * b_f[..., 3:4]

# a few four-point sparkles, gold, with a soft halo (kept off the type)
def sparkle(img, cx, cy, r, a=1.0):
    L = layer(); d = ImageDraw.Draw(L); k = .16
    pts = []
    for i in range(8):
        ang = i * math.pi / 4 - math.pi / 2; rr = r if i % 2 == 0 else r * k; pts.append(((cx + rr * math.cos(ang)) * S, (cy + rr * math.sin(ang)) * S))
    d.polygon(pts, fill=(255, 232, 170, 255)); H = layer(); dh = ImageDraw.Draw(H); dh.ellipse(((cx - r * .9) * S, (cy - r * .9) * S, (cx + r * .9) * S, (cy + r * .9) * S), fill=(255, 214, 120, 120))
    H = H.filter(ImageFilter.GaussianBlur(r * .55 * S)); h_f = to_f(H); s_f = to_f(L)
    img = screen(img, h_f[..., :3], h_f[..., 3:4] * a); return img * (1 - s_f[..., 3:4] * a) + s_f[..., :3] * s_f[..., 3:4] * a
for (cx, cy, r, a) in ((596, 232, 15, .95), (610, 505, 9, .8), (36, 520, 8, .65), (318, 70, 7, .6), (545, 338, 7, .7), (700, 560, 6, .55)): img = sparkle(img, cx, cy, r, a)

# ---------------------------------------------------------------- type on top, then quantise once
t = np.asarray(Image.open(text_png).convert("RGBA")).astype(np.float64) / 255; ta = t[..., 3:4]
img = np.clip(img * (1 - ta) + t[..., :3] * ta, 0, 1)
stem = os.path.splitext(out)[0]
cv2.imwrite(stem + "_16bit.png", np.round(img[..., ::-1] * 65535).astype(np.uint16))
rng2 = np.random.default_rng(11); dth = (rng2.random(img.shape) - rng2.random(img.shape))                  # TPDF dither, +-1 LSB
img8 = np.clip(np.round(img * 255 + dth), 0, 255).astype(np.uint8)
Image.fromarray(img8).save(stem + ".png", optimize=True); Image.fromarray(img8).save(out, quality=97, subsampling=0, optimize=True)
print("wrote", out, "+", stem + ".png", "+", stem + "_16bit.png")
