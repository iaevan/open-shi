"""S4E3 · The Art of Mentorship with Shawn Cunningham: edit plan for the Spotify cut.

All times are seconds on the continuous episode timeline (the twelve chunks in "s4e3/chunks/" joined). The recording
starts right at the top of the show and is clean, so the only hand cut is the live-stream schedule line at the very
end ("Next week, Tuesday, 12:30, same time, same place"), which would be wrong for a podcast listener. Cut points are
placed from the audio energy (inside a gated pause), because the ASR word times drift.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EPISODE = {
    "slug": "S4E3",
    "chunks": [os.path.join(ROOT, "s4e3", "chunks", f"chunk{i:03d}.mp4") for i in range(12)],

    # digital silence until 1.0 s, a click at 1.0-1.2 s, then "Good afternoon" at 1.3 s
    "start": 1.22,
    "start_fade": 0.012,
    # the last word ("care.") ends at 3891.4 s; 0.5 s of room, then fade
    "end": 3891.95,
    "end_fade": 0.08,

    "cuts": [
        dict(a=3884.62, b=3889.06, xf=0.020,
             note='Live-stream schedule line: drops "Next week, Tuesday, 12:30, same time, same place." so the '
                  'close reads "...we look forward to seeing you next week. God bless you. Take care."'),
    ],

    # Pause tightening, same rule as S4E1/S4E2: pauses of at least `min_len` are shortened to `base` + `slope` x
    # (the extra length over min_len), never more than `max`.
    "pauses": dict(thr=-36.0, min_len=0.9, base=0.55, slope=0.12, max=0.95, head=0.25, xf=0.020),

    "filename": "HOPE-Chat-Live_S4E3_The-Art-of-Mentorship_Shawn-Cunningham.mp3",
    "cover": "S4E3_cover_1400.jpg",     # embedded in the MP3 (the 3000 px file is for the upload form)
    "tags": {
        "title": "Episode 20: The Art of Mentorship: Leadership, Growth & Legacy | S04E03",
        "artist": "Andrea Harrison",
        "album_artist": "HOPE Chat Live",
        "album": "HOPE Chat Live | Season 4: The Art of Living Well",
        "track": "3",
        "disc": "4",
        "genre": "Podcast",
        "date": "2026",
        "copyright": "Hope Magazine",
        "comment": "Season 4, Episode 3. Andrea Harrison talks with Shawn Cunningham about mentorship, leadership, growth and legacy. myhopemag.com",
    },
    # Spelling fixes for the transcript (the recogniser's usual mistakes on this recording), applied in order.
    "transcript_fixes": [
        (r"\bSean\b", "Shawn"),
        (r"\bCheryl Pulitz\b", "Cheryl Pullins"),
        (r"\bKintecloth\b", "Kente cloth"),
        (r"\bSteel Agnolias\b", "Steel Magnolias"),
        (r"Strategist\. [Ff]or [Ss]hine with Andrea", "Strategist for Shine with Andrea"),
        (r"\bSatin Allen\b", "Staten Island"),
    ],
}
