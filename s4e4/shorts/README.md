# HOPE Chat Live · S4E4 · Six Shorts + six covers

Six vertical Shorts (1080×1920, 30 fps, 25–46 s) cut from **The Art of Restoring Your Energy** (host Cheryl Pullins, guest Michelle McCoy), each with its own cover image. New layout, Apple emoji, a new sound-effect set. The finished videos and covers are not in git (they live on Google Drive); everything that makes them is.

| # | Short | Hook (on screen from frame 0) | Length | Episode time |
|---|---|---|---|---|
| 1 | `wake-up-1-to-4-am` | WHY YOU WAKE UP AT 1-4 AM EVERY NIGHT 😴 | 44 s | 23:47 · 23:25 · 24:38 · 24:53 |
| 2 | `labs-look-fine` | LABS ARE NORMAL BUT YOU STILL FEEL OFF? 🧪 | 41 s | 14:30 · 14:57 · 15:40 |
| 3 | `3pm-crash` | YOUR 3 PM CRASH IS NOT RANDOM 🕒 | 46 s | 18:39 · 19:32 |
| 4 | `water-before-coffee` | DO THIS BEFORE YOUR COFFEE ☕ | 25 s | 33:21 · 33:15 · 33:47 · 33:51 |
| 5 | `how-are-you-maintaining` | "HOW ARE YOU?" "MAINTAINING." 😅 | 38 s | 12:57 · 12:25 |
| 6 | `pushing-through-is-not-leadership` | PUSHING THROUGH IS NOT LEADERSHIP | 29 s | 14:08 · 13:52 |

## Why these six (what should earn views)

- **The first spoken second is the hook.** Each clip opens on its strongest, most relatable line, even when that line was said later in the conversation (Short 1 opens with "A lot of women wake up between the hours of one and four every single morning…"; Short 4 with "water before coffee"; Short 5 with "How are you? I'm maintaining."). Jump cuts reorder the takes so the payoff comes second.
- **Search-shaped topics**, not episode-shaped ones: waking at 1–4 a.m., a 3 p.m. crash, "my labs are normal but I feel terrible", water before coffee. These are things people type into YouTube and Shorts search; "Restoring Your Energy" is not.
- **Comment bait that fits the clip:** "I'm maintaining" (Short 5), the 3 p.m. list (Short 3), the 1–4 a.m. club (Short 1).
- **Length:** 25–46 s, so completion rate stays high.

## The layout ("Duet Sandwich"), and what moves

The Zoom footage is two 16:9 tiles. Earlier Shorts used one big card plus a reaction bubble; this layout stacks **both tiles** and puts the captions **between the faces**, at the centre of attention:

```
brand row            HOPE Chat Live logo + Season 4 · Episode 4
hook headline        3 lines, one colour label on the key word (frame 0 = the cover)
guest tile           lights up (cream ring) while she speaks
captions + emoji     karaoke words; hero lines slam in bigger; Apple emoji stickers pop at the edges
host tile            dims when she is listening, lights up when she speaks (her reactions are content)
end pill             "Full episode · link below" in the last 3.4 s (no end card, so the loop stays tight)
```

Motion: the headline settles and a shine sweeps across it; the active tile pushes in slowly during each take; every jump cut is a whip (a small slide + punch + a white flash) with a swipe sound; when the speaker changes, the ring and the dim cross-fade and the tile springs to full size; each **hero caption** lands with a spring slam, and the whole stage jolts a few pixels with a boom; the spoken word gets a colour box that hops from word to word; emoji pop in with squash and stretch, bob, and pop out; the backdrop is slow colour blobs and floating sparks in the episode's colour (a different colour per Short).

**Apple emoji:** the artwork from the `emoji-datasource-apple` package (64 px, upscaled 2× with Lanczos so stickers up to ~140 px stay clean). Skin-tone variants are the medium-dark tone where a hand or person is shown. The images are Apple's, so they are not committed; `tools/emoji.py` rebuilds them from the npm package.

## Sound

- **New effect set** (`tools/sfx_pro.py`, in code): `swipe` (pink noise through a gently resonant band-pass that sweeps and closes, panned across the image), `pop` (a rounded bubble pop with a felt click), `bloop` (the sticker sound: a rising sine blip pitched into the bed's key, stepping up a small motif so a Short with several emoji sounds like a little tune), `ding` (a glassy bell with a long quiet tail), `boom` (hook slam: sub with a pitch drop and a dark tail, no hiss), `tick` (a wooden tap on hero words and cuts), `glitter` (four tiny bell notes up the scale, on the last hero line), `rise` (smooth riser into the end pill). Everything shares one synthetic room so it sits together; the mix is soft-clipped, not hard-limited. Older sets were thin noise whooshes and one-note beeps.
- **Bed:** the same instrument family as the film and the recap, but each Short has its own tempo, chords and groove (80–98 bpm), ducked under the voice (mostly 250 Hz–4 kHz).
- **Voice:** the Season 4 chain (high-pass, gentle noise reduction with a soft expander, tone shaping, compressor, limiter), every take gain-matched to −19 LUFS.
- **Finishing:** `finish_mix.sh` re-mixes voice, bed and effects from their stems (effects at 0.55) over the rendered picture and normalises to −14 LUFS (measured −14.1, true peak −1.4 dBFS). Stem levels: voice −19 LUFS, bed −28, effects −25 (peaks 8 dB under the voice's).
- Verified by transcribing the finished audio and comparing it with the captions. **Nobody has listened yet**, so give the sound a listen.

## Covers (`thumbs/out/`)

Six different ideas, one set: each is a Higgsfield portrait (nano_banana_pro, 4K, 9:16) made from face references cut from the episode video, plus HOPE type and Apple emoji added in HTML. Rules: one idea per cover, five words or fewer of big type, the face big and looking at the camera, one saturated colour per cover, type never over the eyes, everything important inside the centre 1080×1440 (Instagram's 4:5 grid crop and YouTube's 9:16 shelf both work).

| # | Idea | Type | Look |
|---|---|---|---|
| 1 | doom-scrolling awake at night | WHY YOU WAKE UP / AT 3 AM / EVERY SINGLE NIGHT? | indigo night, peach neon 3 AM |
| 2 | the lab report full of green ticks | YOUR LABS ARE ~~NORMAL~~ / BUT YOU FEEL OFF? | magenta, red strike-through |
| 3 | wiped out at the desk, coffee and doughnut | 3 PM / CRASH? | orange, huge stacked type |
| 4 | ice water in, coffee pushed away | WATER / BEFORE COFFEE | aqua, ❌ on the mug, ✅ on the glass |
| 5 | host and guest side by side | "HOW ARE YOU?" / "MAINTAINING." | rose, two speech bubbles |
| 6 | tired close-up, phone on empty | PUSHING THROUGH / IS NOT / LEADERSHIP | plum and fire orange, red label |

`thumbs/make_thumbs.py` rebuilds them (type is plain HTML: change a word and re-run). Prompts and Higgsfield job ids are in `thumbs/portraits.json`. On YouTube, Shorts viewers in the feed do not see a cover (the first second is the hook); the cover shows on the channel's Shorts shelf, in search and when shared. YouTube Studio on mobile lets you pick a frame or upload an image as a Short's thumbnail; for Instagram Reels / Facebook use the cover as the reel cover.

## Rebuild

```bash
# once: the episode in s4e4/.cache/episode.mp4, its transcript in s4e4/transcripts/episode.json, the 100 Hz envelope in .cache/env100.npy
python3 -I shorts/tools/emoji.py                         # Apple emoji -> shorts/emoji (needs the npm package, see the file)
python3 -I shorts/tools/prepare.py                       # cut guest.mp4, host.mp4, voice.m4a, takes.json (cut points: tools/cuts.py, ranges: tools/defs.py)
PARAKEET_DIR=... python3 -I shorts/tools/verify.py       # caption words/timing + the leak/clip check on every cut
python3 -I shorts/tools/build.py                         # projects, backing track, effects
shorts/render_all.sh                                     # renders two at a time into shorts/renders/raw
shorts/finish_mix.sh 4 water-before-coffee 0.55          # per Short: final mix + -14 LUFS -> shorts/renders/S4E4-short4-....mp4
python3 -I shorts/thumbs/make_thumbs.py                  # covers
```

Cut points are found on the audio (`tools/cuts.py`): the ASR's word times abut and the last word of a sentence is stamped late, so a cut on them leaks or clips a syllable. Each cut sits in the real pause around the sentence; `verify.py` transcribes every finished cut and flags any leak or loss.

---

# YouTube titles and descriptions

Set each Short's **Related video** to the full episode. Paste the full-episode link where it says `FULL_EPISODE_LINK`. Titles are under 70 characters.

### Short 1 · `S4E4-short1-wake-up-1-to-4-am.mp4`

```text
Why You Wake Up Between 1 and 4 AM Every Night 😴
```

```text
"A lot of women wake up between the hours of one and four every single morning… and they don't know why." 🌙 Michelle McCoy of Treasured Wellness on the wake-ups, the replaying mind, why "if you want a calm morning, start at night," and the phone habit that keeps your brain on high alert.

Full conversation (HOPE Chat Live S4 E4, host Cheryl Pullins): FULL_EPISODE_LINK

Do you wake up at the same time every night? Tell us what time 👇🏾

This conversation is for encouragement and education and is not medical advice.

HOPE Chat Live | Season 4, Episode 4: The Art of Restoring Your Energy
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #SleepTips #WakingUpAtNight #WomensHealth #HighFunctioningFatigue #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *What time do you usually wake up? 🌙*

### Short 2 · `S4E4-short2-labs-look-fine.mp4`

```text
Labs "Normal" But You Still Feel Off? Hear This 🧪
```

```text
"Just because your labs look fine doesn't mean you are fine." 🧪 Michelle McCoy of Treasured Wellness on being told it's "normal," why common isn't the same as normal, and trusting the discernment you already have.

Full conversation (HOPE Chat Live S4 E4, host Cheryl Pullins): FULL_EPISODE_LINK
Michelle's Fatigue Assessment: https://treasuredwellness.com/assessment/

Has anyone ever told you "your labs are normal" when you knew something was off? 👇🏾

This conversation is for encouragement and education and is not medical advice.

HOPE Chat Live | Season 4, Episode 4: The Art of Restoring Your Energy
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #NormalLabs #WomensHealth #Burnout #AdvocateForYourself #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *Has a doctor ever said "it's normal" when you knew it wasn't? 🧪*

### Short 3 · `S4E4-short3-3pm-crash.mp4`

```text
Why You Crash at 3 PM (It's Not Random) ⏰
```

```text
Brain fog every day at 3 p.m.? Cravings you can't explain? 🍩☕ Michelle McCoy of Treasured Wellness on tracking one thing for seven days, and how a skipped breakfast and a stressful phone call at 10 p.m. can show up as a 3 p.m. crash. "It's data. It's information."

Full conversation (HOPE Chat Live S4 E4, host Cheryl Pullins): FULL_EPISODE_LINK

What does your 3 p.m. look like? Coffee, sugar, or a nap? 👇🏾

This conversation is for encouragement and education and is not medical advice.

HOPE Chat Live | Season 4, Episode 4: The Art of Restoring Your Energy
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #AfternoonSlump #BrainFog #EnergyTips #WomensHealth #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *3 p.m.: coffee, sugar, or a nap? ☕🍩😴*

### Short 4 · `S4E4-short4-water-before-coffee.mp4`

```text
Do THIS Before Your Morning Coffee ☕💧
```

```text
"Water before coffee, water before whatever it is that morning drink that you reach for." 💧 Michelle McCoy of Treasured Wellness gives the one simple thing to try this week: you've been asleep all night, so start with water, and keep doing it until you don't have to think about it.

Full conversation (HOPE Chat Live S4 E4, host Cheryl Pullins): FULL_EPISODE_LINK

Water first or coffee first? Be honest 👇🏾

This conversation is for encouragement and education and is not medical advice.

HOPE Chat Live | Season 4, Episode 4: The Art of Restoring Your Energy
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #WaterBeforeCoffee #MorningRoutine #Hydration #HealthyHabits #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *Water first or coffee first? ☕💧*

### Short 5 · `S4E4-short5-how-are-you-maintaining.mp4`

```text
"How Are You?" "Maintaining." 😅 Sound Familiar?
```

```text
"I used to say, 'I'm maintaining.' Then it turned into, 'I'm surviving.'" 😅 Michelle McCoy of Treasured Wellness on the answer so many of us give, why we wear exhaustion as a badge of honor, and the very big difference between functioning and flourishing. 🌱

Full conversation (HOPE Chat Live S4 E4, host Cheryl Pullins): FULL_EPISODE_LINK

When someone asks how you are, what do you say? 👇🏾

This conversation is for encouragement and education and is not medical advice.

HOPE Chat Live | Season 4, Episode 4: The Art of Restoring Your Energy
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #HighFunctioningFatigue #Burnout #SelfCare #Flourishing #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *Be honest: maintaining, surviving, or flourishing? 😅🌱*

### Short 6 · `S4E4-short6-pushing-through-is-not-leadership.mp4`

```text
Pushing Through Is NOT Leadership 🔥 (High-Functioning Fatigue)
```

```text
"I learned this the hard way: pushing through is not leadership. Pushing through is not sustainable." 🔥 Michelle McCoy of Treasured Wellness on high-functioning fatigue, the stage before burnout that so many driven women are in right now.

Full conversation (HOPE Chat Live S4 E4, host Cheryl Pullins): FULL_EPISODE_LINK
Take Michelle's Fatigue Assessment: https://treasuredwellness.com/assessment/

Share this with a woman who keeps pushing through. 👇🏾

This conversation is for encouragement and education and is not medical advice.

HOPE Chat Live | Season 4, Episode 4: The Art of Restoring Your Energy
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #Burnout #HighFunctioningFatigue #WomenInLeadership #Rest #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *Who needed to hear this today? 🔥*

## Suggested posting order

1 (wake-ups) → 3 (3 p.m.) → 2 (labs) → 4 (water) → 5 (maintaining) → 6 (pushing through), one a day, same time, so the channel looks like a series. Put all six in one **playlist** ("Restoring Your Energy · Shorts") and the full episode first in it.
