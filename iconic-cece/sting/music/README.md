# Music

## Official series theme - used in the intro and outro
`official/theme_vocal.m4a` ("Unapologetically Iconic", Suno, ~86 bpm, 3:03) and `official/theme_instrumental.mp3`
("She Is Unapologetically Iconic (Instrumental)", same arrangement, no vocals). `make_audio_official.py` cuts them:

| Video | Source | Cut | Why |
|---|---|---|---|
| Intro (8.4 s) | vocal version, 163.75 s -> 172.15 s | the final chorus: the sung hook "Un-a-pol-o-get-i-cal-ly I-CON-IC" three times (one every 2.8 s) | The title spells out on the words: ICONIC lands on the first "iconic", HER STORY on the second "unapologetically", the glint crosses on the second "iconic", the HOPE credit arrives on the third hook. Cut in the 0.25 s gap before the first "un" |
| Outro (12.8 s) | instrumental version, 169.85 s -> 182.65 s | last-chorus groove -> breakdown -> return -> final hit and ring-out | No voice over the end-screen elements; the end-screen frames appear in the breakdown and the return (6.1 s) and the final hit (11.5 s) get the last ring pulse |

How the cut points were found: ASR token timings (Parakeet) for the sung words, onset detection for the kicks and the final hit, and a check that
the cut intro really contains the hook at 0.3 / 3.0 / 5.8 s. The vocal and instrumental files share tempo and structure but are separate renders
(their offset drifts from +1.49 s to +1.54 s), so they are never layered - each video uses one file.

## Earlier placeholder music (not used now)
`alt/elevenlabs_*.mp3` - instrumental tracks generated with ElevenLabs Music v2.5 via Higgsfield (job ids in git history, commit 168b730).
