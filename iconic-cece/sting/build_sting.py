"""ICONIC: HER STORY intro / outro stings - frame-exact HTML animation (rendered with Chromium by render.js).
usage: python3 build_sting.py <intro|outro> <16x9|9x16> <work_dir>   ->  <work_dir>/<kind>_<aspect>.html  (+ .json with size/duration)
The logo letters are the kit's own outlined glyphs (brand/svgtext.py), so the lockup is identical to the PNG/SVG logos."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brand"))
from svgtext import PF_B, PF_I, FONTS
kind, aspect, work = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(work, exist_ok=True)
HOPE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brand", "hope_wordmark.json")))
S1, T1, S2, T2 = 200, 0.113, 130, 0.066          # same numbers as brand/build_logos.py

def letters(face, text, size, tracking, x0, base):
    out = []; x = x0
    for ch in text:
        adv = face.adv(ch, size)
        if ch != " ": out.append(dict(d=face.path(ch, size, x, base, 0.0, prec=1), cx=x + adv / 2, cy=base - face.cap * size / 2))
        x += adv + tracking * size
    return out

def stacked():
    b, i = PF_B(), PF_I(); w1, w2 = b.width("ICONIC", S1, T1), i.width("HER STORY", S2, T2); PAD = 36
    W = max(w1, w2) + 2 * PAD; cap1, cap2 = b.cap * S1, i.cap * S2; y1 = PAD + cap1; y2 = y1 + 40 + cap2; hy = y2 + 46
    return dict(W=W, H=hy + PAD, ico=letters(b, "ICONIC", S1, T1, (W - w1) / 2, y1), her=letters(i, "HER STORY", S2, T2, (W - w2) / 2, y2),
                hair=[W / 2 - 0.15 * W, hy, W / 2 + 0.15 * W, hy], icoBox=[(W - w1) / 2, y1 - cap1, w1, cap1])

def horizontal():
    b, i = PF_B(), PF_I(); S2h = 124; w1, w2 = b.width("ICONIC", S1, T1), i.width("HER STORY", S2h, T2); cap1, cap2 = b.cap * S1, i.cap * S2h; PAD = 36; gap = 48
    W = PAD * 2 + w1 + gap * 2 + 3 + w2; H = PAD * 2 + cap1; y1 = PAD + cap1; y2 = y1 - (cap1 - cap2) / 2; xd = PAD + w1 + gap
    return dict(W=W, H=H, ico=letters(b, "ICONIC", S1, T1, PAD, y1), her=letters(i, "HER STORY", S2h, T2, xd + 3 + gap, y2),
                hair=[xd, PAD + cap1 * .06, xd, y1 - cap1 * .06], icoBox=[PAD, y1 - cap1, w1, cap1])

size = (1920, 1080) if aspect == "16x9" else (1080, 1920)
dur = {"intro": 8.4, "outro": 12.8}[kind]
cfg = dict(kind=kind, aspect=aspect, W=size[0], H=size[1], dur=dur, stacked=stacked(), horiz=horizontal(),
           hope=dict(word=HOPE["word"], tag=HOPE["tag"], bbox=HOPE["bbox"], tagbox=HOPE["tag_bbox"]))
tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sting_template.html")).read()
html = tpl.replace("__FONTS__", FONTS).replace("__GRAIN__", "file://" + os.path.abspath(os.path.join(os.path.dirname(__file__), "grain.png"))).replace("__CFG__", json.dumps(cfg))
open(f"{work}/{kind}_{aspect}.html", "w").write(html); json.dump(dict(w=size[0], h=size[1], dur=dur), open(f"{work}/{kind}_{aspect}.json", "w")); print(kind, aspect, size, dur, "s")
