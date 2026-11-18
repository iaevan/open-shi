# Why Felicia freezes in some S4E6 Shorts

**Short answer:** it is in the episode file on Drive, not in the cutting. Cheryl's tile never freezes; Felicia's tile is a still picture for 18% of the episode.

## What I checked

| Check | Result |
|---|---|
| Is my copy the Drive file? | Yes. Same size to the byte (173,071,952) as the Drive file `The Art of Owning Your Brilliance with Felicia Davis _ HOPE Chat Live _ S4 E6.mp4`. It is the only S4E6 video in the Drive search. |
| How is the file encoded? | 1280×720 H.264 at **585 kb/s** (very low for 720p), a keyframe every **6 s**, tagged `encoder: Google`. The file name (`_` in place of `|`) and the 1933 s length match the YouTube upload of this episode, so it looks like a YouTube download. |
| Where does it freeze? | Frame-by-frame scan of both tiles (`tools/freeze_scan.py`): Felicia's picture does not change in 18.4% of the episode's frames, in 56 stretches of 1 s or more (173 s in total). Cheryl's tile: 0 stretches. |
| Pattern | Most freezes last a whole 6 s keyframe interval and the picture only refreshes at the next keyframe (e.g. frozen 486.5–492.2 s, updates, frozen 492.5–498.2 s). Lagging video on a bad connection would not line up with the encoder's keyframes; a starved re-encode does. This is my reading of the data, not something I can prove from the file alone. |
| Is it my cut? | No: the same frames come out of the source file at those times (first frames of the guest at 485, 489 and 493 s are the same picture while she is speaking). |

## Which Shorts are affected (time inside the Short)

| Short | Frozen guest picture |
|---|---|
| 1 One more year, two strokes | 30.1–33.1 s and 33.4–39.1 s (last ~9 s) |
| 2 Her own voice | clean |
| 3 Why prepared women freeze | clean |
| 4 Are you enforcing your boundaries | 6.1–8.0 s and 8.3–11.2 s |
| 5 Stop over-explaining | clean |
| 6 Stop putting it on pause | 4.7–22.8 s (almost all of Felicia's answer) |

## The fix

Re-cut from the master recording (the file before YouTube/Drive re-encoded it: the StreamYard or Zoom export, or the original upload) if Felicia is live there. The pipeline is script-driven, so Shorts 1, 4 and 6 can be rebuilt in the old layout the same day once that file is in the Drive folder. `python3 -I tools/freeze_scan.py <new file>` prints the same table for any source, so the new file can be checked before cutting.

I tried to fetch the YouTube version for comparison, but YouTube blocks automated downloads from this server (bot check), so I could not check whether the YouTube renditions are clean.
