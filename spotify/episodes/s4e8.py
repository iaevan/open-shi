"""S4E8 · The Art of Giving with Twanda Young: edit plan for the Spotify cut.

The source is a single MP4 (downloaded from Drive into spotify/.cache/s4e8_source.mp4, git-ignored). A clean stream with
no connection drops, so the cuts are few: the host's on-the-spot "which question do I ask next" deliberation, the
on-screen website check at the end of the interview ("I left out the L. Let's fix that"), the green-room goodbye, and the
sponsor read's on-screen link lines. Each cut point was test-joined and transcribed before being chosen (the ASR word
times drift), so every join below reads cleanly in a transcript of the joined audio.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EPISODE = {
    "slug": "S4E8",
    "chunks": [os.path.join(ROOT, "spotify", ".cache", "s4e8_source.mp4")],

    # The show opens straight on "Hello, beautiful people."; the first 2.0 s of the recording is digital silence.
    "start": 1.93,
    "start_fade": 0.008,
    # the last word ("us.") ends at about 3925.35 s; 0.5 s of room, then fade
    "end": 3925.85,
    "end_fade": 0.08,

    "cuts": [
        dict(a=3078.70, b=3091.99, xf=0.012, pad=0.20,
             note='Host deliberating live: drops "And so I\'m trying to think: like, which one of these do I go with '
                  'now? Hmm." so "...questions that I wanted to ask you about giving. Let me talk to you a little bit '
                  'about giving from a place of lack."'),
        dict(a=3731.51, b=3760.88, xf=0.012, pad=0.20,
             note='On-screen check of the website: drops "And then this is your website, correct? t3leads.com. LT3 '
                  'leads. L okay, I left out the L. Let\'s fix that. Lt3leads.com. And I\'m on all social media as '
                  'Twanda Young. Lt3Leads.com. So the email address is also LT3. Leads.com." so "...happening in June '
                  '2027. The email address is twanda dot young at lt3leads.com."'),
        dict(a=3784.48, b=3797.07, xf=0.012, pad=0.20,
             note='On-screen check of the email and website: drops "Okay. So this is the correct one. Twanda.young at '
                  'lt3leads.com. Correct. Okay. And then here\'s the website, lt3leads.com." so "...we\'ll schedule a '
                  'time to talk. All right. All right. Well, thank you again so much for being here with us."'),
        dict(a=3808.48, b=3820.05, xf=0.012, pad=0.20,
             note='Green-room goodbye: drops "I\'m going to go ahead and put you back in the green room, but don\'t '
                  'leave. Don\'t go anywhere. I\'m here. I\'m here. I\'m here. Thank you again for the honor. '
                  'Absolutely." so "...it has been an absolute pleasure. Wow, wow, wow."'),
        dict(a=3898.85, b=3917.46, xf=0.012, pad=0.20,
             note='Sponsor read: drops "And of course, you can grab this book using this link right here at the bottom '
                  'of your screen. Go ahead and screenshot it, but you know, make sure I look cute when you do, okay? '
                  'Don\'t have me looking crazy out there. Go ahead and get your copy and" (the link was on screen) so '
                  '"...live boldly. And make sure you join us next time for our next Hope Chat Live."'),
    ],

    # Pause tightening, same rule as the other episodes. tick_db as for S4E7.
    "pauses": dict(thr=-36.0, min_len=0.9, base=0.55, slope=0.12, max=0.95, head=0.25, xf=0.020,
                   tick_db=-40.0),

    "filename": "HOPE-Chat-Live_S4E8_The-Art-of-Giving_Twanda-Young.mp3",
    "cover": "S4E8_cover_1400.jpg",     # embedded in the MP3 (the 3000 px file is for the upload form)
    "tags": {
        "title": "Episode 24: The Art of Giving with Twanda Young | S04E08",
        "artist": "Andrea Harrison",
        "album_artist": "HOPE Chat Live",
        "album": "HOPE Chat Live | Season 4: The Art of Living Well",
        "track": "8",
        "disc": "4",
        "genre": "Podcast",
        "date": "2026",
        "copyright": "Hope Magazine",
        "comment": "Season 4, Episode 8. Andrea Harrison talks with retired Brigadier General Twanda Young about leadership, grace and the art of giving. myhopemag.com",
    },
    # Spelling fixes for the transcript (the recogniser's usual mistakes on this recording), applied in order.
    "transcript_fixes": [
        (r"\bTawanda\b", "Twanda"),
        (r"\bTwanda\. Tia Young\b", "Twanda Tia Young"),
        (r"\bBlack Tide Gala\b", "Black Tie Gala"),
        (r"\bkunker burrows\b", "cockleburs"),
        (r"\bshit diggity\b", "shiggity"),
        (r"\bChi Won(?:g)? this\b", "Chew on this"),
    ],
}
