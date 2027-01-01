# ICONIC: HER STORY · Episode Seven · Ms. Pat: Finding Joy in the Life She Built

16:9, 1920×1080, 30 fps, **8:55.7** (16,071 frames), built entirely in code from the Episode 07 Drive folder and the two Dropbox folders its source guide names. No generated imagery, likenesses or quotes: every picture of a real person is a supplied photograph (or a supplied television excerpt) put through a print process.

This is the **third cut**. It replaces the 8:13.8 second cut.

**Final file:** `ICONIC-Her-Story-E07-Ms-Pat.mp4` (about 870 MB, git-ignored like every MP4; delivered from the session). **Thumbnail:** `../renders/ep7_thumbnail.jpg` (+ `.png`, `_16bit.png`). **Captions:** `captions/*.srt|vtt` and `chapters.txt` (the approved script, timed from the recordings). **YouTube text and rights table:** `youtube.md`. **Plan:** `film/TREATMENT.md`.

## What is in the film

Built in [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar)'s method, with its drawing engines (MIT; copy of the licence in `film/engines/`). The page renders any moment from the time alone (`window.render(t)`), so every part can be redone on its own.

| Time | Part | Look |
|---|---|---|
| 0:00 | Series intro sting | as delivered |
| 0:08 | The Laugh That Opens the Door | **stained glass**: lancets in a stone hall, glass that wakes on "A laugh", panes set piece by piece, the whole window |
| 1:22 | Series title slot, with Cheryl Pullins's sign-off | brand card |
| 1:31 | Finding a Place to Speak | **woodcut**: portraits carved along the knife's strokes, big carved type |
| 2:44 | Learning What the Room Will Hear | **halftone case file**: exhibits, pinned notes, stamps, the television frames through the same dot screen |
| 4:07 | Bringing Her Story to the Screen | **silkscreen**: posters pulled ink by ink (*Rabbit*, *The Ms. Pat Show*, *Ms. Pat Settles It*) |
| 5:24 | Recognizing the Good in the Life We Have | **woodcut**, warm two-plate |
| 6:46 | A Voice She Can Call Her Own | **stained glass** again: the *Ms. American Dream* pane, the three questions, the lit window |
| 8:22 | Credits, then the series outro sting | brand cards |

98 shots in the chapters, 4.7 s on average (1.0 s the shortest, 10.6 s the longest). Words on screen are the script's own, apart from short labels ("Exhibit 02", "Detail 01", "One voice"), and land with the narration. Series stings, chapter cards, title card and credits keep the series layout.

**One change from the treatment:** it described a window that fills pane by pane, one chapter at a time. In the film the window is whole from chapter one, lit light by light.

## Sound

* **Narration:** the two supplied recordings in Cheryl Pullins's voice (the full read, and the opening file for the sign-off), cut by `tools/voice7.py`. Her pauses are kept. No stand-in voice remains.
* **Music:** the official instrumental theme, a downbeat on each chapter card, ducked under the voice. Two near-silences: about 8:10 (before "Ms. Pat has given") and 8:14 (before "And the room has learned to listen").
* **Effects:** 476 cues from 48 sfx-kit sounds (CC0), driven by the edit. The second cut had about 770.
* **The television excerpts are silent.** Only their pictures are used.

## Checked

* Finished MP4: full decode with no errors; 535.700 s; −14.1 LUFS integrated, true peak −2.3 dBFS, loudness range 5.2 LU.
* Frames: contact sheets every 2.5 s, one frame from the middle and one from the end of each of the 98 shots. Fixed along the way: speech bubbles that never drew, four shots cut before their words were spoken, overlapping headlines and labels, words landing too late to read.
* Black stretches found by `blackdetect` (8 s, 13 s, 91 s, 411 s, 503 s, the credit roll, the last frame) are the fades and the dark opening.
* The preparation steps in `film/build.sh` were run into an empty folder and reproduced the film's prepared pictures and data byte for byte. The script as a whole has not been run from start to finish in one go.

## Please check before publishing

1. **Nobody has listened to it.** I cannot play audio here; I measured levels only. Please listen once, especially the sting-to-music join at 0:08, the sign-off and its boom at 1:22, the stamp at about 3:10, the two near-silences at 8:10–8:17, and how dense the effects feel.
2. **Rights, all "permission pending":** the *Ms. Pat Settles It* excerpts (BET+), *The Ms. Pat Show* key art (BET+) and the *Ms. American Dream* jacket. The magazine headshots are approved for HOPE Magazine; the source guide warns that this does not automatically extend to ICONIC. `youtube.md` lists every item. Photographer credits were not supplied.
3. **The photographs are visibly altered** (glass, woodcut, halftone, silkscreen). Check that the owners are content with that.
4. **Narrator credit:** the recordings are in a voice model of Cheryl Pullins that the team supplied; the credits say so.
5. **Facts:** they come from the approved narration script (including *Rabbit*, 2017). No graphic recap, no number of children, no reconstructed quotation.
6. **Running time:** 8:55.7, not the 15 minutes of the brief. The script is about 1,080 words, no interview audio was supplied, and the brief says not to stretch it.
7. **Episode number:** the folder is Episode 07; there is no Episode 6 in the repo.
8. The 30-second trailer is in `trailer/` (16x9, 9x16, 1x1), with its own list of things to check.

## Rebuild

```bash
ICONIC_WORK=<work dir> film/build.sh            # sources to finished MP4; the list of what it expects is at the top of the script
# thumbnail: the glass still, then the series type layout
cd film && node stills.mjs <work>/ext/lemo-opuscar "$PWD" <work>/ep7/thumb thumb && python3 ../tools/make_thumb7.py <work>/ep7/thumb/thumb.png ../../renders/ep7_thumbnail.jpg
# the two photograph alternatives (also ep7_trailer_thumbnail_*, with the chip as a third argument)
python3 ../tools/make_thumb7.py photo:closeup ../../renders/ep7_thumbnail_closeup.jpg
python3 ../tools/make_thumb7.py photo:mirror ../../renders/ep7_thumbnail_mirror.jpg
# afterwards: transcripts
python3 ../transcripts/make_transcripts.py --src <repo root>
```

The edit is data in `film/plan.py` (every shot anchored to a spoken word), the scenes are in `film/js/`, the mix in `film/mix.py`, captions and YouTube text in `film/publish.py`.

**In `tools/`,** the third cut uses `voice7.py`, `prep_photos7.py`, `cards7.py`, `e7common.py` and `make_thumb7.py`. The rest is the second cut's build. **Do not run `make_captions7.py` or `make_youtube7.py`:** they would overwrite this cut's captions and YouTube text with the old ones.

## Earlier cuts

The first cut (8:10, engraving collage) was rejected as lazy and not engaging. The second (8:13.8, photo-and-footage-first, four print looks) had a stand-in voice for chapters 2–6; its README is in git history at commit `ec0f1fc`.
