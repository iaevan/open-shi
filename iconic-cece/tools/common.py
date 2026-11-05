"""Shared paths, palette and text helpers for the ICONIC: HER STORY builder."""
import os
WORK = os.environ.get("ICONIC_WORK", "/tmp/claude-0/-home-user-open-shi/5b6bd6d3-d203-5f70-b220-72b16dc165ce/scratchpad")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE = f"{WORK}/assets/video/Cece_Winanss.mp4"
IMG = f"{WORK}/assets/images"
FONTS = f"{WORK}/fonts"
SHOTS = f"{WORK}/shots_assets"      # crops / stills cut from the sample
CLIPS = f"{WORK}/clips"             # pre-rendered 1080p30 clip shots
BEATS_DIR = f"{WORK}/narr/beats"
W, H, FPS = 1920, 1080, 30

# palette sampled from the Fall 2026 HOPE cover
PLUM = (74, 32, 72)
MAUVE = (156, 61, 112)
CREAM = (250, 238, 214)
GOLD = (214, 176, 96)
INK = (20, 10, 22)

def font(name, size):
    from PIL import ImageFont
    return ImageFont.truetype(f"{FONTS}/{name}.ttf", size)

PF = lambda s: font("PlayfairDisplay_700Bold", s)
PFI = lambda s: font("PlayfairDisplay_500Medium_Italic", s)
PFR = lambda s: font("PlayfairDisplay_400Regular", s)
MS = lambda s: font("Montserrat_600SemiBold", s)
MM = lambda s: font("Montserrat_500Medium", s)
MB = lambda s: font("Montserrat_700Bold", s)

def text_w(fnt, s, tracking=0):
    return sum(fnt.getlength(c) + tracking for c in s) - tracking if tracking else fnt.getlength(s)

def draw_tracked(draw, xy, s, fnt, fill, tracking=0, anchor="l"):
    """Draw text with letter-spacing; anchor 'l' | 'm' | 'r' on x."""
    x, y = xy
    w = text_w(fnt, s, tracking)
    if anchor == "m": x -= w / 2
    elif anchor == "r": x -= w
    if not tracking:
        draw.text((x, y), s, font=fnt, fill=fill); return w
    for ch in s:
        draw.text((x, y), ch, font=fnt, fill=fill); x += fnt.getlength(ch) + tracking
    return w
