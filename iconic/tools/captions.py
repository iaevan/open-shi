"""Write the film's subtitles (SRT) from the narration script and its word timings, plus CeCe's sound bites.

    python3 -I iconic/tools/captions.py     ->  $ICONIC_WORK/out/captions.srt

The words are the script's own (spelling and punctuation as written), their times come from the aligned transcription of the finished narration.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film  # noqa: E402

NUMS = {"twenty twenty-five": "2025", "twenty twenty-six": "2026", "nineteen ninety-five": "1995", "nineteen eighties": "1980s", "two thousand six": "2006"}


def fmt(t):
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def beat_words(A, bid):
    stoks, times = A._beat(bid)
    raw = re.findall(r"\S+", film.BEAT_TEXT[bid])
    out, k = [], 0
    for w in raw:
        n = len(film.norm_tokens(w))
        if n == 0:
            out.append((w, None))
            continue
        out.append((w, times[k] if k < len(times) else times[-1]))
        k += n
    # words with no tokens (e.g. a lone dash) take the previous time
    last = None
    fixed = []
    for w, t in out:
        if t is None:
            t = last if last is not None else 0.0
        fixed.append((w, t))
        last = t
    return fixed


def cues_for(words, end_t, max_chars=74, max_dur=6.5):
    cues, cur = [], []
    def flush(nxt_start):
        if not cur:
            return
        text = " ".join(w for w, _ in cur)
        a = cur[0][1]
        b = min(max(cur[-1][1] + 0.45, a + 0.8), nxt_start - 0.02 if nxt_start else end_t)
        cues.append((a, max(b, a + 0.5), text))
    for i, (w, t) in enumerate(words):
        cur.append((w, t))
        text = " ".join(x for x, _ in cur)
        brk = w.endswith((".", "?", "!")) or (w.endswith((",", ":", ";")) and len(text) > 40) or len(text) > max_chars or (t - cur[0][1]) > max_dur
        if brk and i + 1 < len(words):
            flush(words[i + 1][1])
            cur.clear()
    flush(None)
    return cues


def main():
    A = film.Anchors()
    tl = A.tl
    cues = []
    for ev in tl["events"]:
        if ev["kind"] == "beat":
            words = beat_words(A, ev["id"])
            end_t = ev["t0"] + ev["dur"] + 0.2
            cues += cues_for(words, end_t)
        elif ev["kind"] == "bite":
            b = tl["bites"][ev["id"]]
            ws = [(w["text"], ev["t0"] + w["start"]) for w in b["words"]]
            cues += cues_for(ws, ev["t0"] + ev["dur"])
    cues.sort()
    out = []
    for i, (a, b, text) in enumerate(cues, 1):
        for k, v in NUMS.items():
            text = re.sub(k, v, text, flags=re.I)
        # two lines when long
        if len(text) > 42:
            mid = len(text) // 2
            cut = text.rfind(" ", 0, mid + 8)
            if cut > 14:
                text = text[:cut] + "\n" + text[cut + 1:]
        out.append(f"{i}\n{fmt(a)} --> {fmt(b)}\n{text}\n")
    path = os.path.join(film.OUT, "captions.srt")
    open(path, "w").write("\n".join(out))
    print(f"{len(cues)} cues -> {path}")


if __name__ == "__main__":
    main()
