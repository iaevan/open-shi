"""plan4.py: story4.py + the transcripts -> $EP/timeline.json (+ mog_jobs.json, viz_jobs.json).
  python3 plan4.py            writes the plan and prints a summary; every consistency check is an assert (no repeated photo, no overlapping footage window, windows inside the files)."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import story4 as S
from e4common import EP, SRC, A_MP3, B_MP3, ASR, FPS

STING_IN, STING_OUT = 8.4, 12.8                       # the delivered series stings (Intro and Outro folder)
A_LEAD, A_TAIL = 0.5, 1.0                              # picture before the cold open's first word / after its last
B_LEAD = 0.0
HOLD_END, CARD_DUR, ROLL_DUR = 1.4, 10.0, 30.0
GAP_PAD = (0.35, 0.45)                                 # silence before / after a first-person excerpt inside its gap
DISSOLVE = 0.40

def norm(w): return re.sub(r"[^a-z0-9']+", "", w.lower().replace("’", "'"))
def load_words(path):
    d = json.load(open(path)); return d["duration"], [(t, norm(w), w) for s in d["segments"] for t, w in s["words"] if norm(w)]
DUR_A, WA = load_words(f"{ASR}/intro.json"); DUR_B, WB = load_words(f"{ASR}/narration.json"); DUR_N, WN = load_words(f"{ASR}/v03.json")
WORDS = dict(A=WA, B=WB, N=WN); DUR = dict(A=DUR_A, B=DUR_B)
def find(rec, phrase, lo=0.0, hi=1e9):
    p = [norm(x) for x in phrase.split() if norm(x)]; W = WORDS[rec]
    for i in range(len(W) - len(p) + 1):
        if lo - 1e-6 <= W[i][0] <= hi and [W[i + j][1] for j in range(len(p))] == p: return W[i][0]
    raise AssertionError(f"phrase not found in {rec} between {lo}-{hi}: {phrase!r}")

# ----------------------------------------------------------------------------------------------------------------------- pauses in the narration (where a first-person excerpt may go)
def narration_rms():
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", B_MP3, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768; h = 160; n = len(a) // h
    return 20 * np.log10(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-7)
def pause_centre(db, lo, hi):
    i0, i1 = int(lo * 100), int(hi * 100); seg = db[i0:i1]; floor = np.percentile(db, 8) + 7; q = seg < floor; best = (0, None); i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if j - i > best[0]: best = (j - i, (i + j) // 2)
            i = j
        else: i += 1
    k = best[1] if best[1] is not None else int(np.argmin(seg)); return (i0 + k) / 100, best[0] / 100

def parse_ss(s):
    p = [float(x) for x in s.split(":")]; return p[0] if len(p) == 1 else p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]
def vdur(vid):
    f = [x for x in os.listdir(f"{SRC}/video") if x.startswith(vid + "_")][0]
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{SRC}/video/{f}"], capture_output=True, text=True).stdout)

def main():
    db = narration_rms()
    # ---- gaps: snap to the real pause, give them film length
    gaps = []
    for g in S.GAPS:
        c, run = pause_centre(db, *g["at"]); length = g["dur"] + GAP_PAD[0] + GAP_PAD[1]
        gaps.append(dict(g, raw=round(c, 2), pause=run, length=round(length, 2))); print(f"gap {g['id']}: pause at raw {c:.2f} s ({run:.2f} s quiet) -> {length:.1f} s excerpt")
    gaps.sort(key=lambda g: g["raw"])
    B0 = STING_IN + A_LEAD + DUR_A + A_TAIL + B_LEAD                                      # film time of narration second 0
    def filmB(r): return B0 + r + sum(g["length"] for g in gaps if g["raw"] <= r)
    def filmA(r): return STING_IN + A_LEAD + r
    shots = []; sfx = []; used_ph = []; windows = {}; chapters = []; mogs = {}

    def add(sh): shots.append(sh); return sh
    # ---- the intro sting
    add(dict(k="sting", which="intro", t0=0.0, t1=STING_IN))
    for rec, items, f, end_raw in (("A", S.A, filmA, DUR_A + A_TAIL), ("B", S.B, filmB, DUR_B)):
        items = sorted(items); first = True
        for i, (t, spec) in enumerate(items):
            t_next = items[i + 1][0] if i + 1 < len(items) else end_raw; kind, _, arg = spec.partition(":")
            segs = [(t, t_next)]
            if rec == "B":                                                                 # split around the gaps that fall inside this item
                segs = []; cur = t
                for g in gaps:
                    if cur < g["raw"] < t_next:
                        segs.append((cur, g["raw"])); cur = g["raw"]                       # the rest continues after the gap
                segs.append((cur, t_next))
            consumed = 0.0
            for si, (a, b) in enumerate(segs):
                t0 = f(a) if si == 0 else f(a) + 0.0; t0 = (STING_IN if (rec == "A" and first) else t0)
                if si > 0: t0 = f(a) + 1e-6 + sum(0 for _ in [0]) ; t0 = B0 + a + sum(g["length"] for g in gaps if g["raw"] <= a + 1e-9)   # after the gap
                t1 = f(b) if b != end_raw or rec == "A" else f(b)
                if rec == "B" and si < len(segs) - 1: t1 = B0 + b + sum(g["length"] for g in gaps if g["raw"] < b - 1e-9)             # end before the gap starts
                if t1 - t0 < (0.9 if kind != "P" else 1.2) and si > 0: continue            # a sliver after a gap: not worth a shot
                base = dict(t0=round(t0, 3), t1=round(t1, 3), rec=rec, raw0=a, raw1=b)
                if kind == "P":
                    key = arg; assert key in S.PH, key
                    if si == 0: assert key not in used_ph, f"photo used twice: {key}"; used_ph.append(key)
                    add(dict(k="photo", key=key, file=S.PH[key][0], **base))
                elif kind == "C":
                    n = int(arg); title = S.CHAPTERS[n]; mid = f"chapter{n}"
                    add(dict(k="mog", id=mid, comp="Chapter", props=dict(title=title, kicker="B. SMITH", bg=f"bg/c{n}.jpg"), cues={}, **base)); chapters.append(dict(n=n, title=title, t=round(t0, 2)))
                elif kind == "M":
                    m = S.MOGS[arg]; lo, hi = a, b; cues = {}
                    for cn, ph in m.get("cues", {}).items(): cues[cn] = round(find(m["rec"], ph, lo - 0.4, hi + 0.4) - lo + (0.0), 2)
                    props = dict(m["props"]); sh = add(dict(k="mog", id=arg, comp=m["comp"], props=props, cues=cues, **base))
                    if "viz" in m: sh["viz"] = dict(rec=m["viz"]["rec"], ss=a, dur=round(b - a + 0.3, 2))
                else:
                    vid = kind; ss0 = parse_ss(arg); ss = ss0 + (a - t) ; dur = t1 - t0; assert vid in S.VID, vid
                    windows.setdefault(vid, []).append((ss, ss + dur + DISSOLVE, spec)); assert ss + dur < vdur(vid) + .05, f"{spec}: window ends at {ss + dur:.1f} s, file has {vdur(vid):.1f} s"
                    add(dict(k="clip", vid=vid, ss=round(ss, 3), id=f"{vid}_{int(ss * 10):05d}", **base))
            first = False
    # ---- the first-person gaps
    for g in gaps:
        t0 = B0 + g["raw"] + sum(x["length"] for x in gaps if x["raw"] < g["raw"]); t1 = t0 + g["length"]
        if g["kind"] == "wave":
            wl, wh = g["ss"], g["ss"] + g["dur"]; words = [[round(t - wl + GAP_PAD[0], 2), w] for t, n, w in WN if wl - 0.02 <= t <= wh - 0.05]
            sh = add(dict(k="mog", id=g["id"], comp="Waveform", t0=round(t0, 3), t1=round(t1, 3), props=dict(variant="portrait", portrait=f"photos/wave_{g['id']}.jpg", who=g["who"], source=g["source"], words=words), cues={}, gap=True,
                          viz=dict(src="V03", ss=g["ss"], dur=g["dur"], lead=GAP_PAD[0]), audio=dict(src="V03", ss=g["ss"], dur=g["dur"], at=round(t0 + GAP_PAD[0], 3)), portrait_src=g["portrait"]))
        else:
            vid = g["src"]; windows.setdefault(vid, []).append((g["ss"], g["ss"] + g["dur"], g["id"]))
            add(dict(k="clip", vid=vid, ss=g["ss"], id=f"{vid}_{int(g['ss'] * 10):05d}_bite", t0=round(t0, 3), t1=round(t1, 3), gap=True, lt=g["lt"], audio=dict(src=vid, ss=g["ss"], dur=g["dur"], at=round(t0 + GAP_PAD[0], 3)), bite=True))
    shots.sort(key=lambda s: s["t0"])
    # ---- the ending: hold, credits card, credits roll, outro sting
    end_n = filmB(DUR_B); t = end_n + HOLD_END
    used_v = sorted({s["vid"] for s in shots if s["k"] == "clip"})
    cred = credits(used_ph + ["mlle", "bif"], used_v, gaps); T_card = t; T_roll = T_card + CARD_DUR - 0.5; T_out = T_roll + ROLL_DUR; TOTAL = T_out + STING_OUT
    shots[-1]["t1"] = round(end_n + HOLD_END, 3) if shots[-1]["k"] != "mog" else shots[-1]["t1"]
    add(dict(k="mog", id="credits_card", comp="CreditsCard", t0=round(T_card, 3), t1=round(T_card + CARD_DUR, 3), props=cred["card"], cues={}))
    add(dict(k="mog", id="credits_roll", comp="CreditsRoll", t0=round(T_roll, 3), t1=round(T_out, 3), props=dict(sections=cred["sections"]), cues={}))
    add(dict(k="sting", which="outro", t0=round(T_out, 3), t1=round(TOTAL, 3)))
    # ---- close the shot list: every shot ends where the next begins
    shots.sort(key=lambda s: s["t0"])
    for a, b in zip(shots, shots[1:]):
        if abs(a["t1"] - b["t0"]) > 0.02: print(f"  note: {a.get('id', a.get('key', a['k']))} {a['t1']:.2f} -> next {b['t0']:.2f} (gap {b['t0'] - a['t1']:+.2f})")
        a["t1"] = b["t0"]
    # ---- checks
    for vid, ws in windows.items():
        ws.sort()
        for (a0, a1, sa), (b0, b1, sb) in zip(ws, ws[1:]): assert a1 <= b0 + 1e-6, f"{vid}: footage used twice: {sa} and {sb}"
    assert len(set(used_ph)) == len(used_ph)
    # ---- sound cues
    for s in shots:
        t0 = s["t0"]
        if s["k"] == "photo":
            if S.PH[s["key"]][1] and any(w in S.PH[s["key"]][1] for w in ("Publishing", "ESSENCE", "Mademoiselle", "Book cover", "magazine")): sfx.append(dict(t=t0 + 0.05, name="shutter", db=-30))
            elif len([x for x in sfx if x["name"] == "pageturn"]) % 2 == 0 or True: pass
        if s["k"] == "mog":
            c = s["comp"]; cu = s.get("cues", {})
            if c == "Chapter": sfx += [dict(t=t0 + 0.05, name="whoosh_soft", db=-27), dict(t=t0 + 0.2, name="bells_festive", db=-26), dict(t=t0 + 0.12, name="boom", db=-33)]
            elif c == "Waveform" and s.get("gap"): sfx += [dict(t=t0 - 0.05, name="whoosh_soft", db=-27), dict(t=t0 + 0.1, name="twinkle", db=-30)]
            elif c == "Waveform": sfx += [dict(t=t0 + 0.1, name="whoosh_soft", db=-26), dict(t=t0 + 1.0, name="sparkle_long", db=-27), dict(t=t0 + 0.2, name="boom", db=-31)]
            elif c in ("CreditsCard",): sfx += [dict(t=t0 + 0.2, name="sparkle_long", db=-28), dict(t=t0 + 0.6, name="bells_tiny", db=-31)]
            elif c == "CreditsRoll": pass
            else:
                sfx.append(dict(t=t0 + 0.05, name="whoosh_light", db=-30))
                for cn, ct in cu.items():
                    if c == "Words": sfx.append(dict(t=t0 + ct, name="ui_pop", db=-31))
                    elif c == "Questions": sfx.append(dict(t=t0 + ct, name="twinkle", db=-27))
                    elif c == "BigYear": sfx.append(dict(t=t0 + ct, name="sparkle_long" if cn == "big" else "ui_pop", db=-29 if cn == "big" else -32))
                    elif c == "Books": sfx.append(dict(t=t0 + ct, name="pageturn", db=-28))
                    elif c == "MapPins": sfx.append(dict(t=t0 + ct, name="ui_pop", db=-29))
                    elif c == "Closing": sfx += [dict(t=t0 + ct, name="bells_tiny", db=-30), dict(t=t0 + ct + .1, name="twinkle", db=-32)]
        if s["k"] == "clip" and not s.get("gap") and s["t1"] - s["t0"] > 2: pass
    # a soft page turn on a third of the photo cuts (never on a cover, which has the shutter)
    ph = [s for s in shots if s["k"] == "photo"]
    for i, s in enumerate(ph):
        if i % 3 == 1 and not any(abs(x["t"] - s["t0"] - .05) < .01 and x["name"] == "shutter" for x in sfx): sfx.append(dict(t=s["t0"] + 0.02, name="pageturn", db=-35))
    sfx.sort(key=lambda x: x["t"])
    chap_t = {c["n"]: c["t"] for c in chapters}
    amb = [dict(name="restaurant", t0=chap_t[3] + 3.0, t1=chap_t[4] - 0.5, db=-41), dict(name="fireplace", t0=chap_t[5] + 3.0, t1=chap_t[6] - 0.3, db=-37)]
    TL = dict(fps=FPS, total=round(TOTAL, 3), B0=B0, A0=STING_IN + A_LEAD, gaps=[dict(id=g["id"], raw=g["raw"], length=g["length"]) for g in gaps], shots=shots, sfx=sfx, ambience=amb, chapters=chapters, credits=cred, end_narration=round(end_n, 2), credits_t=round(T_card, 2), outro_t=round(T_out, 2))
    json.dump(TL, open(f"{EP}/timeline.json", "w"), indent=1)
    jobs = [dict(id=s["id"], comp=s["comp"], props=s["props"], cues=s.get("cues", {}), dur=round(s["t1"] - s["t0"], 3)) for s in shots if s["k"] == "mog"]; json.dump(jobs, open(f"{EP}/mog_jobs.json", "w"), indent=1)
    kinds = {}
    for s in shots: kinds[s["k"]] = kinds.get(s["k"], 0) + 1
    print(f"total {TOTAL / 60:.2f} min ({TOTAL:.1f} s); shots {kinds}; photos {len(used_ph)} (each once); footage {sum(len(v) for v in windows.values())} windows from {len(windows)} videos (none twice); sfx cues {len(sfx)}")
    for c in chapters: print(f"  chapter {c['n']} {c['title']}: {int(c['t']) // 60}:{c['t'] % 60:05.2f}")
    print(f"  narration ends {end_n:.1f}; credits {T_card:.1f}; roll {T_roll:.1f}; outro sting {T_out:.1f}")

def credits(used_ph, used_v, gaps):
    photo = sorted({S.PH[k][1] for k in used_ph if S.PH[k][1] and "Book cover" not in S.PH[k][1] and "Publishing" not in S.PH[k][1] and S.PH[k][1] not in ("ESSENCE", "Mademoiselle / Condé Nast", "B. Smith Style magazine")})
    covers = sorted({S.PH[k][1] for k in used_ph if S.PH[k][1] and ("Publishing" in S.PH[k][1] or S.PH[k][1] in ("ESSENCE", "Mademoiselle / Condé Nast", "B. Smith Style magazine"))}) + ["Book covers: Before I Forget and B. Smith Cooks Southern-Style, courtesy of their publishers"]
    foot = [S.VID[v]["credit"] for v in used_v if v in S.VID]; foot.append("NPR: Weekend Edition Sunday (Oct. 25, 2009)")
    sections = [dict(title="PHOTOGRAPHY", lines=photo + ["Additional photographs: HOPE Media Group photo archive"]), dict(title="MAGAZINE & BOOK COVERS", lines=covers),
                dict(title="ARCHIVAL FOOTAGE & AUDIO", lines=sorted(set(foot))), dict(title="NARRATION", lines=["Recorded for HOPE Media Group"])]
    sections = [s for s in sections if s["lines"] and s["title"] != "NARRATION"]
    card = dict(lines=[["Photography", "Individual credited photographers"], ["Archival Footage", "Broadcast and publisher archives"], ["Archival Imagery", "Magazines, photo agencies & publishers"]],
                note="Individual credits and licensing details appear in the video description.", producers="Angelia Stone & Cheryl Pullins", copyright="© 2026 HOPE Media Group")
    return dict(card=card, sections=sections)

if __name__ == "__main__": main()
