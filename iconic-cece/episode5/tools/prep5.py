"""prep5.py: cut every footage window the plan uses into $EP/clips/ (30 fps; double-exposure fills in black and white, the CBS windows in colour with the
broadcast's own lower-third strip cropped off).  Runs four ffmpeg jobs at a time; skips files that already exist.
  python3 prep5.py"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e5common import EP, BROLL, INTERVIEWS

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])

def main():
    TL = json.load(open(f"{EP}/timeline.json")); out = f"{EP}/clips"; os.makedirs(out, exist_ok=True); jobs = []
    for key, j in TL["clipjobs"].items():
        dst = f"{out}/{key}.mp4"
        if os.path.exists(dst): continue
        vf = f"setpts=(PTS-STARTPTS)/{j['speed']},fps=30,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,format=gray,format=yuv420p"
        jobs.append(["ffmpeg", "-v", "error", "-y", "-ss", f"{j['ss']:.3f}", "-t", f"{j['dur']:.3f}", "-i", f"{BROLL}/{j['file']}", "-an", "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-g", "30", "-bf", "0", dst])
    parts = [f"{INTERVIEWS}/V01_cbs_mornings_tina_knowles_oprah_part00.mp4", f"{INTERVIEWS}/V01_cbs_mornings_tina_knowles_oprah_part01.mp4"]
    p0 = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", parts[0]], capture_output=True, text=True).stdout)
    for key, j in TL["cbs_clips"].items():
        dst = f"{out}/{key}.mp4"
        if os.path.exists(dst): continue
        src, ss = (parts[0], j["ss"]) if j["ss"] + j["dur"] <= p0 else (parts[1], j["ss"] - p0)
        assert ss >= 0, key
        jobs.append(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{j['dur']:.3f}", "-i", src, "-an", "-vf", "fps=30,crop=1920:770:0:0", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-g", "30", "-bf", "0", "-pix_fmt", "yuv420p", dst])
    print(len(jobs), "clips to cut")
    with ThreadPoolExecutor(4) as ex: list(ex.map(run, jobs))
    print("done")

if __name__ == "__main__": main()
