"""S4E5 · The Art of Gathering with Erica McLain: edit plan for the Spotify cut.

The source is a single MP4 (downloaded from Drive into spotify/.cache/s4e5_source.mp4, git-ignored). Cut points are
placed from the audio energy plus a check of how the joined audio transcribes, because the ASR word times drift.
The cuts are the live-stream-only lines: the "I'm trying to figure out how to post this live" greeting chatter, "put a
one in the chat", and two "I'll put it on the screen" lines at the end.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EPISODE = {
    "slug": "S4E5",
    "chunks": [os.path.join(ROOT, "spotify", ".cache", "s4e5_source.mp4")],

    # digital silence until 3.2 s, then a breath, then "Hello, hello, hello" at 3.7 s
    "start": 3.45,
    "start_fade": 0.012,
    # the last word ("beautiful.") ends at 3206.3 s; 0.5 s of room, then fade
    "end": 3206.85,
    "end_fade": 0.08,

    "cuts": [
        dict(a=63.80, b=96.60, xf=0.010, pad=0.15,
             note='Greeting chatter: drops "I\'m actually trying to figure out how I can post this live... Conversation '
                  'amongst girlfriends... Your office is beautiful... we\'re good. So" so "Oh, I\'m great." goes '
                  'straight to "I guess what I should say to you first is: Erica, talk nerdy to me."'),
        dict(a=2792.10, b=2801.15, xf=0.010, pad=0.15,
             note='Drops "And I\'m sure there are people here... in the comment section... Actually, if that\'s you, '
                  'put a one in the chat."'),
        dict(a=3173.25, b=3181.05, xf=0.012, pad=0.20,
             note='Drops "Let me go ahead and put the link up on the screen for you as well." (sponsor read)'),
        dict(a=3187.45, b=3197.85, xf=0.020,
             note='Drops "Thanks for joining. Thanks for joining us today. And let me pull this down so I can say '
                  'goodbye properly." (the sign-off that follows is kept)'),
    ],

    # Pause tightening, same rule as the other episodes.
    "pauses": dict(thr=-36.0, min_len=0.9, base=0.55, slope=0.12, max=0.95, head=0.25, xf=0.020),

    "filename": "HOPE-Chat-Live_S4E5_The-Art-of-Gathering_Erica-McLain.mp3",
    "cover": "S4E5_cover_1400.jpg",     # embedded in the MP3 (the 3000 px file is for the upload form)
    "tags": {
        "title": "The Art of Gathering with Erica McLain",
        "artist": "Andrea Harrison",
        "album_artist": "HOPE Chat Live",
        "album": "HOPE Chat Live | Season 4: The Art of Living Well",
        "track": "5",
        "disc": "4",
        "genre": "Podcast",
        "date": "2026",
        "copyright": "Hope Magazine",
        "comment": "Season 4, Episode 5. Andrea Harrison talks with Erica McLain about designing spaces that bring people together. myhopemag.com",
    },
    # Spelling fixes for the transcript (the recogniser's usual mistakes on this recording), applied in order.
    "transcript_fixes": [
        (r"\bMcClain\b", "McLain"),
        (r"\bmesophonia\b", "misophonia"),
        (r"\bquinc[ei]+n[a-z]+\b", "quinceañera"),
    ],
}
