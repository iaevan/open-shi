"""Check the finished film: length, black frames (only the expected ones), frozen stretches, loudness, and a contact sheet of frames to look at.

    python3 -I iconic/tools/qa.py [video]     ->  prints a report; writes $ICONIC_WORK/out/qa_sheet_*.jpg
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film  # noqa: E402


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main():
    video = sys.argv[1] if len(sys.argv) > 1 else os.path.join(film.OUT, "ICONIC-HerStory-CeCe-Winans.mp4")
    plan = json.load(open(os.path.join(film.BUILD, "plan.json")))
    total = plan["total"]
    d = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]).stdout)
    print(f"duration {d:.2f}s (plan {total}s)")
    # black stretches: expected at the very start/end, around the title and each chapter card
    r = run(["ffmpeg", "-hide_banner", "-i", video, "-vf", "blackdetect=d=0.25:pix_th=0.06", "-an", "-f", "null", "-"])
    blacks = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]
    expect = [(0.0, 0.0)] + [(c["t0"], c["t0"] + c["dur"]) for c in plan["cards"]] + [(plan["title"]["t0"], plan["title"]["t0"] + plan["title"]["dur"]), (total - 2, total)]
    print("black stretches:")
    for a, b in blacks:
        near = any(abs(a - e0) < 2.5 or (e0 - 1 <= a <= e1 + 1) for e0, e1 in expect)
        print(f"  {a:7.2f} - {b:7.2f}  ({b - a:.2f}s)  {'ok' if near else 'UNEXPECTED'}")
    # frozen picture longer than 6 s (cards and holds on a still excepted: those have a slow move or overlays)
    r = run(["ffmpeg", "-hide_banner", "-i", video, "-vf", "freezedetect=n=-55dB:d=5", "-an", "-f", "null", "-"])
    fr = re.findall(r"freeze_start: ([\d.]+)|freeze_duration: ([\d.]+)", r.stderr)
    print("frozen > 5 s:", len(fr) // 2, [x for pair in fr for x in pair if x][:12])
    # loudness
    r = run(["ffmpeg", "-hide_banner", "-i", video, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"])
    tail = r.stderr[r.stderr.rindex("Summary"):]
    print(re.sub(r"\n\s*\n", "\n", tail)[:520])
    # contact sheets: a frame every ~20 s, 6 x 4 per sheet
    times = [i * 20 + 6 for i in range(int(d // 20))]
    for k in range(0, len(times), 24):
        chunk = times[k:k + 24]
        sel = "+".join(f"eq(n,{int(t * 30)})" for t in chunk)
        out = os.path.join(film.OUT, f"qa_sheet_{k // 24}.jpg")
        run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", f"select='{sel}',scale=480:-1,tile=6x4", "-frames:v", "1", "-q:v", "4", out])
        print("sheet", out, [int(t) for t in chunk][:3], "...")


if __name__ == "__main__":
    main()
