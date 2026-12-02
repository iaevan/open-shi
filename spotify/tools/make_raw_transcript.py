"""Plain-text transcript of a whole source video: no cuts, no spelling fixes, times from the start of the video.

usage: python3 -I make_raw_transcript.py <asr.json> <out.txt> "<video name>" [video length in seconds]

<asr.json> is the output of transcribe.py run on the original video. Paragraphs break at the first sentence end
after about 30 s. This is the "read the whole stream first" file; the corrected transcript of the finished episode
comes from make_transcript.py.
"""
import json
import sys

asr, out, name = sys.argv[1], sys.argv[2], sys.argv[3]
length = float(sys.argv[4]) if len(sys.argv) > 4 else None
words = json.load(open(asr))


def hms(x):
    x = int(x)
    return f"{x // 3600}:{x % 3600 // 60:02d}:{x % 60:02d}"


paras, cur, start = [], [], None
for w in words:
    if start is None:
        start = w["start"]
    cur.append(w["text"])
    if w["text"].endswith((".", "?", "!")) and w["end"] - start >= 30:
        paras.append((start, " ".join(cur)))
        cur, start = [], None
if cur:
    paras.append((start, " ".join(cur)))

total = length if length else words[-1]["end"]
head = (f"FULL TRANSCRIPT (automatic, uncorrected) - {name}\n"
        f"Source: the Drive MP4, {hms(total)}. Times are h:mm:ss from the start of that video. "
        "Transcribed with NVIDIA Parakeet TDT 0.6B; names and terms are as the recogniser heard them.\n\n")
open(out, "w").write(head + "\n\n".join(f"[{hms(s)}] {t}" for s, t in paras) + "\n")
print(f"{len(paras)} paragraphs, {len(words)} words, {hms(total)}")
