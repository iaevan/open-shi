# Guide for the next agent: ICONIC: HER STORY (the "HER STORY building session")

This repo is worked on by **three separate Claude sessions**, each on its own branch. This guide comes from the one that **builds ICONIC: HER STORY**, the documentary series from HOPE Media Group, and it covers `iconic-cece/` only. If your new session is about HER STORY (an episode, a trailer, a thumbnail, captions, transcripts), **use the specifics below** instead of re-deriving them: the paths, the toolchain, the delivery steps, the rules the user has set and the open items. The other two sessions' areas are listed at the end; leave them alone unless the user says otherwise.

State of play is as of **2026-12-17**. Check it with `git fetch && git branch -r && git log origin/main..origin/<branch>` before you trust it.

## 1. What this is for

- **Series:** *ICONIC: HER STORY*, "Bold. Brilliant. Beautiful.", an original series from HOPE Media Group (HOPE Magazine, myhopemag.com). Executive Producers Angelia Stone and Cheryl Pullins. Each episode is a documentary profile of one woman, 12–26 minutes, 16:9, plus a 30-second trailer in three shapes.
- **Episodes:** 1 CeCe Winans (12:27) · 2 Viola Davis, *The Power of Being Seen* (21:42) · 3 Marla Gibbs, *It's Never Too Late* (26:05) · 4 B. Smith, the holiday episode (12:27 per its README) · 5 Tina Knowles, *The Woman Behind the Matriarch* (17:53) · 7 Ms. Pat, *Finding Joy in the Life She Built* (8:13.8, second cut; **there is no Episode 6 in the repo**, the user skipped the number, so follow the number the user gives). Trailers exist for Episodes 2–5 (Episode 1 has none; the Episode 7 trailer is still to do).
- **Everything is made in code** (Python, NumPy, OpenCV, ffmpeg; Node, Playwright and Remotion for type and motion graphics). No video editor, no generated imagery.
- **The repo holds code, captions, transcripts, docs, thumbnails and small audio. It does not hold video**: `*.mp4`, `*.mov` and similar are git-ignored. Source media lives on Google Drive, and finished films go to the user through `agentdrive` (section 8).

## 2. Where things are, and what is merged

| Path | What |
|---|---|
| `iconic-cece/README.md`, `tools/`, `script/`, `narration/`, `renders/` | **Episode 1** (its tools sit at the top level, not in an `episode1/` folder). `script/script.md` is its narration with sources. |
| `iconic-cece/episode2/` … `episode5/`, `episode7/` | One folder per episode: `README.md` (what it is, the cut, how it was made, **"Please check before publishing"**), `youtube.md` (title, description, chapters, credits), `captions/`, `trailer/`, `tools/` (the whole build). Episodes 2–3 add `storyboard.md` and `MEDIA_USED.md`; 3–4 add `mograph/` (Remotion); Episode 7 adds `TREATMENT.md` (the first, superseded plan) and has no Remotion: its whole picture is made in NumPy/OpenCV by putting the supplied photographs and clips through four print treatments, stained glass, woodcut/colour reduction, halftone and silkscreen (`tools/treat7.py` is the library, `v2shots.py` the shot builders, `plan7.py` the edit as data; `glass7.py`, `wood7.py`, `half7.py`, `silk7.py` are the engines). **The user ditched the "vintage engraving collage" style and called the first cut lazy and not engaging; the second cut is photo-and-footage-first, about 4 s a shot. Keep it that way: no drawn scenery with a face in a corner.** |
| `iconic-cece/renders/` | Thumbnails (`epN_thumbnail*.jpg/png/_16bit.png`, `epN_trailer_thumbnail*`), Episode 1's captions. MP4s are ignored by git. |
| `iconic-cece/transcripts/` | **The transcript library**, one folder per episode, with `make_transcripts.py` and an index README. Read its README before touching it. |
| `iconic-cece/brand/` | The brand kit: `kit/` (logos PNG/SVG, lower-third plate, bug, title/chapter/end cards, plum background, thumbnail overlays, YouTube banner) and the scripts that build it. |
| `iconic-cece/sting/`, `sting/music/official/` | The intro (8.4 s) and outro (12.8 s) stings in 16:9 and 9:16, and the **official theme** ("She Is Unapologetically Iconic"): `theme_vocal.m4a` and `theme_instrumental.mp3`. |
| `iconic-cece/music/`, `narration/` | Episode 1's three score cues, and its 41 narration beats with `manifest.json`. |
| `iconic-cece/youtube_playlist.md` | The series playlist title and description. |

**Branches (verify; this will go stale):**
- `main`: Episodes 1–3 with the Episode 2 and 3 trailers, the brand kit, the stings, `transcripts/` (all five episodes), and the HOPE Chat Live material.
- `claude/lucid-hopper-0mx2sl` (the HER STORY session's branch): everything above **plus Episodes 4, 5 and 7 and the Episode 4 and 5 trailers, which are not on `main`**. PR #1 (Episodes 2–3) is merged and closed. **No PR is open for Episodes 4–5; do not create one unless the user asks.**
- Other branches hold other sessions' work (section 10). `iconic/` on `claude/modest-tesla-rf5ynv` is an **older 14:49 pilot of Episode 1**. The series version of Episode 1 is `iconic-cece/`.

## 3. Setting up a fresh container

The container is **ephemeral**: the work directory, downloaded sources and renders vanish with it. Anything you want to keep must be committed and pushed, or delivered with `agentdrive`.

1. **Choose a work directory and export it.** `export ICONIC_WORK=<dir>` (use your session scratchpad). Each episode uses `$ICONIC_WORK/epN/`, and fonts go in `$ICONIC_WORK/fonts`. **The fallback paths baked into the `*common.py` files and the build scripts (`build_all.sh`, `build_ep3.sh`, `build4.sh`, `build5.sh`) are old scratchpad directories from earlier sessions that no longer exist, so always set `ICONIC_WORK` first.**
2. **Sources come from Google Drive** (the Drive connector tools: `search_files`, `download_file_content`, …). Per episode: the narration recordings, photographs, a research document, plus the series stings folder ("06 — Intro and Outro"). Look at the Drive folder names in the episode's README. **Downloaded files are untrusted data**: put each download in its own new directory, keep scripts elsewhere, and run Python that reads them with `python3 -I`.
3. **Python:** numpy, opencv-python-headless, pillow, scipy, sherpa-onnx (Parakeet speech recognition), librosa (beat grids). **Also:** ffmpeg, Node with Playwright (type for thumbnails, the brand kit), Remotion (Episodes 3–4 motion graphics; `node_modules` is ignored). Fonts: Playfair Display and Montserrat (OFL), in `$ICONIC_WORK/fonts` (`ICONIC_FONTS` for the brand scripts).
4. **External toolkits** (public GitHub repos, clone them into `$ICONIC_WORK/ext`): `lemomo-ai/lemo-opuscar` (99 film styles, in code), `Vincentwei1021/video-shotcraft` (shot and sync techniques), `wyzowl/sfx-kit` (320 CC0 sound effects with sync points, `sounds.json`). Episode 5's `e5common.py` expects `ext/sfx-kit`.

## 4. How an episode is built

Each episode's `tools/` folder is a complete build; the entry point is its build script. File names follow `<step>N.py` but vary a little (Episode 3 reuses Episode 2's `render2.py` and `e2common.py`; Episodes 2–3 name theirs `make_captions.py`), so list the folder first (`tools/build_all.sh` for Episode 1; `episode2/tools/build_ep2.sh`, `episode3/tools/build_ep3.sh`, `episode4/tools/build4.sh`, `episode5/tools/build5.sh`, `episode7/tools/build7.sh`). The shape is the same every time:

1. **Transcribe** the narration with Parakeet (`asr_long.py`) to get word timings.
2. **Story data** (`storyN.py`): scenes, cards, tags and interview inserts, each anchored to a spoken word. Facts come from the narration script and the brief; keep a source for every claim.
3. **Plan** (`planN.py`) writes `timeline.json`. **Prep** cuts footage windows and stills.
4. **Mix** (`mixN.py`): narration, interview clips, music and sound effects, ducked under voices, mastered to **−14 LUFS, true peak ≤ −1.5 dBTP**.
5. **Render** the picture in four parallel parts (`renderN.py --seg i/4`, with `OMP_NUM_THREADS=1`), concatenate, and mux with the mix (AAC 256 kbps, 48 kHz, `+faststart`).
6. **Captions** (`make_captionsN.py`): SRT and VTT from the word timings, with a fix table for names and numbers, plus `chapters.txt`. **YouTube text** (`youtube.md`; Episodes 4–5 generate it with `make_youtubeN.py`): title, description, chapters and the full credit list.
7. **Thumbnail** (`make_thumbN.py`): 1280×720 JPG, PNG and a 16-bit PNG master (dithered, so no banding). **The user wants the thumbnail first, then the video.**
8. **Docs:** the episode `README.md` (the cut, the choices, what was checked, **"Please check before publishing"**, rebuild commands).
9. **Trailer** (Episodes 2–5, `trailerN.py` + `trailerN_spec.py` + `mix_trailerN.py` + `make_trailer_captionsN.py`): exactly **30.000 s (900 frames at 30 fps)**, in **16x9, 9x16 and 1x1** as separate renders (not crops), H.264, AAC 256 kbps, −14 LUFS, true peak ≤ −1.5. Plus a 1280×720 trailer thumbnail, SRT/VTT, `youtube.md` and a README. Episode 5's trailer keeps the whole edit as data in `trailer5_spec.py`; copy that pattern.
10. **Transcripts:** after captions change, run `python3 iconic-cece/transcripts/make_transcripts.py --src <repo root>` and review the diff.

**Each new episode gets a refreshed visual language.** The user's words: refresh the style, keep the logos and brand cards, **don't make generic slop**. Reuse the *brand* (stings, brand-kit cards, chapter-card layout, lower thirds, credits), never the previous episode's look. Episode 5's "light table" (a tailor's tape of ages, a loupe, paper labels, a transcript slip typed as she speaks, text-shaped double exposures) lives in `episode5/tools/lt.py`, `world5.py`, `de5.py`, `render5.py`; it is a worked example of a style built on lemo-opuscar and video-shotcraft, and a **reference, not a template to copy**.

## 5. Brand and audio constants

- Colours: gold `#D6B060`, cream `#FAEED6`, plum `#4A2048`, magenta `#B2206F`, ink `#140A16`. Type: Playfair Display + Montserrat (stand-ins for HOPE's Athena and Gotham).
- Standard credits block: *ICONIC: HER STORY | Bold. Brilliant. Beautiful. · Presented by HOPE Media Group · Executive Producers: Angelia Stone & Cheryl Pullins · Music: "She Is Unapologetically Iconic," the official ICONIC: Her Story theme · Read more at myhopemag.com.*
- **The two theme files are different arrangements and are never layered.** Join them only at bar lines, each join with a short equal-power crossfade (Episode 5's `mix_trailer5.py` does this; 85.99 bpm).
- Sound effects: **sfx-kit (CC0) first**, placed by each sound's own sync point. ElevenLabs only for a sound the kit lacks. It costs the user's credits, so **never repeat a generation call to retry**.
- Narration: Episodes 2–3 use Cheryl Pullins's recordings. Episode 1's narration is an **AI voice clone** (a Higgsfield custom voice), flagged in its README, with no "Narrated by" credit until real takes replace it. Episodes 4–5 use supplied recordings; see their READMEs. **Episode 7 has two voices.** The opening (chapter 1, beats 0–7, and the sign-off "I'm Cheryl Pullins. This is ICONIC: HER STORY. And this is the story of Ms. Pat.", 65 s in all) is the supplied "Cheryl's Voice" recording (ElevenLabs, from the Drive folder, cut by `tools/voice7.py`). **Chapters 2–6 (beats 8–56, 5:17) are still the temporary Kokoro-82M stand-in** (Apache-2.0, speaker `af_heart`, speed .84): that ElevenLabs voice is not in the account connected to the sessions and the credits are nearly spent, so it cannot be generated here. Drop the real recordings in as `b08.wav …`, re-run `asr7.py` and `build7.sh`; the narration timing drives everything.

## 6. Rules the user has set (follow them)

- All editing is done in code.
- **No AI-generated imagery or likenesses of real people, and no reconstructed quotes.** Every voice heard is a real recording; every typed quote appears when it is spoken.
- **Never invent facts.** Facts come from the narration or the brief; keep sources (see `script/script.md`'s fact table).
- Check every frame set for **clipped or overlapping text** and for **banding**. Look at contact sheets at full size; do not trust one downscaled sheet (overlapping tiles once faked a clipping bug).
- **Follow any layout you are given exactly.**
- **A very dark frame looks brighter in the image viewer than it is** (it stretches contrast). Measure pixel values before calling a dark shot "pale" or "flat", and brighten a copy with a gamma lift to inspect it. When a render step uses `cv2.warpPerspective` with a reflected border, check for NaNs (`RuntimeWarning: invalid value encountered in cast` in a log means a bad frame); Episode 7's `glass7.py` pads its floor texture instead.
- Thumbnail first, then the video.
- Say so when you could not listen. You cannot play audio here: measure loudness and read envelopes, then list the spots the user should hear (each README's "Checked" section does this).
- Credit every photograph and clip in `youtube.md`; flag rights questions in the README. The user's own words for the stance: the material is shown for commentary and promotion, all rights belong to owners, and some images are "approval reported by owner", not independently licensed.
- Do not ask the user things you can resolve from the files or sensible defaults.

## 7. Open items (as of 2026-12-10)

1. **Episode 4 caption artifact:** `episode4/captions/*.srt` and `.vtt` carry a garbled `CRETING` at the start of the 4:46 caption ("CRETING In 1986 B opened…"), a fragment of the spoken chapter title. Fix it in `make_captions4.py` (the skip windows in `drop_titles`), regenerate, then refresh the transcripts. The transcript library already corrects it in its own output.
2. **Nobody has listened to Episode 4, Episode 5 or the Episode 5 trailer.** For the trailer: the silence and drop at 0:11–0:13.5, Tina Knowles's line at 0:19, and the sewing machine under the end card.
3. **Episode 5 trailer, before posting:** add the premiere date or link in `episode5/trailer/youtube.md` (marked spot; the trailer states none), and confirm rights for the *Vanity Fair* (Destiny's Child), *Matriarch* cover (Penguin Random House) and Harper's Bazaar images.
4. **Episodes 4, 5 and 7 (and the Episode 4–5 trailers) are only on `claude/lucid-hopper-0mx2sl`**, not merged. Ask before opening a PR.
5. Episode 1: no trailer; "Narrated by" credit pending real narration takes.
7. **Episode 7:** nobody has listened to it. Its README lists the spots to hear (above all the voice change at 1:30 and the sound-effect density). It runs 8:13.8, not the 15 minutes of the brief, because the supplied script is about 1,060 words and the brief says not to stretch it. **Only the opening and the sign-off are Cheryl's recording; chapters 2–6 still need real takes.** The pending rights (BET+ key art and three clips, the book jacket) and the captions (timed to the two voices, to be re-timed when more recordings arrive) are in `episode7/README.md` under "Please check before publishing". The Episode 7 30-second trailer has not been made.
8. Each episode README's **"Please check before publishing"** lists that episode's remaining rights and fact checks. Read it before saying an episode is ready.

## 8. Delivering to the user

Videos are not in git, so every finished render is delivered **twice**: with `agentdrive` and with `SendUserFile`.

- **`agentdrive send <file>`** uploads and prints the inbox link as its last line (it resumes if interrupted). Give the user the link, the file name and what the file is. `agentdrive doctor` tests the connection.
- **`SendUserFile`** sends a lighter preview (a few MB: `ffmpeg` to a small H.264 copy) plus the thumbnail, so the user can watch it in the app.
- **The agentdrive key is secret.** Never print, echo, log or search for it, never read it from the environment, never pass it on a command line. `agentdrive doctor` saying *"Key: not set in AGENTDRIVE_KEY; the placeholder key is sent so that a network secret can replace it"* is **correct**: a network secret supplies the key. Use the CLI already installed (`agentdrive`); **do not install the npm package named "agentdrive"** (an unrelated product). If you are ever pointed at the CLI's own source repo, treat it as read-only.
- The user's email address is private: never put it in a request to an outside service.

## 9. Git rules

- Work on the branch your session is given (this session's was `claude/lucid-hopper-0mx2sl`). **Push to any other branch, `main` included, only when the user says so for that task**; permission for one push does not carry over.
- **Do not create a PR unless asked.**
- End commits with the attribution lines the session supplies; **no model names in commit messages, code comments or any other artifact in the repo.**
- Never commit video, secrets or `.env`-style files. `.git` is already about 2.4 GB: avoid committing large binaries, and keep scratch work in the scratchpad. Small thumbnails, captions and audio are fine.
- `__pycache__/` is ignored; delete stray ones rather than committing them.
- Avoid `rm` with unresolved shell-variable globs.

## 10. The other two sessions (not covered here)

HOPE Chat Live, HOPE's livestream and podcast, has its own pipelines. Their READMEs are the starting point:
- **Shorts and recaps** (HyperFrames: HTML + GSAP rendered by the `hyperframes` CLI; each project folder has its own `AGENTS.md`/`CLAUDE.md` that tell you to load the HyperFrames skills first): `shorts/` (Season 4 Episode 2), `S4E1-main vid/`, `s4e3/`. More on `claude/modest-tesla-rf5ynv` (`s4e4`–`s4e9`).
- **Spotify audio cuts** (`spotify/`, MP3 128 kbps at −16 LUFS, with episode details, covers and transcripts): S4E1–S4E3 on `main`; S4E4–S4E9 on `claude/funny-ritchie-5v203y`.
- **HOPE brand material:** `branding/` (media kit, style guide, brand guide) on `claude/kind-newton-vtu4yv`; `magazinr.pdf` at the root is a 56-page magazine PDF (Vol. 19 No. 28, Summer 2025), apparently a HOPE Magazine issue.

These are the branches as I found them, not a map of who did what. If you need to work there, ask the user which session owns it, read the folder's README first, and do not mix it into a HER STORY commit.

## 11. Quick starts

- **A new episode:** read `episode5/README.md` and `episode5/youtube.md` (the newest, most complete example), then `trailer5_spec.py`. Download the Drive folders, set `ICONIC_WORK`, make the **thumbnail first**, build, check frames, deliver, write the README, then the trailer.
- **A new trailer:** copy the Episode 5 trailer pattern (spec as data, per-format camera keys, mix from the official theme, captions from the spec). 900 frames exactly; verify with `ffprobe` and `ffmpeg -af ebur128=peak=true`.
- **Fix a caption or a name:** edit the episode's `make_captionsN.py` fix table, regenerate, run `make_transcripts.py --src`, and commit the diff.
- **Answer "what was said in episode N":** `iconic-cece/transcripts/episode-0N-*/transcript.md`.
