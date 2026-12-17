"""Working copies of the Episode Seven stills, indexed so the story data can name them.
H01..H16  = "Pam's approved magazine headshots" (Dropbox), in file-name order; D01..D07 = the Drive "Photos - Collection"; K01 = Season 5 key art.
Long edge is capped at 3000 px (the Feb 2026 originals are up to 5464x8192); alpha PNGs keep their alpha as H*_a.png.
  python3 -I prep_photos7.py <headshots_dir> <drive_photos_dir> <s5art_dir> <out_dir>"""
import glob, json, os, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
hs, dp, s5, out = sys.argv[1:5]; os.makedirs(out, exist_ok=True); CAP = 3000; man = {}
def save(src, name, alpha=False):
    im = Image.open(src); s = CAP / max(im.size)
    if s < 1: im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    if alpha: im.convert("RGBA").save(f"{out}/{name}.png")
    else: im.convert("RGB").save(f"{out}/{name}.jpg", quality=95)
    man[name] = dict(src=os.path.basename(src), size=im.size, mode=Image.open(src).mode)
jpgs = sorted(f for f in glob.glob(f"{hs}/*.jpg")); pngs = sorted(glob.glob(f"{hs}/*.png"))
for i, f in enumerate(jpgs, 1): save(f, f"H{i:02d}")
for i, f in enumerate(pngs, 1): save(f, f"HA{i:02d}", alpha=True)
for i, f in enumerate(sorted(glob.glob(f"{dp}/*.jp*g")), 1): save(f, f"D{i:02d}")
for i, f in enumerate(sorted(glob.glob(f"{s5}/*.jpg")), 1): save(f, f"K{i:02d}")
json.dump(man, open(f"{out}/manifest.json", "w"), indent=1)
for k, v in man.items(): print(k, v["size"], v["mode"], v["src"])
