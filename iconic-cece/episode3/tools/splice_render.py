"""Re-render a few frames of an already rendered part and splice them back without re-encoding the rest.
usage: python3 splice_render.py <part B0..B3> <first frame> <last frame (exclusive)>      (global frame numbers of part B, as in timeline_B.json x 30)
Cuts happen on keyframes of the part file (the encoder is set to -g 60), so the untouched frames are stream-copied."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import EP
name, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); P = f"{EP}/parts"; f = f"{P}/{name}.mp4"
FB = int(json.load(open(f"{EP}/timeline_B.json"))["duration"] * 30); Q = (FB + 3) // 4; k = int(name[1]); start = k * Q; end = min((k + 1) * Q, FB)
pk = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time,flags", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.splitlines()
kf = sorted(int(round(float(l.split(",")[0]) * 30)) for l in pk if "K" in l.split(",")[1])
ka = max([x for x in kf if x <= a - start - 8] or [0]); kb = min([x for x in kf if x >= b - start + 10] + [end - start])
print(f"{name}: frames {start + ka}..{start + kb} re-rendered (keyframes {ka}, {kb})")
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "render2.py"), "--part", "B", "--frames", str(start + ka), str(start + kb), "--crf", os.environ.get("CRF", "20"), "--out", f"{P}/{name}_m.mp4"], check=True, stdout=subprocess.DEVNULL)
# head and tail are stream-copied straight out of the part (concat inpoint/outpoint: no temporary copies, which matters for large high-quality parts)
lines = []
if ka > 0: lines.append(f"file '{f}'\noutpoint {ka / 30:.6f}\n")
lines.append(f"file '{P}/{name}_m.mp4'\n")
if start + kb < end: lines.append(f"file '{f}'\ninpoint {kb / 30:.6f}\n")
open(f"{P}/{name}_list.txt", "w").write("".join(lines))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{P}/{name}_list.txt", "-c", "copy", f"{P}/{name}_new.mp4"], check=True)
n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", f"{P}/{name}_new.mp4"], capture_output=True, text=True).stdout)
assert n == end - start, (n, end - start); os.replace(f"{P}/{name}_new.mp4", f); print(f"{name}: spliced, {n} frames")
