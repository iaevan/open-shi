# ICONIC: HER STORY · Episode One · CeCe Winans

The pilot of HOPE Media Group's documentary series *ICONIC: Her Story* (created by Angelia Stone & Cheryl Pullins), rebuilt from the sample cut. 16:9, 1920×1080, 30 fps, **12:27**, built entirely in code (Python + ffmpeg) from the files in the Drive folder.

**Final file:** `renders/ICONIC-Her-Story-E01-CeCe-Winans.mp4` (12:27, 460 MB, H.264 ≈ 4.9 Mbps, AAC 256 kbps, **−14.0 LUFS**, true peak −1.5 dBTP)
**Also here:** `renders/*.srt` / `*.vtt` (195 captions), `renders/thumbnail.jpg` (1280×720), `script/youtube.md` (title, description, chapters), `script/script.md` (narration with sources), `script/storyboard.md` (every shot).

> Videos are git-ignored in this repo (they live on Google Drive), so the MP4 is delivered from the session, not committed.

## The film

| Time | Section |
|---|---|
| 0:00 | **Cold open**: "There are voices you recognize before you ever see the face…", NPR Tiny Desk (June 13, 2025) |
| 1:06 | **Title**: ICONIC: HER STORY · Episode One · CeCe Winans |
| 1:13 | **Chapter One**: Before the World Knew Her (Detroit, Pop & Mom Winans, the first solo at eight) |
| 3:04 | **Chapter Two**: Finding Her Voice (PTL, BeBe & CeCe, *Lord Lift Us Up* → *Alone in His Presence* → *Alabaster Box*) |
| 5:58 | **Chapter Three**: The Woman Behind the Music (marriage, family, Nashville Life Church) |
| 7:34 | **Chapter Four**: Life After Forty (2009 → her 18th Grammy, Feb 1, 2026) |
| 10:21 | **The HOPE Connection**: the 2006 cover slides left, the Fall 2026 cover arrives: *2006 → 2026, two journeys, twenty years* |
| 11:13 | **Closing**: "What is a legacy?" → *Her life. Her impact. Her story.* → title card → credits |

Four of CeCe's own interview lines are woven in as soundbites (about 48 s in all), each captioned.

## What was wrong with the sample, and what changed

| Sample (`Cece Winanss.mp4`, 14:00) | This cut |
|---|---|
| Script **stopped mid-thought at 13:52**: no 2006→2026 reveal, no closing line, no title card, no credits | Full structure from the brief: cold open, four chapters, HOPE Connection, closing line, title card, credits |
| No chapter structure; one long essay ("Historical profiles of the family describe…") | Written in HOPE's editorial voice (short lines, first-person "I" and "we"), four chapter cards |
| Cheap baked-in graphics: yellow "THEN IN 2025" label, parchment text strips, grey scrapbook frames, web-page screenshots, tiny photos floating on black | Brand typography (Playfair Display + Montserrat, HOPE plum/gold/cream), lower-thirds, milestone tags, a big-number card; photos fit over a blurred fill so nothing is a postage stamp on black |
| Album covers as small, soft web images | Sharp ~1200 px album art cut from the sample's own frames (*Alone in His Presence*, *Alabaster Box*, *Believe for It*); Mom & Pop Winans portrait; modern BeBe & CeCe photo |
| Stale stats on screen (17 Grammys, 33 Dove, 16 Stellar) | **18 Grammys** (verified on grammy.com); Dove/Stellar totals deliberately left out, because even Wikipedia disagrees with itself (36 vs 33, 28 vs 23) |
| Narration said "BB"; "Goodness of God" credited loosely | "BeBe" kept as is (ASR hears "bb"/"beebe"); "Goodness of God" described as her live recording, since it was written by Bethel Music's team |
| Cuts landed wherever | Every cut, tag and word-stack is **snapped to the spoken word** using speech-recognition timings; dissolves, grade, vignette and film grain throughout |
| Old edit's transition flashes baked into the footage | Each clip is cut from its own cut-free window (hard-cut and dissolve detection), so none of the old edit's flashes leak in |

## How it was made

* **Voice:** a custom Higgsfield voice, **"Angie's Voice (HOPE narrator)"** (`ac920a7d-69c0-457f-a3f8-1e062a8ce3e4`), cloned from `samples/Angie_s_Voice/Recording_1.mp3` and spoken through Higgsfield's ElevenLabs v4 engine (stability 0.5, similarity 0.8). 41 beats, 10:29 of speech. No ElevenLabs API key was used.
* **Score:** three original instrumental cues (ElevenLabs Music v2.5 through Higgsfield): *reflective piano & strings* → *warm acoustic* → *hopeful gospel-tinged build*; cue A returns for the credits. Ducked 17.5 dB under narration, 21.5 dB under CeCe's own words.
* **Picture:** the 20 supplied images, plus 86 clips cut from the sample's footage, each fitted to 1080p.
* **Sound design:** synthesized risers/hits for the title, chapters and the cover reveal.
* **Words:** `tools/script_data.py` is the single source of the narration. Every year/abbreviation has a written and a spoken form, so captions say "2025" while the voice says "twenty twenty-five".

## Please check before publishing

1. **I could not listen to it.** What I could verify: all 41 narration beats were transcribed and diffed against the script (no dropped or substituted words); the *finished MP4's* audio was transcribed again (`tools/qa_final.py`): all 45 segments (41 beats + 4 soundbites) sit at their timeline positions and match their text (the four soundbites at 1.00, so none is clipped); the mix measures −14.0 LUFS, LRA 3.2 LU; a frame from every shot was reviewed as stills, and the joins between the four parallel render parts were checked. Nobody has *listened* yet, so please give it one full listen, especially "BeBe" and the four soundbite cuts.
2. **No "Narrated by" credit on screen.** The brief names Cheryl Pullins as narrator, but this voice is an AI clone of the supplied recording. When Cheryl records the real narration, drop her takes in as `narration/beats/bNN.mp3` (same 41 lines, see `script/script.md`), re-run `tools/qa_narration.py` and `tools/build_all.sh`, and add her credit line to `render.py`'s credits card.
3. **Rights.** The footage, photographs and the four interview soundbites came from the sample cut and are third-party (NPR Tiny Desk, TBN, BET, awards-show and TV clips, press photos). The brief calls for approved or licensed material, so confirm each source before this goes public. `script/storyboard.md` lists every shot's scene number so any clip can be swapped.
4. **Facts to confirm:** *18 Grammys* (grammy.com artist page); *first solo at eight*, *"more than a million copies"* of *Alone in His Presence*, and *"among the first African American artists to get significant airplay on contemporary Christian radio"* (all from Wikipedia); *founding pastors of Nashville Life Church in 2012*; *"their son serves as lead pastor"* (from the church's own leadership page, shown in the sample); *"when this magazine was just beginning"* in 2006 (from the brief). Sources for every claim are in `script/script.md`.
5. **Photo identity.** The black-and-white four-brother photo and the family-with-Grammy photo came from a collage in the sample; I used them for the "older brothers" and "family" lines without naming people on screen. Confirm they show who the line implies.
6. **Proposed signature closing line:** *"Her life. Her impact. Her story."* (from the brief's own wording). Change it in `script_data.py` if you want a different series sign-off.

## Rebuild

```bash
# assets (Drive) under $ICONIC_WORK/assets, fonts under $ICONIC_WORK/fonts (Playfair Display, Montserrat; OFL)
python3 tools/qa_narration.py <beats_dir> <qa.json>   # transcribe the narration, diff against the script, get word timings
tools/build_all.sh                                    # plan → clean windows → clips → mix → captions → 4-way render → mux
python3 tools/make_docs.py && python3 tools/make_thumb.py renders/thumbnail.jpg
```

`tools/plan.py` holds the whole storyboard as data (shot list, tags, soundbites, music and sound-design cues) if you want to re-cut anything. `narration/manifest.json` lists the Higgsfield job behind each beat; `music/` holds the three cues.

## Higgsfield credits used

Custom voice + 41 narration beats ≈ 88.7 credits; three score cues ≈ 143.2; **231.9 in total** (41.6 left on the account). The music cost more than a 180-second preflight suggested, because only one length was preflighted before generating all three.
