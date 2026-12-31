"""What the film page needs beyond the photographs: the frames of each excerpt it shows, and the lower-third plates.
  ICONIC_WORK=<work> python3 media_prep.py <media_dir>
Reads <media>/timeline.json; writes <media>/clip/<name>/<frame>.jpg (30 fps, numbered by source time) and <media>/lt/<i>.png."""
import glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from PIL import Image
from cards7 import make_lt
from e7common import CLIPS_SRC

media = sys.argv[1]
TL = json.load(open(f"{media}/timeline.json"))
NAMES = {"another": "Another_Man", "safaree": "Safaree", "tommie": "Tommie"}

for sh in TL["shots"]:
    if sh["s"] not in ("dclip", "stv"):
        continue
    p = sh["p"]
    src = glob.glob(f"{CLIPS_SRC}/*{NAMES[p['clip']]}*16x9.mp4")[0]
    first = max(0, round((p["src"] - .2) * 30))
    n = round((sh["t1"] - sh["t0"] + .7) * 30)
    out = f"{media}/clip/{p['clip']}"
    os.makedirs(out, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{first / 30:.4f}", "-i", src, "-vf", "fps=30,scale=1600:900:flags=lanczos",
                    "-frames:v", str(n), "-q:v", "2", "-start_number", str(first), f"{out}/%04d.jpg"], check=True)
    print(sh["id"], p["clip"], first, first + n - 1)

# the one still taken from an excerpt: the judge's chair, printed into a dossier page
os.makedirs(f"{media}/clip", exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "15.4", "-i", glob.glob(f"{CLIPS_SRC}/*Tommie*16x9.mp4")[0], "-frames:v", "1", "-q:v", "2", f"{media}/clip/still_judge.jpg"], check=True)

os.makedirs(f"{media}/lt", exist_ok=True)
for i, l in enumerate(TL["lower_thirds"]):
    Image.fromarray(make_lt(l["l1"], l["l2"])).save(f"{media}/lt/{i}.png")
print(len(TL["lower_thirds"]), "lower thirds")
