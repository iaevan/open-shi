"""Resolve story.py (word-anchored) into timelines: $EP/timeline_A.json and timeline_B.json  (+ ../storyboard.md)."""
import json, os, sys
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import *
import story

def resolve(part):
    SH, OV = (story.A_SHOTS, story.A_OVER) if part == "A" else (story.B_SHOTS, story.B_OVER)
    Wd = Words(AUD_A.replace(".mp3", ".json") if False else f"{EP}/asr_{'intro' if part == 'A' else 'full'}.json"); L = LEAD[part]; dur = L + Wd.dur + TAIL[part]
    shots = []
    for i, s in enumerate(SH):
        s = dict(s)
        if s["k"] == "credits":                                       # closing credits card: after the last spoken word + the closing quote's fade
            s["t_word"] = s["t0"] = round(L + Wd.dur + 1.5, 2); shots.append(s); continue
        t_word = Wd.t(s["a"]); s["t_word"] = t_word + L
        s["t0"] = 0.0 if i == 0 else round(t_word + L + s.get("off", -0.1), 2)
        if s["k"] == "title0":
            Wd.cur = 0; seen = [Wd.t("the power of being seen", peek=True)]
            s["times"] = [round(Wd.w[j][0] + L, 2) for j in range(5)]                               # first reading: the power of being SEEN
            k2 = Wd.find("the power of being seen", skip=1, peek=True)[1]; s["t_seen2"] = round(Wd.w[k2 + 4][0] + L, 2)
            s["t_read2"] = round(Wd.w[k2][0] + L, 2)
        elif s["k"] == "txtfm":
            s["times"] = [round(Wd.t(x, peek=True) + L, 2) for x in ("title finding me", "not finding fame", "not finding success", "not finding the approval", "finding yourself")]
        elif s["k"] == "egot":
            i0 = Wd.cur; ts = []
            for x in ("emmy", "grammy", "oscar", "tony"): ts.append(round(Wd.t(x) + L, 2))
            s["times"] = ts
        elif s["k"] == "names":
            s["times"] = [round(Wd.t(x, peek=True) + L, 2) for x in s["t_lines"]]
        shots.append(s)
    # ---- no photo stays up for more than ~10 s: split long ones at a phrase pause and cut to a companion photo
    GROUPS = [["78", "73", "75", "79", "67"], ["99", "00", "01", "02", "03", "68"], ["69", "76", "90", "91"], ["97", "94", "95", "96", "71"], ["80", "81", "82"], ["87", "88"], ["72", "74", "77"], ["85"]]
    def group_of(p): return next((g for g in GROUPS if p in g), [p])
    last = {}
    for _ in range(3):
        out = []
        for s in shots:
            nxt = next((x for x in shots if x["t0"] > s["t0"]), None); t_end = nxt["t0"] if nxt else dur
            if s["k"] == "ph" and t_end - s["t0"] > 10.6:
                lo, hi = s["t0"] + 4.0 - L, t_end - 4.0 - L
                cands = [(Wd.w[j][0], j) for j in range(1, len(Wd.w)) if lo <= Wd.w[j][0] <= hi and Wd.w[j][0] - Wd.w[j - 1][0] > .75]
                mid = (s["t0"] + t_end) / 2 - L
                if cands: ts = min(cands, key=lambda c: abs(c[0] - mid))[0]
                else: ts = min((Wd.w[j][0] for j in range(len(Wd.w)) if lo <= Wd.w[j][0] <= hi), key=lambda v: abs(v - mid), default=None)
                if ts is not None:
                    shown = {x["p"]: x["t0"] for x in out if x["k"] == "ph"}; grp = [q for q in group_of(s["p"]) if q != s["p"]]
                    alt = min(grp, key=lambda q: -(ts + L - shown.get(q, -999))) if grp else None
                    if alt is None: alt = s["p"]
                    n = dict(k="ph", a=s["a"] + " (+)", p=alt, z="in" if s.get("z") == "out" else "out", t0=round(ts + L - .1, 2), t_word=round(ts + L, 2), auto=True)
                    if alt == s["p"]: n.update(z0=1.25, z1=1.0, fx=s.get("fx"), fy=s.get("fy"))
                    out.append(s); out.append(n); continue
            out.append(s)
        shots = sorted(out, key=lambda x: x["t0"])
    for i, s in enumerate(shots): s["t1"] = round(shots[i + 1]["t0"] if i + 1 < len(shots) else dur, 2)
    # ---- overlays
    ov = []; Wd.cur = 0; last = 0
    for o in OV:
        o = dict(o); Wd.cur = max(0, last - 40)
        if o.get("after"): Wd.t(o["after"])
        if o["k"] in ("tag", "quote", "big"):
            t0 = Wd.t(o["a"]) + L - .1 + o.get("off", 0); last = Wd.cur
            if o.get("a2"):
                if o["k"] == "quote": t1 = Wd.end(o["a2"]) + L + .9 if o["a2"] else t0 + o["d"]
                else: t1 = Wd.t(o["a2"], peek=True) + L
            else: t1 = t0 + o.get("d", 4.5)
            if o.get("only"): t1 = min(t1, t0 + o["only"][1])
            o["t0"], o["t1"] = round(t0, 2), round(t1, 2)
            if o["k"] == "quote":
                lines = o["text"].split("\n")
                if o.get("lines_at"): o["line_t"] = [round(Wd.t(x, peek=True) + L - .1, 2) for x in o["lines_at"]]
                else:
                    toks = [x for ln in lines for x in ln.replace("*", "").split()]; seg = [(t, w) for t, w in Wd.w if t0 - L - .3 <= t <= t1 - L]; tt = []; j = 0
                    for tk in toks:
                        n = norm(tk); hit = None
                        for q in range(j, min(len(seg), j + 6)):
                            if seg[q][1] == n: hit = q; break
                        if hit is None: tt.append(None)
                        else: tt.append(seg[hit][0] + L - .05); j = hit + 1
                    # fill gaps by interpolation
                    xs = [i for i, v in enumerate(tt) if v is not None]
                    if not xs: tt = [t0 + .25 * i for i in range(len(toks))]
                    else:
                        for i in range(len(tt)):
                            if tt[i] is None:
                                lo = max([x for x in xs if x < i], default=None); hi = min([x for x in xs if x > i], default=None)
                                if lo is None: tt[i] = tt[hi] - .22 * (hi - i)
                                elif hi is None: tt[i] = tt[lo] + .22 * (i - lo)
                                else: tt[i] = tt[lo] + (tt[hi] - tt[lo]) * (i - lo) / (hi - lo)
                    o["tok_t"] = [round(v, 2) for v in tt]
        elif o["k"] in ("words", "stack"):
            items = []
            for it in o["items"]:
                anchor, text = it[0], it[1]; gold = it[2] if len(it) > 2 else False; items.append(dict(t=round(Wd.t(anchor) + L - .05, 2), text=text, gold=gold))
            last = Wd.cur
            o["items"] = items; o["t0"] = items[0]["t"] - .15
            o["t1"] = round(Wd.t(o["a2"], peek=True) + L - .1, 2) if o.get("a2") else round(items[-1]["t"] + o.get("d", 2.5), 2)
            o["t1"] = max(o["t1"], items[-1]["t"] + 1.2)
            if False: pass
        ov.append(o)
    from PIL import Image
    def auto_fill(p):
        w, h = Image.open(f"{PH}/{pid(p)}.png").size; cover = max(1920 / w, 1080 / h); return abs(w / h - 16 / 9) < .3 and cover <= 2.0
    for o in ov:
        hit = [s for s in shots if s["t0"] < o["t1"] and s["t1"] > o["t0"]]
        if o["k"] == "stack":
            for s in hit:
                if s["k"] == "ph": s["mode"] = "fit"; s["cx"] = .26; s["stackside"] = True; s.pop("room", None)
        if o["k"] == "big":
            for s in hit:
                if s["k"] == "ph": s["mode"] = "fit"; s["cx"] = .745; s["stackside"] = True
        if o["k"] == "quote" and o.get("pos") == "bottom":
            for s in hit:
                if s["k"] == "pair": s["room"] = "quote"
        if o["k"] not in ("tag", "words", "quote"): continue
        if o["k"] == "quote":
            if o.get("big") or o.get("pos") == "bottom": continue
            if all(s["k"] == "ph" and (s.get("mode") or ("fill" if auto_fill(s["p"]) else "fit")) == "fit" for s in hit):
                o["pos"] = "right"
                for s in hit: s["cx"] = .26; s["stackside"] = True
        else:
            for s in hit:
                if s["k"] == "ph" and (s.get("mode") or ("fill" if auto_fill(s["p"]) else "fit")) == "fit" and not s.get("stackside"): s["room"] = o["k"]
    json.dump(dict(part=part, duration=round(dur, 2), lead=L, words_dur=Wd.dur, shots=shots, overlays=ov), open(f"{EP}/timeline_{part}.json", "w"), indent=1)
    return shots, ov, dur

if __name__ == "__main__":
    md = ["# Episode Two storyboard (auto-generated by tools/plan2.py)\n"]
    for part, name in (("A", "Cold open (Viola_Davis_Intro.mp3)"), ("B", "Chapters (Viola_Davis_Full.mp3)")):
        shots, ov, dur = resolve(part); md.append(f"\n## Part {part}: {name}  -  {dur/60:.2f} min, {len(shots)} shots, {len(ov)} overlays\n\n| time | shot | detail |\n|---|---|---|")
        for s in shots: md.append(f"| {int(s['t0'] // 60)}:{s['t0'] % 60:05.2f} | {s['k']} | " + (s.get("title") or ("" if s.get("p") is None else pid(s["p"]) if not isinstance(s.get("p"), list) else " + ".join(pid(x) for x in s["p"]))) + f" (anchor: {s['a']}) |")
        print(f"part {part}: {len(shots)} shots, {len(ov)} overlays, {dur:.1f} s")
    open(os.path.join(HERE, "..", "storyboard.md"), "w").write("\n".join(md) + "\n")
