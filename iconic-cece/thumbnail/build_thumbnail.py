"""ICONIC: HER STORY thumbnail, built entirely in code from a real photo + the brand kit (no generated imagery).
usage: python3 build_thumbnail.py <photo> <A|B> <work_dir>       then: node ../brand/raster.js <work_dir>/jobs_<variant>.json
A = 1548x1024 studio photo, extended left with the (flat) backdrop so the face sits right of centre.   B = small wide photo, upscaled."""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
photo, variant, work = sys.argv[1], sys.argv[2], sys.argv[3]
KIT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "brand", "kit"))
FONTS = os.environ.get("ICONIC_FONTS", "/tmp/claude-0/-home-user-open-shi/5b6bd6d3-d203-5f70-b220-72b16dc165ce/scratchpad/fonts")
os.makedirs(work, exist_ok=True); W, H = 1280, 720
HOPE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brand", "hope_wordmark.json")))   # official HOPE logo (vector) from the HOPE Style Guide
HB = HOPE["bbox"]; HVB = f"{HB[0]} {HB[1]} {HB[2] - HB[0]} {HOPE['tag_bbox'][3] - HB[1]}"; HOPE_W = 244; HOPE_H = round(HOPE_W * (HOPE["tag_bbox"][3] - HB[1]) / (HB[2] - HB[0]))
HOPE_MAGENTA = "#9F2278"   # HOPE magenta, sampled from the Style Guide cover frame
rng = np.random.default_rng(11)

def grade(im, contrast=1.04, color=1.05, sharp=(1.0, 45)):
    im = ImageEnhance.Contrast(im).enhance(contrast); im = ImageEnhance.Color(im).enhance(color)
    return im.filter(ImageFilter.UnsharpMask(radius=sharp[0], percent=sharp[1], threshold=2))

def blur1d(a, r):   # vertical/horizontal smoothing of an edge strip via PIL
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)[None] if a.ndim == 2 else a.astype(np.uint8)); return im.filter(ImageFilter.GaussianBlur(r))

src = Image.open(photo).convert("RGB")
if variant == "A":
    s, dx, dy = 0.84, 230, 0                        # scale; where the photo's top-left lands on the canvas
    im = grade(src.resize((round(src.width * s), round(src.height * s)), Image.LANCZOS)); a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]; canvas = np.zeros((H, W, 3), np.float32)
    # backdrop extension: smoothed edge colour of the real backdrop, plus matching grain
    left = np.asarray(blur1d(a[:, :10].mean(1)[:, None, :].repeat(8, 1), 10))[:, 0, :].astype(np.float32)          # (h,3) per-row colour at the left edge
    top = np.asarray(blur1d(a[:6].mean(0)[None].repeat(8, 0), 10))[0].astype(np.float32)                           # (w,3) per-column colour at the top edge
    canvas[:] = a[0, 0]
    canvas[dy:, :dx] = left[: H - dy, None, :]
    canvas[:dy, dx:] = top[None, : W - dx, :]
    canvas[:dy, :dx] = left[0]
    canvas += rng.normal(0, 1.4, canvas.shape).astype(np.float32)
    ph, pw = min(H - dy, h), min(W - dx, w)
    wx = np.clip((np.arange(pw) / 28.0), 0, 1)[None, :, None]; wy = np.clip((np.arange(ph) / 28.0), 0, 1)[:, None, None]   # feather the seam into the real pixels
    wgt = np.minimum(np.maximum(wx, 0) + 0, 1) * 0 + np.minimum(wx + 0, 1) * np.minimum(wy + 0, 1)
    region = canvas[dy:dy + ph, dx:dx + pw]; canvas[dy:dy + ph, dx:dx + pw] = region * (1 - wgt) + a[:ph, :pw] * wgt
    out = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
else:
    s = H / src.height; im = src.resize((round(src.width * s), H), Image.LANCZOS)
    im = grade(im, 1.05, 1.04, (1.6, 70)); crop_x = 30
    a = np.asarray(im.crop((crop_x, 0, crop_x + W, H))).astype(np.float32) + rng.normal(0, 2.0, (H, W, 1)).astype(np.float32) + rng.normal(0, 1.0, (H, W, 3)).astype(np.float32)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
photo_png = f"{work}/photo_{variant}.png"; out.save(photo_png)

css = f"""@font-face{{font-family:PF;src:url('file://{FONTS}/PlayfairDisplay_700Bold.ttf');font-weight:700}}
@font-face{{font-family:PFI;src:url('file://{FONTS}/PlayfairDisplay_500Medium_Italic.ttf')}}
@font-face{{font-family:MS;src:url('file://{FONTS}/Montserrat_600SemiBold.ttf');font-weight:600}}
html,body{{margin:0;padding:0}} body{{position:relative;overflow:hidden;width:{W}px;height:{H}px;background:#2c1230}} .abs{{position:absolute}}
.kick{{font-family:MS;font-weight:600;color:#D6B060;white-space:nowrap;letter-spacing:8px;font-size:30px}}
.head{{font-family:PF;font-weight:700;color:#FAEED6;font-size:88px;line-height:94px;white-space:nowrap;text-shadow:0 2px 20px rgba(20,10,22,.55)}}
.her{{font-family:PFI;color:#D6B060;font-size:142px;line-height:120px;display:block;margin-top:6px;text-shadow:0 2px 20px rgba(20,10,22,.5)}}"""
body = f"""<img class="abs" src="file://{photo_png}" style="left:0;top:0;width:{W}px;height:{H}px">
<img class="abs" src="file://{KIT}/thumbnails/thumbnail-overlay_A_left-wash.png" style="left:0;top:0">
<svg class="abs" style="left:60px;top:36px" width="{HOPE_W}" height="{HOPE_H}" viewBox="{HVB}"><g fill="#FAEED6"><path d="{HOPE['word']}"/><path d="{HOPE['tag']}"/></g></svg>
<div class="abs" style="left:60px;top:{36 + HOPE_H + 14}px;width:{HOPE_W}px;height:4px;background:{HOPE_MAGENTA}"></div>
<div class="abs kick" style="left:60px;top:{36 + HOPE_H + 38}px">CECE WINANS</div>
<div class="abs head" style="left:58px;top:{36 + HOPE_H + 80}px">Before the<br>World Knew<span class="her">Her</span></div>
<div class="abs" style="left:60px;top:566px;width:5px;height:86px;background:#D6B060"></div>
<div class="abs kick" style="left:86px;top:566px;font-size:24px;letter-spacing:7px">EPISODE ONE</div>
<img class="abs" src="file://{KIT}/logos-png/ICONIC_logo_horizontal_for-dark-bg.png" style="left:84px;top:604px;width:340px">
<div class="abs" style="left:0;bottom:0;width:{W}px;height:10px;background:{HOPE_MAGENTA}"></div>"""
html = f"{work}/thumb_{variant}.html"; open(html, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>")
json.dump([dict(src=html, out=f"{work}/thumbnail_{variant}.jpg", w=W, h=H, type="html", format="jpeg", quality=92)], open(f"{work}/jobs_{variant}.json", "w")); print("wrote", html)
