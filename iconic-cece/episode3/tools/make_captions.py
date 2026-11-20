"""Episode Three captions (SRT + WebVTT) and YouTube chapter list, from the ASR word timings of Cheryl's two recordings.
usage: python3 make_captions.py <out_dir> [--a-dur S --intro-dur S]      (offsets default to the values in the timelines / stings)
The words are machine-transcribed (Parakeet) and then corrected with the list below (names, titles, numbers); they are AUTO-GENERATED
and must be proof-read against the script before upload. The sting parts (intro/outro) carry no speech, so they have no cues."""
import json, os, re, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import EP, WORK, LEAD, norm, film_starts

BRK = "|"      # forced cue break after this token
# normalized phrase -> replacement text (tokens after the first are consumed; trailing punctuation of the last consumed word is kept)
PH = {
    "the woman before hollywood": "The Woman Before Hollywood" + BRK, "discovering a dream in adulthood": "Discovering a Dream in Adulthood" + BRK,
    "the woman who stole the scene": "The Woman Who Stole the Scene" + BRK, "welcome to 227": "Welcome to 227" + BRK, "the music behind the laughter": "The Music Behind the Laughter" + BRK,
    "the music be hind the lauf ter": "The Music Behind the Laughter" + BRK, "a legacy across generations": "A Legacy Across Generations" + BRK, "its never too late": "It's Never Too Late" + BRK,
    "the woman we will always remember": "The Woman We Will Always Remember" + BRK, "the hope reflection still becoming": "The HOPE Reflection: Still Becoming" + BRK,
    "closing iconic her story": "Closing: Iconic Her Story" + BRK,
    "two hundred twenty seven": "227", "two two seven": "227", "june fourteenth nineteen thirty one": "June 14, 1931", "nineteen forty nine": "1949", "nineteen seventy five": "1975", "nineteen eighty five": "1985",
    "twenty twenty six": "2026", "isabel sandford": "Isabel Sanford", "jack a harry": "Jackée Harry", "the huglies": "The Hughleys", "the fresh prince of bel air": "The Fresh Prince of Bel-Air", "this is iconic her story": "This is ICONIC: Her Story",
    "prime time emmy": "Primetime Emmy", "marlas memory lane": "Marla's Memory Lane",
    "the music behind the laufter": "The Music Behind the Laughter" + BRK, "time line": "timeline", "some one": "someone", "to day": "today", "ground breaking": "groundbreaking", "quick witted": "quick-witted",
    "spin off": "spin-off", "business woman": "businesswoman", "sixty five": "sixty-five", "ninety five": "ninety-five", "this has been iconic her story": "This has been ICONIC: Her Story",
}
WORD = {"marla": "Marla", "gibbs": "Gibbs", "margaret": "Margaret", "bradley": "Bradley", "douglas": "Douglas", "ophelia": "Ophelia", "kemp": "Kemp", "chicago": "Chicago", "illinois": "Illinois", "detroit": "Detroit",
        "wendell": "Wendell", "phillips": "Phillips", "united": "United", "airlines": "Airlines", "los": "Los", "angeles": "Angeles", "jeffersons": "Jeffersons", "jefferson": "Jefferson", "florence": "Florence", "johnston": "Johnston",
        "george": "George", "louise": "Louise", "sherman": "Sherman", "hemsley": "Hemsley", "isabel": "Isabel", "manhattan": "Manhattan", "norman": "Norman", "lear": "Lear", "mary": "Mary", "jenkins": "Jenkins", "sandra": "Sandra",
        "clark": "Clark", "regina": "Regina", "king": "King", "brenda": "Brenda", "hal": "Hal", "williams": "Williams", "lester": "Lester", "angela": "Angela", "washington": "Washington", "hollywood": "Hollywood",
        "emmy": "Emmy", "blackish": "Black-ish", "hope": "HOPE", "iconic": "ICONIC", "black": "Black", "american": "American", "america": "America", "jazz": "jazz", "marlas": "Marla's"}
TITLES = [("all in the family", "All in the Family"), ("a jazz supper club", "a jazz supper club"), ("this is us", "This Is Us"), ("its never too late", "It's Never Too Late")]

def split_punct(tok):
    m = re.match(r"^(.*?)([.,?!;:]*)$", tok); return m.group(1), m.group(2)

def fix_words(words):
    """words: [(t, token)] -> [(t, text)] with names/numbers/titles corrected"""
    out = []; i = 0; n = len(words)
    keys = sorted(PH, key=lambda k: -len(k.split()))
    while i < n:
        hit = False
        for k in keys:
            kt = k.split(); m = len(kt)
            if i + m <= n and [norm(words[i + j][1]) for j in range(m)] == [norm(x) for x in kt]:
                last = words[i + m - 1][1]; _, punct = split_punct(last); rep = PH[k]
                if isinstance(rep, tuple):                                   # several output tokens, shared start time
                    for r in rep: out.append((words[i][0], r))
                else:
                    force = rep.endswith(BRK); rep = rep.rstrip(BRK) + (punct if punct else ("." if force else ""))
                    out.append((words[i][0], (BRK if force else "") + rep + (BRK if force else "")))        # headings break the cue before and after
                i += m; hit = True; break
        if hit: continue
        t, w = words[i]; base, punct = split_punct(w); nb = norm(base)
        if nb == "antoine" and i + 1 < n and norm(words[i + 1][1]) == "there" and not punct: punct = "."      # the ASR drops 'Fisher' + the full stop here
        if nb in WORD and w.lower() != WORD[nb].lower(): base = WORD[nb]
        out.append((t, base + punct)); i += 1
    # title capitalisation passes on the joined text are cheap and safe because a replacement is applied token-wise afterwards
    return out

def tidy(text):
    text = re.sub(r"\bHope Media Group\b", "HOPE Media Group", text); text = re.sub(r"\bAt Hope\b", "At HOPE", text)
    text = re.sub(r"\bBlack\b", "Black", text); text = re.sub(r"([,;]) Your\b", r"\1 your", text)
    for a, b in TITLES: text = re.sub(r"\b" + re.escape(a) + r"\b", b, text, flags=re.I) if a in text.lower() else text
    text = re.sub(r"\bblack\b", "Black", text)                                   # 'Black' capitalised (women, actresses, ...)
    text = re.sub(r"\bAcademy award\b", "Academy Award", text); text = re.sub(r"\bTony award\b", "Tony Award", text)
    text = re.sub(r"\bPrimetime emmy award\b", "Primetime Emmy Award", text, flags=re.I)
    text = re.sub(r"\bmemoir, Finding Me\b", "memoir, Finding Me", text)
    return re.sub(r"\s+", " ", text).strip()

def cues(words, off, maxc=76, maxd=5.2, tail=.5):
    """greedy cue builder: break at sentence end / long pause / forced break / length; prefer clause breaks near the limit"""
    toks = fix_words(words); out = []; cur = []
    def end_of(i):  # end time of token i
        return min(toks[i + 1][0], toks[i][0] + tail) if i + 1 < len(toks) else toks[i][0] + tail
    def flush(a, b):
        seg = toks[a:b]
        if not seg: return
        txt = " ".join(x[1].strip(BRK) for x in seg); txt = tidy(txt)
        t0 = seg[0][0]; t1 = end_of(b - 1)
        out.append([t0 + off, t1 + off, txt])
    start = 0; i = 0
    while i < len(toks):
        if toks[i][1].startswith(BRK) and i > start: flush(start, i); start = i
        t, w = toks[i]; txt_len = len(" ".join(x[1] for x in toks[start:i + 1])); dur = end_of(i) - toks[start][0]
        nxt_gap = (toks[i + 1][0] - end_of(i)) if i + 1 < len(toks) else 9
        endsent = bool(re.search(r"[.?!]$", w.strip(BRK))) or w.endswith(BRK)
        if (endsent and txt_len > 8) or w.endswith(BRK) or nxt_gap > .3 and txt_len > 22 or txt_len > maxc or dur > maxd:
            if (txt_len > maxc or dur > maxd) and i > start:           # too long: back up to the last clause break
                j = i
                while j > start and not re.search(r"[,;:]$", toks[j - 1][1]): j -= 1
                if j - start >= 3: i = j - 1
                elif i > start: i -= 1
            flush(start, i + 1); start = i + 1
        i += 1
    flush(start, len(toks))
    # break each cue into <=2 balanced lines of ~42 characters
    for c in out:
        t = c[2]
        if len(t) > 42:
            words_ = t.split(" "); best = None
            for k in range(1, len(words_)):
                a, b = " ".join(words_[:k]), " ".join(words_[k:]); sc = abs(len(a) - len(b)) + (0 if re.search(r"[,;:.]$", a) else 6)
                if best is None or sc < best[0]: best = (sc, a, b)
            c[2] = best[1] + "\n" + best[2]
    # no gaps shorter than 80 ms between consecutive cues, min duration 0.9 s
    for k, c in enumerate(out):
        if c[1] - c[0] < .9: c[1] = c[0] + .9
        if k + 1 < len(out) and out[k + 1][0] < c[1]: c[1] = max(c[0] + .5, out[k + 1][0] - .04)
    return out

def ts(t, vtt=False):
    ms = round(t * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{'.' if vtt else ','}{ms:03d}"

def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip())

def main():
    outd = sys.argv[1]; os.makedirs(outd, exist_ok=True)
    TA = json.load(open(f"{EP}/timeline_A.json")); TB = json.load(open(f"{EP}/timeline_B.json"))
    pa = f"{EP}/partA.mp4"; si = f"{EP}/sting_intro.mp4"
    a_dur = dur(pa) if os.path.exists(pa) else TA["duration"]; i_dur = dur(si) if os.path.exists(si) else 8.4
    for k, v in zip(sys.argv, sys.argv[1:]):
        if k == "--a-dur": a_dur = float(v)
        if k == "--intro-dur": i_dur = float(v)
    a0, b0 = film_starts(a_dur, i_dur); offA = a0 + LEAD["A"]; offB = b0 + LEAD["B"]
    allc = []; gaps = TB.get("gaps", []); PAD = 0.5; MAN = json.load(open(f"{EP}/lib_manifest.json"))["clips"]
    for part, off in (("intro", offA), ("full", offB)):
        d = json.load(open(f"{EP}/asr_{part}.json")); words = [(t, x) for s in d["segments"] for t, x in s["words"] if norm(x)]
        if part == "full": words = [(t + sum(g["dur"] for g in gaps if g["raw"] <= t), x) for t, x in words]          # narration after an interview insert is shifted by its length
        allc += cues(words, off)
    for g in gaps:                                                           # Viola's own words in the interview inserts (from the ASR of the source video)
        c = MAN[g["clip"]]; stem = os.path.splitext(c["src"])[0]; d = json.load(open(f"{EP}/asr_clips/{stem}.json"))
        w = [(t - c["t0"], x) for s in d["segments"] for t, x in s["words"] if norm(x) and c["t0"] - .05 <= t <= c["t0"] + c["dur"]]
        allc += cues(w, b0 + g["t0"] + PAD)
    allc.sort(key=lambda c: c[0])
    srt = "".join(f"{i}\n{ts(a)} --> {ts(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(allc, 1))
    vtt = "WEBVTT\n\n" + "".join(f"{ts(a, True)} --> {ts(b, True)}\n{t}\n\n" for a, b, t in allc)
    open(f"{outd}/ICONIC-Her-Story-E03-Marla-Gibbs.en.srt", "w").write(srt); open(f"{outd}/ICONIC-Her-Story-E03-Marla-Gibbs.en.vtt", "w").write(vtt)
    base = b0; ch = [(0.0, "Introduction: What does it take to become unforgettable?")]          # (the 8 s intro sting stays inside the first chapter: YouTube chapters must be >= 10 s)
    for s in TB["shots"]:
        if s.get("k") == "chap": ch.append((base + s["t0"], s["title"]))
        if s.get("k") == "credits": ch.append((base + s["t0"], "Credits"))
    lines = []
    for t, name in ch:
        t = int(round(t)); lines.append(f"{t // 60}:{t % 60:02d} {name}" if t < 3600 else f"{t // 3600}:{(t % 3600) // 60:02d}:{t % 60:02d} {name}")
    open(f"{outd}/chapters.txt", "w").write("\n".join(lines) + "\n")
    print(f"{len(allc)} cues; offsets A={offA:.2f}  B={offB:.2f}; chapters:"); print("\n".join(lines))

if __name__ == "__main__": main()
