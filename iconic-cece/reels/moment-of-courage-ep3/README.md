# ICONIC Moment of Courage · Episode 3 (Marla Gibbs) · 30-second reel

A vertical reel for HOPE Magazine's social accounts, cut only from the finished *ICONIC: Her Story* Episode 3 film, to send viewers to the full episode on YouTube. Theme: **ICONIC Moment of Courage**. The post copy, the timings and what to check before posting are in [`social.md`](social.md).

**Final file:** `out/ICONIC-Moment-of-Courage_E03-Marla-Gibbs_reel.mp4`: 30.0 s, 1080×1920, 30 fps, H.264 + AAC, **−14.0 LUFS**, peak −1.6 dB, 4.4 MB. Videos are git-ignored; the MP4 is delivered from the session.

## The story (30 s)

Hook question on screen from frame 0 (it doubles as the cover): **"Is it ever too late to begin?"** → Cheryl's narration on the courage it takes to become a beginner later in life → "Marla took those chances." → **Marla's own answer** (PBS American Masters, 2015): "Are you still breathing? … It's too late when you stop breathing." → end card: *It's Never Too Late* · Full episode on YouTube.

## Design

Plum and gold from the ICONIC brand kit (`../../brand`), Playfair Display + Montserrat, the ICONIC | HER STORY logo, kicker "MOMENT OF COURAGE". Word-synced captions with the key words in gold italic (courage, beginner, chosen, chances, act, late, breathing). The episode's motion graphics are cropped to their pictures (their own text is replaced by the captions) and feathered into the background; the two interview shots sit in a gold-edged frame with a slow push-in. The interview carries its on-screen credit.

## How it was made

Built with the frame-by-frame toolkit of [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (its page contract and `core/render/` tools: `still.mjs`, `video.mjs`, `readcheck.mjs`, `mux.sh`):

| File | What it does |
|---|---|
| `timeline.json` | the four cuts (source times for sound and picture, length in frames), the crop for each kind of shot |
| `tools/prepare.py` | cuts the frames (`.cache/frames/<seg>/`) and the sound (`out/mix.wav`, 20–30 ms fades at the joins) from the episode MP4 |
| `tools/captions.py` | caption phrases from a speech-recognition run of the cut sound: `captions.json` for the page, `captions.srt` for upload |
| `index.html` | the page: `window.render(t)` draws each frame, `window.TEXTS(t)` lists the on-screen text for the reading-time check |

Cuts sit in pauses found on the loudness envelope (10 ms frames), not on recogniser word times. On the motion-graphics and b-roll shots the picture starts a little later than the sound (`pic_in`), to skip the episode's own dissolves; the PBS interview is in sync.

## Rebuild

```bash
# episode MP4 from Drive → .cache/ep3.mp4; lemo-opuscar cloned with `npm i` at $LIB; Parakeet model at $PARAKEET_DIR
python3 -I tools/prepare.py .cache/ep3.mp4
PARAKEET_DIR=… python3 -I ../../../spotify/tools/transcribe.py out/mix.wav .cache/mix_asr.json
python3 -I tools/captions.py .cache/mix_asr.json
cd $LIB
node core/render/readcheck.mjs <this folder> --size 1080x1920        # all on-screen text long enough to read
node core/render/video.mjs <this folder> --fps 30 --workers 4 --size 1080x1920 --out <this folder>/out/video.mp4
LEMO_COLOR=bt709 sh core/render/mux.sh <this folder>/out/video.mp4 <this folder>/out/mix.wav <this folder>/out/ICONIC-Moment-of-Courage_E03-Marla-Gibbs_reel.mp4 30 1
```

`mux.sh` needs ffmpeg 7 or newer (Ubuntu ships 6.1; `pip install imageio-ffmpeg` provides one). In a cloud container, set `PLAYWRIGHT_CHROME` to the pre-installed `chrome-headless-shell`.

## Checks done

- The finished MP4 was transcribed again: every word in order, nothing clipped or leaked at the joins.
- `readcheck`: all on-screen titles pass (the end card got 3.0 s, made by trimming two pauses).
- A contact sheet every 1.5 s of the final file was reviewed: captions, frame, credit and end card.
- Not listened to (no audio playback here).
