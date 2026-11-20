# ICONIC: HER STORY · Episode Three · Marla Gibbs

**"It's Never Too Late."** The third episode of HOPE Media Group's documentary series *ICONIC: Her Story* (Executive Producers Angelia Stone and Cheryl Pullins, narrated by Cheryl Pullins), built entirely in code (Python + OpenCV + ffmpeg) from the Drive folder for Episode 3 (Cheryl Pullins's two voiceover recordings, 29 archival photographs, the research document), the series intro and outro stings, and **fifteen downloaded videos** (`marla_clips`, 658 MB): **226 distinct footage clips from all 15 videos** (no clip used twice; the largest single source supplies 28 % of the footage, the five 2006 interview sections together 23 %), **four interview inserts in Marla's own voice**, and **30 distinct archival stills** (35 shots, the extra five are recap call-backs).
1920×1080, 30 fps, ****26:05** (1564.8 s)**.

**Final file:** `renders/ICONIC-Her-Story-E03-Marla-Gibbs.mp4` (845 MB, H.264 ≈ 4.5 Mbps, AAC 256 kbps, **−14.0 LUFS**, LRA 3.4 LU, true peak −1.2 dBTP)
**Also here:** `episode3/captions/*.srt|vtt` and `chapters.txt` (auto-generated, see below), `renders/ep3_thumbnail_A.jpg` (1280×720; B is the alternate), `episode3/youtube.md` (title, description, chapters), `episode3/MEDIA_USED.md` (every still, clip and interview insert on screen, with its source video and time), `episode3/storyboard.md` (every shot and overlay with its anchor word), `episode3/PLAN.md` (the plan written before the build) and `episode3/transcript.md` (the narration with times).

> Videos are git-ignored in this repo, so the MP4 is delivered from the session, not committed. Thumbnails, captions and `youtube.md` are in git.

## The film

| Time | Section |
|---|---|
| 0:00 | **Series intro sting** (the 16:9 file from the Drive *Intro and Outro* folder, unchanged; vocal version of the theme) |
| 0:08 | **Cold open**: Cheryl's intro recording ("What does it take to become unforgettable?…", Florence Johnston, Mary Jenkins, "talent has no expiration date") over photographs and footage from five videos |
| 1:47 | **A Little Girl from Chicago** (title card; the title is not spoken): the name change, born June 14, 1931, the Great Depression, her grandmother's rooming house. **2:04, interview insert (9 s): Marla on changing her name** (Television Academy Foundation, 2006) |
| 4:19 | **The Woman Before Hollywood**: young marriage, three children, United Airlines, moving to Los Angeles |
| 6:12 | **Discovering a Dream in Adulthood**: acting classes and community theatre, "the courage to become a beginner" |
| 7:42 | **The Woman Who Stole the Scene**: *The Jeffersons* (film card, 1975), Florence Johnston, five Primetime Emmy nominations. **9:55, interview insert (11 s): keeping her United Airlines job** (ET, 2024) |
| 11:46 | **Welcome to 227**: film card, 1985, Mary Jenkins, the cast, the 1987 photograph. **13:31, interview insert (12 s): producing *227*** (Reel Urban News, 2018) |
| 14:24 | **Building Her Own Opportunities** (title card; the title is not spoken): Marla's Memory Lane and her theatres |
| 16:02 | **The Music Behind the Laughter** |
| 17:30 | **A Legacy Across Generations**: *The Hughleys*, *Fresh Prince*, *Black-ish*, *This Is Us* |
| 19:05 | **It's Never Too Late**: the 2026 memoir, ninety-five. **19:18, interview insert (14 s): "it's never too late"** (PBS American Masters, 2015) |
| 21:06 | **The Woman We Will Always Remember**: the recap |
| 22:59 | **The HOPE Reflection: Still Becoming**: the three "What if…" questions |
| 24:51 | **Closing: Iconic Her Story** ("Every woman has a story. And some stories become a legacy.") |
| 25:44 | **Credits**: Executive Producers Angelia Stone & Cheryl Pullins · Narrated by Cheryl Pullins · Presented by HOPE Media Group |
| 25:52 | **Series outro sting** (from the Drive folder) |

Cheryl's two recordings are used exactly as delivered. **Her recording is the timing authority**: no extra opening or closing voiceover, and the chapter headings are spoken without numbers. Music plays only underneath the narration (and in the two stings).

## How it was made

* **Voice:** `Marla Intro.mp3` (cold open, 1:37) and `Marla Gibbs Full Script.mp3` (25:06), cleaned with a high-pass, EQ, compressor and limiter and levelled to −20.5 dB active RMS. **The first 2:02 of the Full recording is cut**: it is a second reading of the cold open (Florence, Mary, "a mother of three…") and ends with "This is Iconic, her story…", which is where the film proper starts. Nothing is synthesised and no ElevenLabs/Higgsfield credits were used.
* **Words drive the picture:** both recordings were transcribed with speech recognition (`tools/asr_long.py`, Parakeet) to get a start time for every word. Every shot, chapter card, film card, lower-third, quote and word-stack in `tools/story3.py` is anchored to a phrase of the narration, so cuts land on the spoken word. `tools/plan3.py` resolves the anchors into `timeline_A/B.json` (and `storyboard.md`), snapping cuts to pauses.
* **Picture:** `tools/render2.py` composites each frame: contain-over-blurred-plum or full-bleed photo, a slow Ken Burns move toward a hand-set face focus, dissolves, filmic grade, vignette and grain, plus HOPE-branded cards and overlays. Low-resolution or non-16:9 sources (the PBS interview, the 480×360 *227* titles, the phone recordings) sit framed over a blurred plate of themselves instead of being blown up. The ICONIC | HER STORY logo sits quietly in the bottom-right corner of every photo shot. Rendered in four parallel parts.
* **Footage from fifteen videos, never one source for long** (`tools/clips3.py`): the library is cut into silent b-roll windows (at most ~11 s each, network logos and bugs cropped out) and four interview "bites" with their sound. `tools/story3.py` asks for pools of footage by subject (the 2006 interview, the *Jeffersons* clips in the ET features, her own close-ups, the *227* titles, the Walk of Fame, the Emmys, the PBS interview …), and `tools/plan3.py` fills each scene from the pools, **with each window used once and no single video above ~26 % of the footage** (`tools/audit3.py` checks it and writes `MEDIA_USED.md`).
* **Four interview inserts in Marla's own voice** (`gap()` in `tools/story3.py`): Cheryl's narration is cut inside a pause, Marla's picture and sound play (9–14 s, each a complete thought; the brief's hard limit is 20 s), then the narration resumes. Every word time after an insert is shifted by its length, so cues, overlays and captions stay on the right word. The music keeps playing underneath. Inserts: her name change (Television Academy Foundation, 2006), keeping her United Airlines job while on *The Jeffersons* (ET, 2024), producing *227* (Reel Urban News, 2018), and "it's never too late" (PBS American Masters, 2015).
* **Stings:** the intro and outro are the 16:9 MP4s from the Drive *Intro and Outro* folder, re-encoded once so that the parts can be joined without re-encoding the film. Order: intro sting → cold open → chapters → credits card → outro sting (set `ICONIC_ORDER=cold_open_first` when rebuilding to play the cold open before the intro instead).
* **Score:** the official series track *She Is Unapologetically Iconic*: the vocal version plays in the stings, the instrumental underneath the narration (looped with equal-power crossfades, ducked under speech, lifted when she is silent), ending on the song's own ending. A few quiet synthesised whooshes and hits mark chapter and film cards. Two-pass loudness normalisation to −14 LUFS.
* **No generated imagery.** Every picture is a supplied photograph or a cut from a supplied video; all type, cards and graphics are drawn in code from the HOPE brand kit.

## What changed from the plan

* **Four interview inserts, not three** (about +13 s over the 25:55 I quoted: 26:05).
* **All fifteen videos are used.** The two short *ABC 2019* clips (Marla back as Florence) and the *ET* red-carpet clip are only a few seconds each; the 2006 interview, the ET features, the Reel Urban News interview and the PBS archive interview carry most of the footage.
* **The recap chapter ("The Woman We Will Always Remember") calls back five earlier photographs** in different crops (the one planned exception to "no picture twice"); all other stills and all footage windows appear once.
* **Changes after the first full render (QA):** chapter cards held their title on screen for 9–25 s where no footage had been assigned ("Welcome to 227", "Building Her Own Opportunities") and a frame of the PBS interview was frozen for 12 s after its insert: each card now shows its title for a few seconds and footage covers the narration after it. The large "Still becoming." text, which collided with its own chapter card, was removed. "THE JEFFERSONS" and "PRIMETIME EMMY NOMINATIONS" no longer run under the photograph beside them, the lower-third of the PBS insert no longer overlaps its frame, and a stray caption strip and a broadcaster logo were cut out of two clips. Only the affected seconds were re-rendered (`tools/splice_render.py`), and the film was re-joined and re-measured.

## Please check before publishing

1. **Rights.** The research document itself calls the videos *research leads, not licensed clips*; the library's notes rest on the project brief's fair-use position. Everything on screen belongs to its owner: the Television Academy Foundation (the 2006 interview; licensing requests go to Interviews@televisionacademy.com), PBS / WNET (*American Masters*), Entertainment Tonight / CBS Studios, Reel Urban News, ABC7 and Disney, the studio behind *The Jeffersons* and *227* (the show footage and opening titles), the Emmys broadcast, and ABFF. Two photographs carry credits: IMG_5696 (*227*, © Columbia Pictures Television / Everett Collection) and IMG_5664 (Getty Images / Frazer Harrison, 2025). Confirm clearance, or replace the clip, before this goes public. The owners are named in `youtube.md`.
2. **"227" in the cold-open recording.** The Intro recording says "Two Hundred Twenty-seven" once (about 0:29), while the script and the Full recording say "two-two-seven". It is kept as recorded; ask Cheryl to re-record that word.
3. **Facts I could not confirm.** *Confirmed from sources:* five Primetime Emmy nominations, eleven seasons (her own words), the 2026 memoir, Ophelia Kemp as her mother (her interview). *In the script but unconfirmed:* the birth name Margaret Teresa Bradley with parents Douglas Bradley and Ophelia Kemp, Wendell Phillips High School in 1949, and the link between *227* and a stage production tied to her daughter Angela Gibbs. The on-screen cards repeat only what Cheryl says.
4. **Which photograph is which.** Identified by content and captions, not by faces. Uncertain: IMG_5673 (family photograph), IMG_5681 (with an older woman, which show?), IMG_5662 (b/w portrait, date?), IMG_5695 (scene, which show?). Two tiny photographs (IMG_5663, IMG_5689) were not used.
5. **Footage labels and network bugs.** The lower-thirds on the inserts name the programme each was taken from. One b-roll window in the ABC7 Walk of Fame report shows a 1980s sitcom scene with an NBC bug; it appears only as unlabelled b-roll in the recap and is described generically in `MEDIA_USED.md` (I could not confirm which episode). The ABC7 logo stays visible in the windows taken from that report; other broadcaster logos were cropped out where the framing allowed.
6. **Footage quality.** The PBS interview (V2) is a low-resolution, dark archive file: it is used framed, brightened and denoised, and for the "it's never too late" insert. Clips of her *Jeffersons* scenes come from the ET features and the Reel Urban interview (they show the show's own clips inside those programmes). The chapter "Building Her Own Opportunities" (Marla's Memory Lane, her theatres) has no footage of the venues themselves; it is carried by interview footage.
7. **Captions are machine-transcribed.** Names, titles and numbers were corrected by rule (`tools/make_captions.py`) but proof-read the SRT against the script before uploading. One example to check: in the United Airlines insert the transcription hears "a bird in the hand is worth **20** in the bush".
8. **I could not listen to it.** What was verified: every word of both recordings was re-transcribed from the *finished MP4* (`tools/qa_final2.py`) and compared with the plan (98–99 % of the words match; the rest are spelling and number variants and Marla's own words in the inserts; the narration sits a median 25–35 ms from where the plan put it, 95 % within −55…+115 ms); loudness and peak were measured; frames from throughout (inserts, chapter and film cards, credits, joins) were reviewed as stills. Give it one full listen, especially the music under the quietest narration and the end of the closing chapter.

## Rebuild

```bash
# assets (Drive) under $ICONIC_WORK/ep3: audio/intro.mp3 + audio/full_trim.mp3 (the Full recording minus its first 2:02), asr_{intro,full}.json
#   (PARAKEET_DIR=… python3 -I tools/asr_long.py <mp3> <json>), ph/ (photos as RGB PNG), raw_clips/ (the 15 videos; download_clips.sh),
#   sting_drive/ICONIC_HerStory_{intro,outro}_16x9.mp4, fonts under $ICONIC_WORK/fonts (Playfair Display, Montserrat; OFL)
python3 episode3/tools/clips3.py all                                   # footage windows + interview bites + chapter-card backgrounds + manifest
episode3/tools/build_ep3.sh                                            # plan3 → mixes (mix3) → 4-way render → mux → join with the stings (one audio encode)
python3 episode3/tools/audit3.py                                       # no clip twice, inserts ≤ 15 s; writes MEDIA_USED.md
python3 episode3/tools/make_captions.py episode3/captions              # SRT + VTT + chapters.txt
python3 episode3/tools/make_thumb3.py A renders/ep3_thumbnail_A.jpg    # thumbnail (A or B)
PARAKEET_DIR=… python3 episode3/tools/qa_final2.py renders/ICONIC-Her-Story-E03-Marla-Gibbs.mp4
```

`tools/story3.py` holds the whole edit as data (scenes, cards, tags, quotes, interview inserts, anchors) if you want to re-cut anything. `tools/splice_render.py` re-renders a handful of frames of a rendered part and splices them in without re-encoding the rest.
