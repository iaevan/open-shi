"""Text -> SVG outlines (so logos need no fonts). Uses fontTools; no kerning (tracking is applied instead)."""
import os
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform
from fontTools.ttLib import TTFont

FONTS = os.environ.get("ICONIC_FONTS", "/tmp/claude-0/-home-user-open-shi/5b6bd6d3-d203-5f70-b220-72b16dc165ce/scratchpad/fonts")
_cache = {}

def _num(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s
def _int(v): return str(int(round(v)))

class Face:
    def __init__(self, name):
        self.f = TTFont(f"{FONTS}/{name}.ttf"); self.gs = self.f.getGlyphSet(); self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm; self.hmtx = self.f["hmtx"]
        self.cap = getattr(self.f["OS/2"], "sCapHeight", 0.7 * self.upm) / self.upm
    def adv(self, ch, size): return self.hmtx[self.cmap[ord(ch)]][0] * size / self.upm
    def width(self, text, size, tracking=0.0):
        return sum(self.adv(c, size) + tracking * size for c in text) - tracking * size
    def path(self, text, size, x, base, tracking=0.0, prec=1):
        """SVG path data of `text` with its baseline at `base`, starting at x."""
        d = []; s = size / self.upm
        for c in text:
            g = self.cmap[ord(c)]
            if c != " ":
                pen = SVGPathPen(self.gs, ntos=_num if prec else _int)
                self.gs[g].draw(TransformPen(pen, Transform(s, 0, 0, -s, x, base)))
                d.append(pen.getCommands())
            x += self.adv(c, size) + tracking * size
        return "".join(d)

def face(name):
    if name not in _cache: _cache[name] = Face(name)
    return _cache[name]

PF_B = lambda: face("PlayfairDisplay_700Bold")
PF_I = lambda: face("PlayfairDisplay_500Medium_Italic")
MS = lambda: face("Montserrat_600SemiBold")
