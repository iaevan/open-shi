"""Thumbnail (1280x720) for Episode Three (Marla Gibbs), built in code from a real photo (supplied archive) + the brand kit + the HOPE logo. No generated imagery.\nusage: python3 make_thumb3.py <variant: A|B> <out.jpg>          (photos from $ICONIC_WORK/ep2/ph; needs node + playwright for the type)"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import *
variant, out = sys.argv[1], sys.argv[2]; Wc, Hc = 1280, 720
VAR = {"A": dict(p="L_5664", s=.40, face=(.50, .235), at=(900, 340)),         # 2025 festival portrait, purple sequins on a blue backdrop (the HOPE plum)
       "B": dict(p="L_5679", s=.95, face=(.50, .26), at=(830, 330)),          # red sweater portrait
       "C": dict(p="L_hope_red", s=1.39, face=(.50, .245), at=(966, 286), plate=True),
       "D": dict(p="L_hope_red2", s=1.55, face=(.50, .50), at=(722, 394), plate=True),
       "E": dict(p="L_hope_red3", s=1.08, face=(.55, .50), at=(799, 362), plate=True),
       "F": dict(p="L_hope_red3", s=720 / 1016, face=(.55, .50), at=(323 + .55 * 990 * 720 / 1016, 360), plate=True, split=True, hq=True),   # HOPE's layout: plain plum text panel, the full photo flush right with a hard edge   # HOPE's larger portrait file (990x1016): full height, sharp, pushed left    # HOPE's wider crop of the same portrait (604x508): full height, flush right, no fade at the top    # the red-sweater portrait as supplied by HOPE (452x678 file)          # red sweater portrait
       "T": dict(p="L_hope_red3", s=720 / 1016, face=(.55, .50), at=(323 + .55 * 990 * 720 / 1016, 360), plate=True, split=True, hq=True, chip="TRAILER · EPISODE THREE")}   # the 30-second trailer: layout F, the chip says TRAILER
v = VAR[variant]; rng = np.random.default_rng(5)
im = Image.open(f"{PH}/{pid(v['p'])}.png").convert("RGB")
if v["p"] == "L_5679": im = im.crop((34, 34, im.width - 34, im.height - 34))        # the scan has a white frame
w, h = im.size; s = v["s"]
im = im.resize((round(w * s), round(h * s)), Image.LANCZOS); im = ImageEnhance.Contrast(im).enhance(1.04).filter(ImageFilter.UnsharpMask(1.0, 45, 2))
a = np.asarray(im).astype(np.float32); ih, iw = a.shape[:2]
dx = round(v["at"][0] - v["face"][0] * iw); dy = round(v["at"][1] - v["face"][1] * ih)          # top-left of the photo on the canvas
canvas = np.zeros((Hc, Wc, 3), np.float32); canvas[:] = a[:6].mean((0, 1))
def edge(col):                                     # smoothed edge colour of the backdrop, per row/column
    return np.asarray(Image.fromarray(col.astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32)
x0, y0 = max(0, dx), max(0, dy); sx0, sy0 = max(0, -dx), max(0, -dy); cw, ch = min(Wc - x0, iw - sx0), min(Hc - y0, ih - sy0)
if dx > 0:                                          # extend the backdrop to the left
    left = edge(np.repeat(a[:, :10].mean(1)[:, None, :], 8, 1))[:, 0, :]
    for yy in range(max(0, dy), min(Hc, dy + ih)): canvas[yy, :dx] = left[yy - dy]
    canvas[:max(0, dy), :dx] = left[0]; canvas[min(Hc, dy + ih):, :dx] = left[-1]
if dx + iw < Wc:                                    # extend the backdrop to the right
    right = a[:, -10:].mean(1)
    for yy in range(max(0, dy), min(Hc, dy + ih)): canvas[yy, dx + iw:] = right[yy - dy]
    canvas[:max(0, dy), dx + iw:] = right[0]; canvas[min(Hc, dy + ih):, dx + iw:] = right[-1]
if dy > 0: canvas[:dy, x0:x0 + cw] = edge(np.repeat(a[:6].mean(0)[None, :, :], 8, 0))[0][sx0:sx0 + cw]
canvas += rng.normal(0, 1.4, canvas.shape).astype(np.float32)
wx = np.clip(np.arange(cw) / 28.0, 0, 1)[None, :, None] if dx > 0 else np.ones((1, cw, 1)); wy = np.clip(np.arange(ch) / 28.0, 0, 1)[:, None, None] if dy > 0 else np.ones((ch, 1, 1)); wg = wx * wy
reg = canvas[y0:y0 + ch, x0:x0 + cw]; canvas[y0:y0 + ch, x0:x0 + cw] = reg * (1 - wg) + a[sy0:sy0 + ch, sx0:sx0 + cw] * wg
if v.get("plate"):                                  # a photo too small to extend cleanly: a blurred, darkened copy of itself fills the canvas, the photo feathers into it
    src = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); cs = max(Wc / src.width, Hc / src.height) * 1.08
    bg = src.resize((round(src.width * cs), round(src.height * cs)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(38))
    bg = np.asarray(bg).astype(np.float32)[(round(src.height * cs) - Hc) // 3:(round(src.height * cs) - Hc) // 3 + Hc, (round(src.width * cs) - Wc) // 2:(round(src.width * cs) - Wc) // 2 + Wc] * v.get("plate_gain", 0.55)
    canvas = bg + rng.normal(0, 1.4, bg.shape).astype(np.float32); x0, y0 = max(0, dx), max(0, dy); sx0, sy0 = max(0, -dx), max(0, -dy); cw, ch = min(Wc - x0, iw - sx0), min(Hc - y0, ih - sy0)
    wg = (np.clip(np.arange(cw) / 150.0, 0, 1)[None, :, None] ** 1.5) * (np.clip((cw - 1 - np.arange(cw)) / (240.0 if v.get('wall') else 110.0), 0, 1)[None, :, None] if dx + iw < Wc else 1.0) * (np.clip(np.arange(ch) / 70.0, 0, 1)[:, None, None] if dy > 0 else 1.0)
    if v.get("wall"):                               # right of the photo: the wall of the photo itself, stretched from its right edge and blurred (no darker band)
        rx = dx + iw; strip = a[max(0, -dy):max(0, -dy) + Hc, -40:-8].mean(1)
        red = (strip[:, 0] > strip[:, 1] * 1.6) & (strip[:, 0] > 120); wallc = None          # rows where the sweater reaches the edge take the wall colour from above them
        for yy in range(len(strip)):
            if not red[yy]: wallc = strip[yy].copy()
            elif wallc is not None: strip[yy] = wallc
        wall = np.asarray(Image.fromarray(np.clip(np.repeat(strip[:, None, :], Wc - rx + 200, 1), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))).astype(np.float32)
        canvas[:wall.shape[0], rx - 200:] = wall[:, :Wc - rx + 200]
    reg = canvas[y0:y0 + ch, x0:x0 + cw]; canvas[y0:y0 + ch, x0:x0 + cw] = reg * (1 - wg) + a[sy0:sy0 + ch, sx0:sx0 + cw] * wg
work = f"{EP}/thumb3"; os.makedirs(work, exist_ok=True); photo_png = f"{work}/photo_{variant}.png"; Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8)).save(photo_png)
KIT = os.path.abspath(os.path.join(HERE, "..", "..", "brand", "kit")); HOPE = json.load(open(os.path.join(HERE, "..", "..", "brand", "hope_wordmark.json")))
HB = HOPE["bbox"]; HVB = f"{HB[0]} {HB[1]} {HB[2] - HB[0]} {HOPE['tag_bbox'][3] - HB[1]}"; HOPE_W = 244; HOPE_H = round(HOPE_W * (HOPE["tag_bbox"][3] - HB[1]) / (HB[2] - HB[0])); MAG = "#9F2278"
css = f"""@font-face{{font-family:PF;src:url('file://{FONTS}/PlayfairDisplay_700Bold.ttf');font-weight:700}}
@font-face{{font-family:PFI;src:url('file://{FONTS}/PlayfairDisplay_500Medium_Italic.ttf')}}
@font-face{{font-family:MS;src:url('file://{FONTS}/Montserrat_600SemiBold.ttf');font-weight:600}}
html,body{{margin:0;padding:0}} body{{position:relative;overflow:hidden;width:{Wc}px;height:{Hc}px;background:#2c1230}} .abs{{position:absolute}}
.kick{{font-family:MS;font-weight:600;color:#D6B060;white-space:nowrap;letter-spacing:8px;font-size:30px}}
.chip{{font-family:MS;font-weight:600;color:#FAEED6;background:#9F2278;font-size:22px;letter-spacing:5px;padding:12px 20px 11px 24px;white-space:nowrap;border-radius:2px}}
.head{{font-family:PF;font-weight:700;color:#FAEED6;font-size:80px;line-height:88px;white-space:nowrap;text-shadow:0 2px 20px rgba(20,10,22,.55)}}
.seen{{font-family:PFI;color:#D6B060;font-size:132px;line-height:118px;display:block;margin-top:4px;text-shadow:0 2px 20px rgba(20,10,22,.5)}}"""
y_k = 36 + HOPE_H + 38
split_img = ""; bar_w = Wc
if v.get("split"):                                   # the full photo, fit to the height, flush right, untouched by the wash
    full = Image.open(f"{PH}/{pid(v['p'])}.png").convert("RGB"); fw = round(full.width * Hc / full.height); full = full.resize((fw, Hc), Image.LANCZOS).filter(ImageFilter.UnsharpMask(0.8, 35, 2))
    right_png = f"{work}/photo_{variant}_right.png"; full.save(right_png); bar_w = Wc - fw
    # plain brand plum behind the text; the portrait sits flush right and the layout's left wash fades its edge into the plum (no picture behind the text)
    bg = np.asarray(Image.open(os.path.join(KIT, "video", "background_plum_1920x1080.jpg")).convert("RGB").resize((Wc, Hc), Image.LANCZOS)).astype(np.float32)
    ph = np.asarray(full).astype(np.float32); x0 = Wc - fw; fe = 170
    wgt = np.clip(np.arange(fw) / fe, 0, 1)[None, :, None] ** 1.4
    bg[:, x0:] = bg[:, x0:] * (1 - wgt) + ph * wgt
    Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).save(photo_png); split_img = ""; bar_w = Wc
body = f"""<img class="abs" src="file://{photo_png}" style="left:0;top:0;width:{Wc}px;height:{Hc}px">
<img class="abs" src="file://{KIT}/thumbnails/thumbnail-overlay_A_left-wash.png" style="left:0;top:0">{split_img}
<svg class="abs" style="left:60px;top:36px" width="{HOPE_W}" height="{HOPE_H}" viewBox="{HVB}"><g fill="#FAEED6"><path d="{HOPE['word']}"/><path d="{HOPE['tag']}"/></g></svg>
<div class="abs" style="left:60px;top:{36 + HOPE_H + 14}px;width:{HOPE_W}px;height:4px;background:{MAG}"></div>
<div class="abs kick" style="left:60px;top:{y_k}px">MARLA GIBBS</div>
<div class="abs head" style="left:58px;top:{y_k + 46}px">It's Never<span class="seen">Too Late</span></div>
<div class="abs chip" style="left:60px;top:556px">{v.get("chip", "EPISODE THREE")}</div>
<img class="abs" src="file://{KIT}/logos-png/ICONIC_logo_horizontal_for-dark-bg.png" style="left:60px;top:618px;width:340px">
<div class="abs" style="left:0;bottom:0;width:{bar_w}px;height:10px;background:{MAG}"></div>"""
if v.get("hq"):
    # High-quality path: the text is rasterised alone on a transparent page; the plum, the portrait and the gradient are computed
    # in floating point (no 8-bit palette overlay, no JPEG in between), composited, and only then quantised: a 16-bit PNG master,
    # plus an 8-bit PNG and JPEG with a triangular dither so that the long gradient shows no banding.
    import cv2
    body_txt = body.split("\n", 2)[2] if body.startswith("<img") else body
    css_t = css + " html,body{background:transparent !important}"
    html_t = f"{work}/thumb_{variant}_text.html"; open(html_t, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{css_t}</style></head><body>{body_txt}</body></html>")
    text_png = f"{work}/thumb_{variant}_text.png"; json.dump([dict(src=html_t, out=text_png, w=Wc, h=Hc, type="html", format="png")], open(f"{work}/jobs_{variant}_t.json", "w"))
    env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
    subprocess.run(["node", os.path.join(HERE, "..", "..", "brand", "raster.js"), f"{work}/jobs_{variant}_t.json"], check=True, env=env)
    ss = lambda x: np.clip(x, 0, 1) ** 3 * (np.clip(x, 0, 1) * (np.clip(x, 0, 1) * 6 - 15) + 10)            # smootherstep
    plum = np.asarray(Image.open(os.path.join(KIT, "video", "background_plum_1920x1080.jpg")).convert("RGB")).astype(np.float32) / 255
    plum = cv2.resize(cv2.resize(plum, (48, 27), interpolation=cv2.INTER_AREA), (Wc, Hc), interpolation=cv2.INTER_CUBIC).astype(np.float64)   # the brand plum, as a smooth field
    full = np.asarray(Image.open(f"{PH}/{pid(v['p'])}.png").convert("RGB")).astype(np.float32) / 255
    fw = round(full.shape[1] * Hc / full.shape[0]); ph = cv2.resize(full, (fw, Hc), interpolation=cv2.INTER_AREA).astype(np.float64); x0 = Wc - fw
    base = plum.copy(); wgt = ss(np.arange(fw) / 200.0)[None, :, None]; base[:, x0:] = plum[:, x0:] * (1 - wgt) + ph * wgt
    xs = np.arange(Wc, dtype=np.float64); wa = (0.955 * (1 - ss((xs - 250) / (920 - 250))))[None, :, None]         # the layout's left wash, as a continuous curve
    base = base * (1 - wa) + np.array([38, 16, 40], np.float64)[None, None, :] / 255 * wa
    t = np.asarray(Image.open(text_png).convert("RGBA")).astype(np.float64) / 255; ta = t[..., 3:4]
    img = np.clip(base * (1 - ta) + t[..., :3] * ta, 0, 1)
    stem = os.path.splitext(out)[0]
    cv2.imwrite(stem + "_16bit.png", np.round(img[..., ::-1] * 65535).astype(np.uint16))
    rng2 = np.random.default_rng(11); d = (rng2.random(img.shape) - rng2.random(img.shape))               # TPDF dither, +-1 LSB
    img8 = np.clip(np.round(img * 255 + d), 0, 255).astype(np.uint8)
    Image.fromarray(img8).save(stem + ".png", optimize=True)
    Image.fromarray(img8).save(out, quality=97, subsampling=0, optimize=True)
    print("wrote", out, "+", stem + ".png", "+", stem + "_16bit.png"); sys.exit(0)
html = f"{work}/thumb_{variant}.html"; open(html, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>")
json.dump([dict(src=html, out=out, w=Wc, h=Hc, type="html", format="jpeg", quality=92)], open(f"{work}/jobs_{variant}.json", "w"))
env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
subprocess.run(["node", os.path.join(HERE, "..", "..", "brand", "raster.js"), f"{work}/jobs_{variant}.json"], check=True, env=env); print("wrote", out)
