"""The picture plan for ICONIC: Her Story (CeCe Winans): which picture is under which words.

PLAN[beat] is an ordered list of (anchor, media, opts). `anchor` is a phrase of the beat's script text (None = the beat's first word): the picture
cuts in when that phrase starts and stays until the next anchor (the last one runs through the pause to the next beat).

media:
  "I3796"      a provided still (IMG_3796.JPG) - see IMAGES below for the specials (IPINK, IBC = the 2006 cover, I3427 = the 2026 cover)
  "S14"        a shot of the team's sample video: a live clip if it moves (CLIPS), otherwise a still taken from its middle
  "S14c@2.5"   force a clip, starting 2.5 s into the shot      "S14s@2.5"  force a still taken 2.5 s into the shot
  "BLACK"      nothing under the overlays               "WAVE"  the voice as a gold waveform (the opening)
opts: mode "cover" (fill the frame) or "frame" (the picture whole, on a soft blur of itself); pos "l"|"c"|"r" (frame mode); f=(x,y) focus of a cover crop;
      kb "in"|"out"|"l"|"r"|"u"|"d" (the slow move); xf crossfade in seconds; slow = playback rate of a short clip.
TEXT[beat] is a list of (anchor, kind, text, seconds) overlays: name | stamp | kw | big | year | songs | line.
"""
CLIPS = {13, 14, 15, 16, 17, 63, 64, 126,                  # Tiny Desk
         6, 10, 11, 20, 31, 37, 38, 42, 44, 46, 49, 50, 89, 91, 92, 96, 98, 99, 103, 108, 116, 117, 119, 120, 121, 122, 123, 124,
         129, 130, 131, 135, 138, 139, 140, 141, 142, 143, 22, 94, 76, 8, 104, 39, 41, 58, 67, 133}
SKIP = {12, 18, 19, 26, 28, 53, 54, 61, 62, 147, 148, 74, 84, 102}   # titles, paper collages and web pages in the sample

PLAN = {
    # ---------------------------------------------------------------- open
    "o1": [(None, "WAVE", {}), ("voices that carry", "S57s", {"kb": "in"}), ("take you back", "S32s", {"kb": "in"}),
           ("a family living", "I3808", {"mode": "frame", "pos": "c", "kb": "in"}), ("long drive", "S8c", {"slow": 0.62}),
           ("or a season", "S10s", {"kb": "in"})],
    "o2": [(None, "IPINK", {"mode": "cover", "f": (0.5, 0.36), "kb": "in"})],
    "o3": [(None, "S13c@0", {"slow": 0.92}), ("stages", "S14c@0", {}), ("there was no arena", "S63c@0", {}),
           ("no elaborate production", "S17c@0", {}), ("and nowhere for", "S63c@3", {}), ("just cece", "S14c@2.8", {}),
           ("a band", "S64c", {"slow": 0.7}), ("a room full", "S13c@2.4", {}), ("and songs that", "S126c@0", {})],
    "o4": [(None, "S126c@5", {}), ("believe for it", "S14c@3", {"slow": 0.9}), ("goodness of god", "S13c@3.7", {"slow": 0.9}),
           ("that's my king", "S17c@0", {"slow": 0.9})],
    "o5": [(None, "S63c@0", {}), ("but the story", "S104c@0", {}), ("anything but small", "S143c@0", {})],
    "o6": [(None, "I3801", {"mode": "cover", "f": (0.55, 0.45), "kb": "in"}), ("award winning singer", "S5", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("it is the story of a woman", "S60", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"}), ("shaped by faith", "S76c@1", {}),
           ("longevity", "I3804", {"mode": "cover", "f": (0.55, 0.4), "kb": "in"}),
           ("and a willingness", "S98c@0", {}), ("without surrendering", "S100", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"})],
    "o7": [(None, "I3800", {"mode": "frame", "pos": "c", "kb": "in"})],
    # ---------------------------------------------------------------- detroit
    "d1": [(None, "I3796", {"mode": "frame", "pos": "c", "kb": "in"}), ("in detroit", "I3810", {"mode": "cover", "kb": "in"}),
           ("music and faith", "I3808", {"mode": "frame", "pos": "c", "kb": "in"}), ("she was one of ten", "I3809", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("born to david", "I3802", {"mode": "cover", "kb": "in"})],
    "d2": [(None, "I3811", {"mode": "cover", "kb": "l"}), ("but inside the family", "I3809", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("it was part of church", "S32s", {"kb": "in"}), ("and community", "S76c@1.5", {})],
    "d3": [(None, "I3804", {"mode": "cover", "f": (0.55, 0.4), "kb": "in"}), ("long before grammy", "S5", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("television appearances", "S42c@2", {}), ("and sold out", "S37c@0", {}), ("there was a little girl", "I3796", {"mode": "frame", "pos": "c", "kb": "in"})],
    "d5": [(None, "I3811", {"mode": "cover", "kb": "r"}), ("moved into professional", "S107", {"mode": "cover", "kb": "in"}),
           ("and eventually priscilla", "I3796", {"mode": "frame", "pos": "c", "kb": "out"}), ("become known to millions", "S39", {"mode": "cover", "kb": "in"}),
           ("by the name", "I3801", {"mode": "cover", "f": (0.55, 0.45), "kb": "in"})],
    # ---------------------------------------------------------------- bebece
    "b1": [(None, "I3797", {"mode": "frame", "pos": "c", "kb": "in"}), ("became singers on", "S44c@0", {}), ("the ptl club", "S45c@0", {}),
           ("what developed there", "S46c@3", {})],
    "b2": [(None, "I3806", {"mode": "cover", "f": (0.5, 0.42), "kb": "in"}), ("two distinct voices", "I3805", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("that sounded as though", "S45c@5", {}), ("their music carried", "I3812", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("while reaching", "S49c@0", {})],
    "b3": [(None, "I3798", {"mode": "frame", "pos": "c", "kb": "in"}), ("that tension", "S55", {"mode": "cover", "kb": "in"}),
           ("became part of what", "S49c@2.2", {})],
    "b5": [(None, "I3797", {"mode": "frame", "pos": "c", "kb": "out"}), ("the celebrated duo", "I3806", {"mode": "cover", "f": (0.5, 0.42), "kb": "out"}),
           ("the only way", "S21", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"}), ("she was ready", "S20c@0", {})],
    # ---------------------------------------------------------------- solo
    "s1": [(None, "S21", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"}), ("released her solo", "S4", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("the title almost", "S3", {"mode": "cover", "f": (0.62, 0.3), "kb": "in"}),
           ("after years of being heard", "I3797", {"mode": "frame", "pos": "c", "kb": "in"}), ("and surrounded", "I3811", {"mode": "cover", "kb": "l"}),
           ("this chapter placed", "S22c@0", {})],
    "s2": [(None, "S56", {"mode": "cover", "kb": "in"}), ("it expanded it", "S36", {"mode": "cover", "kb": "in"}),
           ("over the years", "S35", {"mode": "cover", "f": (0.45, 0.4), "kb": "in"}), ("alabaster box", "S55", {"mode": "cover", "kb": "out"})],
    "s4": [(None, "S94c@0.5", {}), ("constantly reinventing", "S128", {"mode": "cover", "kb": "in"}), ("instead her evolution", "S81", {"mode": "cover", "kb": "in"}),
           ("new music", "S87", {"mode": "cover", "kb": "in"}), ("new generations", "S112", {"mode": "cover", "kb": "in"}),
           ("new responsibilities", "S114", {"mode": "cover", "kb": "in"}), ("new ways of serving", "S82", {"mode": "cover", "kb": "in"}),
           ("the presentation changed", "S104c@0", {}), ("but the center held", "S100", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"})],
    "s5": [(None, "S126c@0", {}), ("placing songs", "S13c@0", {}), ("the moment was nostalgic", "S63c@0", {}),
           ("it felt like evidence", "S17c@0", {}), ("and so was the calling", "S14c@0", {})],
    # ---------------------------------------------------------------- beyond
    "w1": [(None, "S24", {"mode": "cover", "kb": "in"}), ("the woman behind it", "S65", {"mode": "cover", "f": (0.5, 0.35), "kb": "in"}),
           ("she and her husband", "I3807", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"}), ("built a family", "S70", {"mode": "cover", "kb": "in"}),
           ("and ashley", "S72", {"mode": "frame", "pos": "c", "kb": "in"})],
    "w3": [(None, "S112", {"mode": "cover", "kb": "out"}), ("because at one point", "S73", {"mode": "cover", "kb": "in"}),
           ("in entertainment", "S94c@6", {}), ("she stepped back", "S59", {"mode": "cover", "kb": "in"})],
    "w4": [(None, "S82", {"mode": "cover", "kb": "in"}), ("she stopped traveling", "S86", {"mode": "cover", "kb": "in"}),
           ("while they served", "S114", {"mode": "cover", "kb": "in"}), ("in a twenty", "S93", {"mode": "cover", "kb": "in"}),
           ("she recalled people", "S81", {"mode": "cover", "kb": "out"}), ("her answer reflected", "S77", {"mode": "cover", "kb": "in"}),
           ("she believed she was where", "S97", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"})],
    "w5": [(None, "S76c@0", {}), ("connected to their son", "S83", {"mode": "cover", "kb": "in"}), ("today the family", "I3807", {"mode": "cover", "f": (0.5, 0.4), "kb": "out"}),
           ("with their son serving", "S114", {"mode": "cover", "kb": "out"}), ("for cece legacy", "S73", {"mode": "cover", "kb": "in"}),
           ("it is also what is built", "S112", {"mode": "cover", "kb": "in"}), ("and in the next generation", "I3808", {"mode": "frame", "pos": "c", "kb": "in"})],
    # ---------------------------------------------------------------- return
    "r1": [(None, "S131c@0", {}), ("she returned from where", "S100", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"})],
    "r2": [(None, "S86", {"mode": "cover", "kb": "out"}), ("disrupted by the pandemic", "S103c@0", {}), ("cece has described", "S89c@0", {}),
           ("the anthem", "S98c@0", {}), ("the message reached", "S99c@0", {}), ("keep hope alive", "S119c", {}), ("keep pressing", "S120c", {}),
           ("believe for healing", "S121c", {}), ("wholeness", "S122c", {}), ("and community", "S91c@0", {})],
    "r3": [(None, "S142c@0", {}), ("and something else", "S143c@0", {}), ("a career that already", "S68", {"mode": "cover", "kb": "in"}),
           ("believe for it goodness", "S104c@0", {}), ("introduced cece", "S135c@0", {}), ("the earliest bebe", "I3806", {"mode": "cover", "f": (0.5, 0.42), "kb": "in"}),
           ("or her nineteen", "S106", {"mode": "frame", "pos": "c", "kb": "in"})],
    "r4": [(None, "S141c@0", {})],
    # ---------------------------------------------------------------- still
    "t1": [(None, "S5", {"mode": "frame", "pos": "c", "kb": "in"}), ("official site", "S39c@0", {}),
           ("most awarded", "S108s", {"mode": "cover", "kb": "in"}), ("the numbers are extraordinary", "S107", {"mode": "cover", "kb": "out"}),
           ("multiple generations", "S146", {"mode": "cover", "kb": "in"}), ("younger artists", "S132", {"mode": "cover", "kb": "in"}),
           ("an intimate performance", "S14c@1", {}), ("a retrospective", "S126c@0", {})],
    "t2": [(None, "S81", {"mode": "cover", "kb": "in"}), ("consistency", "S100", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"}),
           ("cds", "S106", {"mode": "frame", "pos": "c", "kb": "in"}), ("streaming", "S58c@0", {}), ("social media", "S88", {"mode": "cover", "kb": "in"}),
           ("through all of that", "S80", {"mode": "cover", "kb": "in"})],
    "t4": [(None, "I3796", {"mode": "frame", "pos": "c", "kb": "in"}), ("becoming does not always", "I3804", {"mode": "cover", "f": (0.55, 0.4), "kb": "in"}),
           ("leaving the old version", "I3797", {"mode": "frame", "pos": "c", "kb": "in"}), ("sometimes it means", "I3801", {"mode": "cover", "f": (0.55, 0.45), "kb": "in"}),
           ("from the beginning", "IPINK", {"mode": "cover", "f": (0.5, 0.36), "kb": "in"})],
    # ---------------------------------------------------------------- generation
    "g2": [(None, "I3804", {"mode": "cover", "f": (0.55, 0.4), "kb": "in"}), ("at the same time", "IPINK", {"mode": "cover", "f": (0.5, 0.36), "kb": "in"}),
           ("for longtime listeners", "I3806", {"mode": "cover", "f": (0.5, 0.42), "kb": "in"}), ("bebe and cece", "I3805", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("alone in his presence", "S21", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"}),
           ("alabaster box", "S56", {"mode": "cover", "kb": "in"}), ("for someone younger", "S142c@0", {}), ("believe for it", "S89c@0", {}),
           ("goodness of god", "S143c@0", {}), ("a social media clip", "S88", {"mode": "cover", "kb": "in"}), ("a worship playlist", "S119c", {}),
           ("or that tiny desk", "S14c@0", {}), ("those audiences", "S63c@0", {})],
    "g3": [(None, "I3804", {"mode": "cover", "f": (0.55, 0.4), "kb": "in"}), ("she can bring", "IPINK", {"mode": "cover", "f": (0.5, 0.36), "kb": "in"})],
    "g4": [(None, "S134", {"mode": "cover", "kb": "in"}), ("cece's career suggests", "S133c@0", {}), ("another possibility", "S119c", {}),
           ("legacy can also", "S126c@0", {}), ("something that can be handed", "S121c", {}), ("without being finished", "S141c@4", {})],
    "g5": [(None, "S60", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"}), ("a new chapter", "I3800", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("it can mean bringing", "S145", {"mode": "cover", "kb": "in"}), ("and allowing it", "S100", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"})],
    # ---------------------------------------------------------------- hope (the covers are placed by the build: IBC = 2006, I3427 = 2026)
    "h1": [(None, "S127", {"mode": "cover", "kb": "in"}), ("twenty years ago", "IBC", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("hope was just beginning", "S127", {"mode": "cover", "kb": "out"}), ("i was building", "IBC", {"mode": "frame", "pos": "c", "kb": "out"})],
    "h2": [(None, "IBC", {"mode": "frame", "pos": "c", "kb": "in"}), ("but we kept going", "I3427", {"mode": "frame", "pos": "c", "kb": "in"})],
    "h3": [(None, "I3427", {"mode": "frame", "pos": "c", "kb": "in"}), ("because neither", "IBC", {"mode": "frame", "pos": "c", "kb": "in"}),
           ("life happened", "S100", {"mode": "cover", "f": (0.5, 0.4), "kb": "in"}), ("there were new chapters", "I3801", {"mode": "cover", "f": (0.55, 0.45), "kb": "in"}),
           ("there were hard", "S103c@0", {}), ("there was growth", "S145", {"mode": "cover", "kb": "in"}), ("exactly how", "I3427", {"mode": "frame", "pos": "c", "kb": "out"})],
    "h4": [(None, "S114", {"mode": "cover", "kb": "in"}), ("at a different point", "S76c@0", {}), ("not because nothing", "S137", {"mode": "cover", "kb": "in"}),
           ("still purpose", "S114", {"mode": "cover", "kb": "out"}), ("still faith", "S76c@2.5", {}), ("still family", "I3811", {"mode": "cover", "kb": "in"}),
           ("still music", "S142c@0", {}), ("still hope", "I3427", {"mode": "frame", "pos": "c", "kb": "in"})],
    # ---------------------------------------------------------------- close
    "c1": [(None, "S5", {"mode": "frame", "pos": "c", "kb": "in"}), ("before the sold out", "S37c@0", {}),
           ("before the world knew", "S42c@2", {}), ("she was priscilla", "I3804", {"mode": "cover", "f": (0.55, 0.4), "kb": "in"}),
           ("a little girl from detroit", "I3796", {"mode": "frame", "pos": "c", "kb": "in"}), ("surrounded by family", "I3811", {"mode": "cover", "kb": "in"}),
           ("grounded in faith", "S76c@1.5", {}), ("and given a voice", "S14c@2", {}), ("all these years later", "IPINK", {"mode": "cover", "f": (0.5, 0.36), "kb": "in"}),
           ("still singing", "S126c@4", {}), ("and still becoming", "I3800", {"mode": "frame", "pos": "c", "kb": "in"})],
    "c2": [(None, "I3427", {"mode": "frame", "pos": "c", "kb": "in"})],
}

TEXT = {
    "o2": [("cece winans", "name", "CECE WINANS|Gospel artist for more than four decades", 4.6)],
    "o3": [("twenty twenty five", "year", "2025", 3.2), ("npr's tiny desk", "stamp", "NPR TINY DESK|2025", 3.6)],
    "o4": [("well alright", "songs", "Well, Alright|Pray|Alabaster Box|Believe For It|Goodness of God|That's My King", 11.0)],
    "o6": [("shaped by faith", "kw", "Faith", 1.6), ("family", "kw", "Family", 1.6), ("longevity", "kw", "Longevity", 1.6)],
    "o7": [("cece winans", "name", "CECE WINANS|Her story", 3.4)],
    "d1": [("priscilla marie", "line", "Priscilla Marie Winans", 4.0), ("in detroit", "stamp", "DETROIT", 3.4), ("one of ten", "stamp", "ONE OF TEN CHILDREN", 3.6),
           ("david and delores", "stamp", "DAVID & DELORES WINANS", 3.6)],
    "d3": [("long before grammy", "stamp", "LONG BEFORE THE GRAMMY STAGES", 3.6)],
    "d5": [("and eventually priscilla", "stamp", "PRISCILLA", 2.6), ("by the name", "kw", "CeCe", 3.6)],
    "b1": [("the ptl club", "stamp", "THE PTL CLUB|Early 1980s", 4.6)],
    "s1": [("in nineteen ninety five", "year", "1995", 4.2), ("alone in his presence", "line", "Alone in His Presence", 4.6)],
    "s2": [("alabaster box", "stamp", "ALABASTER BOX", 4.4)],
    "s4": [("new music", "kw", "New music.", 1.7), ("new generations", "kw", "New generations.", 1.7),
           ("new responsibilities", "kw", "New responsibilities.", 2.0), ("new ways of serving", "kw", "New ways of serving.", 1.9),
           ("but the center held", "big", "The center held.", 3.2)],
    "s5": [("three decades", "year", "1995 → 2025", 5.0)],
    "w1": [("alvin love the second", "stamp", "ALVIN LOVE II", 2.4), ("alvin love the third", "stamp", "ALVIN LOVE III", 2.2), ("and ashley", "stamp", "ASHLEY", 2.4)],
    "w3": [("she stepped back", "big", "She stepped back.", 3.6)],
    "w4": [("nashville life church", "stamp", "NASHVILLE LIFE CHURCH", 4.4), ("she believed she was where", "big", "She believed she was where she was supposed to be.", 6.0)],
    "w5": [("it is also what is built", "songs", "In people|In family|In the next generation", 6.4)],
    "r2": [("believe for it", "big", "Believe For It", 3.2), ("believe for healing", "songs", "Healing|Wholeness|Family|Community", 6.0)],
    "r4": [("this was not nostalgia", "big", "Not a comeback.|A continuation.", 5.0)],
    "t1": [("the best selling", "big", "The best-selling and most-awarded female gospel artist of all time.", 6.2)],
    "t2": [("cds", "songs", "CDs|Downloads|Streaming|Social media|Viral video", 7.4)],
    "t4": [("becoming does not always", "big", "Becoming does not always mean leaving the old version of yourself behind.", 6.0)],
    "g2": [("for longtime listeners", "stamp", "FOR LONGTIME LISTENERS", 4.0), ("for someone younger", "stamp", "FOR SOMEONE YOUNGER", 4.0)],
    "g3": [("she can bring", "big", "She can bring the history with her.", 3.6)],
    "g4": [("legacy can also", "big", "Legacy can also be something we are still building.", 6.0)],
    "h1": [("it was two thousand six", "year", "2006", 4.6)],
    "h2": [("twenty years later", "year", "2026", 4.6)],
    "h4": [("still purpose", "songs", "Still purpose.|Still faith.|Still family.|Still music.|Still Hope.", 11.0)],
    "c1": [("still singing", "songs", "Still singing.|Still serving.|Still believing.|And still becoming.", 8.0)],
}

# the sound bites: picture is the sample's own footage of her saying it (so the lips match), name card on the first second
BITE_NAME = "CECE WINANS|In her own words"
