import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from cards7 import *
from e7common import EP
out = f"{EP}/qa/cards"
sh = dict(t0=0, t1=5, title="Where the laughter was built")
cv2.imwrite(f"{out}/chap.png", to8(render_C(dict(sh), 3.0)))
cv2.imwrite(f"{out}/title.png", to8(render_X(dict(t0=0, t1=5.5, name_at=1.0), 4.0)))
cv2.imwrite(f"{out}/held.png", to8(render_held(dict(t0=0, t1=5), 2.5)))
props = dict(lines=[["Photography", "Portraits supplied by HOPE Media Group"], ["Archival Footage", "BET+ (permission pending)"], ["Book Cover", "Ms. American Dream (permission pending)"]],
             note="Individual credits and licensing details appear in the video description.", producers="Angelia Stone & Cheryl Pullins", copyright="© 2026 HOPE Media Group")
cv2.imwrite(f"{out}/card.png", to8(render_card(dict(t0=0, t1=12, props=props), 8.0)))
roll = dict(t0=0, t1=14, sections=[dict(title="PHOTOGRAPHY", lines=["A line of credits that is quite long and wraps if it is over fifteen hundred pixels wide ok"] * 3), dict(title="SOUND", lines=["Sound effects: sfx-kit (CC0)"])])
cv2.imwrite(f"{out}/roll.png", to8(render_roll(roll, 7.0)))
f = to8(render_C(dict(sh), 3.0)); f = draw_lts(f, 2.0, [dict(t0=0, t1=5, l1="Ms. Pat presiding", l2="Scene from Ms. Pat Settles It (BET+)")]); cv2.imwrite(f"{out}/lt.png", f)
