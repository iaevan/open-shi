# HOPE Chat Live · S4E7 · Eight Shorts (hook, hold, payoff)

Eight 36-47 s Shorts from *The Art of Simplicity* (host Andrea Harrison, guest Dr. Kudzai Dombo), in the "Spotlight" layout of the S4E6 Shorts: the speaker fills the width in a big card (safe zone x 64-950, y 250-1520, whole heads), the listener is a round bubble on its corner, headline on top that is swapped at every turn of the story, word-synced captions with hero lines, Apple emoji stickers. Final files: `renders/S4E7-short<N>-<slug>.mp4` (not in git; videos live on Google Drive). YouTube copy: [`youtube.md`](youtube.md).

| # | Short | Takes (episode time) |
|---|---|---|
| 1 | An OBGYN missed her own perimenopause | 3:54 - 4:03, 4:03 - 4:09, 5:23 - 5:38, 5:46 - 5:57 |
| 2 | Does menopause look different for Black women? | 10:28 - 10:34, 10:46 - 10:50, 11:13 - 11:28, 13:28 - 13:40 |
| 3 | Hysterectomy and menopause | 7:45 - 7:54, 7:55 - 7:58, 8:16 - 8:36, 9:31 - 9:46 |
| 4 | Why midlife weight goes to your belly | 17:58 - 18:04, 19:07 - 19:20, 19:51 - 20:04, 21:44 - 21:54 |
| 5 | 30 symptoms: is it menopause? | 25:03 - 25:20, 26:15 - 26:20, 26:20 - 26:42 |
| 6 | When your doctor dismisses your symptoms | 14:28 - 14:32, 14:44 - 14:52, 15:30 - 15:40, 15:53 - 16:00, 17:11 - 17:23 |
| 7 | Am I going crazy, or is it menopause? | 42:19 - 42:26, 42:27 - 42:32, 42:51 - 43:00, 43:17 - 43:32 |
| 8 | Menopause: the best time of your life | 58:54 - 59:05, 59:08 - 59:30, 59:42 - 59:50 |

## No frozen guest

Dr. Kudzai's picture freezes in short stretches of the recording (about 9% of frames; it refreshes every second or two). The takes were chosen on `tools/freeze_scan.py`'s map: **in every guest take her picture is live**. In the host's question takes her bubble steps aside while she is frozen (`prepare.py` finds the stretches and writes them to `takes.json` as `freeze`; `lib.write_index` hides the bubble). The finished Shorts were checked: the big card shows the planned speaker in every sample (1,496 of 1,496).

## Hook, hold, payoff

Each Short opens on a question or the most surprising line (spoken and as the headline from frame 0), moves in short takes with a new headline at every turn (a re-hook), and ends on the line that answers it. Left out on purpose: the hormone-therapy answers, GLP-1 medications and the bleeding and anemia numbers (see `youtube.md`).

## Cuts, voice, music

- **Cut points** sit in real pauses on the audio (`tools/cuts.py`); six takes that leaked the next word ("and", "because", "and so") or a stray "yeah" got hand-set out-points in `tools/defs.py` (`OVERRIDES`), found by transcribing the first and last 1.3 s of every take. The cut audio is compared with the transcript in `tools/verify.py` (96-100% matches).
- **Voice:** the same chain as the S4E6 Shorts; every take gain-matched to −19 LUFS; master −14 LUFS.
- **Music:** the 45 s **ElevenLabs Music v2.5** instrumental in `music/` (the one used for the S4E6 Shorts), set 18 LU under the voice, ducked under speech and faded out at the end by `remix_all.sh` (`tools/music_swap.py`); the coded bed stays as `music_coded.m4a`.

## Rebuild

```bash
# once: ../.cache/episode.mp4 = the StreamYard export, ../transcripts/episode.json (tools/transcribe.py), ../tools/freeze_scan.py, ../tools/make_env.py
python3 -I shorts/tools/prepare.py     # guest_big / host_big / guest_sq / host_sq .mp4 + voice.m4a (takes: tools/defs.py)
PARAKEET_DIR=... python3 -I shorts/tools/verify.py
python3 -I shorts/tools/build.py       # hooks, re-hooks, emoji: tools/build.py CFG
shorts/render_all.sh 1 2 3 4 5 6 7 8 && shorts/remix_all.sh
```
