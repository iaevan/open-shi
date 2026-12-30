"""Turn the picture plan (shots.py) and the voice timeline (narration) into a concrete edit: cuts, clip lengths, overlay timings, acts.

    python3 -I iconic/tools/plan.py      ->  $ICONIC_WORK/build/plan.json   (and a printed summary with warnings)

The film is cut into four "acts" at chapter cards (each is rendered as its own HyperFrames project and the four are joined), so a render problem costs
minutes, not the whole film.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film  # noqa: E402
import shots as S  # noqa: E402

LEAD = 0.16        # pictures arrive a hair before the words they illustrate
XF = 0.45          # default cross-dissolve
MIN_SHOT = 1.15
TAIL = 10.8        # end card after the voice's last word
CARD_LEN = 2.7
FADE_IN = 0.8      # first picture comes up from black


def parse_media(spec, sinfo):
    if spec in ("BLACK", "WAVE"):
        return {"kind": spec.lower(), "key": spec.lower()}
    if spec in ("IPINK", "IBC"):
        return {"kind": "still", "src": "f51d30aa.jpg" if spec == "IPINK" else "IBC_up.png", "key": spec.lower()}
    m = re.fullmatch(r"I(\d+)", spec)
    if m:
        n = m.group(1)
        src = f"IMG_{n}.JPG" if n != "3807" else "IMG_3807.WEBP"
        return {"kind": "still", "src": src, "key": f"i{n}"}
    m = re.fullmatch(r"S(\d+)([cs])?(?:@([\d.]+))?", spec)
    if not m:
        raise ValueError(f"bad media spec {spec!r}")
    n, force, off = int(m.group(1)), m.group(2), m.group(3)
    info = sinfo[str(n)]
    kind = "clip" if (force == "c" or (force is None and n in S.CLIPS)) else "still"
    if n in S.SKIP:
        print(f"  WARNING shot {n} is on the skip list ({spec})")
    a, b = info["a"], info["b"]
    if kind == "still":
        t = a + (float(off) if off else 0.5 * (b - a))
        return {"kind": "still", "shot": n, "t": round(t, 2), "crop": info["crop"], "key": f"s{n}_{int(t * 10)}"}
    return {"kind": "clip", "shot": n, "a": a, "b": b, "off": float(off) if off else 0.1, "crop": info["crop"]}


def main():
    A = film.Anchors()
    tl = A.tl
    sinfo = json.load(open(os.path.join(film.WORK, "vf", "shotinfo.json")))
    events = tl["events"]
    voice_end = tl["voice_end"]
    total = round(voice_end + TAIL - 0.0, 2)
    cuts = []      # shot dicts
    texts = []
    cards, title = [], None
    bites = []

    chap_cards = {c["card_t0"]: c for c in tl["chapters"]}
    romans = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
    for i, c in enumerate(tl["chapters"]):
        cards.append({"t0": c["card_t0"], "dur": c["card_dur"], "key": c["key"], "title": c["title"], "num": romans[i]})

    def add(t, spec, opts, why):
        cuts.append({"t0": round(t, 2), "spec": spec, "opts": opts, "why": why})

    for ei, ev in enumerate(events):
        k = ev["kind"]
        if k == "beat":
            bid = ev["id"]
            items = S.PLAN[bid]
            t_first = 0.0 if bid == "o1" else ev["t0"] - 0.3
            for j, (anc, spec, opts) in enumerate(items):
                t = t_first if anc is None else A.at(bid, anc) - LEAD
                add(t, spec, dict(opts), bid)
        elif k == "bite":
            b = tl["bites"][ev["id"]]
            add(ev["t0"] - 0.2, f"BITE:{ev['id']}", {"xf": 0.35}, "bite " + ev["id"])
            bites.append({"id": ev["id"], "t0": ev["t0"], "dur": ev["dur"], "src_a": b["src_a"], "src_b": b["src_b"], "words": b["words"], "text": b["text"]})
            texts.append({"t0": ev["t0"] + 0.35, "dur": 3.4, "kind": "namet", "text": S.BITE_NAME})
        elif k == "title":
            title = {"t0": ev["t0"], "dur": ev["dur"]}
            add(ev["t0"] - 0.9, "BLACK", {"xf": 0.8}, "title")
    for c in cards:
        add(c["t0"] - 0.4, "BLACK", {"xf": 0.4}, "card " + c["key"])
    # end card: black from the voice's last word
    c2_end = A.beats["c2"]["t0"] + A.beats["c2"]["dur"]
    add(c2_end + 1.4, "BLACK", {"xf": 1.2}, "end")

    cuts.sort(key=lambda c: c["t0"])
    # drop cards' black if a card sits inside another black
    for i, c in enumerate(cuts):
        nxt = cuts[i + 1]["t0"] if i + 1 < len(cuts) else total
        if nxt - c["t0"] < MIN_SHOT and c["why"] not in ("end",) and i + 1 < len(cuts):
            print(f"  note: shot at {c['t0']} ({c['spec']}, {c['why']}) lasts only {nxt - c['t0']:.2f}s")
        c["t1"] = round(nxt, 2) if i + 1 < len(cuts) else total
    # media resolution (+ clip length planning)
    for c in cuts:
        spec = c["spec"]
        if spec.startswith("BITE:"):
            c["media"] = {"kind": "bite", "id": spec.split(":")[1], "key": "bite_" + spec.split(":")[1]}
        else:
            c["media"] = parse_media(spec, sinfo)
        xf = c["opts"].get("xf", XF)
        c["xf"] = xf
        slot = c["t1"] - c["t0"] + 0.5      # the next shot dissolves over the end of this one
        m = c["media"]
        if m["kind"] == "clip":
            avail = (m["b"] - 0.08) - (m["a"] + m["off"])
            rate = c["opts"].get("slow", 1.0)
            floor = min(rate, 0.82)
            need = slot * rate                      # source seconds to cover the slot at this rate
            if need > avail:
                r2 = max(floor, avail / slot)
                if r2 < rate:
                    rate = r2
            hold = max(0.0, slot - avail / rate)
            m.update({"rate": round(rate, 3), "src_len": round(min(avail, slot * rate), 2), "out_len": round(slot, 2), "hold": round(hold, 2)})
            m["key"] = f"c{m['shot']}_{int(m['off'] * 10)}_{int(slot * 10)}_{int(rate * 100)}"
            if hold > 0.25:
                print(f"  clip S{m['shot']} at {c['t0']} ({c['why']}): wants {slot:.1f}s, has {avail:.1f}s at x{rate} -> holds last frame {hold:.1f}s")
        c["slot"] = round(slot, 2)

    # overlays
    def beat_end(bid):
        return A.beats[bid]["t0"] + A.beats[bid]["dur"]
    for bid, items in S.TEXT.items():
        for anc, kind, text, dur in items:
            t = A.at(bid, anc) - 0.05
            if kind == "songs":
                lines = text.split("|")
                times = []
                for ln in lines:
                    try:
                        times.append(A.at(bid, re.sub(r"[.,]", "", ln)) - 0.05)
                    except KeyError:
                        times.append(None)
                if any(x is None for x in times):
                    times = [t + (dur * 0.7) * i / max(1, len(lines) - 1) for i in range(len(lines))]
                end = min(t + dur, beat_end(bid) + 0.6)
                texts.append({"t0": round(t, 2), "dur": round(end - t, 2), "kind": "songs", "lines": lines, "times": [round(x, 2) for x in times]})
            else:
                end = t + dur
                texts.append({"t0": round(t, 2), "dur": dur, "kind": kind, "text": text})
    # overlays that share a place on screen must not overlap: a text ends (with a breath) where the next one in its group begins
    groups = {"lower": ("name", "stamp", "line"), "left": ("kw", "year", "songs", "big")}
    for g, kinds in groups.items():
        mine = sorted([t for t in texts if t["kind"] in kinds], key=lambda t: t["t0"])
        for a, b in zip(mine, mine[1:]):
            room = b["t0"] - 0.12 - a["t0"]
            if room < a["dur"]:
                if room < 1.0:
                    print(f"  note: overlay {a['kind']} at {a['t0']} only gets {room:.2f}s before the next")
                a["dur"] = round(max(0.6, room), 2)
    # the sign-off
    t_ang = A.at("c2", "angelia stone") - 0.05
    texts.append({"t0": round(t_ang, 2), "dur": 4.2, "kind": "name", "text": "ANGELIA STONE|Founder, Hope Media Group"})
    t_ic = A.at("c2", "iconic")
    t_bold = A.at("c2", "bold")
    t_bril = A.at("c2", "brilliant")
    t_beau = A.at("c2", "beautiful")
    texts.append({"t0": round(t_ic - 0.1, 2), "dur": round(t_bold - t_ic + 0.0, 2), "kind": "wordmark", "text": "ICONIC|Her Story"})
    texts.append({"t0": round(t_bold - 0.05, 2), "dur": round(total - t_bold, 2), "kind": "tagline", "words": ["Bold.", "Brilliant.", "Beautiful."], "times": [round(t_bold - 0.05, 2), round(t_bril - 0.05, 2), round(t_beau - 0.05, 2)]})

    # acts: at chapter cards
    bounds = [0.0] + [c["t0"] for c in cards if c["key"] in ("solo", "return", "generation")] + [total]
    acts = [{"id": f"act{i + 1}", "t0": round(bounds[i], 2), "t1": round(bounds[i + 1], 2)} for i in range(len(bounds) - 1)]
    plan = {"total": total, "voice_end": voice_end, "acts": acts, "cuts": cuts, "texts": texts, "cards": cards, "title": title, "bites": bites}
    os.makedirs(film.BUILD, exist_ok=True)
    json.dump(plan, open(os.path.join(film.BUILD, "plan.json"), "w"), indent=1)
    n_clip = sum(1 for c in cuts if c["media"]["kind"] == "clip")
    n_still = sum(1 for c in cuts if c["media"]["kind"] == "still")
    print(f"total {total}s ({int(total // 60)}:{total % 60:04.1f}), {len(cuts)} cuts ({n_clip} clips, {n_still} stills), {len(texts)} overlays, acts:",
          [(a['id'], a['t0'], a['t1']) for a in acts])
    durs = [c["t1"] - c["t0"] for c in cuts if c["media"]["kind"] in ("clip", "still")]
    print("shot length: mean %.1fs, min %.1fs, max %.1fs" % (sum(durs) / len(durs), min(durs), max(durs)))


if __name__ == "__main__":
    main()
