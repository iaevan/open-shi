# HOPE Chat Live · Season 4 · Episode 9 · The Art of Reinvention · Recap reel

Host Cheryl Pullins, guest Hyacinth Tucker ("the Laundry Fairy Godmother"). A **116.5-second, 9:16 (1080×1920) recap reel** built with [HyperFrames](https://hyperframes.heygen.com) in the HOPE editorial palette, same format as the S4E3 to S4E8 recaps: a branded title sting, seven chapters with colour floods, callouts, word-synced captions and a call to action.

**Final file:** `renders/S4E9-recap-the-art-of-reinvention.mp4` (not in git: videos live on Google Drive). YouTube copy (title options, your description, pinned comment, full-episode chapters, tags) is in [`youtube.md`](youtube.md).

## What's in it

See the table in [`youtube.md`](youtube.md): seven chapters (meet Hyacinth · the fairy godmother · not starting over · three categories · 100% of your bad days · your story, your edge · one step this week), cut from 10 segments of the 33:53 episode.

## No frozen guest, and Cheryl on screen

- Hyacinth's picture is clean in this recording: `tools/freeze_scan.py` finds 1.5% repeated frames and no stretch of a second or longer (host 3.5%, none either), so there was no need to avoid anything. The scan is still the first step of the pipeline.
- While Hyacinth is on the big frame, **Cheryl's live face rides on its bottom-right corner as a 250 px circle** (`recap/assets/andrea.mp4`, the file name is inherited from the earlier recaps; it is Cheryl's tile cropped above the name label and cut frame-for-frame with the montage by `tools/prepare_recap.py`; `tools/recap_lib.py` shows it on the guest's segments only). `BUB_D` there is the circle size, with a CHERYL name chip below it. When Cheryl is the speaker (introduction and sign-off) she is the big frame. The circle sits out the first ~1.5 s of each chapter while the title card is on screen (it would cut the title short) and pops in once the card has faded (`write_index` in `tools/recap_lib.py` subtracts the title-card windows from the circle's windows). Checked frame by frame: the circle never reaches Hyacinth's face.

## How it was made

- **Source:** the 33:53 StreamYard export (`.cache/episode.mp4`, 1280×720, 30 fps; not in git; downloaded from the Drive folder), transcribed with Parakeet TDT 0.6B (`transcripts/episode.json`). The transcript you send has the same clock as the video. It spells the host "Cheryl Poland": that is an ASR error, her name is **Cheryl Pullins**.
- **Layout of the source:** host alone full frame (0:00 – 2:31 and 32:34 – 33:54), two tiles side by side in between (host tile at (26, 191), guest tile at (653, 191), each 600×338).
- **Cuts:** `tools/segdefs.py` holds the 10 cut ranges. ASR word times drift up to ±0.5 s from the real audio, so in- and out-points were set on the loudness envelope (`python3 -I tools/segdefs.py strip T0 T1` prints it, 20 ms a character) and checked by transcribing the cut montage again. Two in-points were moved after that: a leaked "Bench." before "I wasn't starting over" and a clipped "And so" at the start of the three-categories segment.
- **Frame-snapped segments:** the montage is made with ffmpeg's concat filter, which pads each segment's audio to whole video frames. Fractional segment lengths therefore made the nominal segment offsets drift (up to about 0.17 s by the end) away from the real ones the captions use. `tools/prepare_recap.py` rounds every segment length to whole frames (`round(x * 30) / 30`), which removes the drift; a constant ~30 ms voice-chain latency stays.
- **One patched word list:** the ASR of the full montage dropped Cheryl's "Thank you so much for your service." in segment 1. `transcripts/montage.json` has those words from a re-transcription of a 4 s clip of the montage (10.5 – 14.5 s) merged in by hand. If you re-run `transcribe.py` on the montage, check that sentence's captions (and the "U.S." chip timing) after the rebuild.
- **Caption text fixes** (`TEXT_FIXES`, `FIX_NTH`, `DROP` in `tools/build_recap.py`): "walk" → "walked", "Wasn't" → "I wasn't", "separate" → "to separate" and one "to" → "could" with a stray "is" dropped. Names: Hyacinth Tucker, The Laundry Fairy Godmother, U.S. Army veteran.
- **Voice:** the same chain as the Shorts (`tools/prepare_recap.py`), each segment gain-matched to −19 LUFS; master −14 LUFS.
- **Music:** the 2-minute **ElevenLabs Music v2.5** instrumental made for the S4E6 recap (`s4e6/shorts/music/HOPE-recap-bg-elevenlabs_v2_5.mp3`), laid 18 LU under the conversation, ducked a few dB under speech and faded out over the call to action (`tools/recap_audio.py`).
- **Look:** upright type, colour-flood chapters, one large speaker frame, callouts under it (`tools/build_recap.py`). The title sting reads "The Art of / Reinvention".

## Rebuild and re-render

```bash
# once: .cache/episode.mp4 = the StreamYard export; transcribe it, scan it for frozen guest stretches, make the loudness envelope
PARAKEET_DIR=... python3 -I tools/transcribe.py .cache/episode.mp4 transcripts/episode.json
python3 -I tools/freeze_scan.py
python3 -I tools/make_env.py
python3 -I tools/segdefs.py                       # the cut points
python3 -I tools/prepare_recap.py                 # cut the montage and Cheryl's clip from tools/segdefs.py
PARAKEET_DIR=... python3 -I tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json   # caption timing, from the cut audio (see "One patched word list" above)
python3 -I tools/build_recap.py                   # project, music bed and sound effects
cd recap && npx hyperframes check
npx hyperframes render --video-bitrate 4000k -o ../renders/raw/recap.mp4
../tools/finish_audio.sh ../renders/raw/recap.mp4 ../renders/S4E9-recap-the-art-of-reinvention.mp4
```
