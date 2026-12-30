# HOPE Chat Live · S4E8 · Eight Shorts (hook, hold, payoff)

Eight 38-54 s Shorts from *The Art of Giving* (host Andrea Harrison, guest Brigadier General (Ret.) Twanda Young), in the "Spotlight" layout of the S4E6 and S4E7 Shorts: the speaker fills the width in a big card (safe zone x 64-950, y 250-1520, whole heads), the listener is a round bubble (300 px, whole head from hair to chin, name chip below the circle) set low, on the card's bottom-right corner (y 990-1290), so it covers only the speaker's shoulder and chair, never the face; headline on top that is swapped at every turn of the story, word-synced captions (moved down to y 1335-1520 to clear the circle) with hero lines, Apple emoji stickers. Final files: `renders/S4E8-short<N>-<slug>.mp4` (not in git; videos live on Google Drive). YouTube copy: [`youtube.md`](youtube.md).

| # | Short | Takes (episode time) |
|---|---|---|
| 1 | "What's your name?": then act like one | 22:35 - 23:13, 23:32 - 23:46 |
| 2 | I flopped taking command of 500 people | 31:56 - 32:05, 32:27 - 32:36, 32:44 - 32:58, 33:35 - 33:57 |
| 3 | Perfectionism: the silent killer of leadership | 15:02 - 15:08, 15:12 - 15:20, 15:46 - 16:01, 16:03 - 16:16, 16:29 - 16:33 |
| 4 | When someone demeans you: stop running | 28:16 - 28:28 (Andrea), 28:29 - 28:37, 28:59 - 29:16, 29:20 - 29:29 |
| 5 | Giving from a place of lack | 51:55 - 52:09 (Andrea), 52:30 - 53:10 |
| 6 | Who is your Doris Woods? | 47:25 - 47:28, 47:33 - 47:56, 47:56 - 48:10, 48:34 - 48:40 |
| 7 | The unicorn and the crickets | 39:14 - 39:26, 39:38 - 39:44, 39:48 - 40:13 |
| 8 | Never give anyone the key to your destiny | 59:30 - 60:07 |

## No frozen guest

General Young's picture freezes in stretches of the recording (about 10% of frames; it refreshes every second or two). The takes were chosen on `tools/freeze_scan.py`'s map: **in every guest take her picture is live** (checked in `takes.json`: no `freeze` window on any guest take). In the two takes with Andrea speaking (Short 4's opening, Short 5's opening) her bubble steps aside while she is frozen (`prepare.py` finds the stretches and writes them to `takes.json` as `freeze`; `lib.write_index` hides the bubble).

## Hook, hold, payoff

Each Short opens on a question or the most surprising line (spoken and as the headline from frame 0), moves in short takes with a new headline at every turn (a re-hook), and ends on the line that answers it. Left out on purpose: her business and programme details, the apology to 500 people (in the full episode), contact details, sponsor read (see `youtube.md`).

## Cuts, voice, music

- **Cut points** sit in real pauses on the audio (`tools/cuts.py`); every take was checked by transcribing the cut audio again and comparing it with the transcript (`tools/verify.py`, no leaked or clipped words at any take edge; 94-100% matches, the rest are Parakeet mishearing "Oxymoronic" and the like, where the captions use the transcript's words). Short 6 opens inside a sentence ("But the first story in that book says, [Who is your Doris Woods?]"); that cut point is set by hand in `tools/defs.py` (`OVERRIDES`). Short 7's "70. K" is one caption word, "$70K" (`tools/words_align.py` `JOIN`).
- **Voice:** the same chain as the S4E6 Shorts; every take gain-matched to −19 LUFS; master −14 LUFS.
- **Music:** the 45 s **ElevenLabs Music v2.5** instrumental in `music/` (the one used for the S4E6 and S4E7 Shorts), set 18 LU under the voice, ducked under speech and faded out at the end by `remix_all.sh` (`tools/music_swap.py`); the coded bed stays as `music_coded.m4a`.

## Rebuild

```bash
# once: ../.cache/episode.mp4 = the StreamYard export, ../transcripts/episode.json (tools/transcribe.py), ../tools/freeze_scan.py, ../tools/make_env.py
# emoji (not in git): npm i emoji-datasource-apple@15 in a scratch folder, then EMOJI_PKG=<that>/node_modules/emoji-datasource-apple python3 -I shorts/tools/emoji.py
python3 -I shorts/tools/prepare.py     # guest_big / host_big / guest_sq / host_sq .mp4 + voice.m4a (takes: tools/defs.py)
PARAKEET_DIR=... python3 -I shorts/tools/verify.py
python3 -I shorts/tools/build.py       # hooks, re-hooks, emoji: tools/build.py CFG
shorts/render_all.sh 1 2 3 4 5 6 7 8 && shorts/remix_all.sh
```
