"""youtube.md for Episode Five: title, description with chapters, the full photo / media credits (from timeline.json: only what is on screen), upload notes.  python3 make_youtube5.py"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e5common import EP, HERE
TL = json.load(open(f"{EP}/timeline.json")); cred = TL["credits"]
ch = [(0.0, "Introduction: the woman behind the matriarch")] + [(c["t"], c["title"]) for c in TL["chapters"]] + [(TL["credits_t"], "Photo and media credits")]
chap = "\n".join(f"{int(t) // 60}:{int(t) % 60:02d} {n}" for t, n in ch)
credit_txt = "\n\n".join(s["title"].capitalize().replace("&", "and").replace("Cc licensed", "CC-licensed").replace("(pexels)", "(Pexels)") + ":\n" + "\n".join(s["lines"]) for s in cred["sections"])
title = "Tina Knowles: The Woman Behind the Matriarch | ICONIC: Her Story, Ep. 5"
md = f"""# YouTube: title, description, chapters, credits (Episode Five, Tina Knowles)

**Title** ({len(title)} characters)

```text
{title}
```

**Description**

```text
Long before the world knew Beyoncé and Solange, their mother was already building something of her own. Episode Five of ICONIC: HER STORY, an original series from HOPE Media Group, is about Tina Knowles: born Celestine Ann Beyoncé in Galveston, Texas, the daughter of a seamstress and a dockworker. She opened Headliners, her Houston hair salon, in 1986; made the clothes for Destiny's Child; with Beyoncé, brought House of Deréon, named for her mother, to retail; helped launch Cécred at seventy; and at seventy-one published Matriarch, a bestseller and an Oprah's Book Club selection. With Tina Knowles in her own words, from the Matriarch audiobook, The Oprah Podcast, NPR and CBS Mornings.

{chap}

"There is a whole life within the frame."

What part of your life deserves more attention now? Which experience would you like to record in your own words? Tell us in the comments. 👇🏾

ICONIC: HER STORY | Bold. Brilliant. Beautiful.
Presented by HOPE Media Group
Executive Producers: Angelia Stone & Cheryl Pullins
Music: "She Is Unapologetically Iconic," the official ICONIC: Her Story theme
Read more at myhopemag.com

PHOTO AND MEDIA CREDITS
{credit_txt}

Illustrative footage is labelled on screen as illustrative: it does not show Tina Knowles, her family, her salon or historic events.
Interview, broadcast and reading excerpts are shown for commentary and education; all rights belong to their owners. Individual credits and licensing details are listed above.

#ICONICHerStory #TinaKnowles #Matriarch #HOPEMagazine #BoldBrilliantBeautiful #WomenWhoInspire
```

Upload `captions/ICONIC-Her-Story-E05-Tina-Knowles.en.srt` as the English captions (Subtitles → Upload file → With timing). **They are machine-transcribed and corrected by rule against the narration script: proof-read them first.** Tina Knowles's own words (audiobook, Oprah, NPR, CBS) are captioned too.
Use `renders/ep5_thumbnail.jpg` as the custom thumbnail (1280×720, under YouTube's 2 MB limit; `ep5_thumbnail.png` is the same image lossless and `ep5_thumbnail_16bit.png` the 16-bit master).
The chapter list is also in `captions/chapters.txt`; YouTube needs the first chapter at 0:00 and every chapter at least 10 seconds long (they all are).

**Before this goes public** (see `README.md`): the publisher and press photographs carry "project approval reported by owner; no independent license determination" in the source guide, so confirm each; CC BY-SA items are shown adapted (cropped, bordered, magnified) and credited with their licences.
"""
open(os.path.join(HERE, "..", "youtube.md"), "w").write(md); print("youtube.md written;", len(md), "chars")
