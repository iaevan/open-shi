# ICONIC: HER STORY · Episode Two · Viola Davis

**"The Power of Being Seen."** The second episode of HOPE Media Group's documentary series *ICONIC: Her Story* (Executive Producers Angelia Stone and Cheryl Pullins), built entirely in code (Python + OpenCV + ffmpeg) from the Drive folder *02 — Viola Davis* (Cheryl Pullins's two voiceover recordings and 36 photographs), the series intro and outro stings from folder *06 — Intro and Outro*, and, **since version 2**, the research library *Viola Davis: Media Library* (113 more stills of Viola, 15 videos): 76 distinct stills, 94 distinct film and interview clips, two interview inserts in Viola's own voice.
1920×1080, 30 fps, ****21:14** (1273.9 s)**.

**Final file:** `renders/ICONIC-Her-Story-E02-Viola-Davis.mp4` (620 MB, H.264 ≈ 3.9 Mbps, AAC 256 kbps, **−14.0 LUFS**, LRA 3.4 LU, true peak −1.3 dBTP)
**Also here:** `episode2/captions/*.srt|vtt` (auto-generated, see below), `renders/ep2_thumbnail_A.jpg` (1280×720; B and C are alternates), `episode2/youtube.md` (title, description, chapters), `episode2/storyboard.md` (every shot and overlay with its anchor word).

> Videos are git-ignored in this repo, so the MP4 is delivered from the session, not committed. The thumbnails, captions and `youtube.md` are also in the private Drive folder *ICONIC - Her Story · Episode 2 (Viola Davis) · Renders* (next to the brand kit). The Drive connector refuses uploads over 10 MB, so the 1080p master has to be moved to Drive by hand.

## The film

| Time | Section |
|---|---|
| 0:00 | **Series intro sting** (the 16:9 file from the Drive *Intro and Outro* folder, unchanged; the vocal version of the theme) |
| 0:09 | **Cold open**: Cheryl's intro recording ("What does it mean to be seen?…"), ending on "…the story of Viola Davis" |
| 2:39 | **A Dream Beyond Circumstance**: born August 11, 1965, in St. Matthews, South Carolina; Central Falls; *Finding Me* |
| 4:53 | **Discovering Her Gift**: Rhode Island College, Juilliard, August Wilson, two Tonys |
| 7:04 | **Becoming Unforgettable**: *Antwone Fisher*, *Doubt*, *The Help* |
| 9:51 | **A Woman Who Changed the Room**: *How to Get Away with Murder*, the 2015 Emmy, *Fences*, *The Woman King* |
| 12:45 | **Building Her Own Table**: JuVee Productions with Julius Tennon |
| 14:45 | **Finding Me**: the 2022 memoir, the 2023 Grammy, the EGOT |
| 17:14 | **The Woman Beyond the Awards** |
| 18:56 | **The Power of Being Seen**: closing words to "the woman watching" |
| 20:53 | **Credits**: Executive Producers Angelia Stone & Cheryl Pullins · Narrated by Cheryl Pullins · Presented by HOPE Media Group |
| 21:01 | **Series outro sting** (from the Drive folder) |

The two recordings are used exactly as Cheryl delivered them. **Her recording is the timing authority:** there is no extra opening or closing voiceover, and the chapter headings are spoken without numbers. Music plays only underneath the narration (and in the two stings).

## How it was made

* **Voice:** `Viola_Davis_Intro.mp3` (cold open, 2:29) and `Viola_Davis_Full.mp3` (the eight chapters, 18:12), cleaned with a high-pass, EQ, compressor and limiter and levelled to −20.5 dB active RMS. Nothing is synthesised and no ElevenLabs/Higgsfield credits were used.
* **Words drive the picture:** every recording was transcribed with speech recognition (`tools/asr_long.py`, Parakeet) to get a start time for every word. Every shot, chapter card, lower-third, quote and word-stack in `tools/story.py` is anchored to a phrase of the narration (`Words.find`), so cuts land on the spoken word instead of on fixed timestamps. `tools/plan2.py` resolves the anchors into `timeline_A/B.json`.
* **Picture:** `tools/render2.py` composites each frame: contain-over-blurred-plum or full-bleed photo, a slow Ken Burns move toward a hand-set face focus, dissolves, filmic grade, vignette and grain, plus HOPE-branded cards and overlays. Small archival photos are denoised before they are enlarged and their zoom is capped; any photo that would stay on screen longer than ~10 s is split at a pause and cut to a companion photo. The ICONIC | HER STORY logo sits quietly in the bottom-right corner of every photo shot. Rendered in four parallel parts.
* **Stings:** the intro and outro are the 16:9 MP4s from the Drive folder (byte-identical to `renders/stings/`), re-encoded once so that the four parts can be joined without re-encoding the episode. Order: intro sting → cold open → chapters → credits card → outro sting (set `ICONIC_ORDER=cold_open_first` when rebuilding to play the cold open before the intro instead). HOPE appears in both stings ("Presented by HOPE"), on the credits card and on the thumbnail.
* **Score:** the official series track *She Is Unapologetically Iconic*. The vocal version plays in the intro sting, the instrumental version underneath the narration (looped with 3 s equal-power crossfades, −17.5 dB under speech, −6 dB when free) and ends on the song's own ending (eased down 3 dB over the credits so the closing chord stays under 0 dBTP after AAC encoding); the outro sting carries its own instrumental. A few quiet synthesised whooshes, hits and chimes mark the chapter and award cards. Two-pass loudness normalisation to −14 LUFS.
* **No generated imagery.** Every picture is one of the 36 supplied photographs; all type, cards and graphics are drawn in code from the HOPE brand kit.

## Please check before publishing

1. **Photo rights.** The Drive production notes call the photographs **"research links only"**. Publicly accessible is not the same as cleared. Confirm or replace each one before this goes public (`storyboard.md` lists which photo is used where, by `IMG_53xx` / `IMG_54xx` file name).
2. **Facts and years added on screen.** Cheryl's narration does not say these, but the labels do: Tony **2001** (*King Hedley II*) and **2010** (*Fences*), Oscar **2017**, Grammy **2023**, Emmy **2015**, and the film/role labels. Also confirm the photo → film mapping, which is by inference from the file names and contents: 5385 = *Doubt*, 5380 = *The Help*, 5387/5388 = *The Woman King*, 5369 = *Fences* (stage).
3. **"The Power of Being SEEN" is spoken twice** at the very start of the cold open. It is kept exactly as recorded; ask Cheryl whether she wants the first take trimmed.
4. **Captions are machine-transcribed.** Names, titles and numbers were corrected by rule (`tools/make_captions.py`: Antwone Fisher, Hedley II, Tennon, Aibileen, Nanisca, Maxson, JuVee, Mrs. Miller, St. Matthews, 1965 …), but proof-read the SRT against the script before uploading.
5. **I could not listen to it.** What was verified: every word of both recordings was re-transcribed from the *finished MP4* (`tools/qa_final2.py`) and compared with the plan, so the narration sits where the timeline put it; loudness and peak were measured; frames from every shot were reviewed as stills, including the joins between the parts and the sting joins. Give it one full listen, especially the music under the quietest narration and the end of the closing chapter.

## Rebuild

```bash
# assets (Drive) under $ICONIC_WORK/ep2: audio/Viola_Davis_{Intro,Full}.mp3, ph/ (photos as RGB PNG, screenshot margins cropped),
#   asr_{intro,full}.json (python3 -I tools/asr_long.py <mp3> <json>, with PARAKEET_DIR), sting_drive/ICONIC_HerStory_{intro,outro}_16x9.mp4
# fonts under $ICONIC_WORK/fonts (Playfair Display, Montserrat; OFL)
episode2/tools/build_ep2.sh                                            # plan → mixes → 4-way render → mux → join with the stings
python3 episode2/tools/make_captions.py episode2/captions              # SRT + VTT + chapters.txt
python3 episode2/tools/make_thumb2.py A renders/ep2_thumbnail.jpg      # thumbnail (variants A, B, C)
PARAKEET_DIR=… python3 episode2/tools/qa_final2.py renders/ICONIC-Her-Story-E02-Viola-Davis.mp4
```

`tools/story.py` holds the whole edit (shots, cards, tags, quotes, anchors) as data if you want to re-cut anything.
