"""youtube.md for Episode Seven: title, description with chapters, credits, the rights table (every supplied item that is on screen, where it is used, its source, creator credit and permission status), upload notes.
  python3 -I make_youtube7.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan7 as P
from e7common import HERE

def tc(t): return f"{int(t) // 60}:{int(t) % 60:02d}"
CH = P.CH; ch_span = lambda n: f"{tc(CH[n]['card0'])}–{tc(CH[n]['end'])}"
chap = "\n".join([f"0:00 {P.TITLES[0]}"] + [f"{tc(c['card0'])} {c['title']}" for c in CH[1:]] + [f"{tc(P.CRED0)} Credits"])
title = "Ms. Pat: Finding Joy in the Life She Built | ICONIC: Her Story, Ep. 7"

HS = "Pam's approved magazine headshots (Dropbox link in the source guide), supplied through HOPE"
DP = "Drive folder 'Photos — Collection' (supplied for this episode)"
ND = "Photographer not stated in the files supplied"; AP = "Approved for HOPE Magazine; permission for ICONIC pending"
# which still or clip is on screen where: read from the plan itself, so the table cannot drift from the film
import collections
PIDS = collections.defaultdict(set); CLIPS = collections.defaultdict(float)
CLIPKEY = lambda c: os.path.splitext(os.path.basename(c))[0].replace("_16x9", "")
def chapter_of(t): return next(n for n, c in enumerate(CH) if c["card0"] <= t < c["end"] + 1e-6)
for sh in P.build()["shots"]:
    p = sh.get("p") or {}; n = chapter_of(sh["t0"]) if sh["k"] not in ("X", "credits_card", "credits_roll", "sting", "card") else None
    for pid in ([p["pid"]] if "pid" in p else []) + [d["pid"] for d in p.get("panels", [])]:
        if n is not None: PIDS[pid].add(n)
    if "clip" in p: CLIPS[CLIPKEY(p["clip"])] += sh["t1"] - sh["t0"]
def where(pid):
    ns = sorted(PIDS[pid]); return "; ".join(f"Ch. {n + 1} ({ch_span(n)})" for n in ns)
STYLE = {0: "stained glass", 1: "woodcut", 2: "halftone", 3: "silkscreen", 4: "colour-reduction woodcut", 5: "stained glass"}
HDESC = {"H01": "Portrait, cropped to the face", "H02": "Portrait, burgundy", "H03": "Portrait, cropped to the face", "H04": "Full-length portrait", "H05": "Smiling mid-length portrait", "H06": "Portrait, cropped to the face",
         "H07": "Portrait, wide", "H08": "Portrait, cropped to the face", "H09": "Close-up portrait, smiling", "H10": "Studio portrait with microphone, cropped", "H11": "Portrait, cropped to the face", "H12": "Portrait, teal print suit",
         "H13": "Portrait at a mirror, cropped to the face", "H14": "Close-up portrait (the laugh), cropped"}
DDESC = {"D01": ("Pink dress on set (Ms_Pat_01_Pink_Dress_On_Set_Permission_Pending.jpeg)", "Not stated in the file; permission pending (the file name says so)"),
         "D02": ("Red portrait (Ms_Pat_02_Red_Portrait_Permission_Pending.jpeg)", "Not stated in the file; permission pending (the file name says so)"),
         "D03": ("Denim portrait (Ms_Pat_03_Denim_Portrait_Permission_Pending.jpeg)", "Not stated in the file; permission pending (the file name says so)"),
         "D04": ("Interview still (Ms_Pat_04_Interview_Permission_Pending.jpeg)", "Not stated in the file; permission pending (the file name says so)"),
         "D06": ("Publicity portrait (Pam_PR_Ms. Pat Color 6.jpg)", "Press material from Pam; photographer not stated; permission pending"),
         "D07": ("Ms. American Dream, hardcover jacket (Pam_PR_MsAmericanDreamHC_final.jpg)", "Supplied as press material; publisher and jacket designer not stated; permission pending")}
ROWS = []
for pid in sorted(k for k in PIDS if k.startswith("H")): ROWS.append((pid, HDESC[pid], where(pid), HS, ND, AP))
for pid in sorted(k for k in PIDS if k.startswith("D")): ROWS.append((pid, DDESC[pid][0], where(pid), DP, "BET+ or the publicist, as the file name or note says; photographer not stated", DDESC[pid][1]))
ROWS.append(("D05", "The Ms. Pat Show, season key art (Ms_Pat_05_Show_Key_Art_Permission_Pending.jpeg)", f"Ch. 4 silkscreen, tipped into the poster, with a lower third ({ch_span(3)})", DP, "BET+ (the series' key art); designer not stated", "PERMISSION PENDING (the file name says so)"))
ROWS.append(("K01", "The Ms. Pat Show, Season 5 key art (BET+_TheMsPatShow_S5_2x3-NS.jpg)", where("K01"), "Season 5 key art folder (Dropbox, source guide)", "BET+; designer not stated", "PERMISSION PENDING"))
CLIPDESC = {"MSPI_301_Another_Man": "Ms. Pat Settles It, television excerpt (MSPI_301_Another_Man)", "MSPI_302_Safaree_Touch": "Ms. Pat Settles It, television excerpt (MSPI_302_Safaree_Touch)", "MSPI_301_Tommie_Lee_Smoke": "Ms. Pat Settles It, television excerpt (MSPI_301_Tommie_Lee_Smoke)"}
for k, d in CLIPDESC.items():
    chs = sorted({chapter_of(sh["t0"]) for sh in P.build()["shots"] if (sh.get("p") or {}).get("clip") and CLIPKEY(sh["p"]["clip"]) == k})
    snd = " Its own sound is heard once, for 3 s, low, under the narration (Ch. 4)." if "Tommie" in k else " Picture only."
    ROWS.append(("Clip", f"{d}, {CLIPS[k]:.1f} s on screen in all, treated in {', '.join(STYLE[n] for n in chs)}.{snd}", "; ".join(f"Ch. {n + 1} ({ch_span(n)})" for n in chs), "Pam's magazine clips (Dropbox link in the source guide)", "BET+", "PERMISSION PENDING; its dialogue belongs to the series, is not Ms. Pat's own remarks and is not captioned or quoted"))
rights = "\n".join(f"| {a} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in ROWS)
credits = """PHOTOGRAPHY
Portraits of Ms. Pat: supplied by HOPE Media Group (approved magazine headshots)
Show and book imagery: the rights holders named in the credits (permission pending)

ARCHIVAL FOOTAGE AND KEY ART
Ms. Pat Settles It: excerpt supplied for HOPE Magazine, BET+ (permission pending)
The Ms. Pat Show, Season 5: key art, BET+ (permission pending)
Ms. American Dream: book jacket (permission pending)

NARRATION
Cheryl Pullins: the opening and the series sign-off, in the voice model supplied by the team.
Chapters one to five: a temporary stand-in voice (Kokoro-82M, Apache-2.0) until the recorded narration is delivered.

MUSIC
"She Is Unapologetically Iconic," the official ICONIC: Her Story theme (instrumental)

SOUND
Sound effects: sfx-kit (CC0). Room tone and stone hall: synthesised for this film.

PICTURE
All pictures are made in code from the supplied photographs and clips: stained glass, woodcut, halftone and silkscreen.
Type: Playfair Display, Montserrat, Alfa Slab One, Big Shoulders Display, Cinzel (SIL Open Font License)

SOFTWARE
lemo-opuscar (style grammars), video-shotcraft (shot craft), librosa (beat grid), FFmpeg, NumPy, OpenCV"""
md = f"""# YouTube: title, description, chapters, credits, rights (Episode Seven, Ms. Pat)

**Title** ({len(title)} characters)

```text
{title}
```

**Description**

```text
A laugh can change the atmosphere of a conversation. Episode Seven of ICONIC: HER STORY, an original series from HOPE Media Group, follows Ms. Pat (Patricia Williams): the comedian who turned her voice into work, and the books, the television and the questions that came with it. Six chapters, four ways of printing one voice: stained glass, woodcut, halftone and silkscreen.

{chap}

What have you learned that someone else might recognize? Where is there room for joy in the life you are building now? Tell us in the comments. 👇🏾

ICONIC: HER STORY | Bold. Brilliant. Beautiful.
Presented by HOPE Media Group
Executive Producers: Angelia Stone & Cheryl Pullins
Music: "She Is Unapologetically Iconic," the official ICONIC: Her Story theme
Read more at myhopemag.com

CREDITS
{credits}

Excerpts and key art are shown for commentary and education; all rights belong to their owners. The Ms. Pat Settles It excerpts are brief television clips with lower thirds; their dialogue is the series' own and is not captioned.

#ICONICHerStory #MsPat #StandUp #HOPEMagazine #BoldBrilliantBeautiful #WomenWhoInspire
```

Upload `captions/ICONIC-Her-Story-E07-Ms-Pat.en.srt` as the English captions (Subtitles → Upload file → With timing). The captions are the approved narration script itself, timed from the narration (the opening and the sign-off from Cheryl's voice model, chapters one to five from the stand-in voice); once recorded narration replaces the stand-in voice, **re-time them** (`tools/make_captions7.py` reads the word timings).
Use `renders/ep7_thumbnail.jpg` as the custom thumbnail (1280×720; `ep7_thumbnail.png` is the same image lossless and `ep7_thumbnail_16bit.png` the 16-bit master).
The chapter list is also in `captions/chapters.txt`; YouTube needs the first chapter at 0:00 and every chapter at least 10 seconds long (they all are). Chapter titles are unnumbered, as the brief asks.

## Rights table (what is on screen, where it came from)

The asset collection is marked **Permission pending for documentary**, and the source guide warns that magazine permissions do not automatically extend to ICONIC. Nothing from the guide's YouTube and web "research leads" is used.

| Item | What | Where in the film | Source | Creator credit | Permission status |
|---|---|---|---|---|---|
{rights}

Also on screen: the series' own stings, brand cards, lower-third plate and corner bug (HOPE Media Group, unchanged).
"""
open(os.path.join(HERE, "..", "youtube.md"), "w").write(md); print("youtube.md written;", len(md), "chars; title", len(title), "chars")
