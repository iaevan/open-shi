# ICONIC: HER STORY · Episode Three · Marla Gibbs

**"It's Never Too Late."** The third episode of HOPE Media Group's documentary series *ICONIC: Her Story* (Executive Producers Angelia Stone and Cheryl Pullins, narrated by Cheryl Pullins), built entirely in code (Python + OpenCV + ffmpeg) from the Drive folder for Episode 3 (Cheryl Pullins's two voiceover recordings, 29 archival photographs, the research document), the series intro and outro stings, and **fifteen downloaded videos** (`marla_clips`, 658 MB): @@STATS@@
1920×1080, 30 fps, **@@RUNTIME@@**.

**Final file:** `renders/ICONIC-Her-Story-E03-Marla-Gibbs.mp4` (@@FILE@@)
**Also here:** `episode3/captions/*.srt|vtt` and `chapters.txt` (auto-generated, see below), `renders/ep3_thumbnail_A.jpg` (1280×720; B is the alternate), `episode3/youtube.md` (title, description, chapters), `episode3/MEDIA_USED.md` (every still, clip and interview insert on screen, with its source video and time), `episode3/storyboard.md` (every shot and overlay with its anchor word), `episode3/PLAN.md` (the plan written before the build) and `episode3/transcript.md` (the narration with times).

> Videos are git-ignored in this repo, so the MP4 is delivered from the session, not committed. Thumbnails, captions and `youtube.md` are in git.

## The film

| Time | Section |
|---|---|
@@TABLE@@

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

* **Four interview inserts, not three** (about +13 s over the 25:55 I quoted).
* **The recap chapter ("The Woman We Will Always Remember") calls back five earlier photographs** in different crops (the one planned exception to "no picture twice"); all other stills and all footage windows appear once.
* **@@V9@@**

## Please check before publishing

1. **Rights.** The research document itself calls the videos *research leads, not licensed clips*; the library's notes rest on the project brief's fair-use position. Everything on screen belongs to its owner: the Television Academy Foundation (the 2006 interview; licensing requests go to Interviews@televisionacademy.com), PBS / WNET (*American Masters*), Entertainment Tonight / CBS Studios, Reel Urban News, ABC7 and Disney, the studio behind *The Jeffersons* and *227* (the show footage and opening titles), the Emmys broadcast, and ABFF. Two photographs carry credits: IMG_5696 (*227*, © Columbia Pictures Television / Everett Collection) and IMG_5664 (Getty Images / Frazer Harrison, 2025). Confirm clearance, or replace the clip, before this goes public. The owners are named in `youtube.md`.
2. **"227" in the cold-open recording.** The Intro recording says "Two Hundred Twenty-seven" once (about 0:29), while the script and the Full recording say "two-two-seven". It is kept as recorded; ask Cheryl to re-record that word.
3. **Facts I could not confirm.** *Confirmed from sources:* five Primetime Emmy nominations, eleven seasons (her own words), the 2026 memoir, Ophelia Kemp as her mother (her interview). *In the script but unconfirmed:* the birth name Margaret Teresa Bradley with parents Douglas Bradley and Ophelia Kemp, Wendell Phillips High School in 1949, and the link between *227* and a stage production tied to her daughter Angela Gibbs. The on-screen cards repeat only what Cheryl says.
4. **Which photograph is which.** Identified by content and captions, not by faces. Uncertain: IMG_5673 (family photograph), IMG_5681 (with an older woman, which show?), IMG_5662 (b/w portrait, date?), IMG_5695 (scene, which show?). Two tiny photographs (IMG_5663, IMG_5689) were not used.
5. **Footage quality.** The PBS interview (V2) is a low-resolution, dark archive file: it is used framed, brightened and denoised, and for the "it's never too late" insert. Clips of her *Jeffersons* scenes come from the ET features and the Reel Urban interview (they show the show's own clips inside those programmes). The chapter "Building Her Own Opportunities" (Marla's Memory Lane, her theatres) has no footage of the venues themselves; it is carried by interview footage.
6. **Captions are machine-transcribed.** Names, titles and numbers were corrected by rule (`tools/make_captions.py`) but proof-read the SRT against the script before uploading. One example to check: in the United Airlines insert the transcription hears "a bird in the hand is worth **20** in the bush".
7. **I could not listen to it.** What was verified: every word of both recordings was re-transcribed from the *finished MP4* (`tools/qa_final2.py`) and compared with the plan; loudness and peak were measured; frames from throughout (inserts, chapter and film cards, credits, joins) were reviewed as stills. Give it one full listen, especially the music under the quietest narration and the end of the closing chapter.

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
