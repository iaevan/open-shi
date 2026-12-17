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
ROWS = [
    ("H14", "Close-up portrait (the laugh), cropped", f"Ch. 1 rose window ({ch_span(0)}); Ch. 3 halftone beat ({ch_span(2)}); Ch. 6 rose window ({ch_span(5)})", HS, "Photographer not stated in the files supplied", "Approved for HOPE Magazine; permission for ICONIC pending"),
    ("H10", "Studio portrait with microphone, cropped", f"Thumbnail; Ch. 3 newsprint and snap zoom ({ch_span(2)}); Ch. 6 rose window ({ch_span(5)})", HS, "Photographer not stated in the files supplied", "Approved for HOPE Magazine; permission for ICONIC pending"),
    ("H05", "Smiling mid-length portrait", f"Ch. 2 woodcut re-cut, then the unaltered print ({ch_span(1)})", HS, "Photographer not stated in the files supplied", "Approved for HOPE Magazine; permission for ICONIC pending"),
    ("H12", "Portrait, teal print suit", f"Ch. 3 proof sheet ({ch_span(2)})", HS, "Photographer not stated in the files supplied", "Approved for HOPE Magazine; permission for ICONIC pending"),
    ("H02", "Portrait, burgundy", f"Ch. 3 WORK stamp ({ch_span(2)}); Ch. 6 rose window ({ch_span(5)})", HS, "Photographer not stated in the files supplied", "Approved for HOPE Magazine; permission for ICONIC pending"),
    ("H04", "Full-length portrait, laughing", f"Ch. 5 halftone clipping, then the unaltered print ({ch_span(4)})", HS, "Photographer not stated in the files supplied", "Approved for HOPE Magazine; permission for ICONIC pending"),
    ("H13", "Portrait, teal print suit at a mirror, cropped to the face", f"Ch. 5 halftone clipping that resolves to the print, then slides away ({ch_span(4)})", HS, "Photographer not stated in the files supplied", "Approved for HOPE Magazine; permission for ICONIC pending"),
    ("H01, H03", "Portraits, cropped to faces", f"Ch. 2 woodcut, the room of heads ({ch_span(1)})", HS, "Photographer not stated in the files supplied", "Approved for HOPE Magazine; permission for ICONIC pending"),
    ("D05", "The Ms. Pat Show, season key art (Ms_Pat_05_Show_Key_Art_Permission_Pending.jpeg)", f"Ch. 4 silkscreen, tipped into the poster, with a lower third ({ch_span(3)})", "Drive folder 'Photos — Collection' (supplied for this episode)", "BET+ (the series' key art); designer not stated", "PERMISSION PENDING (the file name says so)"),
    ("D07", "Ms. American Dream, hardcover jacket (Pam_PR_MsAmericanDreamHC_final.jpg)", f"Ch. 6 glass pane ({ch_span(5)})", "Drive folder 'Photos — Collection' (supplied for this episode)", "Publisher and jacket designer not stated in the file", "Supplied as press material; permission pending"),
    ("Clip", "Ms. Pat Settles It, television excerpt (MSPI_301_Tommie_Lee_Smoke_16x9.mp4), 3.6 s, picture and sound", f"Ch. 4 silkscreen, playing inside the poster's screen, with a lower third ({ch_span(3)})", "Pam's magazine clips (Dropbox link in the source guide)", "BET+", "PERMISSION PENDING; its dialogue belongs to the series, is not Ms. Pat's own remarks and is not captioned or quoted"),
]
rights = "\n".join(f"| {a} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in ROWS)
credits = """PHOTOGRAPHY
Portraits of Ms. Pat: supplied by HOPE Media Group (approved magazine headshots)
Show and book imagery: the rights holders named in the credits (permission pending)

ARCHIVAL FOOTAGE AND KEY ART
Ms. Pat Settles It: excerpt supplied for HOPE Magazine, BET+ (permission pending)
The Ms. Pat Show, Season 5: key art, BET+ (permission pending)
Ms. American Dream: book jacket (permission pending)

NARRATION
Temporary stand-in voice until the recorded narration is delivered

MUSIC
"She Is Unapologetically Iconic," the official ICONIC: Her Story theme (instrumental)

SOUND
Sound effects: sfx-kit (CC0). Room tone and stone hall: synthesised for this film.

PICTURE
All pictures are drawn in code: stained glass, woodcut, halftone, silkscreen and engraved collage.
Type: Playfair Display, Montserrat, Alfa Slab One, Cinzel, IM Fell English, Courier Prime (SIL Open Font License)

SOFTWARE
lemo-opuscar (style grammars), video-shotcraft (shot craft), librosa (beat grid), FFmpeg, NumPy, OpenCV"""
md = f"""# YouTube: title, description, chapters, credits, rights (Episode Seven, Ms. Pat)

**Title** ({len(title)} characters)

```text
{title}
```

**Description**

```text
A laugh can change the atmosphere of a conversation. Episode Seven of ICONIC: HER STORY, an original series from HOPE Media Group, follows Ms. Pat (Patricia Williams): the comedian who turned her voice into work, and the books, the television and the questions that came with it. Six chapters, six ways of printing one voice: stained glass, woodcut, halftone, silkscreen and cut paper.

{chap}

What have you learned that someone else might recognize? Where is there room for joy in the life you are building now? Tell us in the comments. 👇🏾

ICONIC: HER STORY | Bold. Brilliant. Beautiful.
Presented by HOPE Media Group
Executive Producers: Angelia Stone & Cheryl Pullins
Music: "She Is Unapologetically Iconic," the official ICONIC: Her Story theme
Read more at myhopemag.com

CREDITS
{credits}

Excerpts and key art are shown for commentary and education; all rights belong to their owners. The Ms. Pat Settles It excerpt is a brief television clip with a lower third; its dialogue is the series' own and is not captioned.

#ICONICHerStory #MsPat #StandUp #HOPEMagazine #BoldBrilliantBeautiful #WomenWhoInspire
```

Upload `captions/ICONIC-Her-Story-E07-Ms-Pat.en.srt` as the English captions (Subtitles → Upload file → With timing). The captions are the approved narration script itself, timed from the narration; if the recorded narration replaces the stand-in voice, **re-time them** (`tools/make_captions7.py` reads the word timings).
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
