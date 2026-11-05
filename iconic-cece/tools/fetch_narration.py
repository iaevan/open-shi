"""Download finished Higgsfield narration jobs listed in a manifest.

usage: python3 fetch_narration.py <manifest.json> <out_dir>
manifest: {"<beat index>": {"job": "...", "url": "https://....mp3"}, ...}
Writes <out_dir>/bNN.mp3 (NN = script_data.BEATS id) and prints durations.
"""
import json, subprocess, sys, os, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from script_data import BEATS

man = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for k, v in sorted(man.items(), key=lambda kv: int(kv[0])):
    bid = BEATS[int(k)][0]
    p = f"{out}/{bid}.mp3"
    if not os.path.exists(p):
        urllib.request.urlretrieve(v["url"], p)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                             capture_output=True, text=True).stdout)
    print(bid, f"{d:6.2f}s")
