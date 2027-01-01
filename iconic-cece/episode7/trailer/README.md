# Episode Seven trailer: 30 seconds, three shapes

The film's four printed looks (stained glass, woodcut, halftone, screen print), cut to the official theme, with five lines of the narration
lettered on screen as they are spoken. Each shape is its own composition, not a crop.

| What | Where |
|---|---|
| Videos | `ICONIC-E07-trailer-30s_{16x9,9x16,1x1}.mp4` (not stored in git) |
| Thumbnail | `../../renders/ep7_trailer_thumbnail.{jpg,png,_16bit.png}` |
| Captions | `ICONIC-E07-trailer-30s.en.srt` / `.vtt` |
| YouTube and social text | `youtube.md` |
| The edit, as data | `../film/trailer_spec.py` |
| Picture, sound, captions | `../film/js/trailer.js`, `../film/mix_trailer.py`, `../film/trailer_captions.py`, `../film/trailer.mjs` |

## Specs

30.000 s, 900 frames at 30 fps. 1920×1080, 1080×1920 and 1080×1080. H.264, AAC 256 kbps 48 kHz, −14 LUFS, true peak under −1.5 dBTP.

## The cut

| Time | Picture | Heard |
|---|---|---|
| 0:00 | Close on her face in the glass, drawing back to the whole window | "A laugh can change the atmosphere of a conversation." |
| 0:04 | Woodcut, halftone, screen print: DIRECT, PERSONAL, UNMISTAKABLY HER OWN | "Her comedy is direct, personal, and unmistakably her own." |
| 0:10.7 | A dark hall; the words are cut into the stone. The theme stops | "There will be laughter here." |
| 0:13.5 | The chorus lands: stand-up, *Rabbit* (2017), *The Ms. Pat Show*, *Ms. Pat Settles It* | theme |
| 0:19 | The window shatters into the row of lights, drawing back | "Where is there room for joy in the life you are building now?" |
| 0:23.7 | Title over the window | "And this is the story of Ms. Pat." |
| 0:26.7 | The series lockup on the theme's last hit | theme |

## Sound

* **Music:** the official theme only. Instrumental to its stop bar, the vocal chorus on the downbeat after it, then the vocal version's last break and final hit. Joined at bar lines; the two versions are never layered.
* **Voice:** five lines cut from the supplied narration recordings (Cheryl Pullins's voice, ElevenLabs). Nothing was generated or reworded for the trailer.
* **Effects:** sfx-kit (CC0) only. No credits were spent.

## Choices to know about

* **Only the portraits of Ms. Pat are pictured.** The BET+ excerpts, the key art and the book jacket, all "permission pending", are left out, because a trailer is promotion. The two television titles and *Rabbit* appear as lettering.
* No date or link is stated.
* The last two seconds are quiet: the theme has ended and the lockup holds.

## Checked

* Test frames of every scene in all three shapes, looked at for clipped or overlapping lettering.
* The three MP4s, measured: 900 frames and 30.000 s each, −14.1 LUFS, true peak −2.0 dBTP. The only black stretch is the intended one at 0:10.7.
* Frames of the full film at six times still match the delivered film, so the changes that let the presses build other frame sizes did not alter it.
* Frames from the three finished files, about one every 0.8 s, looked at in all three shapes.

## Please check before publishing

1. **Nobody has listened to it.** I cannot play audio here; I measured levels only. Listen once, especially the silence and the line at 0:11, the drop at 0:13.5, and how loud the last hit at 0:26.7 feels.
2. **Photograph rights:** the magazine headshots are approved for HOPE Magazine; the source guide warns that this does not automatically extend to ICONIC, and promotion is the more sensitive use. Photographer credits were not supplied.
3. **The photographs are visibly altered** (glass, woodcut, halftone, screen print). Check that the owners are content with that.
4. **Add the full-episode link or premiere details** where `youtube.md` marks the spot.

## Rebuild

After the film's preparation steps (`../film/build.sh`, which fills `film/media`):

```bash
cd ../film
python3 trailer_spec.py media
python3 trailer_captions.py
python3 mix_trailer.py <work>/ep7/narr <work>/ext/sfx-kit <work>/ep7/trailer/trailer_mix.wav
for f in 16x9 9x16 1x1; do node trailer.mjs <work>/ext/lemo-opuscar "$PWD" video <work>/ep7/trailer/out $f; done
# then join each picture to the mix
ffmpeg -i <work>/ep7/trailer/out/16x9.mp4 -i <work>/ep7/trailer/trailer_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart ICONIC-E07-trailer-30s_16x9.mp4
```
