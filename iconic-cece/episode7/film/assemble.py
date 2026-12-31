"""Join the rendered parts without re-encoding and lay the soundtrack under them.
  python3 assemble.py <timeline.json> <bodies_dir> <cards_dir> <mix.wav> <out.mp4>
Parts are named for their first film frame (b######.mp4 chapter bodies, c######.mp4 stings, cards and credits); they must cover every frame once."""
import glob, json, os, re, subprocess, sys

tl_path, bodies, cards, mix, out = sys.argv[1:6]
total = json.load(open(tl_path))["total"]


def frames(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return int(r.stdout.strip().rstrip(","))


parts = sorted((int(re.search(r"[bc](\d{6})\.mp4$", p).group(1)), p) for d in (bodies, cards) for p in glob.glob(f"{d}/[bc][0-9][0-9][0-9][0-9][0-9][0-9].mp4"))
at = 0
for first, path in parts:
    assert first == at, f"gap or overlap: expected frame {at}, {os.path.basename(path)} starts at {first}"
    at += frames(path)
assert at == int(round(total * 30)), f"{at} frames rendered, the film needs {int(round(total * 30))}"
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
lst = out + ".list.txt"
open(lst, "w").write("".join(f"file '{p}'\n" for _, p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-video_track_timescale", "15360",
                "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-t", str(total), out], check=True)
os.remove(lst)
print(f"wrote {out}: {len(parts)} parts, {at} frames, {total:.2f} s")
