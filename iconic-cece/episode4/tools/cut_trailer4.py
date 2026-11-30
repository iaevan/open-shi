"""cut_trailer4.py: the footage windows of the trailer (trailer4_spec.SHOTS) -> $EP/trailer/clips/<vid>_<ss>.mp4 (native resolution, letterbox / channel bug cropped, 30 fps, video only)."""
import os, re, subprocess, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story4 as S, trailer4_spec as T
from e4common import EP, SRC
os.makedirs(f"{EP}/trailer/clips", exist_ok=True)
def vfile(v): return f"{SRC}/video/" + [x for x in os.listdir(f"{SRC}/video") if x.startswith(v + "_") and x.endswith(".mkv")][0]
def crop_for(vid, f, ss, dur):
    info = S.VID[vid]
    if info.get("auto"):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", f"{ss:.2f}", "-t", f"{min(dur, 3):.2f}", "-i", f, "-vf", "cropdetect=24:2:0", "-f", "null", "-"], capture_output=True, text=True).stderr
        m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", r); return f"crop={':'.join(m[-1])}" if m else None
    return f"crop=iw:floor(ih*{1 - info['bug']:.3f}/2)*2:0:0" if info.get("bug") else None
for sh in T.SHOTS:
    if sh["kind"] != "clip": continue
    out = f"{EP}/trailer/clips/{sh['vid']}_{int(sh['ss'] * 10):06d}.mp4"
    if os.path.exists(out): continue
    f = vfile(sh["vid"]); dur = sh["t1"] - sh["t0"] + 1.2; cr = crop_for(sh["vid"], f, sh["ss"], dur)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sh['ss']:.3f}", "-i", f, "-t", f"{dur:.3f}", "-vf", ",".join(x for x in (cr, "fps=30") if x), "-an", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], check=True); print("cut", out)
