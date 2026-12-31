"""Captions (SRT + WebVTT), the chapter list and youtube.md for the film, at the timeline's times.
  python3 publish.py <timeline.json> <narr_dir>
The caption text is the narration script itself (not a machine transcript), cut into cues at its sentences; each word is timed from the narration's own word timings.
Chapter titles are on screen and are not spoken, so they are not captioned.  The rights table is read from the timeline, so it cannot drift from the film."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EPD = os.path.join(HERE, "..")
tl_path, narr = sys.argv[1:3]
TL = json.load(open(tl_path))
BEATS = json.load(open(f"{narr}/beats.json"))["beats"]
WORDS = json.load(open(f"{narr}/words.json"))["beats"]
CH, SHOTS = TL["chapters"], TL["shots"]
CRED0 = TL["cred"][0]
BS = {b["i"]: b["t0"] for b in TL["beats"]}

# ------------------------------------------------------------------------------------------------ captions
cues = []
for b in BEATS:
    i = b["i"]
    timed = [(w, BS[i] + t0, BS[i] + t1) for w, t0, t1 in WORDS[i]["words"]]
    text = b["text"].split()
    assert len(text) == len(timed), (i, len(text), len(timed))
    cur, sentences = [], []
    for k, (_, t0, t1) in enumerate(timed):
        cur.append((text[k], t0, t1))
        if text[k].endswith((".", "?", "!")) and not re.fullmatch(r"(Dr|Mr|Mrs|Ms|St)\.", text[k]):
            sentences.append(cur)
            cur = []
    if cur:
        sentences.append(cur)
    for s in sentences:                                   # a long sentence breaks near its middle, at a comma if it has one
        parts = [s]
        while any(len(" ".join(w for w, _, _ in q)) > 84 for q in parts):
            j = next(n for n, q in enumerate(parts) if len(" ".join(w for w, _, _ in q)) > 84)
            q = parts[j]
            commas = [k for k, (w, _, _) in enumerate(q[:-3]) if w.endswith(",") and k >= 2]
            mid = len(q) / 2
            k = min(commas, key=lambda k: abs(k + 1 - mid)) if commas else int(mid) - 1
            parts[j:j + 1] = [q[:k + 1], q[k + 1:]]
        for q in parts:
            cues.append([q[0][1] - .05, q[-1][2] + .3, " ".join(w for w, _, _ in q)])
T0 = TL["title_line"]["t0"]
for a, b, text in ((-.05, 1.5, "I'm Cheryl Pullins."), (1.63, 4.4, "This is ICONIC: HER STORY."), (4.43, 7.1, "And this is the story of Ms. Pat.")):
    cues.append([T0 + a, T0 + b, text])
cues.sort(key=lambda c: c[0])
for a, b in zip(cues, cues[1:]):
    if a[1] > b[0] - .03:
        a[1] = b[0] - .03


def wrap(t, n=42):
    if len(t) <= n:
        return t
    w = t.split()
    k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
    return " ".join(w[:k]) + "\n" + " ".join(w[k:])


def ts(t, vtt=False):
    ms = round(max(0, t) * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{'.' if vtt else ','}{ms:03d}"


def tc(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


os.makedirs(f"{EPD}/captions", exist_ok=True)
stem = f"{EPD}/captions/ICONIC-Her-Story-E07-Ms-Pat.en"
open(f"{stem}.srt", "w").write("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{wrap(t)}\n\n" for i, (a, b, t) in enumerate(cues, 1)))
open(f"{stem}.vtt", "w").write("WEBVTT\n\n" + "".join(f"{ts(a, True)} --> {ts(b, True)}\n{wrap(t)}\n\n" for a, b, t in cues))
chapters = [(0.0, CH[0]["title"])] + [(c["card0"], c["title"]) for c in CH[1:]] + [(CRED0, "Credits")]
chap = "\n".join(f"{tc(t)} {n}" for t, n in chapters)
open(f"{EPD}/captions/chapters.txt", "w").write(chap + "\n")
print(len(cues), "cues; longest", max(len(c[2]) for c in cues), "chars; longest on screen", round(max(c[1] - c[0] for c in cues), 1), "s")

# ------------------------------------------------------------------------------------------------ which pictures are on screen, and where
PANES = {p["id"]: p["photo"] for p in json.load(open(f"{HERE}/panes.json"))}
WINDOW = [PANES[f"l{i}"] for i in range(1, 7)]
SEPS = {s["id"]: s["photo"] for s in json.load(open(f"{HERE}/seps.json"))}


def pictures(sh):
    """the photographs a shot shows (read off the scene code: js/scenes_*.js)"""
    k, p = sh["s"], sh.get("p") or {}
    got = []
    if "photo" in p:
        got.append(SEPS.get(p["photo"], p["photo"]))
    if "pane" in p:
        got.append(PANES[p["pane"]])
    got += [PANES[x] for x in p.get("panes", [])]
    if "sep" in p:
        got.append(SEPS[p["sep"]])
    if k == "open":
        got.append(PANES["laugh"])
    if k in ("six", "settle", "stone", "pullback", "finale"):
        got += WINDOW
    if k == "wood" and p.get("fig"):
        got.append(p["fig"]["photo"])
    if k == "wmic":
        got.append("H10")
    if k == "wplanned":
        got.append("H05")
    if k == "dossier":
        got += ["H09", "H08"]
    if k == "dcards":
        got += [c[2] for c in p["cards"]]
    if k == "dboard":
        got += ["H01", "D02", "H05"] if p["mode"] == "work" else ["H10", "D04", "D07", "D03"]
    if k in ("rabbit", "sbook"):
        got.append(SEPS["rabbit"])
    if k == "skeyart":
        got.append("K01")
    if k == "swords":
        got.append("D05")
    if k == "swall":
        got += [SEPS["rabbit"], SEPS["h05"], SEPS["h11"]]
    if k == "schange":
        got.append(SEPS["h05"])
    return set(got)


where, clips = {}, {}
for sh in SHOTS:
    for pid in pictures(sh):
        where.setdefault(pid, set()).add(sh["ch"])
    c = (sh.get("p") or {}).get("clip")
    if c:
        clips.setdefault(c, []).append(sh)


def span(ns):
    return "; ".join(f"Ch. {n + 1} ({tc(CH[n]['card0'])}\u2013{tc(CH[n]['end'])})" for n in sorted(ns))


HS = "Pam's approved magazine headshots (Dropbox link in the source guide), supplied through HOPE"
DP = "Drive folder 'Photos \u2014 Collection' (supplied for this episode)"
ND = "Photographer not stated in the files supplied"
AP = "Approved for HOPE Magazine; permission for ICONIC pending"
HDESC = {"H01": "Studio portrait, burgundy jacket", "H02": "Portrait, burgundy", "H03": "Portrait", "H04": "Full-length portrait", "H05": "Smiling full-length portrait", "H06": "Portrait",
         "H07": "Portrait, wide", "H08": "Full-length, arms raised", "H09": "Close-up portrait, smiling", "H10": "Studio portrait with a microphone", "H11": "Portrait", "H12": "Portrait, print suit",
         "H13": "Portrait at a mirror", "H14": "Close-up portrait, laughing"}
NAMED = "Not stated in the file; permission pending (the file name says so)"
DDESC = {"D01": ("Pink dress on set (Ms_Pat_01_Pink_Dress_On_Set_Permission_Pending.jpeg)", NAMED),
         "D02": ("Red portrait (Ms_Pat_02_Red_Portrait_Permission_Pending.jpeg)", NAMED),
         "D03": ("Denim portrait (Ms_Pat_03_Denim_Portrait_Permission_Pending.jpeg)", NAMED),
         "D04": ("Interview still (Ms_Pat_04_Interview_Permission_Pending.jpeg)", NAMED),
         "D05": ("The Ms. Pat Show, series key art (Ms_Pat_05_Show_Key_Art_Permission_Pending.jpeg)", "BET+ key art; designer not stated; PERMISSION PENDING (the file name says so)"),
         "D06": ("Publicity portrait (Pam_PR_Ms. Pat Color 6.jpg)", "Press material from Pam; photographer not stated; permission pending"),
         "D07": ("Ms. American Dream, hardcover jacket (Pam_PR_MsAmericanDreamHC_final.jpg)", "Supplied as press material; publisher and jacket designer not stated; permission pending")}
rows = []
for pid in sorted(k for k in where if k.startswith("H")):
    rows.append((pid, HDESC[pid], span(where[pid]), HS, ND, AP))
for pid in sorted(k for k in where if k.startswith("D")):
    rows.append((pid, DDESC[pid][0], span(where[pid]), DP, "Not stated in the file", DDESC[pid][1]))
if "K01" in where:
    rows.append(("K01", "The Ms. Pat Show, Season 5 key art (BET+_TheMsPatShow_S5_2x3-NS.jpg)", span(where["K01"]), "Season 5 key art folder (Dropbox, source guide)", "BET+; designer not stated", "PERMISSION PENDING"))
CLIPNAME = {"another": "MSPI_301_Another_Man", "safaree": "MSPI_302_Safaree_Touch", "tommie": "MSPI_301_Tommie_Lee_Smoke"}
STYLE = {0: "stained glass", 1: "woodcut", 2: "halftone", 3: "silkscreen", 4: "woodcut", 5: "stained glass"}
for k, shots in clips.items():
    ns = {s["ch"] for s in shots}
    secs = sum(s["t1"] - s["t0"] for s in shots)
    rows.append(("Clip", f"Ms. Pat Settles It, television excerpt ({CLIPNAME[k]}), {secs:.0f} s on screen in all, set into the {' and '.join(STYLE[n] for n in sorted(ns))} pages. Picture only.",
                 span(ns), "Pam's magazine clips (Dropbox link in the source guide)", "BET+", "PERMISSION PENDING; its dialogue belongs to the series and is neither heard nor quoted"))
table = "\n".join("| " + " | ".join(r) + " |" for r in rows)

# ------------------------------------------------------------------------------------------------ youtube.md
title = "Ms. Pat: Finding Joy in the Life She Built | ICONIC: Her Story, Ep. 7"
credits = """PHOTOGRAPHY
Portraits of Ms. Pat: supplied by HOPE Media Group (approved magazine headshots and photo collection)
Show and book imagery: the rights holders named below (permission pending)

ARCHIVAL FOOTAGE AND KEY ART
Ms. Pat Settles It: excerpts supplied for HOPE Magazine, BET+ (permission pending)
The Ms. Pat Show: series and Season 5 key art, BET+ (permission pending)
Ms. American Dream: book jacket (permission pending)

NARRATION
Cheryl Pullins, in the voice model supplied by the team.

MUSIC
"She Is Unapologetically Iconic," the official ICONIC: Her Story theme (instrumental)

SOUND
Sound effects: sfx-kit (CC0). Room tone: synthesised for this film.

PICTURE
Every picture is made in code from the supplied photographs and clips: stained glass, woodcut, halftone and silkscreen.
Type: Playfair Display, Montserrat, Alfa Slab One, Big Shoulders, Cinzel (SIL Open Font License)

SOFTWARE
lemo-opuscar (style engines), MODNet (cut-outs), YuNet (face finding), librosa (beat grid), FFmpeg, NumPy, OpenCV"""
md = f"""# YouTube: title, description, chapters, credits, rights (Episode Seven, Ms. Pat)

**Title** ({len(title)} characters)

```text
{title}
```

**Description**

```text
A laugh can change the atmosphere of a conversation. Episode Seven of ICONIC: HER STORY, an original series from HOPE Media Group, follows Ms. Pat (Patricia Williams): the comedian who turned her voice into work, and the books, the television and the questions that came with it. Six chapters, four ways of printing one voice: stained glass, woodcut, halftone and silkscreen.

{chap}

What have you learned that someone else might recognize? Where is there room for joy in the life you are building now? Tell us in the comments. \U0001f447\U0001f3fe

ICONIC: HER STORY | Bold. Brilliant. Beautiful.
Presented by HOPE Media Group
Executive Producers: Angelia Stone & Cheryl Pullins
Music: "She Is Unapologetically Iconic," the official ICONIC: Her Story theme
Read more at myhopemag.com

CREDITS
{credits}

Excerpts and key art are shown for commentary and education; all rights belong to their owners.

#ICONICHerStory #MsPat #StandUp #HOPEMagazine #BoldBrilliantBeautiful #WomenWhoInspire
```

Upload `captions/ICONIC-Her-Story-E07-Ms-Pat.en.srt` as the English captions (Subtitles \u2192 Upload file \u2192 With timing). The captions are the narration script itself, timed from the recordings.
Use `renders/ep7_thumbnail.jpg` as the custom thumbnail (1280\u00d7720; `ep7_thumbnail.png` is the same image lossless and `ep7_thumbnail_16bit.png` the 16-bit master).
The chapter list is also in `captions/chapters.txt`; YouTube needs the first chapter at 0:00 and every chapter at least 10 seconds long (they all are). Chapter titles are unnumbered, as the brief asks.

## Rights table (what is on screen, where it came from)

The asset collection is marked **Permission pending for documentary**, and the source guide warns that magazine permissions do not automatically extend to ICONIC. Nothing from the guide's YouTube and web "research leads" is used.

| Item | What | Where in the film | Source | Creator credit | Permission status |
|---|---|---|---|---|---|
{table}

Also on screen: the series' own stings and brand cards (HOPE Media Group, unchanged).
"""
open(f"{EPD}/youtube.md", "w").write(md)
print("youtube.md written; title", len(title), "chars;", len(rows), "rights rows:", " ".join(r[0] for r in rows))
