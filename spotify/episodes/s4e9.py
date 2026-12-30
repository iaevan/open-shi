"""S4E9 · The Art of Reinvention with Hyacinth Tucker: edit plan for the Spotify cut.

The source is a single MP4 (downloaded from Drive into spotify/.cache/s4e9_source.mp4, git-ignored). A clean, short
stream with no connection drops, so there are two content cuts: the host pointing at the on-screen LinkedIn card, and the
"don't go away, I'll be with you in a moment" green-room goodbye before the closing. The first entry in the list is
not a content cut but a pause trim by hand: the automatic one at 1257 s landed in the middle of the host's in-breath
before "How did you balance" (a 25 dB step in room noise), so the quiet is trimmed just before the breath instead. Each content cut point was test-joined and
transcribed before being chosen (the ASR word times drift), so both joins read cleanly in a transcript of the joined
audio. The host this time is Cheryl Pullins (as in S4E2); the bumpers name both hosts.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EPISODE = {
    "slug": "S4E9",
    "chunks": [os.path.join(ROOT, "spotify", ".cache", "s4e9_source.mp4")],

    # The show opens straight on "Hello, hello, hello"; the speech starts at about 2.10 s, after 2 s of silence/room noise.
    "start": 2.04,
    "start_fade": 0.008,
    # the last word ("you.") ends at about 2027.72 s; room, then fade
    "end": 2028.10,
    "end_fade": 0.08,

    "cuts": [
        dict(a=1257.38, b=1257.78, xf=0.012,
             note='Pause trim by hand (no words): the quiet before the host\'s in-breath at "How did you balance, if you will", so the breath keeps its natural start.'),
        dict(a=1937.45, b=1940.00, xf=0.012, pad=0.20,
             note='On-screen reference: drops "Your LinkedIn is flashed up on the screen." so "...definitely come hang '
                  'out with me on LinkedIn as well. Absolutely. And actually, that\'s where I see you the most on '
                  'LinkedIn."'),
        dict(a=1948.02, b=1956.60, xf=0.012, pad=0.20,
             note='Green-room goodbye: drops "Don\'t go away. I\'ll be with you in a moment. We\'ll just close out the '
                  'podcast. Awesome. Wow. It is just, it was." so "...it\'s really, really cool. Thank you so much. '
                  'Really, really good chatting with Hyacinth."'),
    ],

    # Pause tightening, same rule as the other episodes (tick_db as for S4E7 and S4E8).
    "pauses": dict(thr=-36.0, min_len=0.9, base=0.55, slope=0.12, max=0.95, head=0.25, xf=0.020,
                   tick_db=-40.0),

    "filename": "HOPE-Chat-Live_S4E9_The-Art-of-Reinvention_Hyacinth-Tucker.mp3",
    "cover": "S4E9_cover_1400.jpg",     # embedded in the MP3 (the 3000 px file is for the upload form)
    "tags": {
        "title": "Episode 25: The Art of Reinvention with Hyacinth Tucker | S04E09",
        "artist": "Cheryl Pullins",
        "album_artist": "HOPE Chat Live",
        "album": "HOPE Chat Live | Season 4: The Art of Living Well",
        "track": "9",
        "disc": "4",
        "genre": "Podcast",
        "date": "2026",
        "copyright": "Hope Magazine",
        "comment": "Season 4, Episode 9. Cheryl Pullins talks with Hyacinth Tucker, the Laundry Fairy Godmother, about reinvention, identity and building a company and a life. myhopemag.com",
    },
    # Spelling fixes for the transcript (the recogniser's usual mistakes on this recording), applied in order.
    "transcript_fixes": [
        (r"\bCheryl (?:Poland|Polins)\b", "Cheryl Pullins"),
        (r"\bNext Fold\b", "NextFold"),
        (r"\bHyathan\b", "Hyacinth"),
        (r"\bHyatt is good\.", "Hyacinth."),
        (r"\bwant His and Junior Laundry\. Now,", "want Hyacinth doing your laundry now."),
        (r"\bHyacinth Tucker\. also known\b", "Hyacinth Tucker, also known"),
        (r"\bthe art of living\. Well,", "the art of living well,"),
        (r"\bjust shit by shit\b", "just bit by bit"),
        (r"\bto laundry\. Basketdelivery\.com\b", "to laundrybasketdelivery.com"),
    ],
}
