# HOPE Chat Live · Spotify cuts

Audio-only versions of each HOPE Chat Live episode for Spotify: the intro and outro bumpers added, retakes and stream-only asides removed, long pauses tightened, loudness set for podcasts, plus the episode artwork and the upload details. Everything for Spotify lives in this folder; nothing outside it was changed.

| Episode | Folder | Status |
|---|---|---|
| S4E1 · The Art of Healing with Dr. Linjo | [`S4E1/`](S4E1/) | Done: 51:47, ready to upload. Start with [`S4E1/episode-details.md`](S4E1/episode-details.md). |
| S4E2 · The Art of Celebration with Bianca B. King | [`S4E2/`](S4E2/) | Done: 37:48, ready to upload. Start with [`S4E2/episode-details.md`](S4E2/episode-details.md). |
| S4E3 · The Art of Mentorship with Shawn Cunningham | [`S4E3/`](S4E3/) | Done: 65:19, ready to upload. Start with [`S4E3/episode-details.md`](S4E3/episode-details.md). |
| S4E4 · The Art of Restoring Your Energy with Michelle McCoy | [`S4E4/`](S4E4/) | Done: 36:55, ready to upload. Start with [`S4E4/episode-details.md`](S4E4/episode-details.md). |
| S4E5 · The Art of Gathering with Erica McLain | [`S4E5/`](S4E5/) | Done: 52:47, ready to upload. Start with [`S4E5/episode-details.md`](S4E5/episode-details.md). |
| S4E6 · The Art of Owning Your Brilliance with Felicia Davis | [`S4E6/`](S4E6/) | Done: 29:48, ready to upload. Start with [`S4E6/episode-details.md`](S4E6/episode-details.md). A raw transcript of the original video is in the folder too. |
| S4E7 · The Art of Simplicity with Dr. Kudzai Dombo | [`S4E7/`](S4E7/) | Done: 61:38, ready to upload. Start with [`S4E7/episode-details.md`](S4E7/episode-details.md). A full transcript of the original video is in the folder too. |
| S4E8 · The Art of Giving with Twanda Young | [`S4E8/`](S4E8/) | Done: 62:42, ready to upload. Start with [`S4E8/episode-details.md`](S4E8/episode-details.md). A full transcript of the original video is in the folder too. |
| S4E9 · The Art of Reinvention with Hyacinth Tucker | [`S4E9/`](S4E9/) | Done: 34:43, ready to upload. Start with [`S4E9/episode-details.md`](S4E9/episode-details.md). A full transcript of the original video is in the folder too. The description is my draft (no YouTube copy was sent). |

## S4E1, what was done

The recording is the six chunks in `S4E1-main vid/chunks/` joined (52:21 of speech after about 3 minutes of dead air and a restart at the top).

**Cut** (`episodes/s4e1.py`, every point placed from the audio, not the transcript times, which drift by up to 0.3 s):

- Dropped the first 190 s: about 150 s of digital silence while the stream was not running, then Cheryl talking with her mic muted and "Okay, here we go."
- Intro retake: the repeated "where we celebrate stories" and "Hold on, one second, I'm giving a little bit of feedback."
- "All right, let's try this again. Welcome," before the guest welcome.
- The closing hiccup: "Oops, I hit the button before she was able to finish…", "I do want to bring Dr. Linjo… Oh, she popped off… I'll just keep it going with our closing", and the on-screen aside "I'm gonna put our website up here as we close out."
- Ended on "keep living with hope" with half a second of room.
- Total from hand cuts: 49 s. Nothing else was cut: no words, no "ums", no stumbles.

**Tightened:** every pause of 0.9 s or more was shortened to between 0.55 s and 0.95 s (a 0.9 s gap becomes 0.55 s, 1.5 s becomes 0.62 s, 4 s becomes 0.9 s): 93 pauses, 64 s in all. Shorter pauses were left alone, since that is normal turn-taking. The one exception is the guided breath near 37:36 ("take a big breath… I am safe… I am getting help now"), where the quiet is deliberate: only its four longest silent stretches were trimmed (6.7 s in all, down to 2.5 s each) and the breaths themselves are untouched. Every splice sits inside a gated silence (the mics are noise-gated, pauses are -60 to -90 dBFS) or in the closure between two words, with a 12–20 ms crossfade.

**Added:** `assets/INTRO_hopepodcast.mp3` (host starts over the last of its music bed, 39 s in) and `assets/OUTRO_hopepodcast.mp3` (slides in under Cheryl's sign-off). The outro repeats a "thank you for joining us" that Cheryl also says, which is how the two were supplied.

**Mastered:** the same light voice clean-up chain as the S4E1 Shorts (high-pass 80 Hz, mud cut, presence lift, gentle compression), then -16 LUFS integrated, true peak -1.3 dBTP (measured on the MP3, ceiling -1.0), MP3 128 kbps CBR, 44.1 kHz stereo. The recording is one mono mix, so the voices sit in the centre and the bumpers keep their own stereo.

**Checked:**

- Every stretch removed by the pause tightening is at least 20 dB below speech (loudest removed 50 ms level: -35.8 dBFS; speech is -10 to -25), so no speech was removed.
- All 98 splices scanned for clicks; the few transients near a splice are mouth noises that were already in the recording.
- The finished MP3 was transcribed again and compared with the transcript of the source: the five hand-cut joins read cleanly ("…Hope Magazine. Where we celebrate stories that inspire…", "…self-trust. Welcome, Dr. Linjo.", "…I've been a student. I just want to thank Dr. Linjo…", "…compassion. And thanking you for joining us…", "…benefit from it. And so be sure this episode is so full…" (that last word group is how the recogniser spells what Cheryl says)).
- All 19 chapter times in the details file land on the line they name.
- I have not listened to it (I cannot play audio here), so give it one pass at the splices before you publish. The times are in `S4E1/edit_list.json`: every kept range of the source with where it sits in the MP3.

**Artwork:** your Season 4 art with a second pill under SEASON 4 reading THE ART OF HEALING, same magenta (#E40369), same fully-rounded shape, right edges lined up, set clear of the headline. Your file is 1254 px, so the 3000 px version is an upscale of it with the new pill drawn at native size, so both pills have the same edges; if you have a bigger master of the art, run the cover script on that.

## S4E2, what was done

The recording is the five chunks in `video_chunks/` joined (37:16). Unlike S4E1 it was already trimmed to the start of the show and is cleaner throughout, so there is much less to cut. Same recipe, same tools (`episodes/s4e2.py`).

- **Start** 1.85 s in, 0.2 s ahead of "Hello, hello" (the first 2 s are room noise).
- **Cut** (2 hand cuts, 19.6 s): the microphone check at the top ("…and I want to double check and make sure my microphone is on because last week… It all looks good. So"), which now reads "I'm Cheryl Pullins. Welcome to episode two of season four."; and the on-screen aside at the end ("at myhope.com, and I'll put it on here for you"), which now reads "…visit Hope Magazine at myhope.com for more inspiring stories…".
- **Tightened** 39 pauses of 0.9 s or more (22.5 s), same rule as S4E1. There is no guided-breath exception here.
- **Ended** on "I'll see you next time" with half a second of room, then the outro.
- **Mastered** the same way: -16 LUFS, -1.1 dBTP, MP3 128 kbps CBR.
- **Checked:** the loudest stretch removed by the pause tightening is -40.9 dBFS (speech is -10 to -25), so no speech was lost; none of the 41 splices flagged for clicks; the finished MP3, transcribed again, matches the source transcript at 98% word for word (the rest is recogniser noise), both hand-cut joins read cleanly, and all 15 chapter times land on the line they name. Not listened to (I cannot play audio here).
- **Cover:** same art, the new pill reads THE ART OF CELEBRATION.

## S4E3, what was done

The recording is the twelve chunks in `s4e3/chunks/` joined (64:54). It starts right at the top of the show and is clean, so, as with S4E2, there is little to cut. Same recipe, same tools (`episodes/s4e3.py`).

- **Start** 1.22 s in, just ahead of "Good afternoon" (digital silence, then a click, before it).
- **Cut** (1 hand cut, 4.4 s): the live-stream schedule line at the very end, "Next week, Tuesday, 12:30, same time, same place." It would be wrong for a podcast listener. The close now reads "…we look forward to seeing you next week. God bless you. Take care."
- **Tightened** 68 pauses of 0.9 s or more (46.9 s), same rule as S4E1 and S4E2.
- **Ended** on "Take care" with half a second of room, then the outro.
- **Mastered** the same way: -16 LUFS, -1.5 dBTP, MP3 128 kbps CBR.
- **Checked:** the loudest stretch removed by the pause tightening is -36.8 dBFS (speech is -10 to -25), so no speech was lost. Of the 69 splices, the few with a transient next to them are mouth noises already in the recording or a word tail that was decaying at the cut (crossfaded), not splice clicks. The finished MP3, transcribed again, matches the source transcript at 97% word for word (the rest is recogniser noise), the one hand-cut join reads cleanly, and all 21 chapter times land on the line they name. Not listened to (I cannot play audio here).
- **Cover:** same art, the new pill reads THE ART OF MENTORSHIP. The host is Andrea Harrison, so the MP3's artist tag is her name (S4E1 and S4E2 use Cheryl Pullins).

## S4E4, what was done

The source is one MP4 (36:50) downloaded from Google Drive into `.cache/s4e4_source.mp4` (git-ignored, so the repo does not carry the video). Same recipe, same tools (`episodes/s4e4.py`).

- **Start** at "So, welcome back to Hope Chat Live" (11.9 s in). The first 12 s are the stream opening ("Yes, we are live… Welcome, welcome, welcome… You have no idea.").
- **Cut** (1 hand cut): the on-screen aside near the end, "And I'm gonna put the magazine URL up on the screen so you have it there if you're watching the actual podcast." The close now reads "…share this episode. Visit Hope Magazine, myhopemag.com…".
- **Tightened** 79 pauses of 0.9 s or more (49 s), same rule as the others.
- **New in the tool:** the pause cutter now skips a mouth click or key tap that sits right where the kept audio would start (one such tick showed up at about 7:15 in the first S4E4 build and was moved past). S4E1 to S4E3 were built before this rule; the only ticks of that kind in them are two small ones in S4E3 (about -18 dBFS, at 15:57 and 27:16 on the recording's own timeline).
- **Mastered** the same way: -16 LUFS, -1.5 dBTP, MP3 128 kbps CBR.
- **Checked:** the loudest stretch removed by the pause tightening is -36.4 dBFS (speech is -10 to -25), so no speech was lost; the finished MP3, transcribed again, matches the source transcript at 99% word for word; the hand-cut join reads cleanly; the chapter times land on the line they name.
- **Cover:** same art. The pill reads RESTORING YOUR ENERGY: the full "THE ART OF RESTORING YOUR ENERGY" does not fit in a pill of the same size without getting too small to read.

## S4E5, what was done

The source is one MP4 (53:29) downloaded from Google Drive into `.cache/s4e5_source.mp4` (git-ignored). Same recipe, same tools (`episodes/s4e5.py`).

- **Start** at "Hello, hello, hello" (3.45 s in; the first 3 s are digital silence and a breath).
- **Cut** (4 hand cuts, 59.5 s), all live-stream-only: the greeting chatter after the intro ("I'm actually trying to figure out how I can post this live… Your office is beautiful… we're good"), "I'm sure there are people here in the comment section… put a one in the chat", "Let me go ahead and put the link up on the screen for you as well", and "Thanks for joining. Thanks for joining us today. And let me pull this down so I can say goodbye properly" (the sign-off that follows is kept). The sponsor read (Harper Collins, *Contend*) is left in.
- **Tightened** 90 pauses of 0.9 s or more (56 s), same rule as the others.
- **Mastered** the same way: -16 LUFS, -2.0 dBTP, MP3 128 kbps CBR.
- **Checked:** the loudest stretch removed by the pause tightening is -35.5 dBFS (speech is -10 to -25), so no speech was lost; the finished MP3, transcribed again, matches the source transcript at 98% word for word; all four hand-cut joins read cleanly (each candidate cut point was test-joined and transcribed before I picked it, because the recording's transcript times drift here); the chapter times land on the line they name. Not listened to (I cannot play audio here).
- **Cover:** same art, the new pill reads THE ART OF GATHERING. The host is Andrea Harrison, so the MP3's artist tag is her name.

## S4E6, what was done

The source is one MP4 (32:12) downloaded from Google Drive into `.cache/s4e6_source.mp4` (git-ignored). `S4E6/S4E6_raw_transcript.txt` is the uncorrected transcript of that original video. Same recipe, same tools (`episodes/s4e6.py`).

This stream had several connection drops on the guest's side, so most of the cutting is around them: 8 hand cuts, 185 s.

- **Start** at "Welcome back to Hope Chat Live" (18.8 s in). The first 18 s are "Go live… we're live… hold your breath". "Go" runs straight into "Welcome" with no pause, so I placed the cut by transcribing test joins until no stray "go" was left.
- **Cut:** the freeze in the stroke story ("Uh-oh… did I go out?… Froze, okay, yeah"), three "we lost you / she's reconnecting" stretches (the guest's restated answer after the second one is dropped, since the point had already been made), "the tech gremlins", "we have your website up on the screen", "Hang on, I'll be backstage with you", and the sponsor read's "link in the chat or the bio" line.
- **Left in on purpose:** one short stretch around 17:57 to 18:18 where host and guest overlap during a lag (I could not tell the voices apart well enough to cut it cleanly), the sponsor read, and "put those links in the chat".
- **Tightened** 29 pauses of 0.9 s or more (17 s). Most long gaps in this recording were the dropouts, which are cut.
- **Tool change:** the click-skipping rule in the pause cutter now also skips a short burst with a decaying tail, not only a bare tick.
- **Mastered** the same way: -16 LUFS, -2.3 dBTP, MP3 128 kbps CBR.
- **Checked:** the loudest stretch removed by the pause tightening is -35.1 dBFS (speech is -10 to -25); the finished MP3, transcribed again, matches the source transcript at 98% word for word; every hand-cut join reads cleanly in the transcript of the finished MP3; the chapter times land on the line they name. Not listened to (I cannot play audio here).
- **Cover:** same art. The pill reads OWNING YOUR BRILLIANCE: the full "THE ART OF OWNING YOUR BRILLIANCE" does not fit in a pill of the same size without getting too small to read.

## S4E7, what was done

The source is one MP4 (62:17) downloaded from the Google Drive folder into `.cache/s4e7_source.mp4` (git-ignored). `S4E7/S4E7_full_transcript.txt` is the uncorrected transcript of that original video. Same recipe, same tools (`episodes/s4e7.py`). A clean stream with no connection drops, so there is little to cut.

- **Start** at "Hello, hello, hello" (1.86 s in; the first 1.9 s are digital silence).
- **Cut** (4 hand cuts, 56.7 s): the stream-only promo after the show intro ("I'm going to bring her to the stage… share this live with your besties… You can watch now. Live or in the replay"), Andrea's stumbling aside about her notes ("I don't know how to explain what I'm thinking in my head. I just don't want to get it wrong"), the on-screen "I have your Instagram here… And we also have your website. Here.", and the sponsor read's on-screen link lines ("we do have a link for you here… get your pen, get your pencil, write it down"). The sponsor read itself (Harper Collins, *Contend*) is left in, and so are the viewer comments Andrea reads out.
- **Tightened** 82 pauses of 0.9 s or more (53 s), same rule as the others. The longest was 8.2 s of silence at about 48:14 on the MP3 (now 0.9 s); the details file offers to restore a longer beat there.
- **Tool change:** the click-skipping rule in the pause cutter has a new per-episode setting, `pauses["tick_db"]` (default -32 dBFS, so S4E1 to S4E6 rebuild as before). S4E7 uses -40, because the first build left a soft lip smack right at a join at about 51:44; it and one more are now moved past (17 ms and 14 ms).
- **Mastered** the same way: -16.1 LUFS, -1.6 dBTP, MP3 128 kbps CBR.
- **Title:** "Episode 23: The Art of Simplicity with Dr. Kudzai Dombo | S04E07", in the format asked for after S4E6 (Episode 22). The 23 is inferred from that. S4E6's title and MP3 tag were updated to the same format at the same time.
- **Checked:** the loudest stretch removed by the pause tightening is -35.9 dBFS (speech is -10 to -25), so no speech was lost; the finished MP3, transcribed again, matches the source transcript at 98.8% word for word (the rest is recogniser noise and fillers); all four hand-cut joins read cleanly; of the 86 splices, the four the click scan flags are word onsets, breaths and decaying word tails, not clicks; all 22 chapter times land on the line they name. Not listened to (I cannot play audio here).
- **Cover:** same art, the new pill reads THE ART OF SIMPLICITY. The host is Andrea Harrison, so the MP3's artist tag is her name.

## S4E8, what was done

The source is one MP4 (65:30) downloaded from the Google Drive folder into `.cache/s4e8_source.mp4` (git-ignored). `S4E8/S4E8_full_transcript.txt` is the uncorrected transcript of that original video (made with `tools/make_raw_transcript.py`). Same recipe, same tools (`episodes/s4e8.py`). A clean stream with no connection drops, so there is little to cut.

- **Start** at "Hello, beautiful people" (1.93 s in; the first 2 s are digital silence).
- **Cut** (5 hand cuts, 84.4 s): Andrea deliberating live ("which one of these do I go with now? Hmm"), the on-screen website check near the end ("this is your website, correct?… I left out the L. Let's fix that" and the repeated website and email lines, the email is kept once), "So this is the correct one… And then here's the website", the green-room goodbye ("I'm going to put you back in the green room, but don't leave… I'm here. I'm here"), and the sponsor read's on-screen link lines. The sponsor read itself (Harper Collins, *Contend*) is left in, and so are the viewer comments Andrea reads out.
- **Tightened** 209 pauses of 0.9 s or more (153.5 s), same rule as the others. This recording has many 1 to 3 second gaps, so it is the most tightened so far.
- **Tool settings:** `tick_db` -40, as for S4E7. New tool `make_raw_transcript.py` writes the full-video transcript.
- **Mastered** the same way: -16.1 LUFS, -1.6 dBTP, MP3 128 kbps CBR.
- **Title:** "Episode 24: The Art of Giving with Twanda Young | S04E08". The 24 is inferred from S4E6 = 22 and S4E7 = 23.
- **Checked:** the loudest stretch removed by the pause tightening is -35.7 dBFS (speech is -10 to -25), so no speech was lost; the finished MP3, transcribed again, matches the source transcript at 98.6% word for word (the rest is recogniser noise and fillers); all five hand-cut joins read cleanly; of the 214 splices, the two the click scan flags are word onsets, not clicks; all 17 chapter times land on the line they name. Not listened to (I cannot play audio here).
- **Cover:** same art, the new pill reads THE ART OF GIVING. The host is Andrea Harrison, so the MP3's artist tag is her name.

## S4E9, what was done

The source is one MP4 (33:54) downloaded from the Google Drive folder into `.cache/s4e9_source.mp4` (git-ignored). `S4E9/S4E9_full_transcript.txt` is the uncorrected transcript of that original video (made with `tools/make_raw_transcript.py`). Same recipe, same tools (`episodes/s4e9.py`). A short, clean stream with almost nothing to cut. The host is Cheryl Pullins (as in S4E2), so the MP3's artist tag is her name.

- **Start** at "Hello, hello, hello" (2.04 s in, about 80 ms before the first word).
- **Cut** (2 content cuts, 10.7 s): the host's "Your LinkedIn is flashed up on the screen", and the green-room goodbye ("Don't go away. I'll be with you in a moment. We'll just close out the podcast. Awesome. Wow. It is just, it was."). Everything else is left in, including the viewer comment Cheryl reads out and her aside about relocating to Northern Virginia.
- **Tightened** 19 pauses of 0.9 s or more (12.0 s), same rule as the others, plus one 0.4 s pause trim by hand at about 21:30: the automatic trim there landed in the middle of the host's in-breath (a 25 dB step in room noise, the loudest join of the first build at -22 dB), so the quiet just before the breath is trimmed instead (the join is now at -44 dB).
- **Tool settings:** `tick_db` -40, as for S4E7 and S4E8.
- **Mastered** the same way: -16.0 LUFS, -1.5 dBTP, MP3 128 kbps CBR.
- **Title:** "Episode 25: The Art of Reinvention with Hyacinth Tucker | S04E09". The 25 is inferred from S4E8 = 24.
- **Checked:** the loudest stretch removed by the pause tightening is -36.4 dBFS (speech is -10 to -25), so no speech was lost; the finished MP3, transcribed again, matches the source transcript at 98.1% word for word (the rest is recogniser noise and fillers); all three hand joins read cleanly; of the 22 splices the worst is -30.5 dB (the click scan flags one at -30.7 dB, a word onset, not a click); all 18 chapter times land on the line they name. Not listened to (I cannot play audio here).
- **Cover:** same art, the new pill reads THE ART OF REINVENTION.

## Folder layout

```
spotify/
  assets/                  INTRO / OUTRO bumpers you sent, the season art (cover-source-s4.webp)
  episodes/s4e1-9.py         the edit plans: start/end, hand cuts, pause rule, tags, transcript spelling fixes
  tools/
    build_episode.py       cut, tighten, add bumpers, master, tag, write the MP3
    make_cover.py          season art + episode-name pill
    transcribe.py          word-level transcription (Parakeet TDT via sherpa-onnx)
    make_transcript.py     .txt and .srt from that transcription
    make_raw_transcript.py plain-text transcript of a whole source video (no cuts, no fixes)
  S4E1/ to S4E9/           the deliverables (MP3, covers, details, transcript, edit list, build report)
  .cache/                  intermediate audio (git-ignored)
```

## Rebuild or do the next episode

Needs ffmpeg, Python with numpy and Pillow, and (only for transcripts) sherpa-onnx plus the `sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8` model from the sherpa-onnx `asr-models` release.

```bash
python3 -I spotify/tools/build_episode.py s4e1                # about 15 minutes
python3 -I spotify/tools/build_episode.py s4e1 --encode-only  # new tags/cover, same audio (about 5 minutes)
python3 -I spotify/tools/make_cover.py "The Art of Healing" spotify/S4E1/S4E1_cover
```

For another episode: copy `episodes/s4e3.py` to a new file, point `chunks` at its files, transcribe it, read the transcript for the real start, retakes and asides, and put those cut points in (place each one from the audio energy, not the transcript times). The cover script takes any episode name (long names shrink to fit; below a readable size it stops and asks for a shorter name). All nine Season 4 episodes are done.
