# HOPE Chat Live — YouTube Shorts

Four vertical (1080×1920, 30 fps) Shorts cut from HOPE Chat Live Season 4, Episode 2, *The Art of Celebration: Embracing Milestones, Joy and What's Next* (host Cheryl Pullins, guest Bianca B. King; streamed live October 20, 2026). Each Short is built from one of the editor's cuts in `cut clips sent by my editor/` and made with [HyperFrames](https://hyperframes.heygen.com).

| # | Short | Source cut | Length | Final file |
|---|-------|-----------|--------|------------|
| 1 | *She closed $1.6 billion & forgot to celebrate.* | `OCT26_CLIP1.mp4` | 87.3 s | `renders/HOPE-short1-celebrate-how-far-youve-come.mp4` |
| 2 | *Failure isn't final. Don't get stuck there.* | `OCT26_clip2.mp4` | 44.6 s | `renders/HOPE-short2-dont-get-stuck-in-failure.mp4` |
| 3 | *Every woman needs a Joy Menu.* | `OCT26_clip3.mp4` | 83.9 s | `renders/HOPE-short3-your-joy-menu.mp4` |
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

## YouTube titles and descriptions

Copy each block as-is. Titles are under 70 characters so they don't get cut off in the Shorts feed. In YouTube Studio, set each Short's **Related video** to the full S4E2 stream so viewers can tap through to the whole conversation.

### Short 1: `HOPE-short1-celebrate-how-far-youve-come.mp4`

**Title**

```text
She Closed $1.6 Billion in Deals… and Forgot to Celebrate 🎉
```

**Description**

```text
She has helped close more than $1.6 billion in transactions, and she still had to learn to pause and celebrate. 🎉

When was the last time you celebrated how far you've come? Host Cheryl Pullins welcomes Bianca B. King: nearly 30 years of business experience, and a woman who left an unstable home at just 13 to build a different future. Bianca opens up about racing from one goal to the next without ever honoring the milestones along the way.

"This was a goal you probably had five years ago. You made it. Take the time to actually enjoy it and celebrate it."

What's one milestone you never stopped to celebrate? Tell us in the comments 👇🏾

From HOPE Chat Live, Season 4, Episode 2: The Art of Celebration: Embracing Milestones, Joy and What's Next (streamed live October 20, 2026). Watch the full conversation on our channel.

HOPE Chat Live | The Art of Living Well Series
Real Conversations. Bolder Women.
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfCelebration #BoldBrilliantBeautiful #CelebrateYourself #WomenInBusiness #Shorts
```

### Short 2: `HOPE-short2-dont-get-stuck-in-failure.mp4`

**Title**

```text
Failure Isn't Final. Just Don't Get Stuck There.
```

**Description**

```text
"Believe me, I've had a lot of failure along the way. But what I'm saying is, don't get stuck there."

So many of us fail once and decide: I'm never doing that again. Bianca B. King shares a better way forward: mourn the loss, glean the lesson, learn, move on, and keep a celebratory mindset so you're not stuck "in the mire, in the muck of the failure."

What's a failure that ended up teaching you the most? Share it below 👇🏾

From HOPE Chat Live, Season 4, Episode 2: The Art of Celebration: Embracing Milestones, Joy and What's Next, with host Cheryl Pullins and guest Bianca B. King (streamed live October 20, 2026). Watch the full conversation on our channel.

HOPE Chat Live | The Art of Living Well Series
Real Conversations. Bolder Women.
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfCelebration #BoldBrilliantBeautiful #FailForward #WomenOver40 #Shorts
```

### Short 3: `HOPE-short3-your-joy-menu.mp4`

**Title**

```text
Every Woman Needs a Joy Menu 🍦💅🏾💃🏾
```

**Description**

```text
Celebration doesn't have to be grandiose. 💕

Host Cheryl Pullins asks: how can a woman discover what genuine celebration looks and feels like for her, even if no one else sees it? Bianca B. King's answer: create yourself a joy menu. An ice cream date, your favorite nail polish, a song, a dance break. These are the small things that bring you joy, woven into your day, your week and your life.

"If you naturally incorporate some of these things in your day, in your week, in your life, you literally can have a joyful life."

What's on YOUR joy menu? Drop one thing in the comments 👇🏾

From HOPE Chat Live, Season 4, Episode 2: The Art of Celebration: Embracing Milestones, Joy and What's Next (streamed live October 20, 2026). Watch the full conversation on our channel.

HOPE Chat Live | The Art of Living Well Series
Real Conversations. Bolder Women.
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfCelebration #BoldBrilliantBeautiful #JoyMenu #SelfCare #Shorts
```

### Short 4: `HOPE-short4-your-circle.mp4`

**Title**

```text
Building It All Alone? Every Woman Entrepreneur Needs Her Circle
```

**Description**

```text
Entrepreneurship can be very lonely, especially when you're a solo operator. 💼

Bianca B. King on why community is essential for women entrepreneurs. You're building every single thing from the ground up, and everything is you. A lot of people in your life don't understand that unless they've actually been through it.

"Making sure that you have a community of women, or a community of people who understand those things, is so, so essential."

Who's in your circle? Tag a woman who gets it 👇🏾

From HOPE Chat Live, Season 4, Episode 2: The Art of Celebration: Embracing Milestones, Joy and What's Next, with host Cheryl Pullins and guest Bianca B. King (streamed live October 20, 2026). Watch the full conversation on our channel.

HOPE Chat Live | The Art of Living Well Series
Real Conversations. Bolder Women.
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfCelebration #BoldBrilliantBeautiful #WomenEntrepreneurs #WomenSupportingWomen #Shorts
```
