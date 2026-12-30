"""cut4.py: everything the renderer and the Remotion scenes need, cut from the sources, driven by timeline.json (incremental: existing files are kept).
  clips/<id>.mp4      each footage window at native resolution, letterbox / channel bug cropped, 30 fps, video only (+ <id>.wav for the first-person excerpts)
  mograph/public/...  photos for scenes, chapter backgrounds, waveform portraits, viz/<id>.json (real audio analysis)"""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageFilter
import story4 as S
from e4common import EP, SRC, A_MP3, B_MP3, HERE
TL = json.load(open(f"{EP}/timeline.json")); PUB = os.path.abspath(os.path.join(HERE, "..", "mograph", "public")); os.makedirs(f"{EP}/clips", exist_ok=True)
for d in ("photos", "bg", "viz"): os.makedirs(f"{PUB}/{d}", exist_ok=True)
def vfile(v): return f"{SRC}/video/" + [x for x in os.listdir(f"{SRC}/video") if x.startswith(v + "_") and x.endswith(".mkv")][0]
def crop_for(vid, f, ss, dur):
    info = S.VID[vid]
    if info.get("auto"):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", f"{ss:.2f}", "-t", f"{min(dur, 3):.2f}", "-i", f, "-vf", "cropdetect=24:2:0", "-f", "null", "-"], capture_output=True, text=True).stderr
        m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", r)
        if m: w, h, x, y = map(int, m[-1]); return f"crop={w}:{h}:{x}:{y}"
        return None
    if info.get("bug"): return f"crop=iw:floor(ih*{1 - info['bug']:.3f}/2)*2:0:0"
    return None
def cut(sh):
    out = f"{EP}/clips/{sh['id']}.mp4"
    if os.path.exists(out) and os.path.getsize(out) > 1000: return
    f = vfile(sh["vid"]); dur = sh["t1"] - sh["t0"] + 1.0; cr = crop_for(sh["vid"], f, sh["ss"], dur)
    vf = ",".join([x for x in (cr, "fps=30") if x])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sh['ss']:.3f}", "-i", f, "-t", f"{dur:.3f}", "-vf", vf, "-an", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], check=True)
    if sh.get("bite"): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sh['audio']['ss']:.3f}", "-i", f, "-t", f"{sh['audio']['dur']:.3f}", "-vn", "-ac", "1", "-ar", "48000", f"{EP}/clips/{sh['id']}.wav"], check=True)
clips = [s for s in TL["shots"] if s["k"] == "clip"]
with ThreadPoolExecutor(3) as ex: list(ex.map(cut, clips))
print(f"{len(clips)} footage windows cut")
# ---- photos for scenes + chapter backgrounds
def save_photo(key, name, maxw=1400):
    im = Image.open(f"{SRC}/photos/{S.PH[key][0]}").convert("RGB"); im.thumbnail((maxw, maxw)); im.save(f"{PUB}/photos/{name}.jpg", quality=92)
save_photo("mlle", "mlle"); save_photo("bif", "bif")
for n, key in S.CHAPTER_BG.items():
    im = Image.open(f"{SRC}/photos/{S.PH[key][0]}").convert("RGB"); im.thumbnail((900, 900)); im.save(f"{PUB}/bg/c{n}.jpg", quality=85)
# ---- waveform portraits: a frame of the video, cropped square around her face (centre and size picked by eye: fractions of the frame)
CROP = {"V26@62": (.48, .38, .80), "V24@34": (.45, .50, .85), "V20@145": (.35, .37, .80)}
for sh in TL["shots"]:
    if sh.get("portrait_src"):
        vid, t = sh["portrait_src"].split("@"); f = vfile(vid); tmp = f"{EP}/clips/{sh['id']}_frame.png"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", f, "-frames:v", "1", tmp], check=True)
        im = Image.open(tmp).convert("RGB"); W, H = im.size; fx, fy, fs = CROP[sh["portrait_src"]]; side = int(min(H, fs * H)); x0 = int(min(max(fx * W - side / 2, 0), W - side)); y0 = int(min(max(fy * H - side / 2, 0), H - side))
        im.crop((x0, y0, x0 + side, y0 + side)).resize((900, 900), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 50, 2)).save(f"{PUB}/photos/wave_{sh['id']}.jpg", quality=93)
# ---- real-audio analysis for the waveform scenes
for sh in TL["shots"]:
    v = sh.get("viz")
    if not v: continue
    out = f"{PUB}/viz/{sh['id']}.json"; dur = sh["t1"] - sh["t0"]
    if v.get("src") == "V03": cmd = ["python3", "-I", f"{HERE}/viz.py", f"{SRC}/audio/V03_b_smith_npr_weekend_edition_healthy_southern_2009.mp3", out, "--ss", str(v["ss"]), "--dur", str(v["dur"]), "--lead", str(v["lead"]), "--total", str(dur + 0.5)]
    else: cmd = ["python3", "-I", f"{HERE}/viz.py", A_MP3, out, "--ss", str(v["ss"]), "--dur", str(v["dur"]), "--total", str(dur + 0.5)]
    subprocess.run(cmd, check=True)
    sh["props"]["vizFile"] = f"viz/{sh['id']}.json"
json.dump(TL, open(f"{EP}/timeline.json", "w"), indent=1)
jobs = [dict(id=s["id"], comp=s["comp"], props=s["props"], cues=s.get("cues", {}), dur=round(s["t1"] - s["t0"], 3), out=f"{EP}/mog/{s['id']}.mp4") for s in TL["shots"] if s["k"] == "mog"]; json.dump(jobs, open(f"{EP}/mog_jobs.json", "w"), indent=1)
print("assets ready;", len(jobs), "scenes to render")
