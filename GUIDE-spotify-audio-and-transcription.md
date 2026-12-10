# Guide: the Spotify audio and transcription session

For the next agent. Written by the session that makes the Spotify audio episodes and the transcripts for **HOPE Chat Live** (HCL), last updated 2026-12-10. Other sessions keep their own guides next to this one (`GUIDE-HEYGENHYPERFRAMES.md` covers the reels, recaps and Shorts: **read it to make the reels themselves**). This guide covers only the `spotify/` area (audio episodes and transcripts) and how it feeds the reels session.

## 1. What this repo is for

The user runs HOPE Chat Live, the live video podcast of Hope Magazine ("Season 4: The Art of Living Well", tagline BOLD. BRILLIANT. BEAUTIFUL., myhopemag.com). Each episode is streamed live (StreamYard) and recorded as one MP4. The user's work is to turn each recording into **reels and shorts** (vertical clips, recaps, trailers) and into a **Spotify-ready audio episode**. Each kind of output has its own folder and, usually, its own agent session. The raw recordings are not in git (`*.mp4` is git-ignored; they live on Google Drive and the user sends a Drive link in chat for each new episode).

Hosts: **Cheryl Pullins** (editor-in-chief of Hope Magazine) and **Andrea Harrison** (Chief Shine Officer). The intro bumper names both of them; so far each episode has been hosted by one of them (section 3 says which). The speech recogniser garbles Cheryl's name ("Pulitz", "Poland", "Polins"); the correct spelling is Pullins.

## 2. Map of the repo (as of 2026-12-10)

| Where | What | Notes |
|---|---|---|
| `spotify/` | **This session.** Spotify audio episodes S4E1 to S4E9, covers, upload details, transcripts, and the tools that make them | Section 3 onwards |
| `S4E1-main vid/` | Six YouTube Shorts for S4E1 (HyperFrames projects, renders) | Reels session; own README and `GUIDE-HEYGENHYPERFRAMES.md` |
| `shorts/` | Four YouTube Shorts for S4E2 | Own README |
| `s4e3/` | S4E3 recap reel and six Shorts | Own README |
| `iconic-cece/` | *ICONIC: Her Story*, a separate documentary series (episodes, trailers, transcript library) | Own READMEs |
| root | `HOPE Chat Live transparent logo.png`, `magazinr.pdf` | Brand assets |

Not yet on `main` when this was written (check `git branch -a` and each branch's own docs):

- `claude/modest-tesla-rf5ynv`: the reels session's newer work, `s4e4/` to `s4e9/` (recaps and Shorts, for example the S4E9 recap); `GUIDE-HEYGENHYPERFRAMES.md` explains it.
- `claude/kind-newton-vtu4yv`: HOPE media kit, style guide and branding summaries (`branding/`).
- `claude/funny-ritchie-5v203y`: this session's S4E4 to S4E9 audio, plus tool updates (see section 4).

Do not guess what another session did: read its README on its branch.

## 3. What this session produces

For every episode, `spotify/S4Ex/` holds:

| File | What it is |
|---|---|
| `HOPE-Chat-Live_S4Ex_<Title>_<Guest>.mp3` | The finished episode: INTRO bumper + body + OUTRO bumper, -16 LUFS, tagged, cover embedded |
| `S4Ex_cover_3000.jpg`, `S4Ex_cover_1400.jpg` | Season 4 art with a second pill under "SEASON 4" naming the episode (3000 px for the Spotify form, 1400 px is embedded) |
| `episode-details.md` | Everything to paste into Spotify: title, description, chapters, tags, "things worth a quick look" |
| `S4Ex_transcript.txt`, `.srt` | Corrected transcript **of the finished MP3** (times are minutes:seconds into the MP3) |
| `S4Ex_full_transcript.txt` (S4E6 calls it `_raw_transcript.txt`; absent for S4E1 to S4E5) | Uncorrected transcript of the **whole original video**; times are h:mm:ss from the start of the recording |
| `edit_list.json` | Maps every kept range of the source to its place in the MP3 (see section 5) |
| `build_report.txt` | What was cut, how much, loudness and true peak |

| Episode | Title | Host | MP3 length |
|---|---|---|---|
| S4E1 | The Art of Healing, Dr. Linjo | Cheryl | 51:47 |
| S4E2 | The Art of Celebration, Bianca B. King | Cheryl | 37:48 |
| S4E3 | The Art of Mentorship, Shawn Cunningham | Andrea | 65:19 |
| S4E4 | The Art of Restoring Your Energy, Michelle McCoy | Cheryl | 36:55 |
| S4E5 | The Art of Gathering, Erica McLain | Andrea | 52:47 |
| S4E6 | The Art of Owning Your Brilliance, Felicia Davis | Cheryl | 29:48 |
| S4E7 | The Art of Simplicity, Dr. Kudzai Dombo | Andrea | 61:38 |
| S4E8 | The Art of Giving, Twanda Young | Andrea | 62:42 |
| S4E9 | The Art of Reinvention, Hyacinth Tucker | Cheryl | 34:43 |

## 4. Where things live (branch state)

- `main` has `spotify/` with S4E1 to S4E3 and the older tools.
- Branch `claude/funny-ritchie-5v203y` (head `86769b7` when this was written) has S4E4 to S4E9 and the newer tools: `make_raw_transcript.py`, the `pauses["tick_db"]` option in `build_episode.py`, the S4E3 and S4E6 retitles, and `episodes/s4e4.py` to `s4e9.py`. It changes only files under `spotify/`; a trial merge into `main` is clean. The user has asked for merges to `main` before ("I want to pull everything in my main machine"), but only each time they asked, so **do not merge or open a PR unless the user says so**.
- To read the newest spotify docs without checking the branch out: `git show origin/claude/funny-ritchie-5v203y:spotify/README.md`. `spotify/README.md` on that branch is the detailed log: one "what was done" section per episode, with every cut and every check.
- Once the branch is merged, this section is out of date; update it.

## 5. Using this for reels (the part you probably need)

**The hand-off.** The first thing this session sends the user for every new episode is `S4Ex_full_transcript.txt`, the uncorrected transcript of the whole original video, on the same clock as the Drive MP4. The user forwards that same file to the reels session (its guide lists it as something "the owner sends you"), so keep its name and format stable (`make_raw_transcript.py` writes it). The reels session also uses the same `transcribe.py` and the same Parakeet model, so word timings from either side agree.

**Pick moments from the full transcript, cut from the original video.**

1. For S4E6 to S4E9 read `S4Ex_full_transcript.txt` (paragraphs about 30 s long, times from the start of the Drive video). The MP3 transcripts are easier to read but their times are wrong for the video (section below).
2. The original video is **not in git**. Ask the user for the Drive link, or find the file with the Drive tools (section 8), and download it. Do not use the MP3 for picture.
3. Word-level timings: run `spotify/tools/transcribe.py` on the video (output `[{id, text, start, end}]`). Recogniser times **drift by 0.3 to 0.5 s**, so never cut on a word time alone. Place the cut in an energy gap (a run below about -40 dBFS in 10 ms frames), then test it: join `4 s before + 4 s after`, transcribe the clip, and check that no stray word leaked in and none got clipped. The recordings are noise-gated mono, so real pauses are very quiet (about -60 to -90 dBFS) and easy to find.
4. Other sessions already have word-level transcripts for some episodes (`shorts/transcripts/`, `S4E1-main vid/transcripts/`, `s4e3/transcripts/`, and the per-episode folders on the newer branch). Reuse them before transcribing again.

**Converting an MP3 time to a video time** with `S4Ex/edit_list.json`:

```
final_time = body_offset_in_final (39.0) + kept[i].body_start + (source_time - kept[i].src_start)
```

where `kept[i]` is the piece with `src_start <= source_time < src_end`. `cuts` lists every hand cut (`a` to `b` in source seconds, plus a `note` saying what was removed). Pauses of 0.9 s or more were shortened, so MP3 time and video time drift apart after the first one. The first 39 s of every MP3 is the intro bumper; the outro starts at `outro_start_in_final`.

**Things a reels agent should know from this session:**

- Every recording starts with a couple of seconds of digital silence or room noise, then "Hello, hello, hello". Earlier episodes also have stream-only chatter ("we're live", retakes, "I'm going to bring her to the stage", "I'll put you back in the green room", on-screen website or link lines, lost-connection stretches). Those are cut from the Spotify audio; the `cuts[].note` entries and each episode's "what was done" section in `spotify/README.md` list them, which makes a ready list of moments to avoid or watch for in a reel.
- Spotify loudness is -16 LUFS; the Shorts use -14 LUFS (`shorts/tools/finish_audio.sh`). Do not mix the two up.
- The voice chain in `build_episode.py` (`VOICE_CHAIN`: high-pass 80 Hz, a small cut at 260 Hz, lifts at 3 kHz and 7.5 kHz, a 2.4:1 compressor, a limiter) is the same light clean-up the S4E1 Shorts use. Reuse it for consistency.
- Brand: the HOPE pill colour is `(228, 3, 105)`; the cover script uses Inter Bold. The other sessions use Playfair Display and Montserrat; see their READMEs and the `branding/` folder on the media-kit branch.
- Spellings that matter: Cheryl **Pullins**, Andrea **Harrison**, guest names as in section 3, plus "HOPE Chat Live" (the user writes HCL), "Hope Magazine", "myhopemag.com". The recogniser's usual mistakes are listed in each `episodes/sNeN.py` under `transcript_fixes`.

## 6. How an episode is made (overview)

Plan file `spotify/episodes/sNeN.py` (a dict called `EPISODE`) plus the shared tools:

| Tool (`spotify/tools/`) | Job |
|---|---|
| `transcribe.py` | Word-level ASR with sherpa-onnx and NVIDIA Parakeet TDT 0.6B v2 (int8) |
| `make_raw_transcript.py` | Full-video transcript txt (no cuts, no fixes), what the user gets first |
| `build_episode.py` | Cut, tighten pauses, add bumpers, master to -16 LUFS, encode MP3 with tags and cover, write `edit_list.json` and `build_report.txt` |
| `make_transcript.py` | Corrected `.txt` and `.srt` from an ASR run of the finished MP3, applying `transcript_fixes` |
| `make_cover.py` | Season 4 cover with the episode pill |

What the builder does, in numbers: the part of the recording between `start` and `end`; hand `cuts` (each `a` to `b`, with a short equal-power crossfade, usually 12 ms, and an optional silent `pad`); every quiet run (below -36 dBFS, smoothed over 50 ms) of 0.9 s or more is shortened to `0.55 + 0.12 * (length - 0.9)` seconds, at most 0.95 s, keeping a 0.25 s lead, joined with a 20 ms crossfade; a small step skips a click or burst at the start of the kept piece (`pauses["tick_db"]`, default -32, S4E7 to S4E9 use -40); then INTRO (the host's voice comes in at 39.0 s) and OUTRO (first 3 s skipped, 1 s overlap), a look-ahead limiter loop that lands on -16 LUFS integrated and at most -1.0 dBTP **measured on the encoded MP3**, then libmp3lame 128 kbps CBR, 44.1 kHz stereo, ID3 tags and a 1400 px cover. The bumpers and cover art are in `spotify/assets/`. Nothing in the builder is episode-specific except the plan file.

## 7. Doing the next episode (recipe)

The user's pattern, every time: they send a Drive folder link (and sometimes the YouTube title and description) and say "transcribe first, give me the txt file, then make the Spotify episode".

1. **Download.** List the folder with the Drive MCP `search_files` (`parentId = '<folder id>'`, check `nextPageToken`), then download the MP4 to `spotify/.cache/sNeN_source.mp4`:
   `curl -sSL -o <file> "https://drive.usercontent.google.com/download?id=<file id>&export=download&confirm=t"` (check the size against the listing).
2. **Transcribe** with `transcribe.py` (about 3 minutes for 35 minutes of video on 4 threads; run it in the background), then `python3 -I spotify/tools/make_raw_transcript.py <asr.json> spotify/S4Ex/S4Ex_full_transcript.txt "<video name>" <seconds>` and **send that txt to the user first** (`SendUserFile`, attach). Then carry on.
3. **Read the whole transcript sentence by sentence** (one sentence per line with start and end is easiest). Decide the real start (the show opens on "Hello, hello, hello"), the end, and what to cut: retakes, stream-only asides ("we're live", "put the link in the chat", "bring her to the stage"), on-screen website or link checks, the green-room goodbye, lost-connection stretches. Keep what carries meaning, including viewer comments read aloud and sponsor reads, and say so in the notes. Cut points are placed from audio energy, not transcript times; test-join and transcribe each one (section 5).
4. **Write the plan** `spotify/episodes/sNeN.py` (copy the latest one). Tags: title `Episode NN: <name> with <guest> | S04E0X`, artist = the host, track = episode number. Then the cover: `python3 -I spotify/tools/make_cover.py "<The Art of ...>" spotify/S4Ex/S4Ex_cover` and delete the extra `*_native.png` it writes. Long names shrink; below a readable size it stops and wants a shorter pill (S4E6 uses "OWNING YOUR BRILLIANCE").
5. **Build:** `python3 -I spotify/tools/build_episode.py s4e9` (**lowercase slug**; use the venv python; 4 to 15 minutes depending on length; run in the background and watch with Monitor).
6. **Check** (every episode got all of these):
   - Removed-span audit: the loudest 50 ms-smoothed level inside every removed pause must be below -36 dBFS (speech sits at -10 to -25), so no speech was lost.
   - Click scan: at every join compare the sample-to-sample jump with its neighbours. Joins around -30 dB or lower are fine; anything louder that is not a word onset needs a look (S4E9's first build had one at -22 dB, a breath onset, fixed with a hand trim; S4E7 had a lip smack, fixed with `tick_db`).
   - Transcribe the finished MP3 and diff it against the source transcript (difflib on normalised words): 97 to 99% matches is normal; read each hand-cut join in the new transcript; spot-check that each chapter time lands on its line.
   - `ffprobe` the tags, and read the loudness and true peak in `build_report.txt`.
   - You cannot play audio here. Say "not listened to" and list any word that might be explicit.
7. **Transcript:** copy the ASR JSON to `spotify/.cache/sNeN_asr.json`, run `python3 -I spotify/tools/make_transcript.py sNeN spotify/.cache/sNeN_asr.json`, read it for garbles (names, "highest" for Hyacinth, and so on), add `transcript_fixes` to the plan and rerun. The fixes are matched against the ASR of the finished MP3, which words things slightly differently from the ASR of the source.
8. **Write `episode-details.md`** (copy the latest one): files table, form fields, short and full description, chapters (from S4E9 on: the floor of the time in seconds, never rounded up, so a chapter never starts after its first word), credits, tags, and the numbered "Things worth a quick look" list (assumptions, guessed spellings, explicit-word check, time-sensitive lines, what was left in on purpose, what was cut and when).
   - The top of the description is the user's own YouTube copy, word for word, **without** the StreamYard affiliate line. If they did not send it, write a draft from the host's intro and say so.
9. **README:** add the table row and a "what was done" section to `spotify/README.md`, and update the folder-layout line.
10. **Commit and push** to the branch you were given. Early checkpoint (plan, cover, raw transcript), then the MP3 once the checks pass, then details and README. Send the user: the cover (render), then the MP3, details and transcript (attach).

## 8. Environment notes

- **Container resets** wipe the scratchpad and anything git-ignored. To rebuild the tools: `python3 -m venv <dir>`; `pip install numpy pillow scipy sherpa-onnx`; download `sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2` from the sherpa-onnx `asr-models` release on GitHub and set `PARAKEET_DIR` to the extracted folder. ffmpeg and ffprobe are already installed. Run every Python script with `python3 -I` (the downloaded media is untrusted data).
- **Disk.** `spotify/.cache/` grows by several GB per episode (source MP4, mono `.npy`, body and final `.wav`). Delete the `*_body.wav`, `*_final.wav`, `*_premaster.npy` and `*_mono.npy` files of finished episodes when space gets tight; keep nothing there you cannot regenerate.
- **The recordings** are noise-gated mono StreamYard files, 30 to 65 minutes. The ASR cache JSON is the only expensive thing to redo (3 minutes).
- **Background work.** A foreground `sleep` is blocked; start long jobs with `run_in_background` and wait with a Monitor `until` loop on the log. The slug passed to the builder is lowercase (`s4e9`).
- **Git.** Work only on the branch you are told to use. The session's Stop hook keeps asking to commit and push untracked or uncommitted files, so push a checkpoint early and keep large intermediate MP3s out of history (an MP3 you may still rebuild should wait until its checks pass). Commits end with the trailer lines the session instructions give. No pull requests unless asked. The GitHub MCP tools are retired; use `gh api` REST if you need GitHub.
- **Privacy.** Do not put the user's email address or personal details in web searches, URLs or any external request.

## 9. Open items at the time of writing

- **Episode numbers in titles.** The user's format is `Episode NN: <name> | S04E0X`. Known from the user: S4E3 is 20 and S4E6 is 22. Inferred: S4E7 = 23, S4E8 = 24, S4E9 = 25. **Unknown: S4E1, S4E2, S4E4, S4E5** (their titles are still the old format); ask rather than guess.
- **S4E9 description** is a draft written from the host's intro, because the user had not sent the YouTube copy yet.
- **Explicit flag:** listen to about 52:04 in S4E8 ("what the shiggity?") and about 20:01 in S4E9 ("bit by bit") before leaving Explicit set to No.
- **S4E7** has an 8.2 s silence at about 48:14 in the source that is now 0.9 s; the details file offers to restore a longer beat.
- **None of the audio was listened to** by this session; only transcripts, energy measurements and join tests were checked.
- Branch `claude/funny-ritchie-5v203y` is not merged into `main` (section 4).
