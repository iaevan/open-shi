# ICONIC: Her Story · CeCe Winans · pilot film

A **14:49, 1920×1080, 30 fps** documentary built from the team's brief (script PDF, CeCe photos, a sample film and the "Angie's Voice" narrator) in the HOPE palette (plum, magenta, gold, cream). It is a better take on the sample: a clean, level narration; every picture cut on the words it illustrates; chapter cards, lower thirds and kinetic text; CeCe's own voice in three sound bites; a score and sound design written for the film.

**Final file:** `ICONIC-HerStory-CeCe-Winans.mp4` (not in git: videos live on Google Drive). YouTube title, description, chapters, tags and the pre-publish checks are in [`youtube.md`](youtube.md); subtitles are in [`ICONIC-CeCe-Winans.srt`](ICONIC-CeCe-Winans.srt).

## The film

| Time | Chapter | What's on screen |
|---|---|---|
| 0:00 | **The room gets quiet** | the narrator's voice drawn as a gold waveform, then memory (clouds, a church, a family, a night drive), "For more than four decades…", the 2025 NPR Tiny Desk and its song list |
| 1:37 | **Title** | *ICONIC · Her Story · CeCe Winans* |
| 1:45 | I · Before the world knew her name | Priscilla Marie Winans, Detroit, ten children, the Winans family; CeCe's own words ("My mom is still with me…") |
| 3:03 | II · A new door opens | BeBe & CeCe, *The PTL Club*, the crossover, "ready to stand on her own" |
| 4:15 | III · Alone in His presence | 1995, the solo debut, "New music. New generations. New responsibilities. New ways of serving.", Tiny Desk 30 years on, "No one can deny the goodness of God" |
| 6:05 | IV · The woman beyond the stage | family, "She stepped back.", Nashville Life Church, CeCe on being "just mom" |
| 7:56 | V · Believe for it | the return to recording, "Not a comeback. A continuation." |
| 9:22 | VI · Still singing. Still serving. Still becoming. | awards, CDs to viral video, "Becoming does not always mean leaving the old version of yourself behind." |
| 10:42 | VII · A song finds a new generation | one catalog, two doors, "She can bring the history with her.", "Legacy can also be something we are still building." |
| 12:22 | VIII · Twenty years of Hope | the 2006 and 2026 HOPE covers, "Still purpose. Still faith. Still family. Still music. Still Hope." |
| 13:57 | Close | the little girl from Detroit to now, "Still singing. Still serving. Still believing. And still becoming." The sign-off and *ICONIC · Her Story*. |

## How it was made

- **Script** (`tools/script.py`): the PDF's text with the director's notes removed and the repeats trimmed to 12–15 minutes; numbers and names spelled as spoken. Eight beats were generated and then cut for length (`DROP` in `narr_build.py`). The first-person Hope paragraph and the closing line (Angelia Stone's sign-off) are from the team's own narration samples, moved to the end as the brief asks.
- **Voice** (`tools/narr_build.py`): each beat is one **Higgsfield** text-to-speech request (MiniMax engine, the team's *"Angie's Voice (HOPE narrator)"* element; ElevenLabs was not used). The beats are trimmed, long pauses tightened to 0.5 s, levels matched, and placed with a rhythm (a breath after a short line, a silent 2.7 s card at each chapter). The narration was transcribed again (Parakeet TDT) so every word has a time.
- **CeCe's sound bites** (`narr_build.py`): three short answers from the interview clips in the sample film, with the sample's music bed taken out (Demucs vocal stem), cut on the words with a short fade. The picture for each is the sample's own footage of her saying it, so the lips match.
- **Picture plan** (`tools/shots.py`): for every beat, which picture is under which words, as `(phrase, media, options)`. `tools/film.py` aligns the script's words to the narration's word times, so a picture cuts exactly on "Tiny Desk" or "She stepped back". Stills are the provided photos (framed whole on a soft backdrop when small or portrait, filled with a slow move when wide) and frames of the sample film; clips are cut from the sample film. `tools/plan.py` turns it into a timeline (215+ cuts, clip lengths, holds, overlay timings); `tools/prep.py` cuts the 1080p clips and bakes each still's backdrop; the 2006 HOPE cover was upscaled on Higgsfield (the childhood photo and the other small archive prints are kept as they are, shown as paper prints).
- **Graphics** (`tools/build.py`): four [HyperFrames](https://hyperframes.heygen.com) projects (one per run of chapters, so a render problem costs minutes): `pic` (pictures, cross-dissolving) and `fx` (chapter cards, title, lower thirds, kinetic words, the bites' word-synced captions, the sign-off), upright type throughout (Playfair Display, Inter).
- **Sound** (`tools/score.py`, `tools/mix.py`): a score written in code and arranged by chapter (drawbar organ, Rhodes-style piano, a choir-like pad, strings, sub bass and a very light kit, C major / A minor, about 70 bpm) that ducks under the voice, plus soft tonal effects (title swell and hit, a bell on each chapter card, a glitter on the Hope reveal, the final bell). The bed sits ~19 dB under the voice while someone speaks and opens up in the pauses.
- **Subtitles** (`tools/captions.py`): the script's own words with the narration's times.
- **Thumbnails** (`tools/thumbs.py`): two candidates (`ICONIC` + CeCe's portrait; *Priscilla → CeCe*) from the provided photos.

## Rebuild

```bash
export ICONIC_WORK=/path/to/workdir    # holds video/cece.mp4 (the sample), images/ (the provided stills), narr/ (the Higgsfield beats) ...
python3 -I iconic/tools/narr_build.py  # voice + bites + word timeline   (out/narration.wav, bites.wav, timeline.json)
python3 -I iconic/tools/plan.py        # picture plan -> build/plan.json   (warns about clips that run short)
python3 -I iconic/tools/prep.py        # clips, stills, backdrops
python3 -I iconic/tools/build.py       # the four HyperFrames projects
iconic/tools/render_all.sh             # render each act (video only), about 20-30 minutes on 4 cores
python3 -I iconic/tools/score.py && python3 -I iconic/tools/mix.py
iconic/tools/finish.sh                 # join the acts, add the mix, encode (about -15 LUFS)
```

Change a picture or a line of text in `tools/shots.py` and re-run `plan.py`, `prep.py`, `build.py`, then re-render only the act that changed (`render_all.sh act3`). The generated projects in `build/` are overwritten on every build.

## Things to confirm before it goes public

See the checklist at the end of [`youtube.md`](youtube.md): the narrator credit (the PDF says Cheryl Pullins; this cut uses the "Angie's Voice" narrator), the rights to the footage and photos that came from the sample film, and the use of CeCe's three interview clips.
