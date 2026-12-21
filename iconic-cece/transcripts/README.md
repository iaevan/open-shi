# ICONIC: HER STORY · transcript library

The words of every episode, in one place and organised by episode: a timestamped transcript, a plain-text copy, and the caption files for the film and its 30-second trailer. No video.

| Ep | Guest · film | Runtime | Transcript | Plain text | Film captions | Trailer captions | Interview clips |
|---|---|---|---|---|---|---|---|
| 1 | CeCe Winans · *Before the World Knew Her* | 12:27 | [md](episode-01-cece-winans/transcript.md) | [txt](episode-01-cece-winans/transcript.txt) | [captions/](episode-01-cece-winans/captions) | none in the repo | 4 |
| 2 | Viola Davis · *The Power of Being Seen* | 21:42 | [md](episode-02-viola-davis/transcript.md) | [txt](episode-02-viola-davis/transcript.txt) | [captions/](episode-02-viola-davis/captions) | [trailer/](episode-02-viola-davis/trailer) | 2 |
| 3 | Marla Gibbs · *It's Never Too Late* | 26:05 | [md](episode-03-marla-gibbs/transcript.md) | [txt](episode-03-marla-gibbs/transcript.txt) | [captions/](episode-03-marla-gibbs/captions) | [trailer/](episode-03-marla-gibbs/trailer) | 4 |
| 4 | B. Smith · *A Place at the Table* (holiday episode) | 12:27 | [md](episode-04-b-smith/transcript.md) | [txt](episode-04-b-smith/transcript.txt) | [captions/](episode-04-b-smith/captions) | [trailer/](episode-04-b-smith/trailer) | 4 |
| 5 | Tina Knowles · *The Woman Behind the Matriarch* | 17:53 | [md](episode-05-tina-knowles/transcript.md) | [txt](episode-05-tina-knowles/transcript.txt) | [captions/](episode-05-tina-knowles/captions) | [trailer/](episode-05-tina-knowles/trailer) | 8 |
| 7 | Ms. Pat · *Finding Joy in the Life She Built* | 8:13 | [md](episode-07-ms-pat/transcript.md) | [txt](episode-07-ms-pat/transcript.txt) | [captions/](episode-07-ms-pat/captions) | none yet | 0 |

Runtimes are the episode READMEs'. Each `captions/` folder also holds the film's YouTube chapter list (`chapters.txt`); Episode 1's holds its narration script instead. Trailer folders hold the SRT and WebVTT of the 30-second trailer.

```text
transcripts/
  README.md
  make_transcripts.py
  episode-0N-<guest>/
    transcript.md        timestamped, by chapter, interview clips labelled
    transcript.txt       the same words, plain text
    captions/            film .srt, .vtt, chapters.txt (Episode 1: narration-script.md)
    trailer/             30-second trailer .srt, .vtt (Episodes 2-5)
```

## How these were made, and what to know

- **Times** are on the finished film, as `m:ss`: the start of each paragraph. **Unlabelled paragraphs are the narration.** Interview clips carry the speaker's name, for example `**[3:16] Viola Davis (interview):**`.
- **Episode 7** is built from its caption file, which is the approved narration script itself, timed from the narration as it stands (the opening and sign-off are a supplied recording; the rest is a stand-in voice); there is no interview audio, so every paragraph is narration. There is no Episode 6 in the library.
- **Episodes 2-5** are built from the film's caption files. The captions were machine-transcribed from the recordings, with names and numbers corrected by rule. **They are not proof-read**, so expect the odd recogniser slip. Cues are joined into paragraphs, and chapter title cards become the `##` headings (the YouTube chapter titles). The film's own words are all there: every caption word appears in the transcript except title cards, the speaker labels, and a title shown twice in a row.
- **Episode 1** is built from its narration script, which is the source its captions were made from and which already marks the four interview lines. Its headings are the script's section names, placed at the chapter-card times.
- **Interview windows.** The caption files do not mark where a guest's own voice plays: Episodes 4 and 5 label only the first caption of each clip, and Episodes 2 and 3 label none. Each clip's window is in `SPEAKERS` in `make_transcripts.py`, with where it came from: the episode READMEs and `MEDIA_USED.md` for Episodes 2 and 3, the cue labels and the point where the narration resumes for Episode 4, the build timeline for Episode 5. Check that file if a clip's start or end looks wrong.
- **One correction.** Episode 4's caption at 4:46 starts with `CRETING`, a garbled fragment of the spoken chapter title "Creating Her Own Table". The transcript drops it (`CORRECTIONS` in the script). The caption files here are untouched copies, so the fragment is still in them.
- **Not included:** the credits and photo-credit lists (in each episode's `youtube.md`), on-screen text that is not spoken (lower thirds, tags, chapter cards other than as headings), and the Episode 3 *recordings* transcript, which sits at `../episode3/transcript.md`.
- **Rights.** Interview words are the speakers' own, from the sources credited in each episode's YouTube text. They are shown for commentary, and all rights belong to their owners.
- The `spotify/` folder at the repository root holds transcripts of a different series (HOPE Chat Live). They are not part of this library.

## Rebuild

```bash
python3 iconic-cece/transcripts/make_transcripts.py                     # regenerate every transcript from the caption copies in this folder
python3 iconic-cece/transcripts/make_transcripts.py --src <repo root>   # first refresh the caption copies from the episode folders (captions, trailers, chapters)
```

The transcripts are written from the caption copies in each folder, so after changing an episode's captions, refresh with `--src` and review the diff.
