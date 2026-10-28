# HOPE Chat Live · Season 4, Episode 3 · Recap reel

A **89.7-second, 9:16 (1080×1920) recap reel** of *The Art of Mentorship* (host Andrea Harrison, guest Shawn Cunningham), built with [HyperFrames](https://hyperframes.heygen.com) in the HOPE magazine editorial palette. It is a different format from the single-moment Shorts: a branded title sting, the guest's introduction, five key moments each with its own colour-flood chapter, and a call to action.

**Final file:** `renders/S4E3-recap-the-art-of-mentorship.mp4` (89.7 s, 43 MB, -14 LUFS)

## What's in it

| Time | Section | Moment (episode time) |
|---|---|---|
| 0:00 | **Title sting** — *The Recap · The Art of Mentorship · Season 4 · Episode 3* (already on screen on frame 0, so it works as the thumbnail) | |
| 0:03 | **01 Meet Shawn** — the host introduces the guest: "…Shawn Cunningham. She is a storyteller, a leader, a bridge builder, and a woman who understands the power of using her voice to make room for others." Her three roles pop in as Andrea says them. | 0:41 – 0:58 |
| 0:19 | **02 You're in my seat** — the White House intern who sat in Wolf Blitzer's seat: "It was Wolf Blitzer… You're going to make it." | 8:30 – 8:43, 9:27 – 9:35 |
| 0:39 | **03 You have worth** — "You have worth, you have value. You are amazing and worthy to be here because you're already divinely made." | 17:39 – 17:47 |
| 0:47 | **04 Drive the bus** — Andrea's own mentor story: "I can mentor you, but you've got to drive the bus… He believed in me before I believed in myself." | 23:24 – 23:37, 24:22 – 24:25 |
| 1:03 | **05 Humble yourself** — learning digital skills from a 20-year-old: "Can someone teach me and be willing to do that?" | 31:36 – 31:42, 33:37 – 33:42 |
| 1:15 | **06 Show up for each other** — "We need to show up for each other, celebrate each other." | 56:15 – 56:23 |
| 1:22 | **Call to action** — *Watch the full conversation* · Watch the live replay · Streamed live Tue, Oct 27 · 12:30 PM ET · myhopemag.com | |

(Episode times are on the stitched 12-chunk timeline in `chunks/`.) The personal and difficult parts of the conversation were left out on purpose.

- **Look:** each chapter floods the screen with a different colour from the brand guide (magenta, blue, orange, teal, rose, slate), a big chapter-title slam, a progress strip, the speaker in one large rounded frame, callouts (chips, stickers, quote cards) hanging under the frame, and word-synced captions with key lines as bigger italic hero captions. Plum floor, HOPE Chat Live logo on cream, Playfair Display and Montserrat as stand-ins for the guide's fonts.
- **Sound (made by Claude, in code):** a dry, simple groove under the whole reel that ducks under speech, plus subtle effects on the graphics (chapter whooshes, a soft thud on each title and hero line, pops as chips land, a paper crinkle on the confetti, a swell into the call to action). Same dry, voice-friendly approach as the S4E1 Shorts. The voice gets the same light tone/level clean-up and every segment is gain-matched so host and guest sit at the same level. Verified by measurement only, so give it a listen.
- **Who is speaking:** checked by voice and by reading the transcript. That caught that the "drive the bus" story is **Andrea's own**, so that chapter shows her, not the guest.

## Captions: worth a quick look

Captions come from automatic transcription, proofread line by line. The transcript hears "Shawn" as "Sean"; every instance is corrected to **Shawn**. The audio is untouched.

## Folder layout

```
s4e3/
  chunks/                 the 12 source chunks (as uploaded)
  transcripts/            word-level timings per chunk (Parakeet TDT 0.6B)
  recap/                  the HyperFrames project (index.html, compositions/, assets/; montage.mp4 is rebuilt, git-ignored)
  renders/                the final MP4 (renders/raw/ is git-ignored)
  tools/
    build_recap.py        the moment list, chapters, callouts, hero lines, sound events, build driver
    recap_lib.py          scene generators (backdrop, chapters, captions, callouts, sting, call to action)
    prepare_recap.py      cuts the montage clip from the stitched episode (+ voice clean-up, level matching)
    verify_speakers.py    voice check on who is speaking in each segment
    synth_audio.py        dry, ducked music bed and sound-effect synthesis
    transcribe.py  sentences.py  finish_audio.sh
  project_template/       static files copied into the project
```

## Rebuild and re-render

```bash
# once: stitch the chunks (stream copy) into s4e3/.cache/episode.mp4
python3 -I s4e3/tools/prepare_recap.py     # cut the montage
python3 -I s4e3/tools/build_recap.py       # write the project, music and sfx
cd s4e3/recap
npx hyperframes preview                    # edit visually
npx hyperframes check
npx hyperframes render --video-bitrate 4000k -o ../renders/raw/recap.mp4
../tools/finish_audio.sh ../renders/raw/recap.mp4 ../renders/S4E3-recap-the-art-of-mentorship.mp4
```

Edit the moments (`SEGMENTS`), chapter titles/colours, callouts and hero lines in `tools/build_recap.py`; the generated `index.html` and `compositions/` are overwritten on every build.

---

## YouTube title and description

**Title** (59 characters)

```text
The Art of Mentorship | HOPE Chat Live S4 E3 Recap 🎙️
```

**Description**

```text
"You're going to make it." 🌟 A 90-second look back at The Art of Mentorship: a conversation about leadership, personal growth, and the power of investing in others to create a lasting legacy.

Join host Andrea Harrison and special guest Shawn Cunningham, a storyteller, a leader, a bridge builder, as she shares the intern-in-Wolf-Blitzer's-seat story, why you have worth, what it means to "drive the bus," and why we need to show up for each other.

In this recap:
01 Meet Shawn
02 You're in my seat
03 You have worth
04 Drive the bus
05 Humble yourself
06 Show up for each other

Watch the full conversation on our channel, and tell us in the comments: who was the mentor who changed your path? 👇🏾

HOPE Chat Live | Season 4, Episode 3
Streamed live Tuesday, October 27 | 12:30 PM ET

BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfMentorship #BoldBrilliantBeautiful #Mentorship #WomenSupportingWomen #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

> Set the video's **Related video** (or add the link to the full episode in the description) so the call to action lands: the reel's end card says "Watch the live replay" but carries no URL.
