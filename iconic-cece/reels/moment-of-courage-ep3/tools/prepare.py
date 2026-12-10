"""Cut the reel's picture and sound from the Episode 3 film, as timeline.json says.

usage: python3 -I tools/prepare.py <episode.mp4> [ffmpeg]
writes .cache/frames/<seg>/0001.jpg ... (cropped, scaled; one per reel frame) and out/mix.wav (48 kHz stereo).
Picture and sound of a segment may start at different source times (pic_in vs audio_in): the narrated shots are
motion graphics or b-roll, so the picture is moved past the film's own dissolves. The interview (D) is in sync.
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.abspath(sys.argv[1])
FF = sys.argv[2] if len(sys.argv) > 2 else "ffmpeg"
tl = json.load(open(os.path.join(HERE, "timeline.json")))
fps = tl["fps"]
cache = os.path.join(HERE, ".cache")
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)


def run(args):
    subprocess.run([FF, "-v", "error", "-y"] + args, check=True)


parts = []
for s in tl["segments"]:
    n = s["frames"]
    dur = n / fps
    if s["pic_in"] is not None:
        c = tl["crops"][s["shot"]]
        d = os.path.join(cache, "frames", s["id"])
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        run(["-ss", f"{s['pic_in']:.3f}", "-i", src, "-frames:v", str(n),
             "-vf", f"fps={fps},crop={c['w']}:{c['h']}:{c['x']}:{c['y']},scale={c['out'][0]}:{c['out'][1]}:flags=lanczos",
             "-q:v", "2", os.path.join(d, "%04d.jpg")])
        got = len(os.listdir(d))
        assert got == n, f"{s['id']}: {got} frames, wanted {n}"
    # sound: short fades at every join so no click; the end card fades its theme in and out
    fi, fo = (0.25, 0.5) if s["shot"] == "end" else (0.02, 0.03)
    w = os.path.join(cache, f"a_{s['id']}.wav")
    run(["-ss", f"{s['audio_in']:.3f}", "-t", f"{dur:.6f}", "-i", src, "-vn", "-ac", "2", "-ar", "48000",
         "-af", f"apad,atrim=0:{dur:.6f},afade=t=in:d={fi},afade=t=out:st={dur - fo:.6f}:d={fo}", w])
    parts.append(w)

lst = os.path.join(cache, "concat.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
run(["-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s16le", os.path.join(HERE, "out", "mix.wav")])
print("frames and out/mix.wav ready;", sum(s["frames"] for s in tl["segments"]) / fps, "s")
