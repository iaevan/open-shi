"""Resolve story2.py (word-anchored) into timelines: $EP/timeline_A.json and timeline_B.json  (+ ../storyboard.md).
Version 2 of the planner (plan2.py is the photo-only first cut).  New in v2:
  * 'vid' shots (silent film / interview b-roll cut-outs from the Drive library, $EP/clips/*.mp4)
  * 'scene' windows: a run of stills and clips is spread over a stretch of narration, cuts snapped to the pauses between phrases, no asset used twice
  * interview inserts ('gap'): Cheryl's narration is split at a pause, Viola's own words (picture + sound) play, the narration resumes.
    Every word time below is a FILM time (Words.tf), so nothing after an insert has to know about it."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import *
import story3 as story

MAN = json.load(open(f"{EP}/lib_manifest.json"))
CLIP = {k: v for k, v in MAN["clips"].items() if not v.get("dropped") and k not in story.DROP}
PAD = 0.5                                                              # seconds of picture + music before and after an interview insert
MAXCLIP = 20.0                                                         # hard limit from the brief; the stills-and-clips planner never exceeds the clip length
PHOTO_LO, PHOTO_HI, CLIP_LO = 4.0, 12.5, 2.0

def resolve(part):
    SH, OV, GP = (story.A_SHOTS, story.A_OVER, story.A_GAPS) if part == "A" else (story.B_SHOTS, story.B_OVER, story.B_GAPS)
    path = f"{EP}/asr_{'intro' if part == 'A' else 'full'}.json"; L = LEAD[part]
    # ---- interview inserts: where in the narration, how long
    W0 = Words(path); gaps = []
    for g in GP:
        c = CLIP[g["clip"]]; assert c["dur"] <= MAXCLIP, g["clip"]
        gaps.append(dict(g, raw=round(W0.raw_t(g["a"]) - 0.22, 3), dur=round(c["dur"] + 2 * PAD, 3), cdur=c["dur"]))
    Wd = Words(path, L, gaps); dur = Wd.tf(Wd.dur) + TAIL[part]
    for g in gaps: g["t0"] = round(Wd.tf(g["raw"]) - g["dur"], 3); g["t1"] = round(g["t0"] + g["dur"], 3)              # film time of the insert (the narration before it ends at t0)
    # ---- shots
    shots = []; used = set()
    def add(s): shots.append(s)
    for i, s in enumerate(SH):
        s = dict(s); k = s["k"]
        if k == "credits": s["t_word"] = s["t0"] = round(Wd.tf(Wd.dur) + 1.5, 2); add(s); continue
        t_word = Wd.t(s["a"]); s["t_word"] = t_word
        s["t0"] = 0.0 if i == 0 else round(t_word + s.get("off", -0.1), 2)
        if k == "title0":
            Wd.cur = 0; k2 = Wd.find("the power of being seen", skip=1, peek=True)[1]
            s["times"] = [round(Wd.w[j][0], 2) for j in range(5)]; s["t_seen2"] = round(Wd.w[k2 + 4][0], 2); s["t_read2"] = round(Wd.w[k2][0], 2)
        elif k == "txtfm": s["times"] = [round(Wd.t(x, peek=True), 2) for x in ("title finding me", "not finding fame", "not finding success", "not finding the approval", "finding yourself")]
        elif k == "egot": s["times"] = [round(Wd.t(x), 2) for x in ("emmy", "grammy", "oscar", "tony")]
        elif k == "names": s["times"] = [round(Wd.t(x, peek=True), 2) for x in s["t_lines"]]
        elif k == "scene": s["b_t"] = Wd.t(s["b"], peek=True) if s.get("b") else None; s["t0"] = round(t_word + s.get("off", 0.0), 2)
        add(s)
    for g in gaps:
        add(dict(k="int", a=g["a"], clip=g["clip"], t0=g["t0"], t1=g["t1"], vstart=round(g["t0"] + PAD, 3), t_word=g["t0"], fx=g.get("fx"), fy=g.get("fy"), mode=g.get("mode"), fmin=g.get("fmin"), z0=g.get("z0"), z1=g.get("z1"), fill=g.get("fill")))
    shots.sort(key=lambda x: x["t0"])
    # ---- scenes -> shots (cuts snapped to the pauses between phrases)
    out = []
    for idx, s in enumerate(shots):
        if s["k"] != "scene": out.append(s); continue
        nxt = next((x for x in shots[idx + 1:] if x["k"] != "scene"), None); t_s = s["t0"]
        t_e = s["b_t"] if s.get("b_t") is not None else (nxt["t0"] if nxt else dur)
        for g in gaps:                                                    # a scene that runs into an interview insert ends where the insert begins
            if t_s < g["t0"] <= t_e + .35: t_e = min(t_e, g["t0"])
            assert not (t_s < g["t0"] < t_e - .3), f"interview insert inside scene {s['a']!r}"
        out += expand_scene(Wd, s, t_s, t_e)
    shots = sorted(out, key=lambda x: x["t0"])
    # ---- a chapter card holds its title for `d` seconds; the narration that follows it (up to the next shot) is covered with footage.
    #      Drawn AFTER every scene has taken its clips, so no other shot changes.
    extra = []
    for i, s in enumerate(shots):
        if s["k"] not in ("chap", "int") or i + 1 >= len(shots) or not s.get("fill"): continue
        te = round(s["t0"] + (s.get("d", 4.0) if s["k"] == "chap" else s["t1"] - s["t0"]), 2); tn = shots[i + 1]["t0"]        # (an insert's own t1 is its end)
        if tn - te < 2.0: continue
        n = max(1, int(round((tn - te) / 6.0))); grp = []; cap = 0.0; k = 0
        while (cap < tn - te - 1e-6 or len(grp) < n) and k < 30:                           # as many clips as the window needs (a clip is never stretched)
            grp.append(dict(kind="v", id=take(s["fill"][k % len(s["fill"])]))); cap += limits(grp[-1])[1]; k += 1
        n = len(grp); print(f"  .. {s['k']} {s.get('title') or s['clip']!r}: {n} clip(s) over the {tn - te:.1f} s that follow it")
        extra += alloc(Wd, grp, te, tn, f"{s['a']} (after the {'title' if s['k'] == 'chap' else 'insert'})")
    shots = sorted(shots + extra, key=lambda x: x["t0"])
    for i, s in enumerate(shots): s["t1"] = round(shots[i + 1]["t0"] if i + 1 < len(shots) else dur, 2)
    # ---- Remotion scenes (episode3/mograph): full-frame animated explainers that replace the footage under a stretch of narration.
    #      Chapter titles are Remotion scenes too (the shot stays a 'chap' so its sound cue stays). Cues = seconds into the scene at which a phrase is spoken.
    mogs = []; tprev = 0.0; PROTECT = ("int", "film", "names", "title0", "credits", "txtfm", "egot", "chap")
    for m in (story.A_MOG if part == "A" else story.B_MOG):
        if m.get("after_chap"):
            ch = next(x for x in shots if x["k"] == "chap" and x["title"] == m["after_chap"]); t0 = round(ch["t1"] + m.get("off", 0.0), 2)
        else: t0 = round(Wd.t_after(m["a"], tprev) + m.get("off", -0.1), 2)
        for x in shots:                                                                                      # a scene that would start inside an interview insert starts where the insert ends
            if x["k"] in ("int", "film", "names", "chap") and x["t0"] < t0 < x["t1"]: t0 = round(x["t1"], 2)
        tprev = t0
        if m.get("b") == "credits": t1 = next(x["t0"] for x in shots if x["k"] == "credits")
        elif m.get("b"): t1 = round(Wd.t_after(m["b"], t0 + 1.0) + m.get("boff", -0.1), 2)
        else: t1 = round(t0 + m["d"], 2)
        cues = {k: round(Wd.t_after(ph, t0 - 0.3) - t0, 2) for k, ph in m["cues"].items()}
        mogs.append(dict(k="mog", mog=m["id"], comp=m["comp"], props=m.get("props", {}), cues=cues, a=m.get("a") or m["after_chap"], t0=t0, t1=t1, t_word=t0, mode="fill", z0=1.0, z1=1.0, mogpath=f"{EP}/mog/{m['id']}.mp4"))
        print(f"  [mograph] {m['id']:12s} {t0:8.2f} - {t1:8.2f}  ({t1 - t0:4.1f} s)  cues " + ", ".join(f"{k} {v:.1f}" for k, v in cues.items()))
    for mg in mogs:
        t0, t1 = mg["t0"], mg["t1"]; new = []
        for s in shots:
            if s["t1"] <= t0 + 1e-3 or s["t0"] >= t1 - 1e-3: new.append(s); continue
            assert s["k"] not in PROTECT, f"mograph {mg['mog']} overlaps a {s['k']} shot at {s['t0']:.1f}"
            if s["t0"] >= t0 - 1e-3 and s["t1"] <= t1 + 1e-3: continue                                  # swallowed
            if s["t0"] < t0 and s["t1"] > t1:                                                              # spans the scene: keep both ends
                b2 = dict(s, t0=t1, cs=round(s.get("cs", 0.0) - (t1 - s["t0"]), 3)); new += [dict(s, t1=t0), b2]; continue
            if s["t0"] < t0: new.append(dict(s, t1=t0))
            else: new.append(dict(s, t0=t1, cs=round(s.get("cs", 0.0) - (t1 - s["t0"]), 3)))           # a clip that starts later keeps its own picture in time
        shots = new + [mg]
        shots = sorted([x for x in shots if x is mg or x["k"] in PROTECT + ("mog",) or x["t1"] - x["t0"] >= 0.5 or x["t0"] < 0.01], key=lambda x: x["t0"])
    for i, s in enumerate(shots): s["t1"] = round(shots[i + 1]["t0"] if i + 1 < len(shots) else dur, 2)
    for s in shots:
        if s["k"] == "chap" and (s["t1"] - s["t0"]) > 0.4:
            n = s["bg"].replace("L_fr_c", ""); s["mogpath"] = f"{EP}/mog/chap_{n}.mp4"; s["mogid"] = f"chap_{n}"; s["mode"] = "fill"; s["z0"] = s["z1"] = 1.0
    for s in shots:
        if s["k"] == "ph":
            assert s["p"] not in used or s.get("reuse"), f"photo used twice: {s['p']} ({s['a']})"; used.add(s["p"])
        if s["k"] == "vid":
            key = (s["clip"], round(s.get("cs", 0.0), 1)); assert key not in used, f"clip used twice: {key}"; used.add(key)
            assert s["t1"] - s["t0"] <= CLIP[s["clip"]]["dur"] + 0.9, (s["clip"], s["t1"] - s["t0"], s["a"], s["t0"])
            assert CLIP[s["clip"]]["dur"] <= MAXCLIP
    # ---- overlays
    ov = []; Wd.cur = 0; last = 0
    for o in OV:
        o = dict(o); Wd.cur = max(0, last - 40)
        if o.get("after"): Wd.t(o["after"])
        if o["k"] in ("tag", "quote", "big"):
            t0 = Wd.t(o["a"]) - .1 + o.get("off", 0); last = Wd.cur
            if o.get("a2"):
                if o["k"] == "quote": t1 = Wd.end(o["a2"]) + .9
                else: t1 = Wd.t(o["a2"], peek=True)
            else: t1 = t0 + o.get("d", 4.5)
            if o.get("only"): t1 = min(t1, t0 + o["only"][1])
            o["t0"], o["t1"] = round(t0, 2), round(t1, 2)
            if o["k"] == "quote":
                lines = o["text"].split("\n")
                if o.get("lines_at"): o["line_t"] = [round(Wd.t(x, peek=True) - .1, 2) for x in o["lines_at"]]
                else:
                    toks = [x for ln in lines for x in ln.replace("*", "").split()]; seg = [(t, w) for t, w in Wd.w if t0 - .3 <= t <= t1]; tt = []; j = 0
                    for tk in toks:
                        n = norm(tk); hit = None
                        for q in range(j, min(len(seg), j + 6)):
                            if seg[q][1] == n: hit = q; break
                        if hit is None: tt.append(None)
                        else: tt.append(seg[hit][0] - .05); j = hit + 1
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
                anchor, text = it[0], it[1]; gold = it[2] if len(it) > 2 else False; items.append(dict(t=round(Wd.t(anchor) - .05, 2), text=text, gold=gold))
            last = Wd.cur
            o["items"] = items; o["t0"] = items[0]["t"] - .15
            o["t1"] = round(Wd.t(o["a2"], peek=True) - .1, 2) if o.get("a2") else round(items[-1]["t"] + o.get("d", 2.5), 2)
            o["t1"] = max(o["t1"], items[-1]["t"] + 1.2)
        if o["k"] in ("tag", "quote", "big", "words", "stack") and any(min(o["t1"], m["t1"]) - max(o["t0"], m["t0"]) > 0.3 for m in mogs):
            print(f"  [mograph] overlay {o['k']} {o.get('a')!r} replaced by a Remotion scene"); continue
        ov.append(o)
    for g in gaps:                                                     # a lower-third for every interview insert
        ov.append(dict(k="tag", a=g["a"], t0=round(g["t0"] + PAD + .35, 2), t1=round(g["t1"] - PAD - .1, 2), kicker=g.get("kicker"), title=g.get("title"), sub=g.get("sub"), d=0, fixed=True))
    for o in ov:                                                       # an overlay that runs into an interview insert ends where the insert begins
        if o.get("fixed"): continue
        for g in gaps:
            if o["t0"] < g["t0"] < o["t1"]: o["t1"] = round(g["t0"] + .15, 2)
    ov.sort(key=lambda x: x["t0"])
    # ---- layout: make room for the overlays
    def vid_mode(s): return s.get("mode") or ("fit" if CLIP[s["clip"]]["w"] / CLIP[s["clip"]]["h"] > 1.95 or CLIP[s["clip"]]["w"] < 700 or CLIP[s["clip"]]["w"] / CLIP[s["clip"]]["h"] < 1.5 else "fill")
    def auto_fill(p):
        from PIL import Image
        w, h = Image.open(f"{PH}/{pid(p)}.png").size; cover = max(1920 / w, 1080 / h); return abs(w / h - 16 / 9) < .3 and cover <= 2.0
    def mode_of(s): return (s.get("mode") or ("fill" if auto_fill(s["p"]) else "fit")) if s["k"] == "ph" else vid_mode(s)
    for o in ov:
        hit = [s for s in shots if min(s["t1"], o["t1"]) - max(s["t0"], o["t0"]) > .35]; media = lambda s: s["k"] in ("ph", "vid")
        if o["k"] == "stack":
            for s in hit:
                if media(s): s["mode"] = "fit"; s["cx"] = .26; s["stackside"] = True; s.pop("room", None)
        if o["k"] == "big":
            for s in hit:
                if media(s): s["mode"] = "fit"; s["cx"] = .745; s["stackside"] = True
        if o["k"] not in ("tag", "words", "quote"): continue
        if o["k"] == "quote":
            if o.get("big") or o.get("pos") == "bottom": continue
            if all(media(s) for s in hit) and hit:
                o["pos"] = "right"
                for s in hit: s["mode"] = "fit"; s["cx"] = .26; s["stackside"] = True
        elif not o.get("fixed"):
            for s in hit:
                if media(s) and mode_of(s) == "fit" and not s.get("stackside"): s["room"] = o["k"]
    for s in shots:
        if s["k"] == "vid" and s["clip"] in story.SWAP: s["clip"] = story.SWAP[s["clip"]]; s["cs"] = 0.0; s.pop("mode", None) if s.get("mode") == "fill" else None
    for s in shots:                                                    # a framed (low-resolution) interview insert makes room for its lower-third
        if s["k"] == "int" and vid_mode(s) == "fit": s["room"] = "tag"
    json.dump(dict(part=part, duration=round(dur, 2), lead=L, words_dur=Wd.dur, gaps=gaps, shots=shots, overlays=ov), open(f"{EP}/timeline_{part}.json", "w"), indent=1)
    return shots, ov, dur, gaps

def expand_scene(Wd, sc, t_s, t_e):
    """Spread sc['items'] over [t_s, t_e]: durations balanced inside each asset's limits, cuts snapped to phrase pauses; items with `at` start at that phrase."""
    items = []
    for x in sc["items"]:                                              # 'f' = a clip drawn from a named pool (each pool is used up in order: nothing twice)
        if x["kind"] == "f": kw = {k_: v_ for k_, v_ in x.items() if k_ not in ("kind", "pool")}; items.append(dict(kind="v", id=take(x["pool"]), **kw))
        else:
            items.append(dict(x))
            if x["kind"] == "v": USED.add(x["id"])
    if True:                                                           # add clips (rotating through the pools) until the window is filled (at the wanted pace if the scene names its pools)
        T = t_e - t_s; cap = sum(limits(x)[1] for x in items); k = 0; auto = sc.get("auto") or ["home", "studio", "floral", "tv2006"]; goal = max(len(items), int(np.ceil(T / sc.get("avg", 8.0)))) if sc.get("auto") else 0
        while (cap < T - 1e-6 or len(items) < goal) and k < 80:
            c = take(auto[k % len(auto)]); k += 1; items.append(dict(kind="v", id=c, **sc.get("vkw", {}))); cap += limits(items[-1])[1]
    pins = [(0, t_s)] + [(i, Wd.t_after(x["at"], t_s) + x.get("off", -0.1)) for i, x in enumerate(items) if x.get("at") and i > 0]
    pins = sorted(set(pins)); res = []
    for pi, (i0, ta) in enumerate(pins):
        i1, tb = (pins[pi + 1] if pi + 1 < len(pins) else (len(items), t_e)); grp = items[i0:i1]
        if grp: res += alloc(Wd, grp, ta, tb, sc["a"])
    return res

USED = set()                                                                                   # every clip placed so far (explicitly named or drawn from a pool): never placed twice
SRC_SEC = {}                                                                                   # seconds of footage placed per source video
CAP = 0.26                                                                                     # no single video may supply more than this share of the footage (once >150 s are placed)
FALLBACK = ["studio", "floral", "tv2006", "pbs", "walk", "event", "emmys", "jeffp", "home"]     # when a pool is used up or capped, the next one in this list supplies the clip (reported)
def _share_ok(c):
    tot = sum(SRC_SEC.values()); return tot < 150 or SRC_SEC.get(CLIP[c]["src"], 0) <= CAP * tot
def take(pool):
    order = [pool] + [x for x in FALLBACK if x != pool]
    for capped in (True, False):
        for pl in order:
            lst = story.POOLS[pl]
            while lst and (lst[0] in USED or lst[0] not in CLIP): lst.pop(0)
            if not lst or (capped and not _share_ok(lst[0])): continue
            c = lst.pop(0); USED.add(c); SRC_SEC[CLIP[c]["src"]] = SRC_SEC.get(CLIP[c]["src"], 0) + CLIP[c]["dur"]
            if pl != pool: print(f"  .. pool {pool!r} -> {pl!r}: {c}")
            return c
    raise KeyError(f"all pools are empty (wanted {pool!r})")

def limits(x):
    if x["kind"] == "v": hi = CLIP[x["id"]]["dur"] - 0.3; return min(CLIP_LO, hi), hi
    return PHOTO_LO, PHOTO_HI

def alloc(Wd, grp, ta, tb, tag):
    n = len(grp); T = tb - ta; lim = [limits(x) for x in grp]
    lo, hi = sum(l for l, _ in lim), sum(h for _, h in lim)
    if T < lo - 1e-6 or T > hi + 1e-6: print(f"  !! scene {tag!r}: {n} items need {lo:.1f}-{hi:.1f} s but the window is {T:.1f} s")
    d = [T / n] * n
    for _ in range(12):                                                   # clamp to limits and give the remainder to the others
        d = [min(max(v, lim[i][0]), lim[i][1]) for i, v in enumerate(d)]; err = T - sum(d)
        free = [i for i in range(n) if (err > 0 and d[i] < lim[i][1] - 1e-6) or (err < 0 and d[i] > lim[i][0] + 1e-6)]
        if abs(err) < 1e-3 or not free: break
        for i in free: d[i] += err / len(free)
    cand = []
    for j in range(1, len(Wd.w)):
        tj = Wd.w[j][0]
        if ta + 1.0 < tj < tb - 1.0:
            gap = Wd.w[j][0] - Wd.w[j - 1][0]; pr = Wd.punct(j - 1) if j - 1 < len(Wd.raw) else ""
            score = min(gap, 1.6) + (.7 if re.search(r"[.?!]", pr) else .3 if re.search(r"[,;:]", pr) else 0); cand.append((tj, score))
    cuts = [ta]; acc = ta
    for k in range(1, n):
        acc += d[k - 1]; prev = cuts[-1]
        lo_k, hi_k = prev + lim[k - 1][0], prev + lim[k - 1][1]
        rest_lo = sum(l for l, _ in lim[k:]); rest_hi = sum(h for _, h in lim[k:]); lo_k = max(lo_k, tb - rest_hi); hi_k = min(hi_k, tb - rest_lo)
        win = .30 * d[k - 1]; best = None
        for tj, sc in cand:
            if lo_k <= tj - .12 <= hi_k and abs(tj - acc) <= win:
                v = sc - .12 * abs(tj - acc)
                if best is None or v > best[0]: best = (v, tj - .12)
        cuts.append(round(best[1] if best else min(max(acc, lo_k), hi_k), 2))
    cuts.append(tb); out = []
    for k, x in enumerate(grp):
        sh = dict(x); sh.pop("at", None); sh.pop("off", None); kind = sh.pop("kind"); ident = sh.pop("id")
        if kind == "p": sh.update(k="ph", p=ident)
        else: sh.update(k="vid", clip=ident)
        sh.update(a=f"{tag} #{k}", t0=round(cuts[k], 2), t_word=round(cuts[k], 2)); out.append(sh)
    return out

if __name__ == "__main__":
    md = ["# Episode Three storyboard (auto-generated by tools/plan3.py)\n"]; allp = {}
    for part, name in (("A", "Cold open (Marla Intro.mp3)"), ("B", "Chapters (Marla Gibbs Full Script.mp3, from 2:02)")):
        shots, ov, dur, gaps = resolve(part)
        md.append(f"\n## Part {part}: {name}  -  {dur/60:.2f} min, {len(shots)} shots, {len(ov)} overlays, {len(gaps)} interview insert(s)\n\n| time | shot | detail |\n|---|---|---|")
        for s in shots:
            det = s.get("title") or (pid(s["p"]) if s["k"] == "ph" else s["clip"] if s["k"] in ("vid", "int") else "" if s.get("p") is None else " + ".join(pid(x) for x in s["p"]) if isinstance(s.get("p"), list) else pid(s["p"]))
            if s["k"] in ("vid", "int"): det += f"  ({CLIP[s['clip']]['note']}; {s['t1'] - s['t0']:.1f} s)"
            md.append(f"| {int(s['t0'] // 60)}:{s['t0'] % 60:05.2f} | {s['k']} | {det} (anchor: {s['a']}) |")
        nph = sum(1 for s in shots if s["k"] == "ph"); nv = sum(1 for s in shots if s["k"] == "vid"); longest = max([s["t1"] - s["t0"] for s in shots if s["k"] in ("ph", "vid")] or [0])
        print(f"part {part}: {len(shots)} shots ({nph} stills, {nv} clips, {len(gaps)} interview inserts), {len(ov)} overlays, {dur:.1f} s, longest still/clip {longest:.1f} s")
    open(os.path.join(HERE, "..", "storyboard.md"), "w").write("\n".join(md) + "\n")
