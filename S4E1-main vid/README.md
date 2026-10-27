# HOPE Chat Live · Season 4, Episode 1 · YouTube Shorts

Six vertical Shorts (1080×1920, 30 fps, every one under 1:30) cut from **HOPE Chat Live Season 4 · Episode 1: The Art of Healing**, Cheryl Pullins in conversation with **Dr. Linjo** (medical doctor, trauma-informed holistic health coach, creator of *She Heals*). The source is the six chunks in `chunks/`.

> **Heads-up on the description you sent:** the text that came with this request ("The Art of Celebration… Bianca B. King…") is the S4E2 description. This episode is *The Art of Healing* with Dr. Linjo (Cheryl says so in her intro: "Season four… the art of living well… our first conversation is the art of healing"). The copy below is written for what is actually in the video. Your hashtags and the StreamYard line are kept; `#TheArtOfCelebration` became `#TheArtOfHealing`.

## The six Shorts (suggested posting order, strongest hook first)

| # | Hook headline | Moment (episode time) | Length | File |
|---|---|---|---|---|
| 1 | *Fight. Flight. Freeze… or fawn?* | 29:03 – 30:13 | 74.2 s | `renders/S4E1-short1-fight-flight-freeze-fawn.mp4` |
| 2 | *Tests say you're fine. But you don't feel fine?* | 18:01 – 19:08 | 70.3 s | `renders/S4E1-short2-tests-say-youre-fine.mp4` |
| 3 | *You've proven enough. Now take care of you.* | 44:13 – 45:10 | 60.4 s | `renders/S4E1-short3-nothing-more-to-prove.mp4` |
| 4 | *Moms cancel their own doctor's appointments.* | 19:13 – 20:27 | 77.9 s | `renders/S4E1-short4-moms-cancel-their-own-appointments.mp4` |
| 5 | *What are you picking yourself up from?* | 11:10 – 12:22 | 76.1 s | `renders/S4E1-short5-what-are-you-picking-yourself-up-from.mp4` |
| 6 | *Healing without reliving it.* | 39:43 – 40:29 (jump cut) | 37.2 s | `renders/S4E1-short6-pick-the-ripe-fruit.mp4` |

Lengths include a 3.4 s branded end card. All six moments are Dr. Linjo speaking, which is why they land: personal, specific, and relatable for women 40+.

## What's in each Short

- **Season and episode on screen the whole time.** A plum header pill beside the HOPE Chat Live logo reads *Season 4 · The Art of Living Well* / *Episode 1 · The Art of Healing*, and the end card repeats it with `myhopemag.com`.
- **Hook headline from frame 0** (so the thumbnail works) with a highlighter sweep on the key phrase, plus a slim progress bar that fills across the Short.
- **Two portrait speaker cards** side by side: Dr. Linjo (ringed in the Short's accent colour) and Cheryl reacting. Punch-ins land on the emphasis words.
- **Word-synced captions** under the cards: a highlighter swipe follows each spoken word, and the key lines pop as bigger italic "hero" captions.
- **Motion graphics timed to the words:** the lion-and-four-responses card (fight/flight/freeze/fawn), "What patients hear", "Keep knocking", the "We've spent too long…" chips, the school pick-up test, "Ask yourself" and "Signs we ignore", "We notice in our kids", the ripe-fruit card, stickers, and confetti on the emotional peaks.
- **Sound (made by Claude, in code):** a soft synthesised bed under each Short (a different key and tempo per Short) and subtle effects on the graphics: whooshes for cards, pops when list items land, a thud on hero captions, a paper-confetti crinkle, a swell and shimmer into the end card.
  - **Why it was rebuilt:** the first version sounded echo-y and unclear. Measuring the recordings showed both mics are dry (sound falls 20 dB within ~50 ms of a word ending) and there is no delayed copy of the voice, so the wash came from the music we had added (ringing piano arpeggios plus a long reverb, right in the voice's range).
  - **Now:** the bed is dry (no reverb, no sustained notes: soft pad, bass, a muted off-beat stab and a very quiet beat), rolled off at the top and carved around 2.3 kHz, and it **ducks 8 dB whenever someone is speaking**. While speech is happening the music is about 5-8 dB lower in the speech range and 20-24 dB lower in the consonant range (1-3.5 kHz) than before. Effects have shorter tails.
  - **Voice:** a light clean-up on the host/guest audio (high-pass at 90 Hz, low-mid mud cut, presence lift, gentle compression and a limiter), then every Short is loudness-normalised to -14 LUFS. A speech recogniser makes fewer mistakes on the new audio than on the old (e.g. 14.0% -> 12.8%, 10.8% -> 9.7%, 8.2% -> 6.2% on three Shorts). Verified by measurement only; nobody has listened yet, so give it a listen and tell me if anything still feels off (I can make the bed quieter, drop it entirely, or soften the effects).
- **Branding:** the HOPE magazine editorial palette from the brand guide you sent (cream `#F6F3E9`, plum `#5B134E`, rose `#DE6384`, magenta `#B9378D`, orange, blue, aqua, slate, gold), Playfair Display for headlines (stand-in for the guide's Athena headline face), Montserrat for sub-heads and captions (stand-in for Avant Garde Gothic). Each Short has its own accent colour so a feed of them reads as a set but not as copies: magenta, rose, orange, blue, teal, slate. The first four Shorts we made for S4E2 were dark and magenta-led; this set is the lighter editorial look.

## Captions: things worth a quick look

Captions come from automatic transcription (Parakeet), proofread line by line against context. Corrections I made on purpose: the transcript heard "fawn" as "phone" and "porn", "Pampers" as "pamphles", "ourselves" as "our socks", and "Dr. Linjo" as "Ninjo". I removed a few uncertain or garbled fragments from the captions rather than guess ("It's like oh nah" in Short 1, "that even have it all along" in Short 5, two brief host back-channels in Short 4). The audio is untouched in all cases. Please skim the captions once for anything I could not hear.

## Folder layout

```
S4E1-main vid/
  chunks/                 the six source chunks (as uploaded)
  transcripts/            word-level timings per chunk (Parakeet TDT 0.6B)
  short1..6/              one HyperFrames project per Short
    index.html            speaker cards, scene hosts, punch-ins, music + sfx tracks
    compositions/         backdrop, hook, speaker, beats (graphics), captions, endcard
    assets/               logo.png, gsap.min.js, music.m4a, sfx.m4a (host.mp4 / guest.mp4 are rebuilt, git-ignored)
    build_report.json     the final caption words, caption groups and every sound-effect time
  renders/                final MP4s (renders/raw/ holds the pre-loudness-normalised renders, git-ignored)
  tools/
    build_s4e1.py         the six Short definitions (moments, hooks, graphics, hero lines) and the build driver
    s4e1_lib.py           scene generators (backdrop, hook, captions, graphics, end card)
    synth_audio.py        dry, ducked music bed and sound-effect synthesis
    prepare_media.py      cuts each Short's clip (host + guest portrait crops) from the stitched episode and cleans the voice
    transcribe.py         word-level transcription      sentences.py   transcript viewer
    finish_audio.sh       loudness-normalises a render to -14 LUFS / -1.5 dBTP
  project_template/       static files copied into each Short project
```

## Rebuild, edit, re-render

```bash
python3 -I "S4E1-main vid/tools/prepare_media.py"        # cut the clips (needs ffmpeg)
python3 -I "S4E1-main vid/tools/build_s4e1.py"           # or: build_s4e1.py 2 4
cd "S4E1-main vid/short3"
npx hyperframes preview                                  # edit visually (HyperFrames desktop app)
npx hyperframes check
npx hyperframes render --video-bitrate 3600k -o ../renders/raw/short3.mp4
../tools/finish_audio.sh ../renders/raw/short3.mp4 ../renders/S4E1-short3-nothing-more-to-prove.mp4
```

Edit copy, timings, graphics and hero lines in `tools/build_s4e1.py` (the generated `index.html` and `compositions/` are overwritten on every build).

---

## YouTube titles and descriptions

Copy each block as-is. In YouTube Studio set each Short's **Related video** to the full S4E1 episode so viewers can tap through. Titles are under 70 characters. The trauma-related Shorts (1, 3, 6) include the U.S. crisis line (988) as a standard care note.

### Short 1: `S4E1-short1-fight-flight-freeze-fawn.mp4`

**Title**

```text
Fight, Flight, Freeze… or FAWN? A Doctor Explains 🦁
```

**Description**

```text
Fight, flight, freeze… or fawn? 🦁 Most of us have heard of three trauma responses. Dr. Linjo, a medical doctor and trauma-informed holistic health coach, explains the fourth, and why hers became her default.

"So my whole life I'm just trying to keep the peace, trying to keep everybody happy… trying to fix myself to be good enough."

Does this sound like you? Tell us in the comments 👇🏾

From HOPE Chat Live, Season 4, Episode 1: The Art of Healing, the first conversation of our Season 4 theme, The Art of Living Well. Host Cheryl Pullins talks with Dr. Linjo, creator of She Heals, about the connection between our physical and emotional well-being. Watch the full episode on our channel.

If you or someone you know is in crisis in the U.S., call or text 988.

HOPE Chat Live | The Art of Living Well Series
Real Conversations. Bolder Women.
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfLivingWell #TheArtOfHealing #BoldBrilliantBeautiful #TraumaHealing #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

### Short 2: `S4E1-short2-tests-say-youre-fine.mp4`

**Title**

```text
Tests Say You're Fine, But You Still Don't Feel Fine? 🩺
```

**Description**

```text
"They tested everything and everything's good." 🩺 Dr. Linjo, a medical doctor of 25+ years, on what happens when your results come back normal but you still feel unwell, and why "it's just stress" is not the whole story.

"Everything's not necessarily good, or you wouldn't be feeling unwell."

Have you ever been told it was "just stress"? Share your experience below 👇🏾

From HOPE Chat Live, Season 4, Episode 1: The Art of Healing, the first conversation of our Season 4 theme, The Art of Living Well. Host Cheryl Pullins talks with Dr. Linjo, creator of She Heals, about the connection between our physical and emotional well-being. Watch the full episode on our channel.

HOPE Chat Live | The Art of Living Well Series
Real Conversations. Bolder Women.
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfLivingWell #TheArtOfHealing #BoldBrilliantBeautiful #WomensHealth #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

### Short 3: `S4E1-short3-nothing-more-to-prove.mp4`

**Title**

```text
We Have Nothing More to Prove. Let's Take Care of Us. 💜
```

**Description**

```text
"We have the sticker, we have the poster, we have the shirt. We have the trophy, we have the medal. We have nothing more to prove." 💜

Dr. Linjo on getting help, and on knocking on the next door when the first one doesn't open. Because we've spent too long surviving, enduring, overcoming, being strong, being resilient.

"Let's just take care of us finally."

Send this to a woman who needs to hear it 👇🏾

From HOPE Chat Live, Season 4, Episode 1: The Art of Healing, the first conversation of our Season 4 theme, The Art of Living Well. Host Cheryl Pullins talks with Dr. Linjo, creator of She Heals, about the connection between our physical and emotional well-being. Watch the full episode on our channel.

If you or someone you know is in crisis in the U.S., call or text 988.

HOPE Chat Live | The Art of Living Well Series
Real Conversations. Bolder Women.
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfLivingWell #TheArtOfHealing #BoldBrilliantBeautiful #SelfCare #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

### Short 4: `S4E1-short4-moms-cancel-their-own-appointments.mp4`

**Title**

```text
Why Moms Cancel Their Own Doctor's Appointments 🩺
```

**Description**

```text
"We are accustomed to having all these hands. And each hand is full. And the one thing that our hand is never on is ourselves." 🙌🏾

Dr. Linjo on the school pick-up test: when the school finishes early and you have a doctor's appointment, which one gets cancelled?

"And I'm the doctor. I know how often I get cancelled though. I have the data in the proof."

When was the last time you put your own appointment first? Tell us below 👇🏾

From HOPE Chat Live, Season 4, Episode 1: The Art of Healing, the first conversation of our Season 4 theme, The Art of Living Well. Host Cheryl Pullins talks with Dr. Linjo, creator of She Heals, about the connection between our physical and emotional well-being. Watch the full episode on our channel.

HOPE Chat Live | The Art of Living Well Series
Real Conversations. Bolder Women.
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfLivingWell #TheArtOfHealing #BoldBrilliantBeautiful #MomLife #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

### Short 5: `S4E1-short5-what-are-you-picking-yourself-up-from.mp4`

**Title**

```text
What Are You Really Picking Yourself Up From? ☕
```

**Description**

```text
"Start asking yourself: what are you picking yourself up from?" ☕ Dr. Linjo on the little "pick me ups" we lean on, and the question underneath them.

Not sleeping? Magnesium may help, "but why?" And here's the shift: we notice the first sniffle in our kids. "We just need to start doing that for ourselves."

What's your daily "pick me up"? 👇🏾

From HOPE Chat Live, Season 4, Episode 1: The Art of Healing, the first conversation of our Season 4 theme, The Art of Living Well. Host Cheryl Pullins talks with Dr. Linjo, creator of She Heals, about the connection between our physical and emotional well-being. Watch the full episode on our channel.

HOPE Chat Live | The Art of Living Well Series
Real Conversations. Bolder Women.
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfLivingWell #TheArtOfHealing #BoldBrilliantBeautiful #WomensWellness #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

### Short 6: `S4E1-short6-pick-the-ripe-fruit.mp4`

**Title**

```text
You Don't Have to Re-Traumatize Yourself to Heal 🍎
```

**Description**

```text
"You do not need to re-traumatize yourself to heal." 🍎 Dr. Linjo shares her "pick the ripe fruit" approach: when a fruit is ripe, it comes out in your hands effortlessly.

"The trauma that is ripe and ready to be processed is going to be right at the surface. In fact, it's probably interrupting your life as we speak."

Save this for when you need it 💛

From HOPE Chat Live, Season 4, Episode 1: The Art of Healing, the first conversation of our Season 4 theme, The Art of Living Well. Host Cheryl Pullins talks with Dr. Linjo, creator of She Heals, about the connection between our physical and emotional well-being. Watch the full episode on our channel.

If you or someone you know is in crisis in the U.S., call or text 988.

HOPE Chat Live | The Art of Living Well Series
Real Conversations. Bolder Women.
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #TheArtOfLivingWell #TheArtOfHealing #BoldBrilliantBeautiful #TraumaInformed #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```
