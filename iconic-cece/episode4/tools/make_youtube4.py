"""youtube.md for Episode Four: title, description with chapters + the full photo / media credits (from timeline.json: only what is on screen), upload notes.  python3 make_youtube4.py"""
import json, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e4common import EP, HERE
TL = json.load(open(f"{EP}/timeline.json")); cred = TL["credits"]
ch = [(0.0, "Introduction: the holiday season and B. Smith")] + [(c["t"], c["title"]) for c in TL["chapters"]] + [(TL["credits_t"], "Photo and media credits")]
chap = "\n".join(f"{int(t) // 60}:{int(t) % 60:02d} {n}" for t, n in ch)
credit_txt = "\n\n".join(s["title"].capitalize().replace("&", "and") + ":\n" + "\n".join(s["lines"]) for s in cred["sections"])
title = "B. Smith: A Place at the Table | ICONIC: Her Story, Ep. 4 (Holiday Episode)"
md = f"""# YouTube: title, description, chapters, credits (Episode Four, B. Smith)

**Title** ({len(title)} characters)

```text
{title}
```

**Description**

```text
At this time of year, small preparations become part of the way we show love. Episode Four of ICONIC: HER STORY, an original series from HOPE Media Group, is a holiday episode about Barbara Elaine Smith: B. Smith, the model, restaurateur, television host, author and home and lifestyle brand who made welcoming people a kind of creative work. From western Pennsylvania and the cover of Mademoiselle to her restaurants in Manhattan, Washington, D.C. and Sag Harbor, B. Smith with Style, her books and her home collection, and her own voice from a 2009 NPR conversation about cooking and family.

{chap}

"A gathering can be thoughtful and still feel human."

What do we want to preserve? What can we create? How do we make the people around us feel included? Tell us in the comments how you gather this season. 👇🏾

ICONIC: HER STORY | Bold. Brilliant. Beautiful.
Presented by HOPE Media Group
Executive Producers: Angelia Stone & Cheryl Pullins
Music: "She Is Unapologetically Iconic," the official ICONIC: Her Story theme
Sound effects: Epidemic Sound
Read more at myhopemag.com

PHOTO AND MEDIA CREDITS
{credit_txt}

Film, interview and radio excerpts are shown for commentary and education; all rights belong to their owners. Individual credits and licensing details are listed above.

#ICONICHerStory #BSmith #HOPEMagazine #HolidayGathering #BoldBrilliantBeautiful #WomenWhoInspire
```

Upload `captions/ICONIC-Her-Story-E04-B-Smith.en.srt` as the English captions (Subtitles → Upload file → With timing). **They are machine-transcribed and corrected by rule: proof-read them first.** B.'s own words (NPR, CBS) are captioned too.
Use `renders/ep4_thumbnail.jpg` as the custom thumbnail (1280×720, under YouTube's 2 MB limit; `ep4_thumbnail.png` is the same image lossless and `ep4_thumbnail_16bit.png` the 16-bit master).
The chapter list is also in `captions/chapters.txt`; YouTube needs the first chapter at 0:00 and every chapter at least 10 seconds long (they all are).

**Before this goes public** (see `README.md`): clip and photo rights (the research notes say public availability is not reuse permission; the credit screen says "Individual credits and licensing details appear in the video description", so confirm each item), and the three facts flagged in `SOURCES.md` (Mademoiselle 1976: first or second Black model on the cover; the start of her modeling career; the unconfirmed photo credits listed under "HOPE Media Group photo archive").
"""
open(os.path.join(HERE, "..", "youtube.md"), "w").write(md); print("youtube.md written;", len(md), "chars")
