# HOPE Chat Live · Season 4 · Episode 8 · The Art of Giving · Recap reel

Host Andrea Harrison, guest Brigadier General (Ret.) Twanda Young. A **119.9-second, 9:16 (1080×1920) recap reel** built with [HyperFrames](https://hyperframes.heygen.com) in the HOPE editorial palette, same format as the S4E3 to S4E7 recaps: a branded title sting, seven chapters with colour floods, callouts, word-synced captions and a call to action.

**Final file:** `renders/S4E8-recap-the-art-of-giving.mp4` (not in git: videos live on Google Drive). YouTube copy (title, description, pinned comment, full-episode chapters, tags) is in [`youtube.md`](youtube.md).

## What's in it

See the table in [`youtube.md`](youtube.md): seven chapters (meet General Young · a cross, and a foundation · give yourself grace · be real · what's your name? · giving beyond money · hold the key), cut from 9 segments of the 65-minute episode.

## No frozen guest, and Andrea on screen

- General Young's picture freezes in stretches of the recording (about 10% of frames; it refreshes every second or two). `tools/freeze_scan.py` finds them; every segment with her on screen was picked outside them, and the cut montage was checked again.
- While she is on the big frame, **Andrea's live face rides on its bottom-right corner as a circle** (`recap/assets/andrea.mp4`, her tile cropped above the Zoom name label and cut frame-for-frame with the montage by `tools/prepare_recap.py`; `tools/recap_lib.py` shows it on the guest's segments only). When Andrea is the speaker (her introduction and sign-off) she is the big frame.

## How it was made

- **Source:** the 65:30 StreamYard export (`.cache/episode.mp4`, 1280×720, 3.1 Mb/s; not in git), transcribed with Parakeet TDT 0.6B (`transcripts/episode.json`). The transcript you send has the same clock as the video.
- **Cuts:** `tools/segdefs.py` holds the 9 cut ranges. In- and out-points sit in real pauses on the audio (`tools/cuts.py` finds them; `python3 -I tools/segdefs.py strip T0 T1` prints the envelope). The cut audio was transcribed again and compared with the caption text; one in-point was moved after that (a leaked "First,") and "Tawanda" is written **Twanda**.
- **Voice:** the same chain as the Shorts (`tools/prepare_recap.py`), each segment gain-matched to −19 LUFS; master −14 LUFS.
- **Music:** the 2-minute **ElevenLabs Music v2.5** instrumental made for the S4E6 recap (`s4e6/shorts/music/HOPE-recap-bg-elevenlabs-v2_5.mp3`), laid 18 LU under the conversation, ducked a few dB under speech and faded out over the call to action (`tools/recap_audio.py`).
- **Look:** upright type, colour-flood chapters, one large speaker frame, callouts under it (`tools/build_recap.py`).

## Rebuild and re-render

```bash
# once: .cache/episode.mp4 = the StreamYard export; transcribe it, scan it for frozen guest stretches, make the loudness envelope
PARAKEET_DIR=... python3 -I tools/transcribe.py .cache/episode.mp4 transcripts/episode.json
python3 -I tools/freeze_scan.py
python3 -I tools/make_env.py
python3 -I tools/segdefs.py                       # the cut points
python3 -I tools/prepare_recap.py                 # cut the montage and Andrea's clip from tools/segdefs.py
PARAKEET_DIR=... python3 -I tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json   # caption timing, from the cut audio
python3 -I tools/build_recap.py                   # project, music bed and sound effects
cd recap && npx hyperframes check
npx hyperframes render --video-bitrate 4000k -o ../renders/raw/recap.mp4
../tools/finish_audio.sh ../renders/raw/recap.mp4 ../renders/S4E8-recap-the-art-of-giving.mp4
```
