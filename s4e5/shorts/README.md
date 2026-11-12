# HOPE Chat Live · S4E5 · Six Shorts

Six vertical Shorts (1080×1920, 30 fps, 31–46 s) cut from **The Art of Gathering** (host Andrea Harrison, guest Erica McLain), in the same "Duet Sandwich" layout, Apple emoji and sound set as the S4E4 Shorts (see [`../../s4e4/shorts/README.md`](../../s4e4/shorts/README.md) for the layout and sound notes). The finished videos are not in git (they live on Google Drive); everything that makes them is.

| # | Short | Hook (on screen from frame 0) | Length | Episode time |
|---|---|---|---|---|
| 1 | `design-is-not-decor` | DESIGN IS NOT DECOR, IT'S BIOLOGY 🧬 | 42 s | 35:29 · 34:57 |
| 2 | `why-some-rooms-stress-you-out` | WHY SOME ROOMS STRESS YOU OUT 😰 | 43 s | 35:58 · 36:21 · 37:03 |
| 3 | `overstimulated-at-the-family-table` | OVERSTIMULATED AT THE TABLE? TRY THIS 🎄 | 35 s | 40:53 · 42:45 · 43:51 · 46:53 |
| 4 | `make-a-loud-house-quieter` | HOLIDAY DINNER TOO LOUD? DO THIS 👇 | 46 s | 41:34 · 42:04 · 44:30 |
| 5 | `more-than-five-senses` | YOU HAVE MORE THAN 5 SENSES, NO, REALLY 👀 | 36 s | 33:10 · 33:30 · 33:43 · 33:49 |
| 6 | `auntie-joni-vs-cousin-larry` | AUNTIE JONI VS COUSIN LARRY? USE PLACE CARDS 😅 | 31 s | 47:52 · 47:25 · 47:46 |

## Why these six (what should earn views)

- **Search-shaped, not episode-shaped:** "why do some rooms stress me out", "overstimulated at family dinner", "how to make a loud house quieter", "how many senses do we have", "how to seat family at Thanksgiving". "The Art of Gathering" is not something people type; every one of these is. The holidays are two weeks out, so 3, 4 and 6 are also timely.
- **The first spoken second is the hook,** even when that line came later in the conversation: Short 1 opens on "that's why I say design is not decor, it's biology" (the thesis, said at 35:29) and only then gives the example (the bedroom versus the home office, said earlier); Short 3 opens on the funniest, most relatable line ("excuse me, I'm gonna take a pause… girl, child, sit your butt right down"); Short 6 opens on the punch line ("If you know Auntie Joni is fighting with Cousin Larry, put the place cards down") and then goes back to Andrea's setup.
- **Comment bait that fits the clip:** the aunt-and-uncle room and Auntie Joni (6), "what time of year is loudest at your house" (4), the room that makes you want to leave (2).
- **Length:** 31–46 s, so completion rate stays high.
- Left out on purpose: Erica's personal passages (her neurodivergence, social anxiety, wedding), the product plugs, and the Yanni story (charming, but it does not carry a search).

## Layout and safe zone

Same "Duet Sandwich" idea as S4E4 (both Zoom tiles stacked, the captions between the faces), but fitted to the Reels / Shorts safe zone: **x 64-950** (the right 130 px belong to the like / comment / share buttons) and **y 250-1520** (the top 250 px and the bottom 400 px belong to the app's header, caption and audio bar). Nothing is drawn outside that box except the background.

```
y  250        progress bar
y  272-334    brand row (HOPE Chat Live + Season 4 · Episode 5); for the last 3.4 s the "Full episode · link below" pill covers it
y  350-600    hook headline (3 lines, on screen from frame 0)
y  616-956    guest tile (Erica)   886 x 340
y  964-1164   captions + Apple emoji stickers
y 1172-1512   host tile (Andrea)   886 x 340
```

The tile crops show **the whole head with room above the hair and below the chin** (the first version cropped Andrea's chin and Erica's hair): host crop y 58-288 and guest crop y 14-244 of the 600 x 338 Zoom tile, full width, both above the Zoom name label, scaled only 1.48x (the S4E4 crops were 1.85x). The push-in on the speaker is 5 % (it was 7.5 %), centred, so it never takes the hair or the chin back out of frame. The name chips (ERICA McLAIN · GUEST, ANDREA HARRISON · HOST) sit at the top right of each tile so the emoji stickers never cover them.

Other changes from S4E4: 29 more Apple emoji (house, door, DNA, car, speaker, chair…), the hook headline capped at 80 px, captions 84 px (hero lines 104 px), and a per-Short bed (80-96 bpm, its own chords and groove).

A few cut points were set by hand where the automatic pause search leaked a syllable (Short 1 started on "…the main thing", Short 3 leaked a "So" and "control for that?"); they are in `tools/defs.py` (`OVERRIDES`, `SKIP_LEAD`). Every finished cut was transcribed again and compared with the transcript (`tools/verify.py`): no leaks, no loss on any first or last word. Caption slips fixed in `tools/words_align.py` ("You can want" → "walk", "intraception" → "interoception").

## Covers

Each Short's **first frame is its cover** (hook, both faces, the brand row), exported to `covers/` as 1080×1920 JPEGs. I did not generate AI portraits this time (the S4E4 covers used Higgsfield, about 4 credits each); say the word and I will make six of those for Erica's episode.

## Rebuild

```bash
# once: the episode in s4e5/.cache/episode.mp4 and its transcript in s4e5/transcripts/episode.json (tools/transcribe.py)
python3 -I shorts/tools/make_env.py                      # the 100 Hz loudness envelope the cut search uses -> .cache/env100.npy
python3 -I shorts/tools/emoji.py                         # Apple emoji -> shorts/emoji (needs the npm package, see the file)
python3 -I shorts/tools/prepare.py                       # cut guest.mp4, host.mp4, voice.m4a, takes.json (sentence ranges: tools/defs.py)
PARAKEET_DIR=... python3 -I shorts/tools/verify.py       # caption words/timing + the leak/clip check on every cut
python3 -I shorts/tools/build.py                         # projects, backing track, effects (hooks, hero lines, emoji: tools/build.py CFG)
shorts/render_all.sh                                     # renders two at a time into shorts/renders/raw
shorts/finish_mix.sh 1 design-is-not-decor 0.55          # per Short: final mix + -14 LUFS -> shorts/renders/S4E5-short1-....mp4
```

---

# YouTube titles and descriptions

Set each Short's **Related video** to the full episode. Paste the full-episode link where it says `FULL_EPISODE_LINK`. Titles are under 70 characters. Erica's Instagram handles are the ones shown on screen in the stream (@livingluxlab, @ericamclain).

### Short 1 · `S4E5-short1-design-is-not-decor.mp4`

```text
Design Is Not Decor, It's Biology 🧠 | Neurodesign Explained
```

```text
"Design is not decor, it's biology." 🧬 Neurodesigner Erica McLain on why every room is affecting you chemically, why your heart rate can spike in the wrong one, and why the room you sleep in needs a different balance of light, sound and materials than your home office.

Full conversation (HOPE Chat Live S4 E5, host Andrea Harrison): FULL_EPISODE_LINK
Follow Erica: https://www.instagram.com/livingluxlab · https://www.instagram.com/ericamclain

Which room in your home feels the calmest? Tell us 👇🏾

This conversation is for education and encouragement and is not medical advice.

HOPE Chat Live | Season 4, Episode 5: The Art of Gathering
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #Neurodesign #InteriorDesign #DesignPsychology #HomeDesign #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *Which room in your home feels the calmest, and why? 🧠*

### Short 2 · `S4E5-short2-why-some-rooms-stress-you-out.mp4`

```text
Why Beautiful Rooms Can Stress You Out 😰
```

```text
Ever walked into a gorgeous room and thought "I gotta go"? 😰 Neurodesigner Erica McLain on the room that's "tuned for you," the one that isn't, and why you can love a lot of objects at someone else's house and still want a quiet, simple one at home.

Full conversation (HOPE Chat Live S4 E5, host Andrea Harrison): FULL_EPISODE_LINK
Follow Erica: https://www.instagram.com/livingluxlab · https://www.instagram.com/ericamclain

Have you ever left a room because it felt like too much? 👇🏾

HOPE Chat Live | Season 4, Episode 5: The Art of Gathering
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #Neurodesign #SensoryOverload #HomeDecor #InteriorDesign #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *Would you rather have a lot of things in your home, or a little? 🏠*

### Short 3 · `S4E5-short3-overstimulated-at-the-family-table.mp4`

```text
Overstimulated at the Family Table? Do This 🎄
```

```text
"Excuse me, I'm going to take a pause" shouldn't get "girl, child, sit your butt right down." 😅 Erica McLain on feeling overstimulated at holiday gatherings, why it's okay to honor yourself, step outside (even to your car) and come back, and host Andrea Harrison's one-line tip: "If you feel that way, step away."

Full conversation (HOPE Chat Live S4 E5, host Andrea Harrison): FULL_EPISODE_LINK
Follow Erica: https://www.instagram.com/livingluxlab · https://www.instagram.com/ericamclain

Do you step away at family gatherings? Tell us where you go 👇🏾

This conversation is for education and encouragement and is not medical advice.

HOPE Chat Live | Season 4, Episode 5: The Art of Gathering
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #HolidayStress #Overstimulated #FamilyGatherings #SelfCare #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *Where do you go when the family table gets to be too much? 🚗*

### Short 4 · `S4E5-short4-make-a-loud-house-quieter.mp4`

```text
Holiday Dinner Too Loud? Fix It With This 🔊
```

```text
Loud holiday table? 🔊 Erica McLain's three fixes: create conversation zones (a pair of chairs here, a table for four there), put a tablecloth down to dampen the noise (and add anything plush), and watch the music volume so every group isn't talking over the next.

Full conversation (HOPE Chat Live S4 E5, host Andrea Harrison): FULL_EPISODE_LINK
Follow Erica: https://www.instagram.com/livingluxlab · https://www.instagram.com/ericamclain

What's the loudest part of your holiday? 👇🏾

HOPE Chat Live | Season 4, Episode 5: The Art of Gathering
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #HolidayHosting #ThanksgivingTips #HostingTips #HomeDesign #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *Save this one for Thanksgiving. 🦃 What's your best hosting tip?*

### Short 5 · `S4E5-short5-more-than-five-senses.mp4`

```text
You Have More Than 5 Senses 👀 Neurodesigner Explains
```

```text
"In grade school they taught you we have five senses… depending on who you ask, up to 53." 👀 Neurodesigner Erica McLain on the senses you don't hear about (balance, orientation, and how you feel inside) and why they change the way you should set up a room.

Full conversation (HOPE Chat Live S4 E5, host Andrea Harrison): FULL_EPISODE_LINK
Follow Erica: https://www.instagram.com/livingluxlab · https://www.instagram.com/ericamclain

Did you know about the sense that tells you how you feel inside? 👇🏾

This conversation is for education and encouragement and is not medical advice.

HOPE Chat Live | Season 4, Episode 5: The Art of Gathering
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #Neurodesign #Senses #Interoception #DesignPsychology #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *Which sense do you rely on most? 👂*

### Short 6 · `S4E5-short6-auntie-joni-vs-cousin-larry.mp4`

```text
Auntie Joni vs Cousin Larry? Use Place Cards 😅
```

```text
"If you know Auntie Joni is fighting with Cousin Larry, put the place cards down. Be the host. You direct traffic." 😅 Erica McLain's holiday-table fix, plus Andrea Harrison's idea for an aunt-and-uncle room (careful which auntie and uncle you put together).

Full conversation (HOPE Chat Live S4 E5, host Andrea Harrison): FULL_EPISODE_LINK
Follow Erica: https://www.instagram.com/livingluxlab · https://www.instagram.com/ericamclain

Who would you seat far, far away this year? 👇🏾 (No names. We know who they are.)

HOPE Chat Live | Season 4, Episode 5: The Art of Gathering
BOLD. BRILLIANT. BEAUTIFUL.

#HOPEChatLive #HolidayHosting #FamilyDrama #Thanksgiving #HostingTips #Shorts

🎙️ New to streaming or looking to level up? Check out StreamYard and get $10 discount! 😍 https://streamyard.com/pal/d/6617350173425664
```

Pinned comment: *Place cards: yes or no? 😅*
