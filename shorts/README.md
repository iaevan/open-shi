# HOPE Chat Live — YouTube Shorts

Four vertical (1080×1920, 30 fps) Shorts cut from *The Art of Celebration: Embracing Milestones, Joy and What's Next* (host Cheryl Pullins, guest Bianca B. King). Each Short is built from one of the editor's cuts in `cut clips sent by my editor/` and made with [HyperFrames](https://hyperframes.heygen.com).

| # | Short | Source cut | Length | Final file |
|---|-------|-----------|--------|------------|
| 1 | *She closed $1.6 billion & forgot to celebrate.* | `OCT26_CLIP1.mp4` | 87.2 s | `renders/HOPE-short1-celebrate-how-far-youve-come.mp4` |
| 2 | *Failure isn't final. Don't get stuck there.* | `OCT26_clip2.mp4` | 44.5 s | `renders/HOPE-short2-dont-get-stuck-in-failure.mp4` |
| 3 | *Every woman needs a Joy Menu.* | `OCT26_clip3.mp4` | 83.8 s | `renders/HOPE-short3-your-joy-menu.mp4` |
| 4 | *Building it all alone? You need your circle.* | `OCT26_clip4.mp4` | 40.9 s | `renders/HOPE-short4-your-circle.mp4` |

All are under 1:30, including a 3.3 s branded end card.

## What's in each Short

- **Stacked speaker layout.** Cheryl is on top and Bianca below, cropped from the StreamYard side-by-side. Short 1 opens on Cheryl's solo intro framing, with a **"Meet our guest" card** in Bianca's slot. Its stats count up as Cheryl says them (30 years, $1.6B, age 13). The card hands off to Bianca's live camera on "Welcome, Bianca B. King", with confetti.
- **Word-synced captions** sit at the seam between the two cameras, so they never cover a face. The word being spoken lights up in HOPE magenta. Key lines become rotated **hero captions** ("You made it.", "Everything is you.") with a punch-in on the speaker and, on the celebration moments, a confetti burst.
- **A hook headline** sits above the cameras for the whole Short, and the full hook is already on frame 0 so it works as the thumbnail. The **HOPE Chat Live logo** is in the corner of the top camera.
- **Animated cards** follow what is being said: the "never again" trap → *Failure → forward* steps, *My Joy Menu* (items appear as Bianca names them), a 10-year-goal road map, *Your job title:* → **ALL YOU** stamp, and *Find your circle*.
- **Branded end card:** logo, *The Art of Celebration*, "Watch the full conversation", BOLD. BRILLIANT. BEAUTIFUL., Real Conversations. Bolder Women.

Brand: HOPE magenta `#D80068` (sampled from the logo), ink `#120A0F`, blush `#FFD9EA` and a gold accent `#F6CB7B` for the celebration moments. Type is Montserrat (captions and headlines, close to the logo's geometric sans) and Playfair Display italic (the elegant accent line). Text and the important content sit inside the Shorts safe band (y 168–1330). Below that is only decoration that the YouTube UI can cover.

## Layout of this folder

```
shorts/
  short1..4/          one HyperFrames project per Short
    index.html        camera panels (media) + scene hosts + punch-ins
    compositions/     backdrop, hook, beats (cards/stickers/confetti), captions, endcard
    assets/           logo.png, bianca.png (short 1), gsap.min.js; clip*.mp4 are git-ignored
  transcripts/        word-level timings for each cut (Parakeet TDT 0.6B via sherpa-onnx)
  tools/
    build.py          generates every short*/index.html and compositions/*.html
    transcribe.py     word-level transcription
    prepare_media.sh  rebuilds the git-ignored assets/clip*.mp4 and gsap.min.js
    finish_audio.sh   loudness-normalises a render to -14 LUFS / -1.5 dBTP
  renders/            final MP4s
```

## Editing and re-rendering

```bash
shorts/tools/prepare_media.sh        # once per fresh checkout
python3 shorts/tools/build.py        # after changing copy, timings or design in build.py
cd shorts/short3
npx hyperframes preview              # edit visually in the browser / HyperFrames desktop app
npx hyperframes check
npx hyperframes render --video-bitrate 3600k -o ../renders/raw/short3.mp4
../tools/finish_audio.sh ../renders/raw/short3.mp4 ../renders/HOPE-short3-your-joy-menu.mp4
```

Caption wording is fixed in `transcripts/clipN.json`; hero lines, cards and the hook copy are set in each `shortN()` function in `tools/build.py`. Running `build.py` overwrites `index.html` and `compositions/`, so make edits in `build.py` rather than in the generated files. If you edit a project directly in HyperFrames, don't run `build.py` on that project afterwards.

## Suggested YouTube copy

Use the episode description, trimmed for Shorts. For example:

> When was the last time you celebrated how far you've come? 🎉 Host Cheryl Pullins & guest Bianca B. King on *The Art of Celebration*. Full conversation on HOPE Chat Live.
> #HOPEChatLive #TheArtOfCelebration #BoldBrilliantBeautiful #Shorts
