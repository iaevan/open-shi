"""The six S4E4 Shorts: sentence ranges (indices into the episode transcript, see cuts.py), hooks, colours, titles.

A Short is a list of "takes": (first_sentence, last_sentence, who) joined with hard cuts, in the order they play (not always
the order they were said: the strongest line goes first). `who` is the person talking: "guest" Michelle McCoy, "host" Cheryl Pullins.
"""
SHORTS = [
    dict(id=1, slug="wake-up-1-to-4-am", color="#4B5FA8", accent="#FFAE82",
         takes=[(289, 292, "guest"), (287, 287, "guest"), (299, 302, "guest"), (304, 305, "guest")]),
    dict(id=2, slug="labs-look-fine", color="#B9378D", accent="#FFD9EA",
         takes=[(187, 190, "guest"), (191, 191, "guest"), (197, 197, "guest")]),
    dict(id=3, slug="3pm-crash", color="#D4601E", accent="#FFE2B8",
         takes=[(230, 234, "guest"), (242, 247, "guest")]),
    dict(id=4, slug="water-before-coffee", color="#2F8FA8", accent="#D9F3FA",
         takes=[(400, 401, "guest"), (398, 399, "guest"), (403, 403, "guest"), (404, 405, "host")]),
    dict(id=5, slug="how-are-you-maintaining", color="#DE6384", accent="#FFE3EA",
         takes=[(162, 172, "guest"), (156, 157, "guest")]),
    dict(id=6, slug="pushing-through-is-not-leadership", color="#8E2A6F", accent="#FFC9E8",
         takes=[(181, 184, "guest"), (178, 179, "guest")]),
]
