# HOPE Chat Live · Season 4 · Episode 7 · The Art of Simplicity

Two deliverables from the StreamYard export: the **recap reel** (below) and **eight Shorts** ([`shorts/README.md`](shorts/README.md), copy in [`shorts/youtube.md`](shorts/youtube.md)).

## Recap reel

Host Andrea Harrison, guest Dr. Kudzai Dombo (board certified OBGYN and menopause specialist). A **114.8-second, 9:16 (1080×1920) recap reel** built with [HyperFrames](https://hyperframes.heygen.com) in the HOPE editorial palette, same format as the S4E3 to S4E6 recaps: a branded title sting, seven chapters with colour floods, callouts, word-synced captions and a call to action.

**Final file:** `renders/S4E7-recap-the-art-of-simplicity.mp4` (not in git: videos live on Google Drive). YouTube copy (title, description, pinned comment, full-episode chapters, tags) is in [`youtube.md`](youtube.md).

## What's in it

See the table in [`youtube.md`](youtube.md): seven chapters (meet Dr. Kudzai · your body isn't failing you · what the data shows · go in prepared · at least 100 symptoms · name it out loud · a beautiful journey), cut from 13 segments of the 62-minute episode.

## No frozen guest

The recording freezes Dr. Kudzai's picture for short stretches (about 9% of frames; it refreshes every second or two). `tools/freeze_scan.py` finds them; every segment with her on screen was picked outside them, and the cut montage was checked again. The treatment questions, bleeding and anemia numbers, live-chat comments and Andrea's personal story were left out on purpose (see `youtube.md`).

## How it was made

- **Source:** the 62:17 StreamYard export (`.cache/episode.mp4`, 1280×720, 3.0 Mb/s; not in git), transcribed with Parakeet TDT 0.6B (`transcripts/episode.json`). The transcript you send has the same clock as the video.
- **Cuts:** `tools/segdefs.py` holds the 13 cut ranges. In- and out-points sit in real pauses on the audio (`tools/cuts.py` finds them; `python3 -I tools/segdefs.py strip T0 T1` prints the envelope). The cut audio was transcribed again and compared with the caption text; one ASR stutter ("board a board") is dropped from the captions and "Kudze" is written **Kudzai**.
- **Voice:** the same chain as the Shorts (`tools/prepare_recap.py`), each segment gain-matched to −19 LUFS; master −14 LUFS.
- **Music:** the 2-minute **ElevenLabs Music v2.5** instrumental made for the S4E6 recap (`s4e6/shorts/music/HOPE-recap-bg-elevenlabs-v2_5.mp3`), laid 18 LU under the conversation, ducked a few dB under speech and faded out over the call to action (`tools/recap_audio.py`).
- **Look:** upright type, colour-flood chapters, one large speaker frame, callouts under it (`tools/build_recap.py`).
- **Andrea's face:** while Dr. Kudzai is on the big frame, Andrea's live face rides on its bottom-right corner as a circle with an ANDREA tag (`recap/assets/andrea.mp4`, her tile cropped above the Zoom name label and cut frame-for-frame with the montage by `tools/prepare_recap.py`; `tools/recap_lib.py` shows it only on the guest's segments). When Andrea is the speaker (her introduction, the line at 1:03 and her sign-off) she is the big frame, so the circle is hidden.

## Rebuild and re-render

```bash
# once: .cache/episode.mp4 = the StreamYard export; transcribe it, scan it for frozen guest stretches, make the loudness envelope
PARAKEET_DIR=... python3 -I tools/transcribe.py .cache/episode.mp4 transcripts/episode.json
python3 -I tools/freeze_scan.py
python3 -I tools/make_env.py
python3 -I tools/segdefs.py                       # the cut points
python3 -I tools/prepare_recap.py                 # cut the montage from tools/segdefs.py
PARAKEET_DIR=... python3 -I tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json   # caption timing, from the cut audio
python3 -I tools/build_recap.py                   # project, music bed and sound effects
cd recap && npx hyperframes check
npx hyperframes render --video-bitrate 4000k -o ../renders/raw/recap.mp4
../tools/finish_audio.sh ../renders/raw/recap.mp4 ../renders/S4E7-recap-the-art-of-simplicity.mp4
```
