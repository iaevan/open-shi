# HOPE Chat Live · S4E6 · Six Shorts (hook, hold, payoff)

Six vertical Shorts (1080×1920) from **The Art of Owning Your Brilliance** (host Cheryl Pullins, guest Felicia Davis), planned from the one Short that did best, "Why You Wake Up Between 1 and 4 AM Every Night 😴", and built in a new layout. YouTube copy: [`youtube.md`](youtube.md). Videos are not in git (Drive).

## What the winning Short did (inferred: I can't see its retention graph, so check it in Studio)

- **The first spoken second was the question.** "A lot of women wake up between one and four every single morning…" is a specific, relatable pain with a number in it: a viewer who recognises it is hooked before any context.
- **Text, voice and sound all hooked at once** (headline on frame 0, a boom, the line itself), so there was no warm-up.
- **Short takes, no drag**, each one moving the answer forward (the replaying mind, "start at night", the phone).
- **The payoff was the ending** ("if you want a calm morning, start at night"), not a sign-off.

## What changed (your three levers)

| Lever | What I did |
|---|---|
| Hook | Every Short opens on a question or an open loop in the first line and the headline (frame 0 = cover): "ONE MORE YEAR… UNTIL THIS 🚨", "ENFORCING THEM?", "WHAT ARE YOU PUTTING ON PAUSE?". Formats reused: "stop doing X", "the real reason", before/after, a number. Visual + verbal + text + audio all land in the first second. |
| Build-up | 26–46 s, takes of 4–22 s, nothing that explains the hook twice. **Re-hook at every turn:** the headline is swapped for a new line (new promise) with a swipe and a hit, the speaker card punches in on every cut, the listener bubble pops, hero lines slam. Not on a timer, only where the story turns, so it never feels busy. |
| Payoff | The last thing you hear answers the question (Short 1 ends on "so busy being busy that I wasn't noticing them", 2 on "our words matter", 3 on "speak it from a very powerful place", 4 on the honest answer, 5 on "this is what I said", 6 on "what's the first step"). Tail is 0.25 s; the "Full episode · link below" pill only covers the brand row at the top for the last 2.6 s. |

## The six

| # | Short | Hook | Length |
|---|---|---|---|
| 1 | `one-more-year-two-strokes` | "ONE MORE YEAR" … UNTIL THIS | 40 s |
| 2 | `who-is-that-my-own-voice` | HER OWN VOICE SOUNDED LIKE A STRANGER | 38 s |
| 3 | `why-prepared-women-still-freeze` | PREPARED. TALENTED. STILL FREEZE? | 46 s |
| 4 | `are-you-enforcing-your-boundaries` | EVERYONE SAYS THEY HAVE BOUNDARIES. ENFORCING THEM? | 43 s |
| 5 | `stop-over-explaining-yourself` | STOP OVER-EXPLAINING YOURSELF | 46 s |
| 6 | `stop-putting-it-on-pause` | WHAT ARE YOU PUTTING ON PAUSE? | 37 s |

Left out: the stake-in-the-ground and "every seat has a leader" passages (good, but not a question), and the stretches broken by the guest's connection drops.

## The "Spotlight" layout (new)

Safe zone: x 64-950, y 250-1520. The speaker fills the width in a big card (886×430, the whole head and shoulders, above the Zoom name label); the listener is a round bubble on the card's corner (so reactions stay on screen); the captions are bigger (96 px, hero lines 120 px) and sit below; the headline on top changes with the story. Both people are cropped with room above the hair and below the chin.

## Rebuild

```bash
python3 -I shorts/tools/make_env.py; python3 -I shorts/tools/emoji.py
python3 -I shorts/tools/prepare.py     # guest_big / host_big / guest_sq / host_sq .mp4 + voice.m4a  (takes: tools/defs.py)
PARAKEET_DIR=... python3 -I shorts/tools/verify.py
python3 -I shorts/tools/build.py       # hooks, re-hooks, emoji: tools/build.py CFG
shorts/render_all.sh && shorts/finish_mix.sh <id> <slug> 0.55
```

## Tried and not used: Reel 1 in a split-screen + cutaways style (no HyperFrames)

`tools/reel_edit.py` re-edits Short 1 in the stacked style of a reference reel: host on top, guest below (each 1080×636, inside the safe zone, whole heads), small black word pills at the seam, and full-frame or half-frame cutaway cards (cream paper grid, heavy Montserrat caps, Playfair italics, vector icons: calendar that flips on each "year", warning triangle, walk/talk/write pictograms, ECG line, signal bars, hourglass, eye). PIL draws every frame and ffmpeg encodes (`tools/fonts/` holds the two variable fonts).

**Why the cutaways:** Felicia's Zoom tile freezes from 30.09 s to the end (the whole third take; the audio carries on). `freezedetect` finds it; takes 1 and 2 are clean. The cards hide the stretch: a full card, then a half card (the host stays live on top, the guest's half is the card), then a full card, a half card and a full end card. The calendar card (4.6 s) and the "2 stress-induced strokes" card (13.4 s) are extra re-hooks in the clean part.

**Music:** ElevenLabs Music v2.5 (through Higgsfield, 45 s instrumental, 13 credits) replaces the bed written in code: it opens sparse and drops at about 10 s, under "…courage to do it. I ended up having two stress-induced strokes". Level 18 LU under the voice, ducked 3 dB under speech, faded over the last 1.6 s; Master −14 LUFS (two-pass loudnorm), sfx from `sfx_pro.py` underneath.

```bash
export REEL_WORK=/some/dir   # holds music_a.mp3 (the ElevenLabs track)
python3 -I shorts/tools/reel_edit.py all out.mp4     # panels -> video -> audio -> mux (about 4 min)
python3 -I shorts/tools/reel_edit.py still 5.6 14.5  # PNG stills of any frame while iterating
```

Copy: [`youtube-short1-v2.md`](youtube-short1-v2.md).

## Music (current): ElevenLabs bed on all six

The bed in `short*/assets/music.m4a` is now the ElevenLabs Music v2.5 track in `music/` (the old coded bed is kept as `music_coded.m4a`). `remix_all.sh` rebuilds each stem (`tools/music_swap.py`: 18 LU under the voice, ducked a few dB under speech, faded out over 1.6 s, slowed up to 3% for the two Shorts longer than the track) and re-mixes through `finish_mix.sh` to −14 LUFS; the picture is not re-rendered. The previous finals are in `renders/old-music/`.

## Source: the StreamYard export, and the frozen guest picture

The Shorts are cut from the StreamYard export (1280×720, 3.0 Mb/s; `.cache/episode.mp4`), not from the 0.6 Mb/s YouTube-sourced copy (`.cache/episode_youtube.mp4`): sharper, and the audio lines up with the old file to 0.02 s, so every cut point carried over.

In Shorts 1, 4 and 6 Felicia's picture is a still for several seconds while she talks (the recording refreshes it about every 2 s; both files show it, see [`../freeze-report.md`](../freeze-report.md)). `prepare.py` finds those windows from `tools/freeze_scan.py` and writes them to `takes.json` (`freeze`); `lib.write_index` then cuts the big card to **Cheryl's live shot** for the window (the guest bubble steps aside, and a long window punches in and out every ~3.4 s); `build.py` adds a swipe on each cut. Rebuild: `python3 -I ../tools/freeze_scan.py` (once per source file), then `prepare.py`, `verify.py`, `build.py`, `render_all.sh`, `remix_all.sh`.
