"""QA of the finished Episode Two MP4: transcribe its own audio track and compare it with the narration ASR + timeline.
usage: PARAKEET_DIR=... python3 qa_final2.py <final.mp4> [asr_final.json]       (runs asr_long.py on the MP4 if asr_final.json is missing)
Reports (1) timing offset between every narrated word in the final file and where the plan put it (median / worst), (2) words that were lost
or invented, (3) the section boundaries (sting joins) and chapter-card times."""
import difflib, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import EP, LEAD, norm, film_starts
mp4 = sys.argv[1]; asr = sys.argv[2] if len(sys.argv) > 2 else f"{EP}/asr_final.json"
if not os.path.exists(asr): subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "asr_long.py"), mp4, asr], check=True)
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())
a_dur, i_dur, o_dur = dur(f"{EP}/partA.mp4"), dur(f"{EP}/sting_intro.mp4"), dur(f"{EP}/sting_outro.mp4"); b_dur = dur(f"{EP}/partB.mp4"); total = dur(mp4)
print(f"final {total:.2f} s  =  A {a_dur:.2f} + intro {i_dur:.2f} + B {b_dur:.2f} + outro {o_dur:.2f}  ({a_dur + i_dur + b_dur + o_dur:.2f})")
def words(p): d = json.load(open(p)); return [(t, norm(x)) for s in d["segments"] for t, x in s["words"] if norm(x)]
fin = words(asr); stats = []
a0, b0 = film_starts(a_dur, i_dur)
GAPS = json.load(open(f"{EP}/timeline_B.json")).get("gaps", [])
for part, off in (("intro", a0 + LEAD["A"]), ("full", b0 + LEAD["B"])):
    ref = words(f"{EP}/asr_{part}.json"); lo, hi = (a0, a0 + a_dur) if part == "intro" else (b0, b0 + b_dur)
    if part == "full": ref = [(t + sum(g["dur"] for g in GAPS if g["raw"] <= t), w) for t, w in ref]            # v2: the narration is shifted by every interview insert before it
    sub = [(t, w) for t, w in fin if lo - 1 <= t <= hi + 1]
    sm = difflib.SequenceMatcher(a=[w for _, w in ref], b=[w for _, w in sub], autojunk=False); d = []; lost = []; extra = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal": d += [sub[j1 + k][0] - (ref[i1 + k][0] + off) for k in range(i2 - i1)]
        else:
            if i2 > i1: lost.append(" ".join(w for _, w in ref[i1:i2]) + f"  @{ref[i1][0] + off:.1f}")
            if j2 > j1: extra.append(" ".join(w for _, w in sub[j1:j2]) + f"  @{sub[j1][0]:.1f}")
    d = sorted(d); n = len(d); med = d[n // 2]; p05, p95 = d[int(n * .05)], d[int(n * .95)]
    print(f"[{part}] {n}/{len(ref)} words matched ({100 * n / len(ref):.1f} %);  offset median {med * 1000:+.0f} ms,  5-95 % {p05 * 1000:+.0f}..{p95 * 1000:+.0f} ms,  worst {d[0] * 1000:+.0f}/{d[-1] * 1000:+.0f} ms")
    print(f"      differing runs in the reference ({len(lost)}): " + "; ".join(lost[:12])); print(f"      differing runs in the final ({len(extra)}): " + "; ".join(extra[:12]))
tb = json.load(open(f"{EP}/timeline_B.json")); base = b0
print("chapter cards (film time): " + ", ".join(f"{base + s['t0']:.1f} {s['title']}" for s in tb["shots"] if s.get("k") == "chap"))
