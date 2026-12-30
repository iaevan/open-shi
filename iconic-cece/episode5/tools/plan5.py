"""plan5.py: story5.py + the transcripts -> $EP/timeline.json (film times for every shot, move, card row, excerpt, sound cue, footage window and credit).
  python3 plan5.py     writes the plan, prints a summary; consistency checks are asserts (footage windows inside their files and never reused, excerpt windows inside
                       their recordings, gaps on real pauses)."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import story5 as S
from e5common import EP, D1, BROLL, INTERVIEWS, ASR, NARR_MP3, OPEN_MP3, FPS, W, H

STING_IN, STING_OUT = 8.4, 12.8
A_LEAD, A_TAIL = 0.8, 1.0
HOLD_END, CARD_DUR, ROLL_DUR = 1.6, 10.0, 30.0
GAP_PAD = (0.55, 0.65)
SRC_AUDIO = {"A01": f"{INTERVIEWS}/A01_oprah_book_club_tina_knowles_full_podcast.mp3", "A02": f"{INTERVIEWS}/A02_npr_tina_knowles_memoir_interview.mp3",
             "A03": f"{INTERVIEWS}/A03_matriarch_official_audiobook_sample.mp3", "V01": f"{EP}/audio/v01.wav"}
ASR_OF = {"A01": "a01", "A02": "a02", "A03": "a03", "V01": "v01"}

def dur_of(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
def words(src):
    d = json.load(open(f"{ASR}/{ASR_OF[src]}.json")); return [(t, w) for s in d["segments"] for t, w in s["words"]]
def rms_db(path):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768; h = 160; n = len(a) // h; return 20 * np.log10(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-7)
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

def credits_from_guide():
    """### filename -> Credit line, from the research folder's SOURCE_GUIDE.md"""
    out = {}; cur = None
    for line in open(f"{D1}/SOURCE_GUIDE.md", encoding="utf-8"):
        m = re.match(r"^### (\S+)", line)
        if m: cur = m.group(1); continue
        m = re.match(r"^- Credit: (.+)", line.strip())
        if m and cur: out[cur] = m.group(1).strip()
    return out

def main():
    DUR_O, DUR_N = dur_of(OPEN_MP3), dur_of(NARR_MP3)
    db = rms_db(NARR_MP3)
    gaps = []
    for g in S.GAPS:
        c, run = pause_centre(db, g["at"] - .6, g["at"] + .6); L = (g["se"] - g["ss"]) + GAP_PAD[0] + GAP_PAD[1]
        assert run >= .25, f"{g['id']}: no real pause near {g['at']} (quiet {run:.2f} s)"
        assert g["se"] <= dur_of(SRC_AUDIO[g["src"]]) + .01
        gaps.append(dict(g, raw=round(c, 2), quiet=run, length=round(L, 3)))
    gaps.sort(key=lambda g: g["raw"])
    A0 = STING_IN + A_LEAD; B0 = A0 + DUR_O + A_TAIL
    def fO(r): return A0 + r
    def fN(r, before=False): return B0 + r + sum(g["length"] for g in gaps if (g["raw"] < r if before else g["raw"] <= r))
    def gstart(g): return B0 + g["raw"] + sum(x["length"] for x in gaps if x["raw"] < g["raw"])
    for g in gaps: g["t0"] = round(gstart(g), 3); g["t1"] = round(g["t0"] + g["length"], 3); g["audio_at"] = round(g["t0"] + GAP_PAD[0], 3)
    F = {"O": fO, "N": fN}
    shots = sorted(S.SHOTS, key=lambda s: (s["rec"] != "O", s["t"]))
    # film start of every shot
    for i, s in enumerate(shots):
        s["t0f"] = STING_IN if i == 0 else F[s["rec"]](s["t"], before=False) if s["rec"] == "N" else fO(s["t"])
    end_n = fN(DUR_N); TEND = end_n + HOLD_END
    for a, b in zip(shots, shots[1:]): a["t1f"] = b["t0f"]
    shots[-1]["t1f"] = TEND
    # a shot starting exactly on a gap point (E9) begins before the gap
    for s in shots:
        if s["rec"] == "N":
            for g in gaps:
                if abs(g["raw"] - s["t"]) < .7 and g["raw"] >= s["t"]: s["t0f"] = fN(s["t"], before=True)
    for a, b in zip(shots, shots[1:]): a["t1f"] = b["t0f"]
    def shot_gap(s):
        if s["rec"] != "N": return None
        for g in gaps:
            if fN(s["t"], before=True) - 1e-6 <= g["t0"] <= s["t1f"] + 1e-6: return g
        return None
    def tf(s, t):                                                       # a time in a shot's recording (or ("g", s) inside its gap) -> film
        if isinstance(t, (list, tuple)):
            g = shot_gap(s); assert g is not None, f"no gap inside shot at {s['rec']} {s['t']}"; return g["t0"] + t[1]
        return F[s["rec"]](t) if s["rec"] == "N" else fO(t)
    cues = {k: round(F[r](t), 3) for k, (r, t) in S.CUES.items()}
    out_shots = []; sfx = []; windows = {}; clipjobs = {}; vdur = {}; audio = []; chapters = []; slips = []; cbs = []
    credits_guide = credits_from_guide(); used_media = set()
    def add_sfx(t, name, db_, trim=None): sfx.append(dict(t=round(t, 3), name=name, db=db_, trim=trim))
    def foot(vid):
        if vid not in vdur:
            f = [x for x in os.listdir(BROLL) if x.startswith(vid + "_")][0]; vdur[vid] = (f, dur_of(f"{BROLL}/{f}"))
        return vdur[vid]
    for s in shots:
        k = s["k"]; t0, t1 = round(s["t0f"], 3), round(s["t1f"], 3); g = shot_gap(s)
        if k == "T":
            cam = [(round(tf(s, t), 3), tgt, d) for (t, tgt, d) in s["cam"]]
            loupe = [(round(tf(s, a), 3), round(tf(s, b), 3), tgt, R, M) for a, b, tgt, R, M in s["loupe"]]
            tags = [(round(tf(s, a), 3), round(tf(s, b), 3), tgt, lines, side, lead) for a, b, tgt, lines, side, lead in s["tags"]]
            light = [(round(tf(s, a) if s["rec"] == "N" else fO(a), 3), v) for a, v in s["light"]] if s["light"] else None
            slide = []
            for name, a, b, dest in (s["slide"] or []):
                slide.append((name, round(tf(s, a), 3), round(tf(s, b), 3), dest))
            sh = dict(k="T", t0=t0, t1=t1, cam=cam, loupe=loupe, tags=tags, light=light, slide=slide, rec=s["rec"], raw=s["t"])
            for (ct, tgt, d) in cam[1:]:
                if d >= 1.4: add_sfx(ct + d * .5, "whoosh-slow-soft", -40)
                if tgt[0] == "tape" and d >= 1.4: add_sfx(ct + .1, "foley-fabric-slide", -33)
            for (a, b, tgt, R, M) in loupe: add_sfx(a + .42, "foley-glass-touch", -31)
            for (a, b, *_r) in tags: add_sfx(a + .02, "foley-card-touch", -33)
            for (name, a, b, dest) in slide: add_sfx(a, "foley-paper-slide", -27)
            if light:
                for (a, v), (b, w) in zip(light, light[1:]):
                    if w > v + .5: add_sfx(b, "mechanical-switch-heavy", -21)
                    if w < v - .5: add_sfx(a, "mechanical-switch-light", -23)
        elif k == "D":
            layers = []
            for j, Ly in enumerate(s["layers"]):
                vid, ss = Ly["clip"]; tin = tf(s, s["t"] + Ly["t_in"]) if Ly["t_in"] > 0 else t0; tout = t1 if Ly["t_out"] is None else tf(s, s["t"] + Ly["t_out"])
                need = (tout - tin) + .15; fname, fd = foot(vid); avail = fd - ss - .05; speed = 1.0 if need <= avail else round(avail / need, 3)
                assert speed >= .5, f"{vid} @ {ss}: needs {need:.1f} s, has {avail:.1f} s"
                if speed < 1: print(f"  slow-motion {vid} from {ss}: speed {speed:.2f} ({need:.1f} s from {avail:.1f} s)")
                windows.setdefault(vid, []).append((ss, ss + need * speed, f"{s['rec']} {s['t']}"))
                key = f"{vid}_{ss:06.2f}_{speed:.3f}"; clipjobs[key] = dict(file=fname, ss=ss, dur=round(need * speed + .1, 3), speed=speed); used_media.add(fname)
                keys = []
                for kk in Ly["keys"]:
                    kt = kk[0]; ft = (g["t0"] + kt[1]) if isinstance(kt, (list, tuple)) else tf(s, s["t"] + Ly["t_in"] + kt)
                    keys.append((round(ft, 3), *kk[1:]))
                keys.sort(key=lambda x: x[0])
                dev = (tin + Ly["develop"]) if Ly["develop"] is not None else None
                layers.append(dict(shape=Ly["shape"], clip=key, t_in=round(tin, 3), t_out=round(tout, 3), keys=keys, develop=dev, fill=Ly["fill"], lamps=[(a, b, round(tin + c, 3)) for a, b, c in Ly["lamps"]],
                                   fade=Ly["fade"], fade_in=j > 0, fade_out=Ly["t_out"] is not None))
                if dev is not None: add_sfx(dev, "mechanical-shutter-light", -27)
                if j > 0: add_sfx(tin + .3, "whoosh-slow-soft", -37)
                for (_a, _b, lt_on) in layers[-1]["lamps"]: add_sfx(lt_on, "data-tick", -38)
            labels = [(s["label"], 64, 1012)]
            sh = dict(k="D", t0=t0, t1=t1, layers=layers, labels=labels)
            if g is not None and g["src"] == "A03":                           # a reading from the memoir, typed beside the window
                import de5
                ws = [(round(g["audio_at"] + (t - g["ss"]), 3), w) for t, w in words(g["src"]) if g["ss"] - .02 <= t <= g["se"] - .05]
                lay, hgt = de5.layout_quote(ws, maxw=760 if g["id"] == "E2" else 820)
                x, y = (150, 420) if g["id"] == "E2" else (550, 560)
                sh["quote"] = dict(t_on=g["t0"] + .3, header=g["who"], source=g["source"], x=x, y=y, h=hgt, words=[(a, b, c, d) for a, b, c, d in lay])
            out_shots.append(sh)
        elif k == "C":
            sh = dict(k="C", t0=t0, t1=t1, n=s["n"], title=S.CHAPTERS[s["n"]]); chapters.append(dict(n=s["n"], title=S.CHAPTERS[s["n"]], t=t0))
            add_sfx(t0 + .12, "SEW", -27, .95); add_sfx(t0 + .1, "whoosh-medium-soft", -33); add_sfx(t0 + 1.45, "impact-deep-soft", -35)
            out_shots.append(sh); continue
        elif k == "X":
            sh = dict(k="X", t0=t0, t1=t1, name_at=round(fO(s["name_at"]), 3)); add_sfx(t0 + .2, "shimmer-long-soft", -30); add_sfx(sh["name_at"], "whoosh-medium-soft", -34)
            out_shots.append(sh); continue
        if k == "T": out_shots.append(sh)
    # ---- the excerpts: audio, slips, the CBS print, the lower thirds
    for g in gaps:
        audio.append(dict(id=g["id"], src=g["src"], file=SRC_AUDIO[g["src"]], ss=g["ss"], dur=round(g["se"] - g["ss"], 3), at=g["audio_at"]))
        if g["id"] in S.SLIPS:
            cx, cy, rot = S.SLIPS[g["id"]]; ws = [(round(g["audio_at"] + (t - g["ss"]), 3), w) for t, w in words(g["src"]) if g["ss"] - .02 <= t <= g["se"] - .05]
            slips.append(dict(name=g["id"], cx=cx, cy=cy, rot=rot, header=g["who"], source=g["source"], words=ws, t_in=g["t0"] - .2, t_out=g["t1"] + .5))
    # the slips slide in (set by the T shots) and leave after their excerpt
    for sh in out_shots:
        if sh["k"] == "T":
            for (name, a, b, dest) in sh["slide"]:
                for sl in slips:
                    if sl["name"] == name: sl["slide_in"] = (a, b)
    cbs_clip = {}
    def cbs_win(t0, t1, ss, tag):
        key = f"cbs_{tag}"; cbs_clip[key] = dict(src="V01", ss=ss, dur=round(t1 - t0 + .3, 3)); cbs.append((round(t0, 3), round(t1, 3), key))
    gE3 = [g for g in gaps if g["id"] == "E3"][0]; gE6 = [g for g in gaps if g["id"] == "E6"][0]
    cbs_win(fN(72.6), fN(78.45), 102.4, "ch1"); cbs_win(gE3["audio_at"], gE3["audio_at"] + (gE3["se"] - gE3["ss"]) + .5, gE3["ss"], "e3")
    cbs_win(gE6["audio_at"], gE6["t1"] - .1, gE6["ss"], "e6"); cbs_win(gE6["t1"] - .1, fN(639.6), 127.6, "ch6")   # E6, then another stretch of the interview, silent under the narration
    lts = [dict(t0=g["audio_at"] + .2, t1=g["audio_at"] + (g["se"] - g["ss"]) - .1, l1=g["lt"][0], l2=g["lt"][1]) for g in gaps if "lt" in g]
    for l in lts: add_sfx(l["t0"] + .55, "whoosh-medium-soft", -36)
    # ---- footage windows never reused
    for vid, ws in windows.items():
        ws.sort()
        for (a0, a1, sa), (b0, b1, sb) in zip(ws, ws[1:]): assert a1 <= b0 + 1e-6, f"{vid}: footage used twice: {sa} [{a0:.1f}-{a1:.1f}] and {sb} [{b0:.1f}-{b1:.1f}]"
    # ---- card sounds
    for k_, t in cues.items():
        if k_[:2] in ("lg", "md") and k_ not in ("md4",): add_sfx(t - .05, "writing-pen-tick", -31)
        elif k_ in ("li2",): add_sfx(t, "writing-pen-draw", -29, .6)
        elif k_ in ("rc3",): add_sfx(t, "writing-pen-draw", -31, .75)
        elif k_ in ("g1", "g2", "g3"): add_sfx(t, "writing-pen-draw", -32, 1.0)
        elif k_ == "dr2": add_sfx(t, "SEW", -28, 1.2)
        else: add_sfx(t, "data-tick", -36)
    # ---- the ending
    T_card = TEND; T_roll = T_card + CARD_DUR - .5; T_out = T_roll + ROLL_DUR; TOTAL = T_out + STING_OUT
    add_sfx(fN(823.1), "shimmer-long-soft", -31)
    cred = credits(credits_guide, used_media)
    out_shots.insert(0, dict(k="sting", which="intro", t0=0.0, t1=STING_IN))
    out_shots[1]["t0"] = STING_IN
    out_shots += [dict(k="credits_card", t0=round(T_card, 3), t1=round(T_card + CARD_DUR, 3), props=cred["card"]), dict(k="credits_roll", t0=round(T_roll, 3), t1=round(T_out, 3), sections=cred["sections"]),
                  dict(k="sting", which="outro", t0=round(T_out, 3), t1=round(TOTAL, 3))]
    out_shots[-4]["t1"] = round(T_card, 3)
    add_sfx(T_card + .3, "shimmer-long-soft", -31)
    sfx.sort(key=lambda x: x["t"])
    TL = dict(fps=FPS, total=round(TOTAL, 3), A0=A0, B0=B0, dur_open=DUR_O, dur_narr=DUR_N, gaps=[{k: g[k] for k in ("id", "src", "raw", "quiet", "length", "t0", "t1", "audio_at")} for g in gaps],
              shots=out_shots, sfx=sfx, audio=audio, cues=cues, slips=slips, cbs=cbs, cbs_clips=cbs_clip, lower_thirds=lts, clipjobs=clipjobs, chapters=chapters, credits=cred,
              end_narration=round(end_n, 3), credits_t=round(T_card, 3), roll_t=round(T_roll, 3), outro_t=round(T_out, 3), light_off=round(fN(830.6), 3))
    json.dump(TL, open(f"{EP}/timeline.json", "w"), indent=1, ensure_ascii=False)
    kinds = {}
    for s in out_shots: kinds[s["k"]] = kinds.get(s["k"], 0) + 1
    print(f"total {TOTAL / 60:.2f} min ({TOTAL:.1f} s); shots {kinds}; footage windows {sum(len(v) for v in windows.values())} from {len(windows)} clips; sfx {len(sfx)}")
    for g in gaps: print(f"  {g['id']} {g['src']} at narration {g['raw']:.2f} (quiet {g['quiet']:.2f} s) film {g['t0']:.2f}-{g['t1']:.2f}")
    for c in chapters: print(f"  chapter {c['n']} {c['title']}: {int(c['t']) // 60}:{c['t'] % 60:05.2f}")
    print(f"  narration ends {end_n:.1f}; credits {T_card:.1f}; outro {T_out:.1f}")

def credits(guide, used_media):
    photo = ["Tina Knowles, 2008 (two portraits): Jennifer-Meg, CC BY 3.0, via Wikimedia Commons",
             "Tina Knowles, 2010: Catherine Servel, CC BY-SA 3.0, via Wikimedia Commons",
             "Beyoncé Cosmetology Center, 2010: dumbonyc, CC BY-SA 2.0, via Wikimedia Commons",
             "Tina Knowles at the HollyRod DesignCare gala, 2023: Ewingmason, crop by Shoot for the Stars, CC BY-SA 4.0, via Wikimedia Commons",
             "Destiny's Child backstage, 2001: Gillian Laub / Vanity Fair",
             "Young Tina Knowles; Beyoncé and Solange: Harper's Bazaar",
             "Agnéz Deréon; Beyoncé and Solange at school: courtesy of Tina Knowles, via Harper's Bazaar",
             "Tina Knowles, 2025: Harper's Bazaar",
             "Author portrait, Matriarch pages and cover: Penguin Random House / One World",
             "Billboard Women in Music, 2025: REVOLT (reported photographer Christopher Polk)",
             "Tina Knowles and Beyoncé: HOLA",
             "Matriarch celebration, 2025: That Grape Juice",
             "Family photographs: family archive, as published"]
    foot = sorted({" ".join(guide.get(f, "?").split()) for f in used_media}, key=str.lower)
    sections = [dict(title="PHOTOGRAPHY", lines=photo),
                dict(title="CC LICENSED PHOTOGRAPHS", lines=["Shown as prints on a light table: bordered, cropped and magnified.", "Licences: creativecommons.org/licenses"]),
                dict(title="INTERVIEWS & READINGS", lines=["CBS Mornings / CBS News", "The Oprah Podcast: Oprah's Book Club", "NPR: Morning Edition", "Matriarch audiobook: Penguin Random House Audio"]),
                dict(title="ILLUSTRATIVE FOOTAGE (PEXELS)", lines=[", ".join(foot[i:i + 3]) for i in range(0, len(foot), 3)]),
                dict(title="SOUND", lines=["Sound effects: sfx-kit (CC0) and ElevenLabs"])]
    card = dict(lines=[["Photography", "Individual credited photographers & publishers"], ["Archival Footage", "CBS Mornings / CBS News"], ["Interviews & Readings", "The Oprah Podcast, NPR, Penguin Random House Audio"]],
                note="Individual credits and licensing details appear in the video description.", producers="Angelia Stone & Cheryl Pullins", copyright="© 2026 HOPE Media Group")
    return dict(card=card, sections=sections)

if __name__ == "__main__": main()
