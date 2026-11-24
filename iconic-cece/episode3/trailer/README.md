# ICONIC: HER STORY · Episode Three · 30-second trailer ("sizzle")

This is the Episode Three companion to the Episode Two sizzle: the same 30-second form, music cut and brand. It was built entirely in code (Python, OpenCV and ffmpeg) from the episode's own stills and clips, with no generated imagery.

| File | Use |
|---|---|
| `renders/ICONIC-E03-trailer-30s_16x9.mp4` (1920×1080) | YouTube, X, LinkedIn, Facebook |
| `renders/ICONIC-E03-trailer-30s_9x16.mp4` (1080×1920) | Reels, TikTok, YouTube Shorts |
| `renders/ICONIC-E03-trailer-30s_1x1.mp4` (1080×1080) | Instagram and Facebook feed |
| `renders/ep3_trailer_thumbnail.jpg` (1280×720); `.png` lossless; `_16bit.png` master | YouTube thumbnail: the approved Episode Three layout (F) with the chip "TRAILER · EPISODE THREE" |
| `trailer/ICONIC-E03-trailer-30s.en.srt`, `.vtt` | Caption files, for platforms that accept them |
| `trailer/youtube.md` | Title, description and hashtags |

**Specs (all three files).** Exactly 30.000 s (900 frames at 30 fps), H.264 video, AAC 256 kbps audio, −14.0 LUFS, true peak at or below −1.5 dBTP.

**Captions.** The spoken words are also burned in as kinetic type, so the trailer works muted and the caption files are optional.

## The cut

| Time | Picture | Sound |
|---|---|---|
| 0:00–0:08.8 | Four portraits across her life: the HOPE portrait, a 1970s publicity photo, *The Jeffersons*, and the 2024 Emmys red carpet. On screen: "WHAT DOES IT TAKE to become unforgettable?" | Theme (instrumental). Cheryl Pullins: "What does it take to become unforgettable? … Marla Gibbs didn't follow Hollywood's traditional timeline. … talent has no expiration date." |
| 0:08.8–0:18.6 | **The drop.** *The Jeffersons*, *227*, *Live in Front of a Studio Audience* (ABC, 2019), the 2024 Emmys and the 2021 Walk of Fame ceremony, cut on the beat. Four on-screen words: FLORENCE · MARY · EMMY NOMINEE · WALK OF FAME | Theme (vocal): the sung hook "Unapologetically iconic" |
| 0:18.6–0:22.1 | A portrait pushing in, cooled, dipping through black between sentences | **Marla Gibbs**, in her own voice (PBS American Masters, 2015): "Do you think it's too late?" / "Are you still breathing?" / "Then it's not too late." |
| 0:22.1–0:27.65 | Four portraits, building | The return and build of the song. Cheryl: "…a woman whose story reminds us that it's never too late." |
| 0:27.65–0:30 | End card: ICONIC \| HER STORY · Bold. Brilliant. Beautiful. · Presented by HOPE Media Group · EPISODE THREE · MARLA GIBBS · It's Never Too Late | The song's own final hit |

**Music.** The official theme, "She Is Unapologetically Iconic", uses the same join as the Episode Two trailer:
- Instrumental from 0:00 to 0:08.8.
- At the bar line, the vocal version's final chorus takes over and plays to the song's own ending.
- The two versions are never layered.
- The music is ducked by 12 dB under every voice.

## Choices to know about

**Every voice cut is a whole sentence or phrase, as recorded.**
- Cheryl's three opening lines come from different places in her cold open (0:00, 0:50 and 0:57), joined in that order. "…talent has no expiration date" is part of a longer sentence ("she proved that talent has no expiration date, that reinvention…"). The caption marks this with an ellipsis.
- Marla's pauses between her sentences were shortened. Her own short "She said, Yeah." between the last two sentences was left out. The cuts are hidden by dips to black.

**Marla is retelling a conversation.** In the interview she quotes someone asking her "Do you think it's too late?", then gives her answers. All three sentences are in her voice. The quote marks and the MARLA GIBBS credit show that these are her words.

**The on-screen words are facts from the episode script.** EMMY NOMINEE refers to her five Primetime Emmy nominations; she did not win. WALK OF FAME refers to her star, received in 2021. The words name her, not the event in the picture under them.

**No date.** The trailer states no premiere date or link. Add them in the description (`youtube.md` has a marked spot).

**The 9:16 and 1:1 versions are separate renders, not crops.**
- In 9:16, stills fill the frame, and clips sit in a feathered 4:5 window over their own blurred plate.
- In both, the framing was set per format so Marla stays in frame and no text sits over a face.

## Checked

- **Text.** Every text moment was checked in all three formats: nothing clipped, no two overlays at once, and no text over faces. The end card was checked too.
- **Sources.** Two shots were replaced in the first pass because the subject fell out of the 9:16 crop. One clip was cropped 4 % to remove a caption fragment ("s") from the source.
- **Audio.** Loudness is −14.0 LUFS integrated, and the duration is 30.000 s.
- **Not done: listening.** I could not listen to the result. Check the join at 0:08.8, and check the level of Marla's interview audio: it comes from a 2015 web copy and was raised 6.8 dB.

## Please check before publishing

1. **Rights.** The position is the same as for the full episode; see `../MEDIA_USED.md`. A trailer is promotion, which is a more sensitive use than commentary. Clips used:
   - Entertainment Tonight: *TV Greats* and *Hollywood Tales*, with *The Jeffersons* scenes;
   - ABC's *Live in Front of a Studio Audience* (2019);
   - the 75th Primetime Emmy Awards (2024);
   - ET's 2024 Emmys red carpet;
   - ABC7's Walk of Fame report (2021);
   - the PBS American Masters interview (2015);
   - stills from the supplied library.
2. **Listen once** (see above).

## Rebuild

```bash
python3 episode3/tools/mix_trailer3.py                                    # -> $ICONIC_WORK/ep3/trailer_mix.wav
python3 episode3/tools/trailer3.py --fmt 16x9 --out silent_16x9.mp4      # also 9x16, 1x1; --stills t1,t2 --outdir d dumps QA frames
ffmpeg -i silent_16x9.mp4 -i trailer_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t 30 ICONIC-E03-trailer-30s_16x9.mp4
python3 episode3/tools/make_trailer_captions3.py episode3/trailer         # SRT + VTT
python3 episode3/tools/make_thumb3.py T renders/ep3_trailer_thumbnail.jpg  # thumbnail (layout F, trailer chip)
```

`episode3/tools/trailer3_spec.py` contains the whole edit as data: shots with their sources and focus points, text, flashes, music join points and voice cut points.
