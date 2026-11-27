"""Audit of the text drawn by render2.py (chapter/film/name cards, lower-thirds, quotes, stacks): every line must sit inside its canvas,
which is the frame (minus a 40 px safe margin) for full-frame layers.  usage: python3 audit_text.py   (exit 1 if anything is clipped)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render2 as R
bad = []; orig = R.draw_tracked
def checked(d, xy, s, fnt, fill, tracking=0, anchor="l"):
    w = R.text_w(fnt, s, tracking); x, y = xy; x0 = x - (w / 2 if anchor == "m" else w if anchor == "r" else 0)
    bb = d.textbbox((x0, y), s, font=fnt); W_, H_ = d.im.size; m = 40 if W_ >= R.W else 4
    if x0 < m or x0 + w > W_ - m or bb[1] < 0 or bb[3] > H_ - (0 if H_ < R.H else 10): bad.append((s, round(x0), round(x0 + w), bb[1], bb[3], W_, H_, R._ctx))
    return orig(d, xy, s, fnt, fill, tracking, anchor)
R.draw_tracked = checked
for part in "AB":
    eng = R.Engine(part)
    for sh in eng.shots:
        if isinstance(sh, R.CardShot): R._ctx = f"{part} {sh.sh['k']} @{sh.sh['t0']:.1f}"; sh.prep()
    for ov in eng.over:
        R._ctx = f"{part} overlay {ov.o['k']} @{ov.o['t0']:.1f}"; ov.build()
for b in bad: print("CLIPPED", repr(b[0]), f"x {b[1]}..{b[2]} y {b[3]}..{b[4]} on {b[5]}x{b[6]}", "|", b[7])
print(f"{len(bad)} clipped line(s)"); sys.exit(1 if bad else 0)
