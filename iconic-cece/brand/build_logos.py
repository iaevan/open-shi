"""ICONIC: HER STORY logo suite -> SVG (outlined text). usage: python3 build_logos.py <out_dir>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgtext import PF_B, PF_I, MS

GOLD, CREAM, PLUM, MAGENTA, INK = "#D6B060", "#FAEED6", "#4A2048", "#B2206F", "#140A16"   # MAGENTA = HOPE magenta (HOPE 20 media kit)
HOPE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hope_wordmark.json")))   # official wordmark, vector
PALETTES = {
    "gold-cream": dict(ico=GOLD, her=CREAM, hair=GOLD, tag=GOLD, pres=CREAM, hope=CREAM, bg=PLUM, ring=GOLD, mono=CREAM),   # for dark / plum backgrounds
    "plum-magenta": dict(ico=PLUM, her=MAGENTA, hair=MAGENTA, tag=MAGENTA, pres=PLUM, hope=MAGENTA, bg=PLUM, ring=GOLD, mono=CREAM),  # for light backgrounds
    "white":      dict(ico="#FFFFFF", her="#FFFFFF", hair="#FFFFFF", tag="#FFFFFF", pres="#FFFFFF", hope="#FFFFFF", bg="#FFFFFF", ring="#FFFFFF", mono="#FFFFFF"),
    "black":      dict(ico="#000000", her="#000000", hair="#000000", tag="#000000", pres="#000000", hope="#000000", bg="#000000", ring="#000000", mono="#000000"),
}
S1, T1, S2, T2, PAD = 200, 0.113, 130, 0.066, 36     # ICONIC size/tracking, HER STORY size/tracking, clear-space padding

def stacked(tagline=False):
    b, i, m = PF_B(), PF_I(), MS()
    w1, w2 = b.width("ICONIC", S1, T1), i.width("HER STORY", S2, T2)
    W = max(w1, w2) + 2 * PAD; cap1, cap2 = b.cap * S1, i.cap * S2
    y1 = PAD + cap1; y2 = y1 + 40 + cap2; hy = y2 + 46
    parts = [("ico", b.path("ICONIC", S1, (W - w1) / 2, y1, T1)), ("her", i.path("HER STORY", S2, (W - w2) / 2, y2, T2)),
             ("hairline", (W / 2 - 0.15 * W, hy, W / 2 + 0.15 * W, hy))]
    H = hy + PAD
    if tagline:
        t = "Bold.  Brilliant.  Beautiful."; lab = "PRESENTED BY"; med = "MEDIA GROUP"
        wt, wl, wm = i.width(t, 46, 0.03), m.width(lab, 17, 0.34), m.width(med, 14, 0.5)
        hw = 190.0; hs = hw / (HOPE["bbox"][2] - HOPE["bbox"][0]); hh = (HOPE["bbox"][3] - HOPE["bbox"][1]) * hs
        W = max(W, hw + 2 * PAD); ty = hy + 78; ly = ty + 74; hy2 = ly + 24; my = hy2 + hh + 28
        parts[0] = ("ico", b.path("ICONIC", S1, (W - w1) / 2, y1, T1)); parts[1] = ("her", i.path("HER STORY", S2, (W - w2) / 2, y2, T2))
        parts[2] = ("hairline", (W / 2 - 0.15 * (W - 2 * PAD), hy, W / 2 + 0.15 * (W - 2 * PAD), hy))
        parts += [("tag", i.path(t, 46, (W - wt) / 2, ty, 0.03, prec=0)), ("pres", m.path(lab, 17, (W - wl) / 2, ly, 0.34, prec=0)),
                  ("hopeword", ((W - hw) / 2, hy2, hs)), ("pres", m.path(med, 14, (W - wm) / 2, my, 0.5, prec=0))]
        H = my + PAD
    return W, H, parts

def horizontal():
    b, i = PF_B(), PF_I(); S2h = 124
    w1, w2 = b.width("ICONIC", S1, T1), i.width("HER STORY", S2h, T2); cap1, cap2 = b.cap * S1, i.cap * S2h
    gap = 48; W = PAD * 2 + w1 + gap * 2 + 3 + w2; H = PAD * 2 + cap1; y1 = PAD + cap1; y2 = y1 - (cap1 - cap2) / 2
    xd = PAD + w1 + gap
    return W, H, [("ico", b.path("ICONIC", S1, PAD, y1, T1)), ("hairline", (xd, PAD + cap1 * .06, xd, y1 - cap1 * .06)),
                  ("her", i.path("HER STORY", S2h, xd + 3 + gap, y2, T2))]

def monogram(filled=True):
    b = PF_B(); S = 600; wI, wD = b.adv("I", S), b.adv(".", S); tr = 0.03 * S
    x0 = 500 - (wI + tr + wD) / 2 + 8; base = 500 + b.cap * S / 2
    parts = []
    if filled: parts.append(("disc", (500, 500, 500)))
    parts += [("ring", (500, 500, 478, 9)), ("ring2", (500, 500, 452, 2.5)),
              ("mono", b.path("I", S, x0, base)), ("dot", b.path(".", S, x0 + wI + tr, base))]
    return 1000, 1000, parts

def svg(layout, pal, title, hair_w=3.2):
    W, H, parts = layout; out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" width="{W:.0f}" height="{H:.0f}" role="img" aria-label="{title}"><title>{title}</title>']
    for role, data in parts:
        if role in ("ico", "her", "tag", "pres", "mono"): out.append(f'<path fill="{pal[role]}" d="{data}"/>')
        elif role == "dot": out.append(f'<path fill="{pal["ring"]}" d="{data}"/>')
        elif role == "hopeword":
            x, y, k = data; out.append(f'<g fill="{pal["hope"]}" transform="translate({x:.1f} {y:.1f}) scale({k:.4f}) translate(-{HOPE["bbox"][0]} -{HOPE["bbox"][1]})"><path d="{HOPE["word"]}"/></g>')
        elif role == "hairline":
            x1, y1, x2, y2 = data; out.append(f'<path stroke="{pal["hair"]}" stroke-width="{hair_w}" stroke-linecap="butt" d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}"/>')
        elif role == "disc": out.append(f'<circle cx="500" cy="500" r="500" fill="{pal["bg"]}"/>')
        elif role == "ring": out.append(f'<circle cx="{data[0]}" cy="{data[1]}" r="{data[2]}" fill="none" stroke="{pal["ring"]}" stroke-width="{data[3]}"/>')
        elif role == "ring2": out.append(f'<circle cx="{data[0]}" cy="{data[1]}" r="{data[2]}" fill="none" stroke="{pal["ring"]}" stroke-width="{data[3]}" opacity=".7"/>')
    out.append("</svg>"); return "".join(out)

FILES = [  # (basename, layout factory, palette, title)
    ("ICONIC_logo_stacked_for-dark-bg", lambda: stacked(), "gold-cream", "ICONIC: HER STORY"),
    ("ICONIC_logo_stacked_for-light-bg", lambda: stacked(), "plum-magenta", "ICONIC: HER STORY"),
    ("ICONIC_logo_stacked_white", lambda: stacked(), "white", "ICONIC: HER STORY"),
    ("ICONIC_logo_stacked_black", lambda: stacked(), "black", "ICONIC: HER STORY"),
    ("ICONIC_logo_horizontal_for-dark-bg", lambda: horizontal(), "gold-cream", "ICONIC: HER STORY"),
    ("ICONIC_logo_horizontal_for-light-bg", lambda: horizontal(), "plum-magenta", "ICONIC: HER STORY"),
    ("ICONIC_logo_horizontal_white", lambda: horizontal(), "white", "ICONIC: HER STORY"),
    ("ICONIC_logo_tagline_presented-by_for-dark-bg", lambda: stacked(True), "gold-cream", "ICONIC: HER STORY, Bold. Brilliant. Beautiful. Presented by HOPE Media Group"),
    ("ICONIC_logo_tagline_presented-by_for-light-bg", lambda: stacked(True), "plum-magenta", "ICONIC: HER STORY, Bold. Brilliant. Beautiful. Presented by HOPE Media Group"),
    ("ICONIC_monogram_plum-badge", lambda: monogram(True), "gold-cream", "ICONIC monogram"),
    ("ICONIC_monogram_outline_for-dark-bg", lambda: monogram(False), "gold-cream", "ICONIC monogram"),
]

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, fac, pal, title in FILES:
        s = svg(fac(), PALETTES[pal], title); open(f"{out}/{name}.svg", "w").write(s)
        print(f"{name:55s} {len(s)/1024:6.1f} KB")
