"""Everything in the film that is not a chapter body: the series stings, the chapter cards, the series title slot and the credits.
  ICONIC_WORK=<work> python3 cards.py <media_dir> <out_dir>
The brand layouts are the series' own (../tools/cards7.py).  Each run of frames is written as <out_dir>/c<first frame>.mp4, encoded
exactly like the chapter bodies (render.mjs), so the film joins without re-encoding."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
import cards7 as cd
from e7common import STING

media, out = sys.argv[1], sys.argv[2]
TL = json.load(open(f"{media}/timeline.json"))
os.makedirs(out, exist_ok=True)
FPS = 30
F = lambda t: int(round(t * FPS))
TAGS = ["-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "15360"]
CODEC = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-g", "30", "-threads", "4"]

CARD = dict(lines=[["Photography", "Portraits supplied by HOPE Media Group"], ["Archival Footage & Key Art", "BET+ (permission pending)"], ["Book Cover", "Ms. American Dream (permission pending)"]],
            note="Individual credits and licensing details appear in the video description.", producers="Angelia Stone & Cheryl Pullins", copyright="\u00a9 2026 HOPE Media Group")
ROLL = [dict(title="PHOTOGRAPHY", lines=["Portraits of Ms. Pat: supplied by HOPE Media Group (approved magazine headshots and photo collection)", "Show and book imagery: rights holders in the video description (permission pending)"]),
        dict(title="ARCHIVAL FOOTAGE", lines=["Ms. Pat Settles It: excerpts supplied for HOPE Magazine, BET+ (permission pending)", "The Ms. Pat Show, Season 5: key art, BET+ (permission pending)"]),
        dict(title="NARRATION", lines=["Cheryl Pullins (voice model supplied by the team)"]),
        dict(title="MUSIC", lines=['"She Is Unapologetically Iconic," the official ICONIC: Her Story theme (instrumental)']),
        dict(title="SOUND", lines=["Sound effects: sfx-kit (CC0)"]),
        dict(title="PICTURE", lines=["Every picture is made in code from the supplied photographs and clips: stained glass, woodcut, halftone and screen print",
                                     "Type: Playfair Display, Montserrat, Alfa Slab One, Cinzel, Big Shoulders", "All typefaces under the SIL Open Font License"]),
        dict(title="SOFTWARE", lines=["lemo-opuscar (style engines), MODNet (cut-outs), YuNet (face finding), FFmpeg, NumPy, OpenCV"])]


def encode(first, count, frame):
    """frame(n) -> uint8 BGR for film frame n"""
    path = f"{out}/c{first:06d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv:out_h_chr_pos=128:out_v_chr_pos=128,format=yuv420p,setsar=1", "-chroma_sample_location", "center", *CODEC, *TAGS, "-r", str(FPS), path], stdin=subprocess.PIPE)
    for n in range(first, first + count):
        p.stdin.write(np.ascontiguousarray(frame(n)).tobytes())
    p.stdin.close()
    assert p.wait() == 0, path
    print(os.path.basename(path), count, "frames", flush=True)


def sting(first, count, which):
    """the series stings are files already: convert their colour matrix and keep their pictures"""
    path = f"{out}/c{first:06d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", STING[which], "-an", "-vf", "fps=30,scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p,tpad=stop_mode=clone:stop_duration=1",
                    "-frames:v", str(count), *CODEC, *TAGS, "-r", str(FPS), path], check=True)
    print(os.path.basename(path), count, "frames (sting)", flush=True)


def faded(fn, shot, first, last, fin=.35, fout=.35):
    def frame(n):
        t = n / FPS
        a = min(1.0, (n - first) / (fin * FPS)) if fin else 1.0
        b = min(1.0, (last - 1 - n) / (fout * FPS)) if fout else 1.0
        return cd.to8(fn(shot, t) * max(0.0, min(a, b)))
    return frame


ch = TL["chapters"]
sting(0, F(ch[0]["card0"]), "intro")
for i, c in enumerate(ch):
    first, last = F(c["card0"]), F(c["body0"])
    encode(first, last - first, faded(cd.render_C, dict(t0=c["card0"], t1=c["body0"], title=c["title"]), first, last))
# the series title slot sits after chapter one: the sign-off is spoken over it
first, last = F(ch[0]["end"]), F(ch[1]["card0"])
encode(first, last - first, faded(cd.render_X, dict(t0=ch[0]["end"], t1=ch[1]["card0"], name_at=TL["name_at"]), first, last, .45, .45))
cred0, roll0, out0 = TL["cred"]
first, last = F(cred0), F(roll0)
encode(first, last - first, faded(cd.render_card, dict(t0=cred0, t1=roll0, props=CARD), first, last, 0, 0))
first, last = F(roll0), F(out0)
encode(first, last - first, faded(cd.render_roll, dict(t0=roll0, t1=out0, sections=ROLL), first, last, .3, .3))
sting(F(out0), F(TL["total"]) - F(out0), "outro")
