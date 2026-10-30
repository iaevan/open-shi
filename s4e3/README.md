# HOPE Chat Live · Season 4, Episode 3 · Recap reel + six Shorts

Two things live in this folder, both 9:16 (1080×1920) and both in the HOPE magazine palette: a **90-second recap reel** (first half of this file) and **six YouTube Shorts** (second half, from [The six Shorts](#the-six-shorts)).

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
  recap/                  the HyperFrames project for the recap (index.html, compositions/, assets/; montage.mp4 is rebuilt, git-ignored)
  short1..6/              one HyperFrames project per Short (main.mp4 / pip.mp4 in assets/ are rebuilt, git-ignored)
  shorts_ranges.json      the snapped cut points of every Short (global seconds on the stitched episode)
  renders/                the final MP4s (renders/raw/ is git-ignored)
  tools/
    build_recap.py        the moment list, chapters, callouts, hero lines, sound events, build driver (recap)
    recap_lib.py          scene generators shared by the recap and the Shorts (backdrop, captions, callouts)
    prepare_recap.py      cuts the montage clip from the stitched episode (+ voice clean-up, level matching)
    verify_speakers.py    voice check on who is speaking in each recap segment
    shorts_defs.py        the six Shorts: ranges, speakers, hooks, colours; snaps cuts onto the audio
    shorts_lib.py         Short-only scenes (hook headline, end card, index with the speaker frame + reaction bubble)
    build_shorts.py       per-Short callouts, hero lines, sound events and the build driver (`--dump` prints the caption words)
    prepare_shorts.py     cuts main.mp4 (speaker tile) and pip.mp4 (listener face) per Short
    verify_shorts.py      voice check that each range is spoken by the person on screen
    words.py              word-level transcript viewer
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

---

# The six Shorts

Six vertical Shorts (1080×1920, 30 fps, every one under 1:30 including the 3.4 s end card) cut from **HOPE Chat Live Season 4 · Episode 3: The Art of Mentorship**, host Andrea Harrison with guest Shawn Cunningham. The source is the twelve chunks in `chunks/`.

> **Heads-up on the description you pasted:** the "Art of Celebration… Bianca B. King" text that came with the last message is the S4E2 description (you sent the same one for S4E1). The copy below uses what is actually in this episode, with your Season 4 / Episode 3 line, the 12:30 PM ET stream time, the BOLD. BRILLIANT. BEAUTIFUL. tagline and the StreamYard line.

## The six Shorts (suggested posting order, strongest hook first)

| # | Hook headline | Speaker on screen | Moment (episode time) | Length | File |
|---|---|---|---|---|---|
| 1 | *She sat in Wolf Blitzer's seat* | Shawn | 7:29 – 9:34 (6 jump cuts) | 66.5 s | `renders/S4E3-short1-wolf-blitzer-seat.mp4` |
| 2 | *Tired of figuring it out alone?* | Andrea asks, Shawn answers | 57:29 – 59:47 (5 jump cuts) | 61.9 s | `renders/S4E3-short2-tired-of-figuring-it-out-alone.mp4` |
| 3 | *Stop comparing your life to their feed* | Shawn | 16:10 – 17:47 (3 jump cuts) | 63.2 s | `renders/S4E3-short3-stop-comparing-your-life.mp4` |
| 4 | *Want a mentor? Drive the bus.* | Andrea | 21:27 – 24:25 (7 jump cuts) | 73.8 s | `renders/S4E3-short4-drive-the-bus.mp4` |
| 5 | *Can success keep you from growing?* | Andrea asks, Shawn answers | 24:50 – 33:41 (6 jump cuts) | 67.7 s | `renders/S4E3-short5-success-vs-growing.mp4` |
| 6 | *Afraid of success? You're not alone.* | Shawn | 35:41 – 37:04 (2 jump cuts) | 55.5 s | `renders/S4E3-short6-afraid-of-success.mp4` |

Each is a tight edit (hard jump cuts, a fraction of a second of air at each) of the best lines on one idea, so none carries dead air. The personal and difficult parts of the conversation were left out on purpose. Episode times are on the stitched 12-chunk timeline.

## What's in each Short

- **Season and episode on screen the whole time**: a plum header pill beside the HOPE Chat Live logo reads *Season 4 · Episode 3 / The Art of Mentorship*; the end card repeats it with the stream time and `myhopemag.com`.
- **Hook headline from frame 0** (so the thumbnail works): white Playfair headline with the key phrase on a plum label, and a slim progress bar that fills across the Short.
- **A third look**, different from the S4E2 (dark, magenta-led) and S4E1 (two portrait cards) sets but the same brand: one saturated brand colour floods each Short (blue, rose, magenta, teal, orange, slate), the speaker fills a big rounded 16:9 frame (sharper than a portrait crop), and the other person sits in a small circular reaction bubble that cuts with the frame. Jump cuts alternate a slight punch-in so each cut reads as intentional.
- **Word-synced captions** under the frame (the spoken word pops), with key lines as bigger italic "hero" captions, and **callouts timed to the words** hanging under the frame: stickers, "steps" and "affirmation" chips that land as each word is said, the "40+ learning from a 20-year-old" stat, quote cards, confetti on the emotional peaks.
- **Sound (made by Claude, in code):** the same dry, voice-friendly approach as the S4E1 rebuild. A soft synthesised bed under each Short (a different key and tempo per Short; pad, bass, muted off-beat stab and a very quiet beat, no reverb) that **ducks 8 dB whenever someone speaks**, and subtle effects on the graphics (short whooshes for cards, pops when chips land, a thud on hero captions, a paper-confetti crinkle, a swell and shimmer into the end card). The voice gets a light tone/level clean-up (high-pass 90 Hz, low-mid cut, presence lift, gentle compression, limiter), every cut is gain-matched so host and guest sit at the same level, and every Short is normalised to -14 LUFS. Measured: all six land at -14.0 to -14.1 LUFS, and a speech recogniser run on the finished audio matches the captions 96-99% of the time (the gaps are its own slips on soft or overlapping words, not missing speech). Nobody has listened yet, so give it a listen.
- **Branding:** cream `#F6F3E9`, plum `#5B134E`, rose `#DE6384`, magenta `#B9378D`, orange, blue, aqua, slate and gold from the brand guide; Playfair Display and Montserrat as stand-ins for the guide's fonts.

## Captions and speakers: things worth a quick look

- Captions come from automatic transcription (Parakeet), proofread line by line against context. Corrections made on purpose: "Sean" is **Shawn** everywhere, "Bronskir" is **Bronx girl**, "Kinte" is **Kente**, and "for the A, for the fact" became "for the fact". Fillers ("um") are dropped from the captions, a few listener back-channels ("Yes.", "Yeah.") are not captioned, and a garbled half-sentence in Short 6 was cut rather than guessed at. The audio is untouched apart from the cuts. Please skim the captions once for anything I could not hear.
- **Who is speaking:** every range was checked by voice (`tools/verify_shorts.py`) and by reading the transcript. A voice match can wobble on a single 3-second window when a person laughs or the other person says "Yes", so where a window disagreed I went with the transcript (it is one person telling one story). Worth knowing: Andrea tells the "drive the bus" story (Short 4); Shawn tells the Wolf Blitzer story (Short 1) and the 20-year-old weatherman story (Short 5).

## Rebuild, edit, re-render

```bash
# once: stitch the chunks (stream copy) into s4e3/.cache/episode.mp4
python3 -I s4e3/tools/shorts_defs.py             # snap the cut points onto the audio (writes shorts_ranges.json)
python3 -I s4e3/tools/prepare_shorts.py          # cut main.mp4 / pip.mp4 per Short (or: prepare_shorts.py 2 4)
python3 -I s4e3/tools/build_shorts.py            # write each project, music and sfx (or: build_shorts.py 2 4)
cd s4e3/short3
npx hyperframes preview                          # edit visually
npx hyperframes check
npx hyperframes render --video-bitrate 4000k -o ../renders/raw/short3.mp4
../tools/finish_audio.sh ../renders/raw/short3.mp4 ../renders/S4E3-short3-stop-comparing-your-life.mp4
```

Edit ranges, hooks and colours in `tools/shorts_defs.py` and callouts / hero lines in `tools/build_shorts.py` (the generated `index.html` and `compositions/` are overwritten on every build).

---

## YouTube titles and descriptions for the Shorts

Copy each block as-is. In YouTube Studio set each Short's **Related video** to the full S4E3 episode (the end card says "Watch the full episode" but carries no URL). Titles are under 70 characters.

### Short 1: `S4E3-short1-wolf-blitzer-seat.mp4`

**Title**

```text
The Day a White House Intern Sat in Wolf Blitzer's Seat 📺
```

**Description**

```text
"Is your name on this seat?" 📺 As a White House intern, Shawn Cunningham sat down in the wrong seat at a press conference… and it belonged to Wolf Blitzer. Then he asked what she wanted to do with her life.

"I can see right now you're going to make it."

Who believed in you before you believed in yourself? Tell us in the comments 👇🏾

From HOPE Chat Live, Season 4, Episode 3: The Art of Mentorship. Join host Andrea Harrison and special guest Shawn Cunningham for an inspiring conversation about leadership, personal growth, and the power of investing in others to create a lasting legacy. Watch the full episode on our channel.

HOPE Chat Live | Season 4, Episode 3
Streamed live Tuesday, October 27 | 12:30 PM ET
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfMentorship #BoldBrilliantBeautiful #Mentorship #WomenInMedia #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

### Short 2: `S4E3-short2-tired-of-figuring-it-out-alone.mp4`

**Title**

```text
Tired of Figuring It Out Alone? A Message for You 💗
```

**Description**

```text
Talented. Capable. Full of dreams. And tired of figuring it all out by herself. 💗 Andrea Harrison asks Shawn Cunningham what she would say to that woman, and what the first step is.

"Then wipe your tears and get back up."

Is this you, or someone you love? Send it to her and tell us in the comments 👇🏾

From HOPE Chat Live, Season 4, Episode 3: The Art of Mentorship. Join host Andrea Harrison and special guest Shawn Cunningham for an inspiring conversation about leadership, personal growth, and the power of investing in others to create a lasting legacy. Watch the full episode on our channel.

HOPE Chat Live | Season 4, Episode 3
Streamed live Tuesday, October 27 | 12:30 PM ET
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfMentorship #BoldBrilliantBeautiful #WomenSupportingWomen #SelfWorth #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

### Short 3: `S4E3-short3-stop-comparing-your-life.mp4`

**Title**

```text
Stop Comparing Your Life to Their Feed: You Have Worth 🤍
```

**Description**

```text
What we see on social media is just a portion of people's lives. 🤍 Shawn Cunningham on giving yourself grace, and why you are not "less than."

"You have worth, you have value. You are amazing and worthy to be here because you're already divinely made."

Say it out loud, then tell us what you needed to hear today 👇🏾

From HOPE Chat Live, Season 4, Episode 3: The Art of Mentorship. Join host Andrea Harrison and special guest Shawn Cunningham for an inspiring conversation about leadership, personal growth, and the power of investing in others to create a lasting legacy. Watch the full episode on our channel.

HOPE Chat Live | Season 4, Episode 3
Streamed live Tuesday, October 27 | 12:30 PM ET
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfMentorship #BoldBrilliantBeautiful #SelfWorth #SocialMedia #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

### Short 4: `S4E3-short4-drive-the-bus.mp4`

**Title**

```text
Want a Mentor? Here's What She Was Told: Drive the Bus 🚌
```

**Description**

```text
She asked a stranger, "Would you mentor me?" 🚌 Host Andrea Harrison shares how a chance meeting turned into a 25-year mentorship, and the one condition he set.

"I can mentor you, but you got to drive the bus."

Today that man is her daughter's godfather, and he believed in her before she believed in herself. Who is your mentor? Tell us in the comments 👇🏾

From HOPE Chat Live, Season 4, Episode 3: The Art of Mentorship. Join host Andrea Harrison and special guest Shawn Cunningham for an inspiring conversation about leadership, personal growth, and the power of investing in others to create a lasting legacy. Watch the full episode on our channel.

HOPE Chat Live | Season 4, Episode 3
Streamed live Tuesday, October 27 | 12:30 PM ET
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfMentorship #BoldBrilliantBeautiful #Mentorship #Leadership #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

### Short 5: `S4E3-short5-success-vs-growing.mp4`

**Title**

```text
Can Your Success Keep You From Growing? 🌱
```

**Description**

```text
"Can our own success become the very thing that keeps us from growing?" 🌱 Shawn Cunningham's answer: humility. She sat down as an over-40-year-old to learn digital skills from the 20-year-old morning-show weatherman, and walked away with a whole new skill set.

"You have to say, I don't know this, but I want to learn this."

What is one thing you want to learn this year? Tell us in the comments 👇🏾

From HOPE Chat Live, Season 4, Episode 3: The Art of Mentorship. Join host Andrea Harrison and special guest Shawn Cunningham for an inspiring conversation about leadership, personal growth, and the power of investing in others to create a lasting legacy. Watch the full episode on our channel.

HOPE Chat Live | Season 4, Episode 3
Streamed live Tuesday, October 27 | 12:30 PM ET
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfMentorship #BoldBrilliantBeautiful #Leadership #NeverStopLearning #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

### Short 6: `S4E3-short6-afraid-of-success.mp4`

**Title**

```text
Afraid of Success? You're Not Alone 💪🏾
```

**Description**

```text
Why me? Can I really handle it? 💪🏾 Shawn Cunningham on the fear of success, making mistakes, and learning to advocate for yourself, especially about money.

"A lot of people are just as afraid of success as they are of failure."

Have you ever felt this? Share your story below 👇🏾

From HOPE Chat Live, Season 4, Episode 3: The Art of Mentorship. Join host Andrea Harrison and special guest Shawn Cunningham for an inspiring conversation about leadership, personal growth, and the power of investing in others to create a lasting legacy. Watch the full episode on our channel.

HOPE Chat Live | Season 4, Episode 3
Streamed live Tuesday, October 27 | 12:30 PM ET
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfMentorship #BoldBrilliantBeautiful #Mindset #Success #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```
