"""Trailer thumbnail (1280x720) for Episode Five (Tina Knowles), built in code from two supplied pictures + the brand kit + the HOPE logo.  No generated imagery.
The series' thumbnail layout (plum text panel on the left: HOPE logo, name, two-line headline, chip, ICONIC logo, magenta base bar) with the chip
"TRAILER · EPISODE FIVE"; on the right the trailer's own motif on the light table: her 2025 portrait and the Matriarch cover as prints, the tailor's tape of
her ages lying across them, the loupe on 70, one gold catalogue mark on 71.  Composited in float, quantised once with a TPDF dither (16-bit PNG master, 8-bit PNG and JPEG).
  python3 make_thumb_trailer5.py <out.jpg>
Pictures: P10 Tina Knowles, 2025 (Harper's Bazaar) and the Matriarch cover (Penguin Random House / One World)."""
import json, os, subprocess, sys, math
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from e5common import EP, PHOTOS, FONTS, KIT, REPO, INK, GOLD, GOLD_DK
import lt
out = sys.argv[1]; Wc, Hc = 1280, 720
work = f"{EP}/thumb_trailer"; os.makedirs(work, exist_ok=True)
HOPE = json.load(open(os.path.join(REPO, "brand", "hope_wordmark.json")))
HB = HOPE["bbox"]; HVB = f"{HB[0]} {HB[1]} {HB[2] - HB[0]} {HOPE['tag_bbox'][3] - HB[1]}"; HOPE_W = 244; HOPE_H = round(HOPE_W * (HOPE["tag_bbox"][3] - HB[1]) / (HB[2] - HB[0])); MAG = "#9F2278"
ss = lambda x: np.clip(x, 0, 1) ** 3 * (np.clip(x, 0, 1) * (np.clip(x, 0, 1) * 6 - 15) + 10)

# ---------------------------------------------------------------- the text layer (transparent page)
css = f"""@font-face{{font-family:PF;src:url('file://{FONTS}/PlayfairDisplay_700Bold.ttf');font-weight:700}}
@font-face{{font-family:PFI;src:url('file://{FONTS}/PlayfairDisplay_500Medium_Italic.ttf')}}
@font-face{{font-family:MS;src:url('file://{FONTS}/Montserrat_600SemiBold.ttf');font-weight:600}}
html,body{{margin:0;padding:0;background:transparent !important}} body{{position:relative;overflow:hidden;width:{Wc}px;height:{Hc}px}} .abs{{position:absolute}}
.kick{{font-family:MS;font-weight:600;color:#D6B060;white-space:nowrap;letter-spacing:8px;font-size:30px}}
.chip{{font-family:MS;font-weight:600;color:#FAEED6;background:#9F2278;font-size:22px;letter-spacing:5px;padding:12px 20px 11px 24px;white-space:nowrap;border-radius:2px}}
.head{{font-family:PF;font-weight:700;color:#FAEED6;font-size:57px;line-height:66px;white-space:nowrap;text-shadow:0 2px 20px rgba(20,10,22,.55)}}
.seen{{font-family:PFI;color:#D6B060;font-size:92px;line-height:96px;display:block;margin-top:6px;margin-left:-4px;text-shadow:0 2px 20px rgba(20,10,22,.5)}}"""
y_k = 36 + HOPE_H + 38
body = f"""<svg class="abs" style="left:60px;top:36px" width="{HOPE_W}" height="{HOPE_H}" viewBox="{HVB}"><g fill="#FAEED6"><path d="{HOPE['word']}"/><path d="{HOPE['tag']}"/></g></svg>
<div class="abs" style="left:60px;top:{36 + HOPE_H + 14}px;width:{HOPE_W}px;height:4px;background:{MAG}"></div>
<div class="abs kick" style="left:60px;top:{y_k}px">TINA KNOWLES</div>
<div class="abs head" id="head" style="left:58px;top:{y_k + 52}px">The Woman Behind<span class="seen">the Matriarch</span></div>
<div class="abs chip" style="left:60px;top:556px">TRAILER  ·  EPISODE FIVE</div>
<img class="abs" src="file://{KIT}/logos-png/ICONIC_logo_horizontal_for-dark-bg.png" style="left:60px;top:618px;width:340px">
<div class="abs" style="left:0;bottom:0;width:{Wc}px;height:10px;background:{MAG}"></div>"""
html_t = f"{work}/thumb_text.html"; open(html_t, "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>")
text_png = f"{work}/thumb_text.png"; json.dump([dict(src=html_t, out=text_png, w=Wc, h=Hc, type="html", format="png")], open(f"{work}/jobs_t.json", "w"))
env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
subprocess.run(["node", os.path.join(REPO, "brand", "raster.js"), f"{work}/jobs_t.json"], check=True, env=env)

# ---------------------------------------------------------------- the light table (rendered at 1920x1080 by the film's own engine, then reduced)
import world5
P = lambda f: cv2.imread(f"{PHOTOS}/{f}")
im10 = P("P10_tina_knowles_harpers_bazaar_2025.jpg")[:, :1225]                       # the portrait half of the 2025 picture (its right half is the book cover)
t10 = lt.make_print(im10); p10 = lt.Obj(t10, 300, -40, 2.2, 880 / t10.shape[0], 1.2, "p10")
btex, bs = world5.make_book(world5.P2("IMG_5993.PNG"), h_wu=660); book = lt.Obj(btex, 830, 120, -6.0, bs, 1.6, "cover")
tp = world5.tape_segment(65.5, 75.5); tape = lt.Obj(tp, 470, 400, -7.0, world5.TSC, .8, "tape")
objs = [book, p10, tape]
cam = lt.Cam(0, 0, 1.0)
lt.TABLE_RECT = [-40, -1400, 3000, 1400]
fr = lt.render_world(cam, objs)
# the loupe on 70, a catalogue mark on 71
def on_tape(age): return cam.w2s(*tape.frac2w((age - 65.5) / 10 * (tape.w0 - 6) / tape.w0 + 3 / tape.w0, .5))
lx, ly = on_tape(70.0); lt.loupe(fr, cam, objs, lx, ly + 2, 104, M=1.9)
ax, ay = on_tape(71.0); ay -= 28
lt.circle(fr, (ax, ay), 7, GOLD_DK, fill=True); lt.circle(fr, (ax, ay), 22, GOLD_DK, 3.2)
lt.line(fr, (ax + 16, ay - 16), (ax + 64, ay - 64), GOLD_DK, 3.2); lt.line(fr, (ax + 64, ay - 64), (ax + 104, ay - 64), GOLD_DK, 3.2)
lt.rect(fr, ax + 112, ay - 98, ax + 112 + lt.text_w("AGE 71", "JetBrainsMono-Medium", 27, .03) + 26, ay - 98 + 48, (250, 247, 240), .9)
lt.put_text(fr, "AGE 71", "JetBrainsMono-Medium", 27, ax + 124, ay - 89, INK, track=.03)
cv2.imwrite(f"{work}/table_full.png", np.clip(fr * 255, 0, 255).astype(np.uint8))
# crop the right part of the frame into the thumbnail's photo side
X0, X1 = 560, 1280; crop_w = int((X1 - X0) / Hc * 1080); cx0 = 1920 - crop_w - 0
tab = cv2.resize(fr[:, cx0:cx0 + crop_w], (X1 - X0, Hc), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float64)   # RGB float
# ---------------------------------------------------------------- base: brand plum field, the table flush right, feathered into the plum
plum = np.asarray(Image.open(os.path.join(KIT, "video", "background_plum_1920x1080.jpg")).convert("RGB")).astype(np.float32) / 255
plum = cv2.resize(cv2.resize(plum, (48, 27), interpolation=cv2.INTER_AREA), (Wc, Hc), interpolation=cv2.INTER_CUBIC).astype(np.float64)
base = plum.copy(); PW = X1 - X0; wgt = ss(np.arange(PW) / 70.0)[None, :, None]; base[:, X0:] = plum[:, X0:] * (1 - wgt) + tab * wgt
xs = np.arange(Wc, dtype=np.float64); wa = (0.93 * (1 - ss((xs - 250) / (900 - 250))))[None, :, None]
base = base * (1 - wa) + np.array([38, 16, 40], np.float64)[None, None, :] / 255 * wa
yy = np.arange(Hc, dtype=np.float64)[:, None, None]; base = base * (1 - .10 * ss((yy - 520) / 200))     # settle the bottom into the base bar
img = np.clip(base, 0, 1)
# ---------------------------------------------------------------- type on top, then quantise once
t = np.asarray(Image.open(text_png).convert("RGBA")).astype(np.float64) / 255; ta = t[..., 3:4]
img = np.clip(img * (1 - ta) + t[..., :3] * ta, 0, 1)
stem = os.path.splitext(out)[0]
cv2.imwrite(stem + "_16bit.png", np.round(img[..., ::-1] * 65535).astype(np.uint16))
rng2 = np.random.default_rng(11); dth = (rng2.random(img.shape) - rng2.random(img.shape))
img8 = np.clip(np.round(img * 255 + dth), 0, 255).astype(np.uint8)
Image.fromarray(img8).save(stem + ".png", optimize=True); Image.fromarray(img8).save(out, quality=97, subsampling=0, optimize=True)
print("wrote", out, "+", stem + ".png", "+", stem + "_16bit.png")
