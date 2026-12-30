# HOPE Chat Live · Season 4 · Episode 6 · The Art of Owning Your Brilliance

Host Cheryl Pullins, guest Felicia Davis (House of Vocal Empowerment). Two deliverables, both built from the StreamYard export (`.cache/episode.mp4`, 1280×720, 3.0 Mb/s; not in git, videos live on Google Drive):

- **Six Shorts** (old "Spotlight" layout): [`shorts/README.md`](shorts/README.md), copy in [`shorts/youtube.md`](shorts/youtube.md).
- **Recap reel** (9:16, 1:50): below, copy in [`youtube.md`](youtube.md).

## Felicia's frozen picture

In stretches of the recording her picture is a still while she talks (it refreshes about every 2 s; the live episode has the connection drops Cheryl mentions). The Shorts cut to Cheryl's live shot in those stretches; **the recap uses none of them**. See [`freeze-report.md`](freeze-report.md); `tools/freeze_scan.py` finds the stretches in any source file.

## Recap reel

**Final file:** `renders/S4E6-recap-the-art-of-owning-your-brilliance.mp4` (110 s, 1080×1920). Same format as the S4E3 to S4E5 recaps: branded title sting, seven chapters with colour floods, callouts, word-synced captions, call to action.

| Time | Chapter | Moment (episode time) |
|---|---|---|
| 0:00 | Title sting | *The Recap · The Art of Owning Your Brilliance · Season 4 · Episode 6* |
| 0:03 | 01 Meet Felicia | Cheryl introduces her (1:20 – 1:36), host alone |
| 0:19 | 02 One more year | "just get one more year … two stress-induced strokes", "learn how to walk, talk, write" (4:14 – 4:30, 5:06 – 5:12) |
| 0:40 | 03 Who is that? | "I would hear the words come out of my mouth and I would say, who is that?" (5:52 – 5:58) |
| 0:46 | 04 Every seat has a leader | (8:45 – 8:59) |
| 1:00 | 05 Enforce your boundaries | "are you enforcing those boundaries?" (12:02 – 12:18) |
| 1:11 | 06 Regulate, communicate, lead | the three pillars of Voice Sovereignty (14:33 – 14:44) |
| 1:23 | 07 Stop putting it on pause | "iterate your way to success", "stop putting it on pause", Cheryl: "Just one thing." (27:32 – 27:45, 28:13 – 28:16, 30:42 – 30:47) |
| 1:43 | Call to action | *Watch the full conversation* · myhopemag.com |

- **Moments:** chosen from the transcript, then checked against the freeze scan: in every segment where Felicia is on screen her picture is live (the 100 s montage has no still stretch of 0.25 s or more). Cut points are set on the audio's pauses (`tools/segdefs.py strip T0 T1` prints the envelope), and the cut audio was transcribed again to catch clipped or leaked words (two in-points were moved after that).
- **Voice:** the same chain as the Shorts (`tools/prepare_recap.py`), each segment gain-matched to −19 LUFS; master −14 LUFS.
- **Music:** a 2-minute **ElevenLabs Music v2.5** instrumental (`shorts/music/HOPE-recap-bg-elevenlabs-v2_5.mp3`), generated with the same prompt as the Shorts' bed but longer. `tools/recap_audio.py` lays it 18 LU under the conversation, ducks it a few dB under speech and fades it out over the call to action. The old coded bed is still there as `write_music_coded`.
- **Look:** HyperFrames, upright type, colour-flood chapters, callouts hanging under the frame (`tools/build_recap.py`).

## Rebuild and re-render

```bash
# once: .cache/episode.mp4 = the StreamYard export; transcribe it and scan it for frozen guest stretches
PARAKEET_DIR=... python3 -I tools/transcribe.py .cache/episode.mp4 transcripts/episode.json
python3 -I tools/freeze_scan.py
python3 -I tools/segdefs.py                       # the cut points (set by hand on the audio)
python3 -I tools/prepare_recap.py                 # cut the montage from tools/segdefs.py
PARAKEET_DIR=... python3 -I tools/transcribe.py recap/assets/montage.mp4 transcripts/montage.json   # caption timing, from the cut audio
python3 -I tools/build_recap.py                   # project, music bed and sound effects
cd recap && npx hyperframes check
npx hyperframes render --video-bitrate 4000k -o ../renders/raw/recap.mp4
../tools/finish_audio.sh ../renders/raw/recap.mp4 ../renders/S4E6-recap-the-art-of-owning-your-brilliance.mp4
```
