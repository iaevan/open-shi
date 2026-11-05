"""Cut every footage shot of the timeline out of the sample video as a ready 1080p30 clip.

- trims the scene (0.12 s off both ends to drop the old edit's transition frames)
- slows a clip down (never below 0.7x) if the scene is shorter than the shot needs; the compositor
  holds the last frame for any remainder
- removes black pillar/letter-box bars (detected on the catalog thumbnails) and, when the picture is
  not 16:9, fits it over a blurred, darkened copy of itself instead of leaving black bars
usage: python3 prep_clips.py [--only <shot index>] ; writes WORK/clips/<key>.mp4 and clips.json
"""
import json, os, subprocess, sys, hashlib
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

TL = json.load(open(f"{WORK}/timeline.json"))
SC = json.load(open(f"{WORK}/work/scenes.json"))
PAD_IN, PAD_OUT = 0.30, 0.30          # extra seconds before/after a shot for the dissolves
TRIM = 0.10
WIN = json.load(open(f"{WORK}/windows.json")) if os.path.exists(f"{WORK}/windows.json") else {}

def bars(scene):
    """(x0, y0, x1, y1) of the real picture on the 2560x1440 frame, from the catalog thumbnail."""
    im = cv2.imread(f"{WORK}/work/sc/s{scene:03d}.jpg"); h, w = im.shape[:2]
    mx = im.max(axis=2)
    cols = np.where(mx.max(axis=0) > 3)[0]; rows = np.where(mx.max(axis=1) > 3)[0]
    if len(cols) == 0: return (0, 0, 2560, 1440)
    x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
    k = 2560 / w
    # only treat as bars if substantial (>=4%) and symmetric-ish; otherwise full frame
    bx = (x0 + (w - x1)); by = (y0 + (h - y1))
    ux = (x0 / w > .04 and (w - x1) / w > .04); uy = (y0 / h > .04 and (h - y1) / h > .04)
    X0, X1 = (x0, x1) if ux else (0, w); Y0, Y1 = (y0, y1) if uy else (0, h)
    inset = 3
    return (int((X0 + inset) * k), int((Y0 + inset) * k), int((X1 - inset) * k), int((Y1 - inset) * k))

def job(sh):
    key = clip_key(sh)
    out = f"{CLIPS}/{key}.mp4"
    d = (sh["t1"] - sh["t0"]) + PAD_IN + PAD_OUT
    if "sb" in sh:
        s0 = sh["sb"]["src"][0] - PAD_IN; avail = (sh["sb"]["src"][1] + PAD_OUT) - s0; speed = 1.0
    else:
        a, b = WIN.get(str(sh["ref"]), SC[sh["ref"]]); s0 = a + TRIM + sh.get("off", 0.0); avail = b - TRIM - s0
        speed = sh.get("speed") or 1.0
        if speed == 1.0 and avail < d: speed = max(0.7, avail / d)
    src_len = min(d * speed, avail)
    x0, y0, x1, y1 = bars(sh["ref"]) if "sb" not in sh or True else (0, 0, 2560, 1440)
    cw, ch = x1 - x0, y1 - y0
    crop = f"crop={cw}:{ch}:{x0}:{y0}"
    if abs(cw / ch - 16 / 9) < 0.035:
        graph = f"{crop},scale=1920:1080:flags=lanczos"
    else:
        graph = (f"{crop},split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                 f"boxblur=36:8,eq=brightness=-0.20:saturation=0.9[bg];[b]scale=1920:1080:force_original_aspect_ratio=decrease[fg];"
                 f"[bg][fg]overlay=(W-w)/2:(H-h)/2")
    if speed < 0.999:
        graph += f",setpts=PTS/{speed:.4f},minterpolate=fps=30:mi_mode=blend"
    else:
        graph += ",fps=30"
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.3f}", "-t", f"{src_len:.3f}", "-i", SAMPLE, "-an",
           "-filter_complex", graph, "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-pix_fmt", "yuv420p", "-r", "30", out]
    subprocess.run(cmd, check=True)
    return key, dict(file=out, frames=int(round(src_len / speed * 30)), speed=round(speed, 3), box=[x0, y0, x1, y1], need=round(d, 2), held=src_len / speed < d - 0.05)

def clip_key(sh):
    return hashlib.md5(json.dumps([sh["ref"], round(sh["t0"], 2), round(sh["t1"], 2), sh.get("speed"), sh.get("off"), "sb" in sh]).encode()).hexdigest()[:12]

def clip_shots(tl):
    """all clip shots of the timeline; a montage shot is expanded into one short clip per scene."""
    out = []
    for s in tl["shots"]:
        if s["kind"] == "clip": out.append(s)
        elif s["kind"] == "montage":
            n = len(s["refs"]); dur = (s["t1"] - s["t0"]) / n
            for i, sc in enumerate(s["refs"]):
                out.append(dict(kind="clip", ref=sc, t0=s["t0"] + i * dur, t1=s["t0"] + (i + 1) * dur, off=0.0, montage=True))
    return out

if __name__ == "__main__":
    os.makedirs(CLIPS, exist_ok=True)
    shots = clip_shots(TL)
    info = {}
    with ThreadPoolExecutor(4) as ex:
        for key, meta in ex.map(job, shots):
            info[key] = meta
    json.dump(info, open(f"{WORK}/clips.json", "w"), indent=1)
    held = [k for k, v in info.items() if v["held"]]
    print(len(info), "clips prepared;", len(held), "need a hold at the end;",
          "slowed:", sum(1 for v in info.values() if v["speed"] < 0.999))
    for k, v in info.items():
        if v["box"] != [0, 0, 2560, 1440]: print("  bars removed", v["box"], "(clip", k, ")")
