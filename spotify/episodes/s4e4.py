"""S4E4 · The Art of Restoring Your Energy with Michelle McCoy: edit plan for the Spotify cut.

The source is a single MP4 (downloaded from Drive into spotify/.cache/s4e4_source.mp4, git-ignored). Cut points are
placed from the audio energy (inside a gated pause or between two words), because the ASR word times drift.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EPISODE = {
    "slug": "S4E4",
    "chunks": [os.path.join(ROOT, "spotify", ".cache", "s4e4_source.mp4")],

    # "Yes, we are live. We're live... Welcome, welcome, welcome. So excited that we're live. You have no idea." is
    # the stream opening; the show starts at "So, welcome back to Hope Chat Live" (speech begins at 12.08 s).
    "start": 11.92,
    "start_fade": 0.012,
    # the last word ("hope.") ends at 2203.7 s; 0.5 s of room, then fade
    "end": 2204.20,
    "end_fade": 0.08,

    "cuts": [
        dict(a=2179.70, b=2186.75, xf=0.012, pad=0.25,
             note='On-screen aside: drops "And I\'m gonna put the magazine URL up on the screen so you have it there '
                  'if you\'re watching the actual podcast." so the close reads "...share this episode. Visit '
                  'Hope Magazine, myhopemag.com..."'),
    ],

    # Pause tightening, same rule as the other episodes.
    "pauses": dict(thr=-36.0, min_len=0.9, base=0.55, slope=0.12, max=0.95, head=0.25, xf=0.020),

    "filename": "HOPE-Chat-Live_S4E4_The-Art-of-Restoring-Your-Energy_Michelle-McCoy.mp3",
    "cover": "S4E4_cover_1400.jpg",     # embedded in the MP3 (the 3000 px file is for the upload form)
    "tags": {
        "title": "The Art of Restoring Your Energy with Michelle McCoy",
        "artist": "Cheryl Pullins",
        "album_artist": "HOPE Chat Live",
        "album": "HOPE Chat Live | Season 4: The Art of Living Well",
        "track": "4",
        "disc": "4",
        "genre": "Podcast",
        "date": "2026",
        "copyright": "Hope Magazine",
        "comment": "Season 4, Episode 4. Cheryl Pullins talks with Michelle McCoy about high-functioning fatigue and restoring your energy. myhopemag.com",
    },
    # Spelling fixes for the transcript (the recogniser's usual mistakes on this recording), applied in order.
    "transcript_fixes": [
        (r"\bCheryl Collins\b", "Cheryl Pullins"),
        (r"\bpassage of Zion\b", "passage of Psalm 23"),
        (r"\bslothing off\b", "sloughing off"),
        (r"\bTreasure Wellness\b", "Treasured Wellness"),
        (r"\bTreasured Wellness\.com\b", "treasuredwellness.com"),
        (r"\btreasurewellness\.com\b", "treasuredwellness.com"),
    ],
}
