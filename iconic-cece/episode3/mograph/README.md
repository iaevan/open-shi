# Episode 3 motion graphics (Remotion)

Animated chapter titles and explainer scenes for *ICONIC: Her Story*, Episode 3 (Marla Gibbs). Everything is drawn in code (React + SVG + CSS, driven by Remotion's frame clock) from the HOPE palette and fonts; the only pictures are the supplied archival photographs and the public-domain US Census state outlines from the `us-atlas` package. Nothing is generated.

## How it fits into the film

* `tools/story3.py` lists the scenes (`B_MOG`, `A_MOG`): the phrase of Cheryl's narration where each starts and ends, and **cues** (phrases whose spoken time the scene animates to).
* `tools/plan3.py` turns those phrases into film times (from the ASR word times) and carves each scene into the shot list in place of the footage underneath it. Chapter titles are scenes too (`Chapter`).
* `tools/render_mog.py` renders every scene the timeline asks for (`node render.mjs videos …`) into `$ICONIC_WORK/ep3/mog/<id>.mp4` (1080p, 30 fps, +0.3 s tail for the dissolve into the next shot). A scene is re-rendered only if its length, cues or props changed.
* `tools/render2.py` plays those files as full-frame shots (the film's grade, grain and dissolves are applied on top) and `tools/mix3.py` adds a soft whoosh at the start of each.

## Scenes

| Composition | Where | What it shows (all facts are from the narration) |
|---|---|---|
| `Chapter` ×12 | every chapter | kicker, gold rule, title rising out of a mask over the chapter's blurred plate |
| `OwnTimeline` | cold open | Hollywood's straight "traditional timeline" against the winding line of her own; "no expiration date" |
| `Chicago`, `Detroit`, `LosAngeles` | chapters 1–2 | map: Illinois lit, Chicago pin, "born June 14, 1931", the route to Detroit and to Los Angeles |
| `Jobs` | chapter 2 | clerical → administrative → United Airlines, "stable employment" |
| `Beginner` | chapter 3 | one gold dot through the classroom, the audition spotlight, a different life, the weight of responsibilities |
| `SpinOff`, `JeffCast` | chapter 4 | *All in the Family* → *The Jeffersons* (1975), Manhattan skyline, the cast |
| `TwoJobs` | chapter 4 | *The Jeffersons* + United Airlines, side by side |
| `Emmys`, `Seasons` | chapter 4 | five nominations (1981–1985), eleven seasons (1975–1985) |
| `Setting227`, `Cast227` | chapter 5 | Washington, DC pin; Mary Jenkins and the cast |
| `BuildQuote` | chapter 6 | "a place at the table" → "what we can build" |
| `MemoryLane` | chapter 6 | Marla's Memory Lane, live music, theatre and performing-arts spaces |
| `Theme227`, `NotOnly` | chapter 7 | the *227* theme song; "not only an actress, a comedian, a mother, a businesswoman… a woman with multiple gifts" |
| `Shows`, `AgeRuler` | chapter 8 | *The Hughleys*, *Fresh Prince*, *Black-ish*, *This Is Us*; a 0–95 age ruler with her breakthrough in her forties |
| `NinetyFive` | chapter 9 | a counter to 95 |
| `Recap` | chapter 10 | the six women she was, one by one |
| `HopeIntro`, `WhatIf` ×3 | chapter 11 | the HOPE reflection: "we are allowed to grow / change / begin again / dream new dreams", the three "What if…" questions |
| `Closing` | chapter 12 | "Every woman has a story. And some stories become a legacy." and the ICONIC lock-up |

## Working on it

```bash
cd episode3/mograph
npm install
npx remotion studio                       # preview every composition (defaults carry sample cues)
node render.mjs sheet out/prev '{"Emmys":[1,3,5]}'          # review stills (set REMOTION_BROWSER if Chrome is not at the default path)
python3 ../tools/render_mog.py            # render what the timeline needs
```

Licence note: Remotion is source-available. It is free for individuals and small companies, and larger companies need a Remotion company licence (see remotion.pro); check which applies to HOPE Media Group before using these compositions in production.
