# ICONIC: HER STORY · Episode Four · 30-second trailer ("sizzle")

The Episode Four companion to the Episode Two and Three sizzles: the same 30-second form, music cut and brand, dressed like the episode thumbnail (plum field, pine garland with ornaments, cream and gold type). It was built entirely in code (Python, OpenCV and ffmpeg) from the episode's own photographs and clips, with no generated imagery and no generated sound.

| File | Use |
|---|---|
| `renders/ICONIC-E04-trailer-30s_16x9.mp4` (1920×1080) | YouTube, X, LinkedIn, Facebook |
| `renders/ICONIC-E04-trailer-30s_9x16.mp4` (1080×1920) | Reels, TikTok, YouTube Shorts |
| `renders/ICONIC-E04-trailer-30s_1x1.mp4` (1080×1080) | Instagram and Facebook feed |
| `renders/ep4_trailer_thumbnail.jpg` (1280×720); `.png` lossless; `_16bit.png` master | YouTube thumbnail: the supplied Episode Four look with your photo of B. Smith (orange sweater) cut out and the chip "TRAILER · EPISODE FOUR" |
| `trailer/ICONIC-E04-trailer-30s.en.srt`, `.vtt` | Caption files, for platforms that accept them |
| `trailer/youtube.md` | Title, description and hashtags |

**Specs (all three files).** Exactly 30.000 s (900 frames at 30 fps), H.264 video, AAC 256 kbps audio, −14.0 LUFS, true peak at or below −1.5 dBTP.

**Captions.** The spoken words are also burned in as kinetic type, so the trailer works muted and the caption files are optional.

## The cut

| Time | Picture | Sound |
|---|---|---|
| 0:00–0:08.8 | Three holiday moments from *B. Smith's Christmas Style* and *Thanksgiving Style* (2004). On screen: "There's something special ABOUT THE HOLIDAY SEASON." / "It's a time when we gather AROUND THE TABLE," / "reconnect with THE PEOPLE WE LOVE," | Theme (instrumental), rising to the drop. The host: "There's something special about the holiday season. It's a time when we gather around the table, reconnect with the people we love," |
| 0:08.8–0:18.6 | **The drop.** Photographs and clips cut on the beat, with four on-screen words: MODEL · RESTAURATEUR · TV HOST · AUTHOR (TV HOST over a clip of *B. Smith with Style*; AUTHOR over the cover of *B. Smith Cooks Southern-Style*) | Theme (vocal): the sung hook "Unapologetically iconic" |
| 0:18.6–0:22.1 | One portrait, cooled, pushing in slowly | **B. Smith**, in her own voice (NPR *Weekend Edition Sunday*, 2009): "…a map, and then you take that map and you go where you want to go with it." |
| 0:22.1–0:27.65 | Portraits, a holiday clip and a table photograph, building | The return and build of the song. The narration: "…a sense of occasion, and a place in the story of how we live." |
| 0:27.65–0:30 | End card: ICONIC \| HER STORY · Bold. Brilliant. Beautiful. · Presented by HOPE Media Group · EPISODE FOUR · B. SMITH · A Place at the Table | The song's own final hit, with festive bells |

**Music.** The official theme, "She Is Unapologetically Iconic", uses the same join as the Episode Two and Three trailers:
- Instrumental from 0:00 to 0:08.8.
- At the bar line, the vocal version's final chorus takes over and plays to the song's own ending.
- The two versions are never layered.
- The music is ducked by 12 dB under every voice.

**Sound effects.** Five real catalogue sounds (Epidemic Sound, downloaded through Higgsfield `search_sound_effects` / `download_sound_effect` for this video; none generated): a riser into the drop, a low boom at the drop, the return and the end card, a soft whoosh into the quote, festive bells and a twinkle on the end card. All are set well under the music and the voices.

## Choices to know about

**Every voice cut is a whole phrase, as recorded.**
- The host's three opening phrases are consecutive in her cold open ("There's something special about the holiday season. It's a time when we gather around the table, reconnect with the people we love, prepare…"). The third cut stops in the silence before "prepare", so the line ends on a comma, as in the caption.
- B. Smith's words start mid-sentence in the recording ("…a map, and then you take that map…"); the caption marks this with an ellipsis. Her voice is levelled to the narration (+6.7 dB; the 2009 radio file is quiet).
- The closing narration is the end of a longer sentence ("…a sense of occasion, and a place in the story of how we live."); the caption starts with an ellipsis.

**The on-screen words are facts from the episode.** MODEL (the magazine covers, shown here with the 1982 *ESSENCE* cover), RESTAURATEUR (her restaurants, shown with a New York restaurant awning), TV HOST (*B. Smith with Style*, shown with a clip from the series) and AUTHOR (*Entertaining and Cooking for Friends*, *Rituals and Celebrations*, *B. Smith Cooks Southern-Style*, as named in the episode) are all described in the narration and `SOURCES.md`.

**No date.** The trailer states no premiere date or link. Add them in the description (`youtube.md` has a marked spot).

**The 9:16 and 1:1 versions are separate renders, not crops.** The framing was set per format so B. Smith stays in frame, and the garland and ornaments are placed so they never cross a face or the text.

**The thumbnail uses your supplied photo.** The B. Smith portrait (orange sweater) was cut out in code (colour-line matting, with the hair edge cleaned of the old background) and placed on the plum field. The trailer's end card and every frame use the same garland as the thumbnail.

## Checked

- **Text.** Every text moment was checked in all three formats at full size: nothing clipped, no two overlays at once, no text over faces.
- **Garland.** Ornaments were moved to the frame edges after the first pass (one hung over a face).
- **Audio.** Loudness −14.0 LUFS integrated, true peak −2.2 dBTP, duration 30.000 s; the mix was rebuilt once to move the third voice cut into silence.
- **Not done: listening.** I could not listen to the result. Check the join at 0:08.8, the level of B. Smith's NPR line, and the festive bells on the end card.

## Please check before publishing

1. **Rights.** The position is the same as for the full episode; see `../README.md` and `../SOURCES.md`. A trailer is promotion, which is a more sensitive use than commentary. Clips used: *B. Smith's Christmas Style* (2004), *B. Smith's Thanksgiving Style* (2004), *B. Smith with Style* (1998 and episode 409), NPR *Weekend Edition Sunday* (2009, audio only), and stills credited to ESSENCE, Anthony Barboza / Getty Images, Lisa Hancock / WireImage, Omar Tobias Vega / Getty Images and the HOPE Media Group photo archive.
2. **Listen once** (see above).

## Rebuild

```bash
python3 episode4/tools/mix_trailer4.py                                    # -> $ICONIC_WORK/ep4/trailer/trailer_mix.wav
python3 episode4/tools/trailer4.py --fmt 16x9 --out silent_16x9.mp4      # also 9x16, 1x1; --stills t1,t2 --outdir d dumps QA frames
ffmpeg -i silent_16x9.mp4 -i trailer_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t 30 ICONIC-E04-trailer-30s_16x9.mp4
python3 episode4/tools/make_trailer_captions4.py episode4/trailer         # SRT + VTT
python3 episode4/tools/make_thumb_trailer4.py renders/ep4_trailer_thumbnail.jpg
```

`episode4/tools/trailer4_spec.py` holds the whole edit as data: shots with their sources and focus points, text, flashes, sound effects, music join points and voice cut points.
