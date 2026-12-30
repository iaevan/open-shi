"""Shared paths and palette for the Episode Five builder (Tina Knowles).  Sources live under $ICONIC_WORK/ep5 (downloaded from the two Drive folders)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WORK = os.environ.get("ICONIC_WORK", "/tmp/claude-0/s/758651711873/scratchpad")
EP = f"{WORK}/ep5"
D1 = f"{EP}/drive1"                                     # "Tina Knowles" research folder (photos, b-roll, interviews, SOURCE_GUIDE.md, assets.json)
D2 = f"{EP}/drive2"                                     # production folder (voice recordings, scripts, extra photos)
PHOTOS = f"{D1}/Photos"; BROLL = f"{D1}/B-Roll"; INTERVIEWS = f"{D1}/Interviews and Sources"; PHOTOS2 = f"{D2}/Photos — Collection"
ASR = f"{EP}/asr"; FONTS = f"{WORK}/fonts"; FPS = 30
W, H = map(int, os.environ.get("E5_SIZE", "1920x1080").split("x"))      # frame size: the episode is 1920x1080; the trailer also renders 1080x1920 and 1080x1080
OPEN_MP3 = f"{EP}/audio/opening.mp3"                    # "ICONIC: HER STORY  Tina Knowles" (the host's opening, 88.5 s)
NARR_MP3 = f"{EP}/audio/narration.mp3"                  # "ElevenLabs_ICONIC_HER_STORY_—_Tina_Knowles.mp3" (the episode narration, 834.8 s)
STING = {"intro": f"{EP}/sting/ICONIC_HerStory_intro_16x9.mp4", "outro": f"{EP}/sting/ICONIC_HerStory_outro_16x9.mp4"}
MUSIC = f"{REPO}/sting/music/official/theme_instrumental.mp3"
SFXKIT = f"{WORK}/ext/sfx-kit"
KIT = f"{REPO}/brand/kit"

# palette (RGB); BGR versions are made where OpenCV needs them
PLUM = (74, 32, 72); PLUM_DK = (30, 14, 32); CREAM = (250, 238, 214); GOLD = (214, 176, 96); GOLD_DK = (176, 136, 58); INK = (30, 18, 32); MAG = (159, 34, 120)
TABLE = (247, 243, 236)                                 # the light table's glow: a warm paper white (the brand cream, lit from below)
def bgr(c): return (c[2], c[1], c[0])
