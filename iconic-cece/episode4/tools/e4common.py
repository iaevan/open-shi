"""Shared paths for the Episode Four builder (assets live under $ICONIC_WORK/ep4)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("ICONIC_WORK", "/tmp/claude-0/-home-user-open-shi/5b6bd6d3-d203-5f70-b220-72b16dc165ce/scratchpad")
EP = f"{WORK}/ep4"; SRC = f"{EP}/src"; ASR = f"{EP}/asr"; FPS = 30
A_MP3, B_MP3 = f"{EP}/audio/intro.mp3", f"{EP}/audio/narration.mp3"
