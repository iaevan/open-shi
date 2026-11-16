"""Print every scene window of story2.py (start, end, seconds, capacity of its items) and the assets that are still unused."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import *
import story2 as story, plan3
CLIP = plan3.CLIP; MAN = json.load(open(f"{EP}/lib_manifest.json"))
used_p, used_c = set(), set()
for part in "AB":
    SH, GP = (story.A_SHOTS, story.A_GAPS) if part == "A" else (story.B_SHOTS, story.B_GAPS)
    path = f"{EP}/asr_{'intro' if part == 'A' else 'full'}.json"; W0 = Words(path); gaps = []
    for g in GP: c = CLIP[g["clip"]]; gaps.append(dict(g, raw=round(W0.raw_t(g["a"]) - .22, 3), dur=round(c["dur"] + 2 * plan3.PAD, 3)))
    Wd = Words(path, LEAD[part], gaps); print(f"\n===== PART {part}")
    rows = list(SH)
    for i, s in enumerate(rows):
        k = s["k"]
        if k == "credits": continue
        if k != "scene":
            Wd.t(s["a"])
            if k in ("chap", "film", "names"): print(f"  [{k}] {s.get('title', '')}"); 
            if s.get("p") and s["p"].startswith("L_"): pass
            continue
        t_s = Wd.t(s["a"]) + s.get("off", 0.0); t_e = Wd.t(s["b"], peek=True) if s.get("b") else Wd.tf(Wd.dur) + plan3.TAIL[part]
        for g in gaps:
            gt0 = Wd.tf(g["raw"]) - g["dur"]
            if t_s < gt0 <= t_e + .35: t_e = min(t_e, gt0)
        T = t_e - t_s; lo = sum(plan3.limits(x)[0] for x in s["items"]); hi = sum(plan3.limits(x)[1] for x in s["items"]) if all((x["kind"] == "p" or x["id"] in CLIP) for x in s["items"]) else -1
        ids = ",".join(x["id"] for x in s["items"]); flag = "" if lo - 1e-6 <= T <= hi + 1e-6 else f"   <<< capacity {lo:.0f}-{hi:.0f}"
        print(f"  {s['a'][:34]:34s} {T:5.1f} s  n={len(s['items'])}  {ids}{flag}")
        for x in s["items"]: (used_p if x["kind"] == "p" else used_c).add(x["id"])
allp = [k for k in MAN["images"] if not k.startswith("L_fr_")] + [f"{n:02d}" for n in range(67, 100) if n != 70] + ["00", "01", "02", "03"]
allp = sorted(set(allp) - {"67x"})
print("\nUNUSED stills:", [p for p in allp if p not in used_p and p not in ("83", "84", "86", "93")])
print("UNUSED clips:", sorted([c for c in CLIP if c not in used_c and not c.startswith("IV")]))
print("MISSING ids:", sorted(p for p in used_p if p not in MAN["images"] and not os.path.exists(f"{PH}/{pid(p)}.png")), sorted(c for c in used_c if c not in CLIP))
