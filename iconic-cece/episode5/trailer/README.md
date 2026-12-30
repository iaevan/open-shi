# ICONIC: HER STORY · Episode Five · 30-second trailer

Unlike the earlier sizzles, this trailer is cut in Episode Five's own visual language:
- one light table, with a tailor's tape measure laid across it marking her ages;
- a loupe that magnifies the tape;
- catalogue labels on paper;
- a transcript slip that types her words as she speaks them;
- a double exposure whose window is a word;
- a gold rule stitched on by a sewing machine.

It runs on the episode's own world and renderer (`world5.py`, `render5.py`). The camera moves over the same table the episode is built on. It was made entirely in code (Python, OpenCV and ffmpeg), with no generated imagery and no reconstructed quotes. Every voice is a real recording.

| File | Use |
|---|---|
| `renders/ICONIC-E05-trailer-30s_16x9.mp4` (1920×1080) | YouTube, X, LinkedIn, Facebook |
| `renders/ICONIC-E05-trailer-30s_9x16.mp4` (1080×1920) | Reels, TikTok, YouTube Shorts |
| `renders/ICONIC-E05-trailer-30s_1x1.mp4` (1080×1080) | Instagram and Facebook feed |
| `renders/ep5_trailer_thumbnail.jpg` (1280×720); `.png` lossless; `_16bit.png` master | YouTube thumbnail: the episode thumbnail's light table with the chip "TRAILER · EPISODE FIVE" |
| `trailer/ICONIC-E05-trailer-30s.en.srt`, `.vtt` | Caption files, for platforms that accept them |
| `trailer/youtube.md` | Title, description, credits and hashtags |

**Specs (all three files).** Exactly 30.000 s (900 frames at 30 fps), H.264 video, AAC 256 kbps audio, −14.0 LUFS, true peak −1.5 dBTP.

**Captions.** The host's words are typed onto a paper strip as she says them, and Tina Knowles's words onto the transcript slip, so the trailer works with the sound off. The caption files add the sung line.

## The cut

| Time | Picture | Sound |
|---|---|---|
| 0:00–0:04.1 | The table light flickers on over the tape at 70. The loupe lands on 70. Label: "AT 70 · Cécred, her beauty brand · 2024" | The theme (instrumental verse) and a light switch. The host: "At seventy she helped launch a new beauty brand." |
| 0:04.1–0:07.9 | The camera glides along the tape to 71, where the *Matriarch* cover lies. Label: "AT 71 · Matriarch, her memoir · 2025" | "At seventy-one, she became a bestselling author." |
| 0:07.9–0:13.5 | The camera rewinds along the tape, blurred, to 32: the Headliners card (1986, Houston, Texas, age 32). The loupe lands on 32, and a gold ring is drawn round "Headliners" on the word "boss". The light dims. | "And long before the world knew Beyoncé, she was already a boss in her own right." The music goes silent for the instrumental's own stop bar (0:11.3–0:13.0). |
| 0:13.5–0:19.07 | **The drop.** Four cuts on the beat: <br>• Destiny's Child backstage. Label: "she designed their stage clothes" <br>• ICONIC as a double exposure, with footage inside the letters, labelled "Illustrative footage" <br>• The House of Deréon card, its rows typing on the beat <br>• The Beyoncé Cosmetology Center opening, 2010 | The vocal version's chorus: "Unapologetically iconic, her fire divine" |
| 0:19.07–0:22.7 | A transcript slip slides onto the table under the tape at 70 and types her words as she says them. The loupe returns to 70. | The song's break. **Tina Knowles** (*The Oprah Podcast*, reading from *Matriarch*): "I am 70 and I just learned that I am enough." |
| 0:22.7–0:26.74 | The camera pulls back over the table and the episode's prints and cards, zooming about the caption strip's lower edge (see below). | The song's return. The host: "Ladies, who says our best years have to be behind us?" |
| 0:26.74–0:30 | End card: EPISODE FIVE · TINA KNOWLES / *The Woman Behind the Matriarch*, a gold rule stitched on, the ICONIC HER STORY lockup, presented by HOPE Media Group | The song's own final hit; a sewing machine under the stitch |

**Music.** The official theme, "She Is Unapologetically Iconic". The two supplied versions are different arrangements, so they are never layered. They are joined only at bar lines:
- 0:00–0:13.5: the instrumental from 0:45.97, its verse and then its stop bar.
- 0:13.5–0:19.07: the vocal version from 0:57.96, the chorus line "Unapologetically iconic, her fire divine,".
- 0:19.07–0:30: the vocal version from 2:52.36: the last break, the return (0:21.16 here) and the final hit (0:26.74 here), decaying to silence.

Each join has a 30 ms equal-power crossfade. The music is ducked by 11 dB under every voice. It comes back to full level exactly on the drop and on the final hit.

**Voices.**
- The host's opening lines are consecutive in her recorded cold open (0:00–0:12.95 of the opening voiceover), uncut. They use the episode's cleaning chain and level.
- "Ladies, who says our best years have to be behind us?" is a later line from the same opening voiceover (1:07.45).
- Tina Knowles's words come from *The Oprah Podcast* (Oprah's Book Club, 51:51 into the episode file). She is reading from *Matriarch*. The cut is the whole sentence. It is levelled to the host (−0.1 dB).

**Sound effects.** 26 quiet cues, each placed so that the sound's own sync point meets the picture. All come from **sfx-kit** (CC0) except the sewing machine:
- a light switch as the table light comes on;
- glass touches as the loupe lands;
- card touches on each label;
- soft whooshes on the camera moves;
- a fabric slide on the rewind along the tape;
- a pen drawing the ring and pen ticks as the House of Deréon rows type;
- a reverse whoosh and a deep impact at the drop;
- a shutter on the double exposure;
- a paper slide for the transcript slip;
- an impact and a shimmer on the final hit.

The sewing machine under the end card's stitch is the one generated with ElevenLabs for the episode. It is a sound effect, not a voice.

## Choices to know about

**The on-screen facts are the episode's.** The narration gives her birth date as January 4, 1954, and the ages on the tape follow from it:
- Headliners, her Houston salon, opened in 1986, when she was 32.
- Cécred launched in 2024, when she was 70.
- *Matriarch* was published in 2025, when she was 71.

"She designed their stage clothes" (Destiny's Child) follows the narration ("her own design instincts to create coordinated stage outfits"). "2010, the Beyoncé Cosmetology Center" comes from the photograph's credit. The House of Deréon card is the episode's card, spelled as the narration script spells it ("Agnéz"). Its three rows type on the beat and are still typing when the shot cuts.

**Illustrative footage is labelled.** The footage inside the letters of ICONIC (cottonbro studio, Pexels; a clothing rack) carries the episode's "ILLUSTRATIVE FOOTAGE" label.

**The three formats are separate renders, not crops.** Each has its own camera moves and label positions on the same table:
- 9:16 has its own camera keys and label positions, and some label lines are split differently.
- In 9:16 the transcript slip slides in from the left, not from below, so it never crosses the family photograph beneath it.
- In 9:16 the closing pull-back reaches the table's far edge, with the dark room above it, like a table under a lamp.
- 16:9 and 1:1 stay inside the table's edges.

**The pull-back keeps faces clear of the caption.** The camera zooms about the caption strip's lower edge. The table below that edge closes up towards it but never passes under the strip, so the faces in the family photograph and the portraits beneath it stay uncovered. Only the slip and the tape above slide under the strip, once they are small. A plain pull-back passed the girls' faces under the strip and ended with it over a row of portraits.

**Nothing is reconstructed.** Every word heard is a real recording. Every typed word appears at the moment it is spoken, using the word timings of the episode's transcription.

## Checked

- **Text.** Frames were checked at full size in all three formats, at every cut and every label, the caption strip, the slip and the end card. After fixes, nothing is clipped, no labels overlap, and no text sits over a face. Fixed along the way:
  - "AGE 71 · MATRIARCH" was clipped in the thumbnail.
  - Labels were clipped at the frame edge on the drop cuts.
  - The two drop labels appeared too late to read. They are now pinned on the cut.
  - The table's edge showed at the top of the 16:9 and 1:1 pull-back.
  - In 9:16 the Headliners and House of Deréon cards ran past the frame edge, and the loupe touched the caption strip.
  - In every format, faces passed under the caption strip during the pull-back. The pull-back was rebuilt (see above) and checked every 0.1 s, rendered without the caption, at the strip's exact position.
- **Banding.** The end card's plum gradient and the table were checked in each format.
- **Audio.** −14.0 LUFS integrated, true peak −1.5 dBTP, duration 30.000 s. The energy envelope shows the intended shape: the music goes silent at 0:11.3, drops at 0:13.5, Tina speaks over the break, the final hit lands at 0:26.74, and the music decays to silence by 0:30.
- **Not done: listening.** I could not listen to the result. Please check these:
  - the silence and drop at 0:11.3–0:13.5;
  - the join into the break and the level of Tina Knowles's line at 0:19.1;
  - the sewing machine under the end card.

## Please check before publishing

1. **Rights.** The position is the same as for the full episode; see `../README.md`. A trailer is promotion, which is a more sensitive use than commentary. The trailer features these:
   - the Destiny's Child photograph (Gillian Laub / *Vanity Fair*);
   - the *Matriarch* cover (Penguin Random House / One World);
   - the thumbnail's Harper's Bazaar portrait.

   The source guide marks all three as "project approval reported by owner; no independent license determination". The Beyoncé Cosmetology Center photograph is CC BY-SA 2.0 (dumbonyc). The closing shot shows most of the prints on the table, so `youtube.md` lists every photograph credit.
2. **Listen once** (see above).
3. **Add the date or link** in the description (`youtube.md` has a marked spot). The trailer states none.

## Rebuild

```bash
python3 episode5/tools/make_thumb_trailer5.py                                   # -> renders/ep5_trailer_thumbnail.{jpg,png,_16bit.png}
python3 episode5/tools/mix_trailer5.py                                          # -> $ICONIC_WORK/ep5/trailer/trailer_mix.wav
python3 episode5/tools/trailer5.py --fmt 16x9 --seg 0/4 --out part0.mp4          # one segment of n (they run in parallel); also 9x16, 1x1
python3 episode5/tools/trailer5.py --fmt 9x16 --stills 14,19.6 --outdir qa      # QA frames at film seconds
ffmpeg -f concat -i parts.txt -i trailer_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -t 30 -movflags +faststart ICONIC-E05-trailer-30s_16x9.mp4
python3 episode5/tools/make_trailer_captions5.py episode5/trailer               # SRT + VTT
```

`episode5/tools/trailer5_spec.py` holds the whole edit as data. The picture, the sound and the captions all read from it:
- the shots, with camera keys per format;
- the loupe, labels and rings;
- the light;
- the music joins;
- the voice cut points;
- the sound-effect cues.
