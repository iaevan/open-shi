# HOPE Chat Live · Season 4 · Episode 4 · Recap reel

A **110.7-second, 9:16 (1080×1920) recap reel** of *The Art of Restoring Your Energy* (host Cheryl Pullins, guest Michelle McCoy of Treasured Wellness), built with [HyperFrames](https://hyperframes.heygen.com) in the HOPE magazine editorial palette. Same format as the S4E3 recap: a branded title sting, seven chapters with colour floods, callouts, word-synced captions and a call to action.

**Final file:** `renders/S4E4-recap-the-art-of-restoring-your-energy.mp4` (not in git: videos live on Google Drive). YouTube titles and descriptions for the **full episode** and for the **recap** are in [`youtube.md`](youtube.md).

## What's in it

| Time | Chapter | Moment (episode time) |
|---|---|---|
| 0:00 | **Title sting** | *The Recap · The Art of Restoring Your Energy · Season 4 · Episode 4* |
| 0:03 | **01 Meet Michelle** | Cheryl's introduction: "…board-certified holistic functional health coach and high-functioning fatigue strategist." (1:23 – 1:37) |
| 0:16 | **02 Her Psalm 23 moment** | The night at the stove, "God really got a hold of me… He made me lie down." (3:30 – 3:39, 3:59 – 4:09) |
| 0:34 | **03 More than functioning** | "A very big difference between functioning and flourishing", then "Pushing through is not leadership… depletion with a badge of honor." (12:31 – 12:35, 14:09 – 14:24) |
| 0:52 | **04 Common isn't normal** | "Just because something is common doesn't mean it's normal. Just because your labs look fine doesn't mean you are fine." (14:47 – 14:57) |
| 1:02 | **05 Start with one thing** | Track one thing, every day for seven days. (18:32 – 18:39, 19:27 – 19:31) |
| 1:14 | **06 Start at night** | "If you want a calm morning, start at night." and Psalm 4:8. (23:25 – 23:30, 28:58 – 29:06) |
| 1:26 | **07 Water first** | Cheryl's question about one manageable action, then "water before coffee." (30:59 – 31:08, 33:23 – 33:29, 33:47 – 33:51) |
| 1:43 | **Call to action** | *Watch the full conversation* · Watch the live replay · Streamed live on HOPE Chat Live · myhopemag.com |

The conversation's most personal passages (the details of her symptoms and of her daughter's illness) were left out on purpose; the recap keeps the ideas a viewer can act on.

## How it was made

- **Source:** the 36:50 Zoom-layout episode (1280×720) from the shared Drive folder; transcribed with Parakeet TDT 0.6B (sherpa-onnx), `transcripts/episode.json`.
- **Cuts:** `tools/segdefs.py` holds the 13 cut ranges. They were set by hand on the audio envelope, because the ASR word times abut and drift by up to ~0.5 s (a sentence's last word is stamped late). `python3 -I tools/segdefs.py strip T0 T1` prints the envelope around any time.
- **Voice:** the same chain as the Season 4 film: high-pass, gentle noise reduction with a soft expander, the Shorts' tone shaping, a gentle compressor and a ceiling; each segment is gain-matched (−19 LUFS) so host and guest sit at the same level.
- **Captions:** the text and timing come from a second transcription of the *cut* montage (`transcripts/montage.json`), so they stay in sync with what is actually audible.
- **Sound (made in code):** a warm instrumental bed in C major / A minor at ~84 bpm (Rhodes-style piano, sub bass, pad, kalimba motif, light swung drums) that ducks under the voice, plus soft tonal effects (page-air, felt thump, kalimba pluck, bell, riser). No noise grains, no scratch. Master loudness −14 LUFS.
- **Look:** upright type throughout (no italics), colour-flood chapters, one large speaker frame, callouts hanging under it, word-synced captions with key lines as bigger hero captions.

## Rebuild and re-render

```bash
# once: put the episode at s4e4/.cache/episode.mp4 (it is not in git) and transcribe it
python3 -I tools/transcribe.py .cache/episode.mp4 transcripts/episode.json      # needs PARAKEET_DIR
python3 -I tools/prepare_recap.py                                              # cut the montage from the CUTS in tools/segdefs.py
python3 -I tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json  # caption timing, from the cut audio
python3 -I tools/build_recap.py                                                # write the project, backing track and effects
cd recap
npx hyperframes check
npx hyperframes render --video-bitrate 4000k -o ../renders/raw/recap.mp4
../tools/finish_audio.sh ../renders/raw/recap.mp4 ../renders/S4E4-recap-the-art-of-restoring-your-energy.mp4
```

Edit the moments (`tools/segdefs.py`), chapter titles and colours, callouts and hero lines (`tools/build_recap.py`). The generated `recap/index.html` and `recap/compositions/` are overwritten on every build.
