# ICONIC: HER STORY · Episode Seven · Ms. Pat: Finding Joy in the Life She Built

16:9, 1920×1080, 30 fps, **8:13.8**, built entirely in code (Python, NumPy, OpenCV and ffmpeg for the picture and the mix) from the Episode 07 Drive folder and the two Dropbox folders its source guide names. No generated imagery, likenesses or quotes: every picture of a real person is a supplied photograph (or a supplied television excerpt) put through a print process, and nothing she is said to say is reconstructed.

**Final file:** `ICONIC-Her-Story-E07-Ms-Pat.mp4` (git-ignored like every MP4; delivered from the session). **Thumbnail (made first):** `../renders/ep7_thumbnail.jpg` (+ `.png`, `_16bit.png`). **Captions:** `captions/*.srt|vtt` (the approved narration script itself, timed from the narration). **YouTube text with the rights table:** `youtube.md`. **Treatment** (the first, now superseded plan): `TREATMENT.md`.

> **Two voices, and only the first is Cheryl's.** The Drive folder now holds a recording of the **opening voiceover** (a voice made for Cheryl Pullins in ElevenLabs): chapter 1 up to the sign-off, *"I'm Cheryl Pullins. This is ICONIC: HER STORY. And this is the story of Ms. Pat."* (beats 0–7 and the title-slot line). **Chapters 2–6 (beats 8–56) are still the free, open-source Kokoro-82M stand-in** (Apache-2.0), because no recording of them exists and the connected ElevenLabs account has neither that voice nor credit to make it. So there is a voice change at about 1:30 (the last paragraph of chapter 1 and the sign-off are Cheryl's; the first paragraph of chapter 2 is the stand-in). About 65 s of the speech is the recording; the other 5:17 is the stand-in. Each paragraph is its own file (`b00.wav … b56.wav`), so recordings can replace the stand-in one by one: drop them in, run `asr7.py` for the word timings, then `build7.sh`. The credits roll says so.

> **Update, 2026-12-30: the full narration has arrived; the film has not been rebuilt yet.** A second recording in the voice folder (`ElevenLabs_Ms_Pat.mp3`, 7:41) reads the whole script, chapter titles included, in the same voice as the opening. `tools/voice7.py` now cuts it (with the sign-off from the opening file) and the stand-in scripts are removed. The description below is still of the delivered second cut, with its two voices.
>
> **To finish:** the episode's Drive folder (photographs, script, source guide) and the two Dropbox folders it names; then wire the spoken chapter titles (`narr/ch0.wav … ch5.wav`) onto the chapter cards in `plan7.py`/`mix7.py`, rebuild, and regenerate captions, `youtube.md` and transcripts.

## The second cut (v2)

The first cut (8:10) was rejected as "lazy, low effort, not engaging", and the collage style was dropped. v2 is **photo-and-footage-first**: nearly every shot is a real photograph or the real excerpt, run through a treatment that moves, instead of drawn scenery with a face tucked in a corner. 111 shots, 100 of them pictures, **4.2 s on average, 9.3 s at the longest** (the hall camera move), each anchored to a spoken word; cuts are the five transitions below, not dissolves.

The brand stays as it was (the series intro and outro stings as delivered, the brand-kit title card, the chapter-card layout with a sewn gold rule, the lower-third plate, the credit card and roll). Everything between them is built on four of the print styles you named, with grammar from **lemo-opuscar** (the engines are written from scratch in this repo, none of its code is copied):

| Chapter | Press | What it does |
|---|---|---|
| The Laugh That Opens the Door | **Stained glass** (`treat7.py` Glass, `glass7.py`, `glass_bake7.py`) | The real photographs are cut into leaded glass: Voronoi pieces with lead came, features drawn in grisaille, backlit. Lancet panes light one by one on the spoken words (stand-up, books, television, conversations) in a bank of panels, the pieces assemble from scattered shards and later clear to the true photograph, then the hall: a pinhole camera in real perspective through a stone hall with the rose window, the window's light on the flagstones, and "THERE WILL BE LAUGHTER HERE." carved into the wall and gilded at "laughter" |
| Finding a Place to Speak | **Woodcut and colour reduction** (`wood7.py`, Reduction) | Photographs carved as woodcuts and pulled as multi-colour reduction prints (one block, one ink per pass, each pass carving away more), big carved type slammed on the spoken word |
| Learning What the Room Will Hear | **Halftone** (`half7.py`) | Four-ink CMYK halftone portraits whose dots swell, big condensed type on the spoken words (STAND-UP COMEDY, STARTLING, SPECIFIC, A SOCIAL RULE…), numerals, a snap-zoom into one dot, the laugh as a beat grid on the bar of the music, a four-plate proof, the television frames run through the same dot screen, a WORK stamp on the word |
| Bringing Her Story to the Screen | **Silkscreen** (`silk7.py`, Silk) | Flat-ink separations of each photograph, one screen pulled per tone band with its own registration, posters (*RABBIT*, *THE MS. PAT SHOW*, *MS. PAT SETTLES IT*) pulled screen by screen, and the real television excerpt played inside the printed set |
| Recognizing the Good in the Life We Have | **Colour-reduction woodcut**, typed cards | Reduction prints of the family-and-kitchen photographs; a quiet typed card ("THE HUMOR IN THE FAMILIAR", "THE KITCHEN", "WHAT WE PLANNED / WHAT HAPPENS", "A SHARED LAUGH") where the narration is about ideas, not faces; a checklist; the real clip |
| A Voice She Can Call Her Own | **Stained glass**, same hall, new light | The *Ms. American Dream* cover lit as a transparency in its own pane, the lancets fill, the rose window carries her studio portrait, then the laugh again, and the room listens |

* **The real face is never drawn or generated.** Each press is a process applied to the supplied photograph, and the unaltered photograph is shown at the end of the shots where it matters.
* **Transitions** (`treat7.wipe`): ink roll, dot iris, squeegee bars, glass shards and a flash, chosen per cut.
* **From video-shotcraft:** the beat-sync and shot-length notes (a hit on the spoken word, a held beat before it, short shots against long ones). **From librosa:** the theme's beat grid (86 bpm); each chapter card lands on a downbeat, and the halftone pulses ride the same bar.
* Finish: fine film grain on everything but the stings and credits; the type is Playfair Display, Montserrat, Alfa Slab One, Big Shoulders Display and Cinzel (SIL Open Font License).

## Structure
| Time | Part |
|---|---|
| 0:00 | Series intro sting (as delivered) |
| 0:08 | The Laugh That Opens the Door |
| 1:15 | **Series title card, 9.3 s**, with Cheryl Pullins's sign-off ("I'm Cheryl Pullins. This is ICONIC: HER STORY. And this is the story of Ms. Pat.") and *MS. PAT · Finding Joy in the Life She Built* |
| 1:24 | Finding a Place to Speak |
| 2:34 | Learning What the Room Will Hear (lower thirds on the first two television excerpts) |
| 3:51 | Bringing Her Story to the Screen (lower thirds on the key art and the excerpts) |
| 5:03 | Recognizing the Good in the Life We Have |
| 6:17 | A Voice She Can Call Her Own |
| 7:40 | Credit card, then credit roll (7:47) |
| 8:01 | Series outro sting (as delivered) to 8:13.8 |

Chapter titles are unnumbered. There is no added voiced series introduction or outro.

## Sound
* **Narration:** the 57 paragraphs of the approved script, verbatim (beats 0–7 and the sign-off are the recording, the rest the stand-in). Each take is levelled on its own to −20.5 dBFS active level (the gain each needed was between +3.5 and +6.9 dB), one cleaning chain, and a short synthetic room, wetter in the glass hall.
* **Music:** the official instrumental ("She Is Unapologetically Iconic"), never layered with the vocal version. Each chapter's bed starts on a downbeat exactly on its card (librosa grid, fitted, 85.98 bpm) with an equal-power crossfade; ducked 11.5 dB under the voice; three planned near-silences (the WORK stamp, the empty chair, the last line); the song's own ending under the credit card, a quieter bed under the roll. No television theme music.
* **Excerpt audio:** one of the three excerpts (*Tommie Lee Smoke*) lets its own sound be heard for about 3 s, 11 dB under the narration; the others are picture only.
* **Sound effects:** 770 cues from **43 different sfx-kit sounds** (CC0), now **event-driven**: a sound for each transition kind, text arrival, glass assembling, clearing and lighting, ink passes, peels, stamps, typed keys and the 808 pulses on the bar. Each is placed so the sound's own sync point meets the picture or the spoken word. Applause (a few people) is under the last line only. No ElevenLabs sound was needed, so none of your credits were spent for sfx.
* Loudness, measured on the finished MP4 (after the AAC encode): −14.0 LUFS integrated, true peak −1.7 dBTP, loudness range 5.1 LU (the mix before the encode: −14.0 LUFS, −2.0 dBFS).

## Please check before publishing
1. **I could not listen to it.** I measured levels and read the envelopes of each layer, and checked frames by eye on full-size contact sheets. Please listen once, especially: **the voice change at about 1:30** (Cheryl's recording to the stand-in at the start of chapter 2) and whether the loudness matches across it; **the sign-off at 1:16**, with a boom at about 1:15 and another on "Ms. Pat" at 1:22 (the two loudest effects against the voice, on purpose); the sting-to-music join at 0:08; the three planned near-silences (the WORK stamp at 3:41, the empty chair at 6:00, the last line at 7:35); the television excerpt at 4:38; the five chapter-card joins; and **how dense the sound effects feel** (770 cues, quiet but many, in a short film).
2. **Only the opening is a real voice** (see the box at the top). The stand-in covers 5:17 of the 6:22 of speech. Please generate or record chapters 2–6 (or, if the ElevenLabs voice is added to the account used here, I can) and drop them in the Drive folder.
3. **Running time:** 8:13.8, not the 15:00 target. The brief assumed about five minutes of interview excerpts and performance sound; none was supplied (the source guide's YouTube and web links are "research leads, not approved for documentary use" and were not used), and the brief says not to stretch footage to fill time. The narration alone is 6:22, with the sign-off.
4. **Rights (all "permission pending"):** the three *Ms. Pat* television excerpts (BET+), the *The Ms. Pat Show* key art (BET+) and the *Ms. American Dream* jacket; the approved magazine headshots are approved for HOPE Magazine, and the brief warns that magazine permissions do not automatically extend to ICONIC. The rights table in `youtube.md` lists every item with source, creator credit and status, per chapter. Photographer credits were not supplied. Treating the photographs as glass, woodcut, halftone and silkscreen is a visual change to each image; check that the owners are content with that.
5. **The excerpt lower thirds** read "Ms. Pat Settles It · Ms. Pat presiding · BET+ excerpt" and similar; I did not verify the show's format beyond that wording. Confirm it, and that the few seconds of clip dialogue under the narration are acceptable.
6. **Facts:** every sentence is the approved narration script. No number of children, no tour details, no recollected interview remark as a quotation, no graphic recap.
7. **Episode number:** the repo has Episodes 1–5; the folder you named is Episode 07, so this is Episode Seven. No Episode Six exists.
8. **Captions** are the script text, timed from the narration as it is now (the opening from the recording, the rest from the stand-in). Re-time them (`tools/make_captions7.py`) when more recordings arrive. The working title is "Finding Joy in the Life She Built"; release date unassigned.
9. **The thumbnail changed:** the portrait is now the studio photograph as leaded glass in a gothic lancet, the same look as the film. The first thumbnail is replaced in `../renders/`.

## Rebuild
```bash
# sources: the Drive folder into $ICONIC_WORK/ep7/drive, the two recordings as ep7/newvoice/cheryl_full.mp3 (full read) and cheryl_voice.mp3 (opening, for the sign-off), the two
#          Dropbox folders into ep7/dbx_headshots and ep7/dbx_clips, the series stings into ep7/sting, sfx-kit / lemo-opuscar / video-shotcraft into $ICONIC_WORK/ext,
#          and the Parakeet model (see build7.sh)
export ICONIC_WORK=<work dir>
tools/build7.sh                                              # photos, glass bake, narration + timings, plan, mix, 12-part render (four at a time), join + mux
python3 -I tools/make_captions7.py captions                  # SRT + VTT + chapters.txt
python3 -I tools/make_youtube7.py                            # youtube.md with the credit list and the rights table
python3 -I tools/make_thumb7.py ../renders/ep7_thumbnail.jpg # the thumbnail
```
`tools/plan7.py` is the whole edit as data (every card, paragraph and shot, each anchored to a spoken word) and writes `timeline.json`; `tools/treat7.py` (the photo treatments) and `tools/v2shots.py` (the shot builders) hold the picture; `tools/voice7.py` cuts the supplied recordings; `tools/render7.py --stills t1,t2 --outdir d` renders single frames for checking.
