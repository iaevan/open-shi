# Guide: the HEYGENHYPERFRAMES session (reels from HOPE Chat Live episodes)

Written by the session that makes **9:16 reels from HOPE Chat Live (HCL) episodes** with [HyperFrames](https://hyperframes.heygen.com) (HeyGen's HTML → video framework). Read this before touching anything under `s4e*/`, `shorts/` or `S4E1-main vid/`. Other sessions keep their own guides next to this one (`GUIDE-<session>.md` at the repo root); this file only covers the reels work.

## 1. What this session is for

The owner (HOPE Media Group, host **Cheryl Pullins** or **Andrea Harrison**, editor-in-chief Cheryl) sends an episode and gets back finished social video. Two request types, both vertical 1080×1920, 30 fps:

| The owner says | You deliver |
|---|---|
| "make the recap vid" | One **recap reel**, ~2 min: branded sting, 7 chapters with colour floods, callouts, word-synced captions, call to action. |
| "make 6-8 reels / Shorts" | **6-8 Shorts**, 25-54 s each, "hook, hold, payoff". Shipped in batches of 4 plus `youtube.md`. |

Every delivery is the MP4(s) **plus a `youtube.md`** (titles, description, pinned comment, hashtags, full-episode chapters, episode link). The owner has asked for "all da info" and complained once when it was missing.

**Not this session's job** (other agents own them, don't edit): `iconic-cece/` (the *ICONIC: Her Story* documentary series) and `spotify/` (audio-only podcast cuts).

## 2. Where things live (read this first: branches)

`main` and the reels branch have diverged. At the time of writing:

| What | Where |
|---|---|
| `S4E1-main vid/` (6 Shorts), `shorts/` (S4E2, 4 Shorts), `s4e3/` (recap + 6 Shorts) | on `main` |
| `s4e4/` … `s4e9/` (recaps for S4E4-S4E9, Shorts for S4E4-S4E8) | on branch **`claude/modest-tesla-rf5ynv`**, **not yet merged to `main`** |

`git merge-tree --write-tree` of that branch into `main` is clean (no conflicts). To work on the newest pipeline: `git fetch origin claude/modest-tesla-rf5ynv && git checkout -b my-work origin/claude/modest-tesla-rf5ynv`. The newest recap tools are in `s4e9/tools/`, the newest Shorts tools in `s4e8/shorts/tools/`, and the recap music bed lives in `s4e6/shorts/music/`, so **the recap tools only run with the episode folders from that branch present**. Merging that branch into `main` needs the owner's say-so.

Episode index (host · guest · what exists):

| Ep | Title | Host · guest | Folder | Deliverables |
|---|---|---|---|---|
| S4E1 | The Art of Healing | Cheryl · Dr. Linjo | `S4E1-main vid/` | 6 Shorts |
| S4E2 | The Art of Celebration | Cheryl · Bianca B. King | `shorts/` | 4 Shorts |
| S4E3 | The Art of Mentorship | Andrea · Shawn Cunningham | `s4e3/` | recap + 6 Shorts |
| S4E4 | The Art of Restoring Your Energy | Cheryl · Michelle McCoy | `s4e4/` | recap + 6 Shorts |
| S4E5 | The Art of Gathering | Andrea · Erica McLain | `s4e5/` | recap + 6 Shorts |
| S4E6 | The Art of Owning Your Brilliance | Cheryl · Felicia Davis | `s4e6/` | recap + 6 Shorts |
| S4E7 | The Art of Simplicity | Andrea · Dr. Kudzai Dombo | `s4e7/` | recap + 8 Shorts |
| S4E8 | The Art of Giving | Andrea · Brig. Gen. (Ret.) Twanda Young | `s4e8/` | recap + 8 Shorts |
| S4E9 | The Art of Reinvention | Cheryl · Hyacinth Tucker | `s4e9/` | recap (Shorts not requested yet) |

Every `s4eN/README.md` explains that episode (cuts, takes, quirks); every `s4eN/youtube.md` is the copy that was delivered. **Read the last episode's README before starting a new one.**

## 3. The owner's standing rules (these came from corrections, don't relearn them)

1. **No frozen guest.** StreamYard exports freeze the remote guest's picture for stretches (0-10% of frames depending on the episode, a second or two at a time). Every on-screen guest moment must be live. If it can't be avoided, show an indicator that the guest had connection trouble (never needed so far). `tools/freeze_scan.py` finds the stretches; pick moments outside them and re-check the cut.
2. **The host's face stays on screen as a circle** at the bottom-right of the guest's frame whenever the guest is on the big frame. The owner reacted angrily to both extremes: too small to see her face, then covering the guest's face. The rule: **whole head visible in the circle, and the circle never touches the guest's face.** Recap: 250 px circle on the card's corner. Shorts (S4E8 "Spotlight" layout): 300 px circle set low (y 990-1290), captions moved down to y 1335-1520. When the host is the speaker she is the big frame.
3. **Whole heads in frame.** Never crop a forehead or chin off the guest or host.
4. **Music is an ElevenLabs bed**, not the coded fallback. Recap: `s4e6/shorts/music/HOPE-recap-bg-elevenlabs-v2_5.mp3` (2 min). Shorts: `s4e8/shorts/music/HOPE-reel-bg-elevenlabs-v2_5.mp3` (45 s). Both are reused episode after episode.
5. **Loudness:** voice segments gain-matched to −19 LUFS, music 18 LU under the voice and ducked, master **−14 LUFS / −1.5 dBTP** (`tools/finish_audio.sh`).
6. **Use the owner's YouTube description word for word** when they send one. Additions (chapter list, link, hashtags) go around it, and `youtube.md` says exactly what was added. Use the live URL they give you as the episode link.
7. **Get names right.** The owner's auto-transcript mangles them: "Cheryl Poland" is **Cheryl Pullins**, "Tawanda" is **Twanda** Young. Check the YouTube description and the episode itself.
8. **Look like the earlier reels.** The owner liked the established design and disliked a restyle; keep the format of the previous recap/Shorts unless asked to change it.
9. **Code goes to git, videos never do.** Videos live on Google Drive; `*.mp4`, `renders/`, `.cache/` and generated media are git-ignored. The Stop hook nags "commit and push"; treat it as a standing instruction (commit the code + docs, never media).
10. The owner is blunt and fast. Fix the thing, say plainly what was wrong, don't over-explain. Don't re-render old episodes unprompted (the S4E6/S4E7 Shorts still have the older, smaller circle; offered, not requested).

## 4. What the owner sends you

- A Google Drive folder link (the StreamYard export is the only MP4 in it, ~800 MB for a 34-min episode).
- An uploaded `S4E<N>_full_transcript.txt` (auto-transcript, **same clock as the Drive MP4**; use it for wording and names, but cut on the audio, see §6).
- The YouTube description and (usually) the YouTube live link.

Download from Drive (the Drive connector reads metadata; the bytes come from curl):

```bash
# find the file id with the Google Drive connector (search_files / get_file_metadata), then:
mkdir -p sNeM/.cache && curl -sSL -o sNeM/.cache/episode.mp4 \
  "https://drive.usercontent.google.com/download?id=<fileId>&export=download&confirm=t"
```

## 5. Setup in a fresh container

- **Pinned CLI:** always `npx --yes hyperframes@0.8.205 …` (`check`, `snapshot --at 1,3,5`, `render --video-bitrate 4000k`). It scaffolds `AGENTS.md`/`CLAUDE.md` inside each project; they say to invoke the `/hyperframes` skills before editing compositions.
- **Tools:** ffmpeg 6, Node 22, Python 3 with `numpy`, `Pillow`, `sherpa_onnx`. Chromium is pre-installed (HyperFrames renders with software GL; a 2-min recap renders in ~5 min).
- **ASR:** Parakeet TDT 0.6B via sherpa-onnx. Download `sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8` from the `asr-models` release of `k2-fsa/sherpa-onnx` and point `PARAKEET_DIR` at it. `tools/transcribe.py` writes word-level JSON.
- **Emoji (Shorts only):** the Apple emoji artwork is not in git: `npm i emoji-datasource-apple@15` in a scratch folder, then `EMOJI_PKG=<scratch>/node_modules/emoji-datasource-apple python3 -I shorts/tools/emoji.py`.
- **Untrusted input:** run Python that reads downloaded/uploaded files with `python3 -I`, keep downloads in their own folder, use the session scratchpad (not the repo) for temp files and frame dumps.
- **Waiting:** renders take minutes. Start them with `nohup … &`, then wait with a background `until grep -q "rendered in" <log>; do sleep 10; done`. Never sleep in the foreground.

## 6. Recap workflow (new episode `sNeM`)

1. **Scaffold** from the newest episode: copy `s4e9/{tools,project_template,.gitignore}` to `sNeM/`. Per episode you then edit: `tools/segdefs.py` (cuts), `tools/build_recap.py` (chapters, callouts, hero lines, text fixes), the strings in `tools/recap_lib.py` ("Season 4 · Episode N", the episode title in the header pill, the sting `#st-title` markup, the call to action), `tools/prepare_recap.py` (`FACE` crop of the host's face and the source layout), and `bubble_name` (the host's name on the circle chip).
2. **Look at the source layout** (grab a frame): in the StreamYard exports so far the host is solo full-frame at the start and end and two tiles (600×338 each) in between; check the tile coordinates every time.
3. **Transcribe + scan:**
   ```bash
   PARAKEET_DIR=… python3 -I tools/transcribe.py .cache/episode.mp4 transcripts/episode.json
   python3 -I tools/freeze_scan.py      # guest freeze map
   python3 -I tools/make_env.py         # loudness envelope used to place cuts
   python3 -I tools/sentences.py 0 240  # transcript as timed sentences between two episode seconds (the script's docstring still says S4E5; it reads this episode's transcript)
   ```
4. **Choose the story**: host's intro line (solo) → ~6 guest moments of 5-20 s that tell the arc → host sign-off. One chapter per idea; total conversation ≈ 100-110 s. Prefer quotable, self-contained lines; leave out business plugs and contact details (they go in `youtube.md`).
5. **Set cut points on the audio, not the transcript.** ASR word times drift up to ±0.5 s. `python3 -I tools/segdefs.py strip T0 T1` prints the loudness envelope (20 ms per character); put every in/out in a real pause. Edit `CUTS = [(in, out, "solo"|"guest", chapter_index), …]` (episode seconds).
6. **Cut:** `python3 -I tools/prepare_recap.py` writes `recap/assets/montage.mp4`, the host face clip and `recap/segments.json`. It snaps every segment length to whole frames; do not remove that (the concat filter pads audio to whole frames and the caption timing drifts up to ~0.17 s otherwise).
7. **Caption timing from the cut audio:** `transcribe.py recap/assets/montage.mp4 transcripts/montage.json`, then **read what the montage actually says** against the lines you meant to keep. Typical fixes: a stray word at a cut edge (move the in-point), a dropped sentence (re-transcribe a short clip and merge it into `montage.json` by hand, and note it in the README), wrong words (`TEXT_FIXES`, `FIX_NTH`, `DROP` in `build_recap.py`). The captions render each ASR word as one token ("I wasn't" is one word).
8. **Build:** `python3 -I tools/build_recap.py` creates/regenerates the whole `recap/` HyperFrames project (copies `project_template/` into it, writes `index.html`, `compositions/*`, the music bed and the sfx). Edit the generator, not the generated HTML (a rebuild overwrites it).
9. **Check:** `cd recap && npx --yes hyperframes@0.8.205 check` (0 errors; `timeline_track_too_dense` warnings are cosmetic) and `snapshot --at …` at every chapter start, mid-chapter, the sting, the end card. **Read the frames.** Things that have gone wrong here: the sting still carrying the previous episode's title; a chip on screen < 1.2 s; the host circle cutting off the chapter-title card (fixed in `recap_lib.write_index`: the circle waits until the card has faded).
10. **Render + finish:**
    ```bash
    cd recap && npx --yes hyperframes@0.8.205 render --video-bitrate 4000k -o ../renders/raw/recap.mp4
    cd .. && tools/finish_audio.sh renders/raw/recap.mp4 renders/SNEM-recap-<slug>.mp4
    ffmpeg -nostats -i renders/SNEM-recap-<slug>.mp4 -af ebur128=peak=true -f null -   # expect I ≈ −14.0, peak ≤ −1.0
    ```
11. **QA on the final MP4, not the HTML:** a contact sheet every ~2 s; the guest's face vs the host circle on every guest segment; captions not colliding with callouts; the sign-off; the end card text. Fix → rebuild → re-render.
12. **Docs and delivery:** write `README.md` (what's in it, how it was made, odd fixes) and `youtube.md` (see §8) in the episode folder; commit and push; send the MP4 and `youtube.md` to the owner (§9).

## 7. Shorts workflow (6-8 reels)

The newest pipeline is `s4e8/shorts/` (README there is the reference). Copy it to `sNeM/shorts/` and the episode's `tools/` + `.cache/` + `transcripts/` come from the recap setup above.

- **Style: "Spotlight".** The speaker fills the width in a big card (safe zone x 64-950, y 250-1520), the listener is a round bubble (300 px, whole head, name chip under the circle) low on the card's bottom-right corner, a headline on top that is swapped at every turn of the story, word-synced captions with hero lines, Apple emoji stickers. Layout constants are in `shorts/tools/lib.py`.
- **Hook, hold, payoff.** Open on a question or the most surprising line (spoken *and* as the headline from frame 0, it doubles as the thumbnail), move in short takes with a new headline at each turn (a re-hook), end on the line that answers it. 36-54 s.
- **Define takes** in `shorts/tools/defs.py` (`OVERRIDES` for hand-set cut points), planned from the transcript and placed in pauses (`tools/cuts.py`). Choose takes outside the guest's freeze stretches. If the **host** is speaking and the guest is frozen, hide the listener bubble (`prepare.py` records `freeze` windows in `takes.json`, `lib.write_index` hides the bubble).
- **Rebuild:**
  ```bash
  python3 -I shorts/tools/prepare.py          # guest_big / host_big / *_sq .mp4 + voice.m4a
  PARAKEET_DIR=… python3 -I shorts/tools/verify.py   # re-transcribes every cut, diffs against the transcript
  python3 -I shorts/tools/build.py            # hooks, re-hooks, emoji in tools/build.py CFG
  shorts/render_all.sh 1 2 3 4 5 6 7 8 && shorts/remix_all.sh   # remix_all swaps in the ElevenLabs bed and normalises
  ```
- Odd transcript tokens ("70. K") are joined in `tools/words_align.py` (`JOIN`).
- Deliver in batches of 4 plus `youtube.md`; give each Short its own title (<70 chars), description, pinned comment, hashtags.

## 8. What goes in `youtube.md`

- Header: episode title, host, guest, full-episode link, length.
- **Title options** (2-3; one plain "… | HOPE Chat Live S4 E<N> Recap 🎙️", others quoting the guest) with character counts.
- **Description:** the owner's text verbatim + "In this recap:" chapter list + "Watch the full conversation: <live URL>" + hashtags (`#HOPEChatLive #TheArtOf… #BoldBrilliantBeautiful … #Shorts`) + their StreamYard line last. Say what you added and how to remove it.
- **Pinned comment** (a question tied to the episode).
- A table of the recap's chapters with recap time and the **episode times** of each quote.
- Full-episode **chapter timestamps** (start at 0:00), built from the transcript.
- Notes: name corrections, anything the owner should confirm (e.g. a website heard in the audio).

## 9. Delivering to the owner

The owner watches in the Claude app. Send files with `SendUserFile` (MP4 with `display: "render"`, `youtube.md` as `attach`), a few lines of honest explanation: what's in it, what you checked, what you want confirmed, what you did *not* do. If something failed a check, say so. Commit and push code/docs to the working branch; **only push to `main` when the owner explicitly says to.** Don't add videos to git.

**To the owner's own drive** ("spacend drive"): see [`GUIDE-spacend-drive.md`](GUIDE-spacend-drive.md).

## 10. Lessons and traps (all hit for real)

- ASR drift is ±0.5 s: cuts on the envelope, then re-transcribe the cut and compare. Clipped first words and leaked last words are the usual bugs.
- A concat of fractional-length segments drifts; snap to whole frames (already in `prepare_recap.py`).
- The ASR may drop a whole short sentence at a splice; the captions then miss it. Re-transcribe a short clip and patch.
- Enlarging an overlay (the host circle) can start colliding with something that used to fit (the chapter-title card). Re-check the **whole** timeline after layout changes, not just the frame you changed.
- Episode-specific strings hide in `recap_lib.py` (header pill, sting, end card). Grep for the previous episode's number and title after copying.
- Names, titles and numbers on screen must match the owner's description, not the ASR.
- The same tools are duplicated per episode on purpose (each `sNeM/tools/` is a snapshot that reproduces that episode). Improve the newest copy; don't rewire old episodes unless asked.
- Untracked/uncommitted files trigger the Stop hook every turn: commit docs + code as you go.
