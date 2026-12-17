# ICONIC: HER STORY · Episode Seven · Ms. Pat: Finding Joy in the Life She Built

16:9, 1920×1080, 30 fps, **8:10**, built entirely in code (Python, NumPy, OpenCV and ffmpeg for the picture and the mix) from the Episode 07 Drive folder and the two Dropbox folders its source guide names. No generated imagery, likenesses or quotes: every picture of a real person is a supplied photograph (or the supplied television excerpt), and nothing she is said to say is reconstructed.

**Final file:** `ICONIC-Her-Story-E07-Ms-Pat.mp4` (git-ignored like every MP4; delivered from the session). **Thumbnail (made first):** `../renders/ep7_thumbnail.jpg` (+ `.png`, `_16bit.png`). **Captions:** `captions/*.srt|vtt` (the approved narration script itself, timed from the narration). **YouTube text with the rights table:** `youtube.md`. **Treatment** (written before any frame): `TREATMENT.md`.

> **The voice you hear is a stand-in.** No narration recording came with the Drive folder, and the paid voice routes had no credit left, so the narration is the free, open-source **Kokoro-82M** voice (Apache-2.0), read offline: a placeholder for timing and review, not a clone of anyone. Each paragraph is its own file (`b00.wav … b56.wav`), so Cheryl's recorded takes can replace them one by one; re-run `asr7.py` for the word timings and `build7.sh`. The credits roll says so.

## The refreshed look: one voice, printed six ways

The brand stays as it was (the intro and outro stings as delivered, the brand-kit title card, the chapter-card layout with a sewn gold rule, the lower-third plate, the credit card and roll). Everything between them is new and drawn in code, built on the five print styles you named, with grammar from **lemo-opuscar** (the engines are written from scratch in this repo, none of its code is copied):

| Chapter | Press | What it does |
|---|---|---|
| The Laugh That Opens the Door | **Stained glass** (`glass7.py`, `glass_bake7.py`) | A stone hall, dark and grey. A pinhole camera moves through real perspective: light reaches one lancet at "laugh", the rest as people settle and recognise, a rose window at "career" with her laugh in its eye, a clock of twelve petals, the window's patch projected on the flagstones, then "THERE WILL BE LAUGHTER HERE." carved into the wall and gilded at "laughter" |
| Finding a Place to Speak | **Woodcut** (`wood7.py`) | Seven carved plates, each pulled as a print: the mirrored name block turned true (*Ms. Pat*), a skyline with one lit window, a notebook, a stool and a mic in a gold spotlight, the mic carved from a height field, a room of heads, then a woodcut of the real photograph peeled back to the real print |
| Learning What the Room Will Hear | **Halftone press proof** (`half7.py`) | Three exhibits slammed on the spoken words (01 RHYTHM, 02 EMPHASIS, 03 THE MOMENT), a portrait as newsprint whose dots swell, a snap-zoom into one dot that ignites gold, the laugh as a beat grid pulsing on the bar of the music, the four-plate proof, a WORK stamp on the word |
| Bringing Her Story to the Screen | **Silkscreen poster series** (`silk7.py`) | *RABBIT*, *THE MS. PAT SHOW* (the real key art tipped in) and *MS. PAT SETTLES IT* pulled screen by screen, the sheet of separations flying together, a push into the printed TV where the real excerpt plays, then the three posters re-inked in turn |
| Recognizing the Good in the Life We Have | **Engraving collage** (`coll7.py`) | A kitchen table of torn paper, cut-letter PUBLIC, EVERYDAY and VIVID (the words of the sentence, as they are spoken), a taped portrait that resolves from halftone dots, bubbles that collide, kettle, cups, dominoes, a typed question slip ("Are we making room to enjoy…?"), *enjoy* slipping forward on a calendar, an empty chair pulled out, a halftone clipping of the real photograph that resolves to the print |
| A Voice She Can Call Her Own | **Stained glass**, same hall, new light | A new pane (the *Ms. American Dream* cover, lit as a transparency) is leaded into the fifth lancet, the room fills, the rose carries her studio portrait, then the laugh again, and the room listens |

* **The real face is never drawn or generated.** Each press is a process applied to the supplied photograph (a backlit transparency, a re-cut block, a newsprint screen, a tipped-in plate, a clipping), and the unaltered photograph is shown last in its chapter.
* **From video-shotcraft:** the beat-sync and shot-length notes (a hit on the spoken word, a held beat before it). **From librosa:** the theme's beat grid (86 bpm); each chapter card lands on a downbeat, and the halftone pulses in Chapter 3 ride the same bar.
* Finish: fine film grain on everything but the stings and credits; the type is Playfair Display, Montserrat, Alfa Slab One, Cinzel, IM Fell English, Courier Prime (SIL Open Font License).

## Structure
| Time | Part |
|---|---|
| 0:00 | Series intro sting (as delivered) |
| 0:08 | The Laugh That Opens the Door |
| 1:15 | **Series title card, 6.5 s, held for Cheryl Pullins's own line** (no voice yet), with *MS. PAT · Finding Joy in the Life She Built* |
| 1:21 | Finding a Place to Speak |
| 2:31 | Learning What the Room Will Hear |
| 3:48 | Bringing Her Story to the Screen (lower thirds on the key art and the excerpt) |
| 4:59 | Recognizing the Good in the Life We Have |
| 6:14 | A Voice She Can Call Her Own |
| 7:37 | Credit card, then credit roll (7:44) |
| 7:58 | Series outro sting (as delivered) to 8:10 |

Chapter titles are unnumbered. There is no added voiced series introduction or outro.

## Sound
* **Narration:** the 57 paragraphs of the approved script, verbatim, with one cleaning chain, a short synthetic room (more of it in the glass hall), −20.5 dBFS active level.
* **Music:** the official instrumental ("She Is Unapologetically Iconic"), never layered with the vocal version. Each chapter's bed starts on a downbeat exactly on its card (librosa grid, fitted, 85.98 bpm) with an equal-power crossfade into it; ducked 11.5 dB under the voice; three planned near-silences (the WORK stamp, the empty chair, the last line); the song's own ending under the credit card, a quieter bed under the roll. No television theme music.
* **Excerpt audio:** the 3.6 s of *Ms. Pat Settles It* sound, 11 dB under the narration.
* **Sound effects:** 441 quiet cues from **sfx-kit** (CC0; 55 different sounds), each placed so that the sound's own sync point meets the picture or a spoken word: glass shimmer and chimes as lancets light, stone and wood hits, ratchet clicks for the petals, carving slides and a press thump for each woodcut plate, swish and thunk for each silkscreen layer, paper slides and typewriter keys for the collage, applause (a few people) under the last line only. No ElevenLabs sound was needed, so none of your credits were spent. A stone-hall room tone and a quiet paper-room air are synthesised.
* Loudness, measured on the finished MP4 (after the AAC encode): −14.0 LUFS integrated, true peak −1.6 dBTP, loudness range 5.3 LU. Two-pass loudnorm plus a light limiter, because the AAC encode alone added about 0.4 dB and pushed the first master to −1.2 dBTP.

## Please check before publishing
1. **I could not listen to it.** I measured levels and read the envelopes of each layer, and checked every chapter's frames by eye. Please listen once, especially: the sting-to-music join at 0:08; the first 17 seconds of the stone hall, which are deliberately almost dark until the first lancet lights (check it on a bright screen, not just a dim one); the held title slot at 1:15–1:21 (music and room tone only); the carving and gilding at 1:05; the WORK stamp and the near-silence at 3:38; the screen-pull swishes at 3:52; the TV excerpt under the narration at 4:35; the typed slip at 5:42; the empty chair at 5:57; the last line, the small applause and the song's ending into the credits at 7:31–7:44; and the five chapter-card joins.
2. **The narration is a placeholder** (see above). The closing line of the opening voiceover, "I'm Cheryl Pullins. This is ICONIC: HER STORY. And this is the story of Ms. Pat.", is **not narrated by the stand-in voice**: its slot is the title card at 1:15–1:21, left without a voice for her real take. The captions skip it.
3. **Running time:** 8:10, not the 15:00 target. The budget in the brief assumed about five minutes of interview excerpts and performance sound; none was supplied (the source guide's YouTube and web links are "research leads, not approved for documentary use" and I did not use them), and the brief says not to stretch footage to fill time. The narration alone is 6:15.
4. **Rights (all "permission pending"):** the *Ms. Pat Settles It* excerpt (BET+), the *The Ms. Pat Show* key art (BET+) and the *Ms. American Dream* jacket; the approved magazine headshots are approved for HOPE Magazine, and the brief warns that magazine permissions do not automatically extend to ICONIC. The rights table in `youtube.md` lists every item with source, creator credit and status. Photographer credits were not supplied.
5. **The excerpt:** the lower third reads "Ms. Pat Settles It · Ms. Pat presiding · BET+ excerpt". I did not verify the show's format beyond that wording; confirm it, and that the clip's own dialogue (a few seconds, low under the narration) is acceptable.
6. **Facts:** every sentence is the approved narration script. No number of children, no tour details, no recollected interview remark as a quotation, no graphic recap; humor is shown with her real laugh and a short real excerpt.
7. **Episode number:** the repo has Episodes 1–5; the folder you named is Episode 07, so this is Episode Seven. No Episode Six exists.
8. **Captions** are the script text with the stand-in voice's timing: re-time them (`tools/make_captions7.py`) when the recorded narration arrives. The working title is "Finding Joy in the Life She Built"; release date unassigned.

## Rebuild
```bash
# sources: the Drive folder into $ICONIC_WORK/ep7/drive, the two Dropbox folders into ep7/dbx_headshots and ep7/dbx_clips, the series stings into ep7/sting,
#          sfx-kit / lemo-opuscar / video-shotcraft into $ICONIC_WORK/ext, Kokoro-82M and Parakeet models (see build7.sh)
export ICONIC_WORK=<work dir>
tools/build7.sh                                              # photos, glass bake, narration + timings, plan, mix, 12-part render (four at a time), join + mux
python3 -I tools/make_captions7.py captions                  # SRT + VTT + chapters.txt
python3 -I tools/make_youtube7.py                            # youtube.md with the credit list and the rights table
python3 -I tools/make_thumb7.py ../renders/ep7_thumbnail.jpg # the thumbnail
```
`tools/plan7.py` is the whole edit as data (every card, paragraph and shot, each anchored to a spoken word) and writes `timeline.json`; `tools/shots7.py` holds the shot builders; `tools/render7.py --stills t1,t2 --outdir d` renders single frames for checking.
