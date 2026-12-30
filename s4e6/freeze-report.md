# Why Felicia freezes in some S4E6 Shorts

**Short answer:** her picture is a still in the recordings themselves, in stretches where it only refreshes about every 2 seconds, while her audio keeps running. Cheryl's tile never freezes. It is not caused by the cutting, and it is **not** caused by YouTube or Drive re-encoding: the StreamYard master has the same freezes in the same places.

(The first version of this report blamed a starved YouTube re-encode. The StreamYard export disproved that, so it is corrected here.)

## What I checked

| Check | YouTube-sourced file (173 MB, 585 kb/s) | StreamYard export (759 MB, 3.0 Mb/s) |
|---|---|---|
| Guest tile is a still | 18.4% of frames, 56 stretches ≥ 1 s | 13.6% of frames, 95 stretches ≥ 1 s |
| Host tile is a still | 0 stretches ≥ 1 s | 0 stretches ≥ 1 s |
| Pattern | still for a whole 6 s keyframe interval | still in steps of exactly 2.0 s (e.g. 30.9–32.9, 32.9–34.9, … in Short 1) |
| Same frames in the same Short windows? | Short 1, 4, 6 | Short 1, 4, 6 |

The audio of both files lines up to within 0.02 s, so the same moments were cut. In the frozen stretches the mouth is moving in the audio but the face only changes at each 2 s update, which is what a camera feed arriving at about 0.5 frames per second looks like (a weak upload on her side while recording). That is my reading of the data; the files cannot prove why her feed was slow.

## Which Shorts are affected (time inside the Short)

| Short | Felicia's picture is a still (or refreshes only about once a second) |
|---|---|
| 1 One more year, two strokes | 30.1–40.2 s (the last ~10 s) |
| 2 Her own voice | 19.3–20.5 s |
| 3 Why prepared women freeze | 17.7–21.5 s |
| 4 Are you enforcing your boundaries | 6.1–11.2 s |
| 5 Stop over-explaining | 2.3–3.8, 4.4–5.7 and 6.3–9.1 s, only in her bubble while Cheryl speaks |
| 6 Stop putting it on pause | 4.7–22.8 s and 34.6–36.4 s |

(An earlier table here listed Shorts 2, 3 and 5 as clean; that was measured on the YouTube-sourced file with a stricter test. The windows above come from the StreamYard export that the Shorts are now cut from.)

## What the Shorts do about it

All six are re-cut from the StreamYard export (sharper: 3.0 Mb/s instead of 0.6). In the stretches above, the big card switches to **Cheryl's live listening shot** (a reaction cut) and Felicia's bubble steps aside; in a long stretch the shot punches in and out every ~3.4 s. Her voice, the captions and the headline carry on. When her picture is live again the card goes back to her. The windows are found automatically from the scan (`shorts/tools/prepare.py` writes them to `takes.json` as `freeze`).

## If you want her on screen the whole time

Her own **local recording** would fix it: StreamYard can record each guest's camera on their own computer (separate from the live feed), which is not affected by her connection. If that exists for this episode, drop it in the Drive folder and the three affected Shorts can use it for her half. `python3 -I s4e6/tools/freeze_scan.py <file>` prints the same table for any new file.
