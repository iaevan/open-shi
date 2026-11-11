# HOPE Chat Live · Season 4 · Episode 5 · Recap reel

A **106.2-second, 9:16 (1080×1920) recap reel** of *The Art of Gathering* (host Andrea Harrison, guest Erica McLain of Living Lux Lab), built with [HyperFrames](https://hyperframes.heygen.com) in the HOPE magazine editorial palette. Same format as the S4E3 and S4E4 recaps: a branded title sting, seven chapters with colour floods, callouts, word-synced captions and a call to action.

**Final file:** `renders/S4E5-recap-the-art-of-gathering.mp4` (not in git: videos live on Google Drive). YouTube copy for the **recap** (and the full episode's chapters, retimed to the video) is in [`youtube.md`](youtube.md).

## What's in it

| Time | Chapter | Moment (episode time) |
|---|---|---|
| 0:00 | **Title sting** | *The Recap · The Art of Gathering · Season 4 · Episode 5* |
| 0:03 | **01 Meet Erica** | Andrea's introduction: "Joining me is my guest, Erica McLain. She is a former Olympian, Stanford and Berkeley trained, and also a former Facebook and Google product leader." (0:28 – 0:41) |
| 0:17 | **02 Design is biology** | "That's why I say design is not decor, it's biology. Every sensory thing you are experiencing … is affecting you chemically. It measurably is." (35:29 – 35:45) |
| 0:33 | **03 Your taste stays** | "Nothing about the design itself or your taste, your style needs to change at all." (10:56 – 11:06) |
| 0:44 | **04 More than five senses** | "In grade school they taught you we have five senses … Really, we have eight primary ones." (33:10 – 33:21) |
| 0:55 | **05 Conversation zones** | "What I like to just call conversation zones … a pair of chairs … a table of maybe four chairs", and the tablecloth that dampens noise. (41:39 – 41:51, 42:07 – 42:11) |
| 1:12 | **06 Okay to step away** | "…or even go back out in your car and just sit for a moment, and that's okay." Then Andrea: "If you feel that way, step away." (43:50 – 43:58, 46:52 – 46:58) |
| 1:25 | **07 Honor yourself** | "What I want everyone to feel comfortable and safe doing is honoring yourself … there's literally a science behind how you're feeling … there's nothing wrong with you. So honor yourself." (48:50 – 48:56, 49:12 – 49:17, 49:27 – 49:30) |
| 1:39 | **Call to action** | *Watch the full conversation* · Watch the live replay · Streamed live on HOPE Chat Live · myhopemag.com |

The recap keeps the ideas a viewer can use at their own table. Erica's personal passages (her neurodivergence, her social anxiety, her wedding) were left out on purpose, and so were the product plugs and the documentary and assessment she is building.

## How it was made

- **Source:** the 53:29 Zoom-layout episode (1280×720) from the shared Drive folder; transcribed with Parakeet TDT 0.6B (sherpa-onnx), `transcripts/episode.json`. The pasted transcript is timed to the MP3 (bumper in, dead air out), so it does not line up with the video; every time here is from the video's own audio.
- **Cuts:** `tools/segdefs.py` holds the 11 cut ranges. They were set by hand on the audio envelope, because the ASR word times abut and drift by up to ~0.5 s (a sentence's last word is stamped late). `python3 -I tools/segdefs.py strip T0 T1` prints the envelope around any time; a few in-points were also checked by transcribing the cut ("what I like to just call conversation zones" came in with a stray "create" until the in-point moved 0.1 s).
- **Voice:** the same chain as the Season 4 film and the S4E4 recap: high-pass, gentle noise reduction with a soft expander, the Shorts' tone shaping, a gentle compressor and a ceiling; each segment is gain-matched (−19 LUFS) so host and guest sit at the same level (Erica's tile is quieter than Andrea's, so her clips get +8 to +12 dB, and the soft last line +18 dB).
- **Captions:** the text and timing come from a second transcription of the *cut* montage (`transcripts/montage.json`), so they stay in sync with what is audible. Fixes in `tools/build_recap.py`: "McClain" is written **McLain**; a filler ("in *like* grade school") and a breath the ASR heard as "right?" are dropped; the "Because" the ASR missed is put back.
- **Sound (made in code):** a warm instrumental bed in C major / A minor at ~84 bpm (Rhodes-style piano, sub bass, pad, kalimba motif, light swung drums) that ducks under the voice, plus soft tonal effects (page-air, felt thump, kalimba pluck, bell, riser). Master loudness −14 LUFS.
- **Look:** upright type throughout (no italics), colour-flood chapters, one large speaker frame, callouts hanging under it, word-synced captions with key lines as bigger hero captions.

## Rebuild and re-render

```bash
# once: put the episode at s4e5/.cache/episode.mp4 (it is not in git) and transcribe it
python3 -I tools/transcribe.py .cache/episode.mp4 transcripts/episode.json      # needs PARAKEET_DIR
python3 -I tools/prepare_recap.py                                              # cut the montage from the CUTS in tools/segdefs.py
python3 -I tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json  # caption timing, from the cut audio
python3 -I tools/build_recap.py                                                # write the project, backing track and effects
cd recap
npx hyperframes check
npx hyperframes render --video-bitrate 4000k -o ../renders/raw/recap.mp4
../tools/finish_audio.sh ../renders/raw/recap.mp4 ../renders/S4E5-recap-the-art-of-gathering.mp4
```

Edit the moments (`tools/segdefs.py`), chapter titles and colours, callouts and hero lines (`tools/build_recap.py`). The generated `recap/index.html` and `recap/compositions/` are overwritten on every build.
