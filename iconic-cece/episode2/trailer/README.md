# ICONIC: HER STORY · Episode Two · 30-second trailer ("sizzle")

Made for the magazine team's ask: *"Can you provide a sizzle. 30 second tease that can share via social."* Built entirely in code (Python + OpenCV + ffmpeg) from the episode's own stills and clips; no generated imagery.

| File (in `renders/`, git-ignored like all MP4s) | Use |
|---|---|
| `ICONIC-E02-trailer-30s_16x9.mp4` (1920×1080, 33 MB) | YouTube, X, LinkedIn, Facebook |
| `ICONIC-E02-trailer-30s_9x16.mp4` (1080×1920, 35 MB) | Reels, TikTok, YouTube Shorts |
| `ICONIC-E02-trailer-30s_1x1.mp4` (1080×1080, 23 MB) | Instagram / Facebook feed |
| `ep2_trailer_thumbnail_A.jpg`, `_B.jpg` (1280×720) | YouTube thumbnail (A recommended) |
| `trailer/ICONIC-E02-trailer-30s.en.srt`, `.vtt` | caption file for platforms that take one |
| `trailer/youtube.md` | title, description, hashtags |

All three: exactly 30.000 s (900 frames at 30 fps), H.264, AAC 256 kbps, **−14.0 LUFS**, true peak −1.5 dBTP. The words are also burned in as kinetic type (most social viewing is muted), so the caption file is optional.

## The cut

| Time | Picture | Sound |
|---|---|---|
| 0:00–0:08.8 | Four close portraits of Viola Davis; "What does it mean to be SEEN?" | Theme (instrumental version: its swell and first groove). Cheryl Pullins: "What does it mean to be seen? Not simply noticed, not simply recognized, but truly seen." |
| 0:08.8–0:18.6 | **The drop**: film and ceremony footage cut on the beat (*Doubt*, *The Help*, *How to Get Away with Murder*, *Fences*, *The Woman King*); TONY · EMMY · OSCAR · GRAMMY on four beats; four quick cuts into the breakdown | Theme (vocal version): the sung hook "Unapologetically iconic" |
| 0:18.6–0:22.1 | Drained, quiet: Viola's own interview words | Viola Davis: "…you are invisible." / "Nobody sees you." |
| 0:22.1–0:27.65 | Four portraits, building | The return and build of the song; Cheryl: "…finally recognizing the power of the woman you have always been." |
| 0:27.65–0:30 | End card: ICONIC | HER STORY, "Bold. Brilliant. Beautiful.", Presented by HOPE Media Group · EPISODE TWO · VIOLA DAVIS · The Power of Being Seen | The song's own final hit and ring-out |

**Music: the official theme, "She Is Unapologetically Iconic."** The first 8.8 s are the instrumental version (file 1.81–10.61 s); at the bar line the vocal version takes over from its final chorus (file 161.11 s) and plays to the song's own ending. The two versions are never layered, because their timing drifts apart; the join was set from the kick-drum grid measured in both files, so the drop lands on a downbeat. A quiet riser and impacts glue the cuts; the music is ducked 12 dB under every voice. Voices use the same cleaning chain and level as the film.

## Choices to know about

* **Pauses were shortened, never words.** Cheryl's pause after "seen?" (0.9 s to 0.5 s) and Viola's pause between "invisible." and "Nobody sees you." (1.35 s to 0.3 s) so the lines fit the music. The cut in Viola's pause is hidden by a dip through black.
* **No face but hers on screen.** In the source interview the picture cuts to the interviewer while Viola says "Nobody sees you." The trailer stays on Viola (a still, then her face on the last word).
* **No date.** The trailer states no premiere date or episode link; add them in the description once they exist (`youtube.md` has a marked spot).
* **9:16 and 1:1 are separate renders**, not crops of the 16:9: stills fill the frame, clips sit in a feathered 4:5 window over their own blurred plate (the 720p sources would be enlarged 2.7× otherwise), type sits clear of the app UI at the bottom. In 9:16 and 1:1 the "truly seen" moment uses a direct-gaze portrait instead of the book-cover close-up (which would show its printed title).

## Please check before publishing

1. **Photo and clip rights.** The same position as the full episode: the Drive notes call the photographs "research links only" and the library's SOURCES.md rests on the project brief's fair-use position. A trailer is promotion, a more sensitive use than commentary, so confirm clearance before posting. Sources used: stills from the supplied library and the Drive folder 02; the *Finding Me* memoir cover (a publisher's product image); film clips from *Doubt*, *The Help*, *Fences*, *How to Get Away with Murder* and *The Woman King*; the 2015 Emmy Awards and 2017 Academy Awards broadcasts (their network/Academy logos are visible in the corner); a Yahoo News interview via the Goalcast compilation (Viola's words).
2. **Which still is which.** TONY sits over a *Fences* stage photograph, GRAMMY over a portrait; the words name her awards, they do not claim the picture is from that event.
3. **Listen once.** Levels, ASR sync (every word within ~0.2 s of plan, no stray word fragments) and frames were checked; I could not listen to it. Check the join at 0:08.8 and the voice-to-music balance.

## Rebuild

```bash
python3 episode2/tools/mix_trailer.py                                   # -> $ICONIC_WORK/ep2/trailer_mix.wav (needs ep2/audio, ep2/clips/IV1.wav, sting/music/official)
python3 episode2/tools/trailer.py --fmt 16x9 --out silent_16x9.mp4     # also 9x16, 1x1; --stills t1,t2 --outdir d dumps frames for QA
ffmpeg -i silent_16x9.mp4 -i trailer_mix.wav -c:v libx264 -preset medium -crf 20 -maxrate 11M -bufsize 22M -pix_fmt yuv420p -g 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -map 0:v -map 1:a -t 30 ICONIC-E02-trailer-30s_16x9.mp4
python3 episode2/tools/make_trailer_captions.py episode2/trailer         # SRT + VTT
python3 episode2/tools/make_thumb_trailer.py A renders/ep2_trailer_thumbnail_A.jpg    # thumbnail (A or B)
```

`episode2/tools/trailer_spec.py` is the whole edit as data (shots with sources and focus points, text, flashes, music join points, voice cut points).
