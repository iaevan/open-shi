# ICONIC: HER STORY · Episode Two · Viola Davis

**"The Power of Being Seen."** The second episode of HOPE Media Group's documentary series *ICONIC: Her Story* (Executive Producers Angelia Stone and Cheryl Pullins), built entirely in code (Python + OpenCV + ffmpeg) from the Drive folder *02 — Viola Davis* (Cheryl Pullins's two voiceover recordings and 36 photographs), the series intro and outro stings from folder *06 — Intro and Outro*, and, **since version 2**, the research library *Viola Davis: Media Library* (113 more stills of Viola, 15 videos): 76 distinct stills, 94 distinct film and interview clips, two interview inserts in Viola's own voice.
1920×1080, 30 fps, **21:42** (1301.5 s).

**Final file:** `renders/ICONIC-Her-Story-E02-Viola-Davis.mp4` (674 MB, H.264 ≈ 4.1 Mbps, AAC 256 kbps, **−14.0 LUFS**, LRA 3.5 LU, true peak −1.4 dBTP)
**Also here:** `episode2/captions/*.srt|vtt` (auto-generated, see below), `renders/ep2_thumbnail_A.jpg` (1280×720; B and C are alternates), `episode2/youtube.md` (title, description, chapters), `episode2/MEDIA_USED.md` (every still, clip and interview insert on screen, with its source), `episode2/storyboard.md` (every shot and overlay with its anchor word).

> Videos are git-ignored in this repo, so the MP4 is delivered from the session, not committed. The thumbnails, captions and `youtube.md` are also in the private Drive folder *ICONIC - Her Story · Episode 2 (Viola Davis) · Renders* (next to the brand kit). The Drive connector refuses uploads over 10 MB, so the 1080p master has to be moved to Drive by hand.

**Trailer:** a 30-second social sizzle (16:9, 9:16, 1:1; official theme music) and its YouTube thumbnails are documented in `trailer/README.md`.

## The film

| Time | Section |
|---|---|
| 0:00 | **Series intro sting** (the 16:9 file from the Drive *Intro and Outro* folder, unchanged; the vocal version of the theme) |
| 0:09 | **Cold open**: Cheryl's intro recording ("What does it mean to be seen?…"); *Antwone Fisher* and *Doubt* scenes |
| 2:39 | **A Dream Beyond Circumstance**: born August 11, 1965, in St. Matthews, South Carolina; Central Falls; *Finding Me*. **3:15, interview insert (13 s): Viola, "…you are invisible. Nobody sees you."** |
| 5:07 | **Discovering Her Gift**: Rhode Island College, Juilliard, August Wilson, two Tonys |
| 7:18 | **Becoming Unforgettable**: *Antwone Fisher*, *Doubt*, *The Help* (film scenes) |
| 10:05 | **A Woman Who Changed the Room**: *How to Get Away with Murder*, the 2015 Emmy, *Fences*, the 2017 Oscar, *The Woman King* |
| 13:00 | **Building Her Own Table**: JuVee Productions with Julius Tennon |
| 14:59 | **Finding Me**: the 2022 memoir, the 2023 Grammy, the EGOT |
| 17:28 | **The Woman Beyond the Awards** |
| 19:10 | **The Power of Being Seen**: closing words to "the woman watching". **20:07, interview insert (12 s): Viola on CBS Sunday Morning, "…the value in a human being is being seen for your ideas, your humor, your fears."** |
| 21:21 | **Credits**: Executive Producers Angelia Stone & Cheryl Pullins · Narrated by Cheryl Pullins · Presented by HOPE Media Group |
| 21:29 | **Series outro sting** (from the Drive folder) |

The two recordings are used exactly as Cheryl delivered them. **Her recording is the timing authority:** there is no extra opening or closing voiceover, and the chapter headings are spoken without numbers. Music plays only underneath the narration (and in the two stings).

## How it was made

* **Voice:** `Viola_Davis_Intro.mp3` (cold open, 2:29) and `Viola_Davis_Full.mp3` (the eight chapters, 18:12), cleaned with a high-pass, EQ, compressor and limiter and levelled to −20.5 dB active RMS. Nothing is synthesised and no ElevenLabs/Higgsfield credits were used.
* **Words drive the picture:** every recording was transcribed with speech recognition (`tools/asr_long.py`, Parakeet) to get a start time for every word. Every shot, chapter card, lower-third, quote and word-stack in `tools/story.py` is anchored to a phrase of the narration (`Words.find`), so cuts land on the spoken word instead of on fixed timestamps. `tools/plan2.py` resolves the anchors into `timeline_A/B.json`.
* **Picture:** `tools/render2.py` composites each frame: contain-over-blurred-plum or full-bleed photo, a slow Ken Burns move toward a hand-set face focus, dissolves, filmic grade, vignette and grain, plus HOPE-branded cards and overlays. Small archival photos are denoised before they are enlarged and their zoom is capped; any photo that would stay on screen longer than ~10 s is split at a pause and cut to a companion photo. The ICONIC | HER STORY logo sits quietly in the bottom-right corner of every photo shot. Rendered in four parallel parts.
* **Stings:** the intro and outro are the 16:9 MP4s from the Drive folder (byte-identical to `renders/stings/`), re-encoded once so that the four parts can be joined without re-encoding the episode. Order: intro sting → cold open → chapters → credits card → outro sting (set `ICONIC_ORDER=cold_open_first` when rebuilding to play the cold open before the intro instead). HOPE appears in both stings ("Presented by HOPE"), on the credits card and on the thumbnail.
* **Score:** the official series track *She Is Unapologetically Iconic*. The vocal version plays in the intro sting, the instrumental version underneath the narration (looped with 3 s equal-power crossfades, −17.5 dB under speech, −6 dB when free) and ends on the song's own ending (eased down 3 dB over the credits so the closing chord stays under 0 dBTP after AAC encoding); the outro sting carries its own instrumental. A few quiet synthesised whooshes, hits and chimes mark the chapter and award cards. Two-pass loudness normalisation to −14 LUFS.
* **Version 2 (this cut): new library, video, no repeats.** The first cut used only 30 of the 36 photographs, one of them 18 times. Version 2 adds the research library *Viola Davis: Media Library* (113 more stills with Viola, 15 videos; `tools/lib_prep.py` cuts and prepares it): **76 distinct stills and 94 distinct clips, and no still or clip appears twice** (`tools/audit_v2.py` checks it, `MEDIA_USED.md` lists them). Film scenes and trailers sit under the lines about those films; Viola's own interviews and speeches (Oprah, CBS, Women in the World, Barnard, the Emmys, the Oscars) carry the lines about her. Stills that do not show Viola (the *Antwone Fisher* and *Doubt* posters) are not used; stills with printed titles are cropped; the corner logo of the Goalcast compilation is painted out.
* **Two interview inserts in Viola's own voice** (`gap()` in `tools/story2.py`, `tools/plan3.py`): Cheryl's narration is cut inside a pause, Viola's picture and sound play for 13.5 s and 12.1 s (a complete sentence each; hard limit from the brief 20 s, wish under 15), then the narration resumes. Every word time after an insert is shifted by its length, so cues, overlays and captions stay on the right word. The music keeps playing underneath. Every other inserted clip is under 12 s (one silent b-roll shot is 11.9 s, all others under 10 s).
* **No generated imagery.** Every picture is a supplied photograph or a cut from a supplied video; all type, cards and graphics are drawn in code from the HOPE brand kit.

## Please check before publishing

1. **Photo and clip rights.** The Drive production notes call the original photographs **"research links only"**, and the new library's SOURCES.md says its images and videos are "under fair use" *as stated in the project brief*. Publicly accessible is not the same as cleared. Confirm or replace each one before this goes public (`MEDIA_USED.md` and `storyboard.md` list what is used where). The footage comes from studio trailers and scenes, broadcasts (FOX, the Academy), and interviews (Oprah's Book Club, CBS, Yahoo News via Goalcast, Women in the World, Barnard, Good Hang): the owners are named in the YouTube description.
2. **Which clip is which.** The library's file names and SOURCES.md say who is in each video (Viola Davis = yes for all but one that I did not use); I used cuts where she is on screen (checked frame by frame in contact sheets), and trimmed the CBS clips automatically where the interviewer's cutaways begin. Film clips sit under the film's own lines; clips of Viola in conversation are generic b-roll for the surrounding narration, never presented as a particular event.
3. **Facts and years added on screen.** Cheryl's narration does not say these, but the labels do: Tony **2001** (*King Hedley II*) and **2010** (*Fences*), Oscar **2017**, Grammy **2023**, Emmy **2015**, and the film/role labels. Also confirm the photo → film mapping, which is by inference from the file names and contents: 5385 = *Doubt*, 5380 = *The Help*, 5387/5388 = *The Woman King*, 5369 = *Fences* (stage).
4. **"The Power of Being SEEN" is spoken twice** at the very start of the cold open. It is kept exactly as recorded; ask Cheryl whether she wants the first take trimmed.
5. **Captions are machine-transcribed.** Names, titles and numbers were corrected by rule (`tools/make_captions.py`: Antwone Fisher, Hedley II, Tennon, Aibileen, Nanisca, Maxson, JuVee, Mrs. Miller, St. Matthews, 1965 …), but proof-read the SRT against the script before uploading.
6. **I could not listen to it.** What was verified: every word of both recordings was re-transcribed from the *finished MP4* (`tools/qa_final2.py`) and compared with the plan, so the narration sits where the timeline put it; loudness and peak were measured; frames from every shot were reviewed as stills, including the joins between the parts and the sting joins. Give it one full listen, especially the music under the quietest narration and the end of the closing chapter.

## Rebuild

```bash
# assets (Drive) under $ICONIC_WORK/ep2: audio/Viola_Davis_{Intro,Full}.mp3, ph/ (photos as RGB PNG, screenshot margins cropped),
#   asr_{intro,full}.json (python3 -I tools/asr_long.py <mp3> <json>, with PARAKEET_DIR), sting_drive/ICONIC_HerStory_{intro,outro}_16x9.mp4
# fonts under $ICONIC_WORK/fonts (Playfair Display, Montserrat; OFL)
python3 episode2/tools/lib_prep.py all                                  # new Drive library -> stills, clips, interview bites (needs the downloaded library under $ICONIC_WORK/lib2/raw)
episode2/tools/build_ep2.sh                                            # plan3 → mixes (mix3) → 4-way render → mux → join with the stings (one audio encode)
python3 episode2/tools/audit_v2.py                                     # no still or clip twice; writes MEDIA_USED.md
python3 episode2/tools/make_captions.py episode2/captions              # SRT + VTT + chapters.txt
python3 episode2/tools/make_thumb2.py A renders/ep2_thumbnail.jpg      # thumbnail (variants A, B, C)
PARAKEET_DIR=… python3 episode2/tools/qa_final2.py renders/ICONIC-Her-Story-E02-Viola-Davis.mp4
```

`tools/splice_render.py` re-renders a handful of frames of a rendered part and splices them in without re-encoding the rest (used for last-minute fixes). `tools/story2.py` holds the whole v2 edit (scenes, cards, tags, quotes, interview inserts, anchors) as data if you want to re-cut anything; `tools/story.py`, `plan2.py` and `mix2.py` are the photo-only first cut.
