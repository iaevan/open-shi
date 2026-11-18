"""Print the words (with global start/end seconds) in a window: python3 -I tools/words.py FROM_S TO_S"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sentences import load_all  # noqa: E402

if __name__ == "__main__":
    lo, hi = float(sys.argv[1]), float(sys.argv[2])
    print("  ".join(f"{w['text']}[{w['start']:.2f}-{w['end']:.2f}]" for w in load_all() if lo <= w["start"] <= hi))
