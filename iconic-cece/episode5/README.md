# ICONIC: HER STORY · Episode Five · Tina Knowles: The Woman Behind the Matriarch

16:9, 1920×1080, 30 fps, **17:53**, built entirely in code (Python, NumPy, OpenCV and ffmpeg for the picture and the mix) from the two Drive folders for this episode. No generated imagery, likenesses or quotes: every picture of a real person is a supplied photograph, every word she says is her own recorded voice.

**Final file:** `ICONIC-Her-Story-E05-Tina-Knowles.mp4` (git-ignored like every MP4; delivered from the session). **Thumbnail (made first):** `renders/ep5_thumbnail.jpg` (+ `.png`, `_16bit.png`). **Captions:** `captions/*.srt|vtt` (machine-transcribed, corrected by rule against the narration script: proof-read). **YouTube text with the full credit list:** `youtube.md`.

## The refreshed look

The brand stays as it was (intro and outro stings as delivered, the brand-kit title card, the series chapter-card layout with the kicker, the Episode Four lower thirds, credit card and roll). Everything between them is new, and built on two styles from **lemo-opuscar**:

* **The light table** (after its *Archive Light Table* style; `tools/lt.py`, `tools/world5.py`): every authentic picture (the supplied photographs, the *Matriarch* cover and pages, the CBS Mornings interview playing on a print) lies on one backlit table, with paper cards typed in code and a tailor's tape measure that carries her ages. One camera travels over that one world for the whole film: consecutive table shots are a single continuous move. A loupe lands on faces and details and magnifies them through the lens (pincushion, slight colour fringe); catalogue labels on paper are pinned to the prints with a gold ring and leader; the table light flickers on in the cold open and switches off at the end.
* **The double exposures** (after its *Double Exposure* style; `tools/de5.py`): all stock footage is printed in black and white inside a shape cut from a pale paper ground: a dress form, a spool of thread, an open book, a house, an arch, an oval frame, a photo frame, and the word GALVESTON. Every one is labelled ILLUSTRATIVE FOOTAGE; none is presented as Tina Knowles, her family, Headliners or a historic event.
* **The joins:** a luma dissolve (the incoming picture's light arrives first) between the table and the double exposures; a sewn running stitch draws the chapter-card rule; the stings cut.
* From **video-shotcraft**: the *text-as-mask* shot (GALVESTON) and its music-beat-sync notes. From **librosa**: the theme's beat grid (85.99 bpm); the music bed is edited at a bar line before each chapter card so that a downbeat lands where the stitch closes.
* Finish: a gentle film curve and vignette on the table and the double exposures, fine grain on everything but the stings.

## Structure
| Time | Part |
|---|---|
| 0:00 | Series intro sting (as delivered) |
| 0:08 | Cold open: Cheryl Pullins's opening over the table as its light comes on, the tape measure (70, 71), the memoir, Galveston; the series title card with "Tina Knowles · The Woman Behind the Matriarch" |
| 1:38 | The Story Behind the Family Photograph |
| 3:07 | The Women Who Came Before (her own reading from the *Matriarch* audiobook, twice; CBS Mornings, with lower third) |
| 6:52 | A Business Built With Her Hands (Headliners, 1986; the 2010 Beyoncé Cosmetology Center) |
| 8:36 | The Work Behind the Performance (The Oprah Podcast and NPR excerpts) |
| 10:47 | A Fashion House Named for Her Mother |
| 11:54 | Still Becoming: Life After Sixty (the tape-measure run 60 → 71; CBS Mornings with lower third, The Oprah Podcast) |
| 15:01 | The Woman Within the Role (NPR; the closing recap across the table and the family photograph) |
| 17:00 | Photo and media credits (card, then roll), then the outro sting |

## Sound
* **Voices:** the opening and the narration with the same cleaning chain and level as the other episodes; her own words (audiobook, Oprah, NPR, CBS) levelled to the narration; the narration is cut only inside its pauses to let her speak.
* **Music:** the official instrumental under everything, ducked 11.5 dB under every voice, a little higher into the closing lines; the song's own ending under the credit card, a quieter bed under the roll.
* **Sound effects:** 276 quiet cues from **sfx-kit** (CC0), each placed so that the sound's own sync point meets the picture: soft whooshes on camera moves, a card tack on each label, a glass touch as the loupe lands, a fabric slide along the tape, a paper slide for the slips, a shutter as a double exposure develops, light switches for the table lamp, pen ticks and strokes as cards type, a shimmer on the title and credits. The one sound the kit lacks, a sewing machine (under each stitched chapter rule), is an ElevenLabs sound effect.
* Loudness: −14 LUFS integrated, true peak −1.5 dBTP (two-pass loudnorm).

## Please check before publishing
1. **I could not listen to it.** I checked levels, every join and dozens of frames by eye; please listen once, especially the eight places where she speaks and the sound-effect levels.
2. **Running time:** 17:53. The script file is titled "15-Minute Episode Draft" but its own note sets a finished target of 18–20 minutes; the narration alone is 13:55 and nothing was cut from it.
3. **Images not used:** IMG_5994, IMG_5995 and IMG_5997 look AI-generated, so they are excluded. IMG_5992, Tina_Knowles_02_Event and IMG_5996 have no credit in the source guide, so they are not used.
4. **Rights:** the publisher and press photographs (Harper's Bazaar, Vanity Fair, HOLA, REVOLT, That Grape Juice, Penguin Random House) are marked in the source guide "project approval reported by owner; publisher asset, no independent license determination". The five Wikimedia Commons photographs are CC BY / BY-SA and are credited with creator, licence and the changes (bordered, cropped, magnified). The interview and reading excerpts are short and credited.
5. **Spellings** follow the narration script (Celestine Ann Beyoncé, Lumis Albert Beyincé, Agnéz Deréon, House of Deréon, Cécred, WACO Theater Center, Knowles-Rowland Center for Youth). The recording speaks each chapter title; the cards appear as they are spoken.

## Rebuild
```bash
# sources: the two Drive folders into $ICONIC_WORK/ep5/{drive1,drive2}; sfx-kit, lemo-opuscar, video-shotcraft into $ICONIC_WORK/ext
python3 ../episode4/tools/asr_long.py <audio> <out.json>     # Parakeet transcripts (opening, narration, interviews) into $ICONIC_WORK/ep5/asr
tools/build5.sh                                              # plan -> footage windows -> mix -> 4-way render -> join + mux
python3 tools/make_captions5.py captions                     # SRT + VTT + chapters.txt
python3 tools/make_youtube5.py                               # youtube.md with the credit list
python3 tools/make_thumb5.py ../renders/ep5_thumbnail.jpg    # the thumbnail
```
`tools/story5.py` is the whole edit as data (every shot, camera key, loupe, label, double-exposure layer and excerpt); `tools/plan5.py` turns it into `timeline.json`; `tools/render5.py --stills t1,t2 --outdir d` renders single frames for checking.
