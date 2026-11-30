# ICONIC: HER STORY · Episode Four · B. Smith (the holiday episode)

16:9, 1920×1080, 30 fps, **12:27**, built entirely in code (Python + OpenCV + ffmpeg for the picture and mix, Remotion for the motion graphics) from the files in the Drive folder "Episode 04 — B. Smith". No generated imagery, no generated sound effects.

**Final file:** `renders/ICONIC-Her-Story-E04-B-Smith.mp4` (git-ignored like every MP4; delivered from the session). **Thumbnail (made first):** `renders/ep4_thumbnail.jpg` (+ `.png`, `_16bit.png`). **Captions:** `captions/*.srt|vtt` (machine-transcribed, corrected by rule: proof-read). **YouTube text with the full credit list:** `youtube.md`.

## What the brief asked for, and what is in the film

| Ask | In the film |
|---|---|
| Holiday (Christmas) themed | A string of lights trims every picture, snow falls on every plate and scene, the chapter cards and explainers carry the same dressing as the thumbnail, and the picture is the real holiday footage from *B. Smith's Christmas Style* and *Thanksgiving Style* (2004) |
| Real sound effects from Higgsfield, not generated | 15 catalogue sounds (Epidemic Sound via Higgsfield `search_sound_effects` / `download_sound_effect`), see below; 98 cues, all quiet |
| No repeating images or video | Every photograph is used once (34 of 34 distinct) and every footage window once (60 windows from 13 videos; `plan4.py` asserts it). The three waveform portraits are three different video frames |
| Motion graphics like the previous video, with subtle SFX | 24 Remotion scenes: 6 chapter cards, a map of western Pennsylvania, the 1986 restaurants map, "roles", "doorways", the three gathering questions, "small acts", "the whole woman", the 1976 cover, the three books, the 2001 home collection, *Before I Forget*, the closing lines, the credit card and the credit roll; layout-audited (0 overlaps / clipping) |
| Premium waveform **reactive to the podcast audio** | `Waveform` scenes (see below) |
| Photo / media credits at the end (your mock-up) | `CreditsCard` follows the layout of your screenshot; `CreditsRoll` lists every photographer, agency, magazine, broadcaster and clip actually on screen (from `SOURCES.md`) |

### The waveform
Used for the radio audio (three B. Smith excerpts from NPR *Weekend Edition Sunday*, 25 Oct 2009) and for the host's voice on the title card. It is driven frame by frame by the audio itself (`tools/viz.py`; nothing synthesised): a 64-band spectrum (FFT at every video frame, attack/release smoothed) drives a mirrored radial ring around her portrait; a 60 Hz peak envelope draws the scrolling waveform of the words under a fixed playhead (played = gold, still to come = cream); the pulse rings fire on the real onsets; sparkle particles follow the level; her words appear one by one on the transcript's timing. The two excerpts on either side of "She described recipes as a starting point…" are the 2009 conversation the narration describes.

### Structure
| Time | Part |
|---|---|
| 0:00 | Series intro sting (as delivered) |
| 0:08 | Cold open: the host's recording ("Intro B Smith.mp3", 1:49) over the Christmas special, the Western Pennsylvania map, the title card with the host's voice on the waveform, the roles |
| 1:58 | Before the Guests Arrive |
| 3:24 | A Woman With a Vision (the 1976 *Mademoiselle* cover) |
| 4:46 | Creating Her Own Table (Manhattan 1986, Washington, D.C., Sag Harbor) |
| 6:18 | At Home With B. (television, books, the 2001 home collection, the doorways) |
| 7:49 | The Art of Gathering (the NPR excerpts, the three questions, small acts of care) |
| 9:52 | Remembering the Whole Woman (*Before I Forget*, her own words from CBS News, 2014, the closing lines) |
| 11:35 | Photo and media credits (card, then roll), then the outro sting |

## Sound
* **Voices:** both recordings with the same cleaning chain and level as the other episodes; B. Smith's own words (NPR, CBS) levelled to the narration; the narration is cut only inside its pauses to let her speak.
* **Music:** the official instrumental under everything, ducked 11.5 dB under every voice; the song's own ending under the credit card.
* **Real sound effects** (`$ICONIC_WORK/ep4/sfx`, from the Higgsfield / Epidemic Sound catalogue): soft whooshes (scene and chapter starts), festive and tiny sleigh-bell rings (chapter cards, closing lines), shimmer / twinkle (questions, cover, credits), page turns (books, a third of photo cuts), shutter (magazine covers), UI pops (each word of an explainer, each map pin), a low boom (chapter cards), plus two beds at −37/−41 dBFS: a fireplace under *The Art of Gathering* and a dining room under *Creating Her Own Table*. Peak levels sit 26–35 dB below full scale; the final mix is −14.0 LUFS, true peak −1.5 dBTP.

## Please check before publishing
1. **I could not listen to it.** I verified: the mix levels; every Remotion scene by layout audit and by eye; frames at every join; the word times behind every cue come from the transcripts. Please listen once, especially the four gaps where B. Smith speaks, and the sound-effect levels.
2. **"Podcast audio":** I read this as B. Smith's radio audio (NPR) plus the host's voice, and made the waveform for those. If you meant the whole narration should carry a waveform, say so; the scene supports it.
3. **Credit screen wording:** your mock-up says "Archival Imagery: Licensed Sources" and "Additional Footage: Pexels & Pixabay". The film uses no stock footage and nothing has been licensed yet (the research notes say so), so the card says "Photography: Individual credited photographers / Archival Footage: Broadcast and publisher archives / Archival Imagery: Magazines, photo agencies & publishers". Edit the text in `mograph/src/Root.tsx` (`CreditsCard`) or `plan4.py:credits()` once the licences are in.
4. **Rights:** public availability is not reuse permission (the research notes). Every clip and photo belongs to its broadcaster, publisher, photographer or agency; credits on the roll come from `SOURCES.md`. Unconfirmed photo credits are listed as "HOPE Media Group photo archive".
5. **Facts flagged in `SOURCES.md`:** the narration says B. Smith was "one of the first" Black women on the *Mademoiselle* cover (July 1976); the sources disagree on first vs second. The title "A Place at the Table" comes from the guide's working title ("A Life of Style, A Place at the Table").
6. **Sensitive material:** the Alzheimer's chapter uses her own hopeful words from the 2014 CBS interview and a 2015 interview still; the photographs of her in later years at home were not used.
7. **Spoken chapter titles:** the recording speaks each chapter title ("a woman with a vision", "Creating her own table", …); the cards appear as they are spoken.

## Rebuild
```bash
# sources: gdown the Drive folders (see tools/ in git history) into $ICONIC_WORK/ep4/{audio,src}; sfx into $ICONIC_WORK/ep4/sfx
python3 tools/asr_long.py <audio> <out.json>      # Parakeet transcripts (intro, narration, NPR, interviews)
tools/build4.sh                                   # plan -> cut -> scenes -> mix -> 4-way render -> join + mux
python3 tools/make_captions4.py captions          # SRT + VTT + chapters.txt
python3 tools/make_youtube4.py                    # youtube.md with the credit list
python3 tools/make_thumb4.py renders/ep4_thumbnail.jpg
```
`tools/story4.py` is the whole edit as data (every shot, scene, cue phrase and excerpt); `tools/plan4.py` turns it into `timeline.json`.
