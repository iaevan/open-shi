"""Gradient overlays + background as tiny exact SVGs (same numbers as finish_assets.py).  usage: python3 svg_overlays.py <out_dir>"""
import os, sys
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
INK, INK2, GOLD = "#140A16", "#251028", "#D6B060"
def lg(i, color, stops, vertical=True):
    d = 'x1="0" y1="0" x2="0" y2="1"' if vertical else 'x1="0" y1="0" x2="1" y2="0"'
    return f'<linearGradient id="{i}" {d}>' + "".join(f'<stop offset="{o}" stop-color="{color}" stop-opacity="{a}"/>' for o, a in stops) + '</linearGradient>'
def svg(w, h, body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>\n'
BOT = [(0, 0), (.52, .34), (1, .86)]
files = {
 "lower-third_plate.svg": svg(1920, 1080, f'<defs>{lg("b", INK, BOT)}</defs><rect x="0" y="680" width="1920" height="400" fill="url(#b)"/><rect x="118" y="863" width="5" height="106" fill="{GOLD}"/>'),
 "thumbnail-overlay_A_left-wash.svg": svg(1280, 720, f'<defs>{lg("w", INK2, [(0, .96), (.22, .94), (.68, 0), (1, 0)], False)}</defs><rect width="1280" height="720" fill="url(#w)"/>'),
 "thumbnail-overlay_B_top-bottom-scrims.svg": svg(1280, 720, f'<defs>{lg("b", INK, BOT)}{lg("t", INK, [(0, .84), (.55, .55), (1, 0)])}</defs><rect x="0" y="420" width="1280" height="300" fill="url(#b)"/><rect x="0" y="0" width="1280" height="200" fill="url(#t)"/><rect x="60" y="560" width="5" height="96" fill="{GOLD}"/>'),
 "background_plum_1920x1080.svg": svg(1920, 1080, '<defs><radialGradient id="p" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" gradientTransform="translate(960 496.8) scale(1190.4 842.4)"><stop offset="0" stop-color="#7b3b73"/><stop offset=".4" stop-color="#5c2858"/><stop offset="1" stop-color="#2c1230"/></radialGradient></defs><rect width="1920" height="1080" fill="url(#p)"/>'),
}
for n, s in files.items(): open(f"{out}/{n}", "w").write(s); print(n, len(s))
