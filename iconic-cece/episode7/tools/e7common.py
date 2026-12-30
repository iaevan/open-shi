"""Shared paths and palette for the Episode Seven builder (Ms. Pat).  Sources live under $ICONIC_WORK/ep7 (downloaded from the Drive folder and the two Dropbox links in the brief)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WORK = os.environ.get("ICONIC_WORK", "/tmp/claude-0/s/758651711873/scratchpad")
EP = f"{WORK}/ep7"
DRIVE = f"{EP}/drive"                                   # the Drive folder "Episode 07 - Ms. Pat" (scripts, brief, Photos - Collection)
HEADS_SRC = f"{EP}/dbx_headshots/x"                     # "Pam's approved magazine headshots" (Dropbox)
CLIPS_SRC = f"{EP}/dbx_clips/x"                         # "Pam's magazine clips" (Dropbox): three Ms. Pat Settles It excerpts, 16x9 and 9x16
S5ART = f"{EP}/s5art/f"                                 # Season 5 key art (Drive)
PH = f"{EP}/photos"                                     # working copies of the stills, named H01.. (headshots) and D01.. (Drive collection)
ASR = f"{EP}/asr"; FONTS = f"{WORK}/fonts"; FPS = 30
W, H = map(int, os.environ.get("E7_SIZE", "1920x1080").split("x"))      # the episode is 1920x1080; the trailer also renders 1080x1920 and 1080x1080
STING = {"intro": f"{EP}/sting/ICONIC_HerStory_intro_16x9.mp4", "outro": f"{EP}/sting/ICONIC_HerStory_outro_16x9.mp4"}   # from the Drive folder "06 - Intro and Outro" (video is not in git)
MUSIC = f"{REPO}/sting/music/official/theme_instrumental.mp3"
SFXKIT = f"{WORK}/ext/sfx-kit"
KIT = f"{REPO}/brand/kit"

# brand palette (RGB); BGR versions are made where OpenCV needs them
PLUM = (74, 32, 72); PLUM_DK = (30, 14, 32); CREAM = (250, 238, 214); GOLD = (214, 176, 96); GOLD_DK = (176, 136, 58); INK = (20, 10, 22); MAG = (178, 32, 111)
def bgr(c): return (c[2], c[1], c[0])
