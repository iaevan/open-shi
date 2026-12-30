"""The eight S4E8 Shorts (The Art of Giving, host Andrea Harrison, guest Brigadier General (Ret.) Twanda Young): sentence ranges (indices into the episode
transcript, see cuts.py), colours, slugs.

A Short is a list of "takes": (first_sentence, last_sentence, who) joined with hard cuts. Every Short is built the same way, from the three
parts of a retention curve: a HOOK (the first spoken second is a question or the most surprising line, plus a headline that is on screen from
frame 0), a BUILD-UP (short takes, no drag, the headline is swapped for a new line at every turn of the story: a re-hook) and a PAYOFF that is
the last thing you hear (no tail, no outro). `who` is "guest" General Young or "host" Andrea Harrison.

The takes were chosen on tools/freeze_scan.py's map of the guest's frozen picture: in every guest take her picture is live.
"""
SHORTS = [
    dict(id=1, slug="whats-your-name-then-act-like-one", color="#7A3FB0", accent="#E8D4FF",
         takes=[(267, 273, "guest"), (281, 286, "guest")]),
    dict(id=2, slug="i-flopped-taking-command-of-500-people", color="#B8402E", accent="#FFD8C2",
         takes=[(380, 381, "guest"), (389, 390, "guest"), (392, 394, "guest"), (400, 402, "guest")]),
    dict(id=3, slug="perfectionism-the-silent-killer-of-leadership", color="#2F6FA8", accent="#D2E9FF",
         takes=[(171, 171, "guest"), (173, 173, "guest"), (181, 184, "guest"), (186, 188, "guest"), (191, 191, "guest")]),
    dict(id=4, slug="when-someone-demeans-you-stop-running", color="#3E7D6B", accent="#D6F0E4",
         takes=[(335, 336, "host"), (337, 339, "guest"), (342, 345, "guest"), (347, 348, "guest")]),
    dict(id=5, slug="giving-from-a-place-of-lack", color="#B58A2E", accent="#FFF1CC",
         takes=[(629, 629, "host"), (633, 637, "guest")]),
    dict(id=6, slug="who-is-your-doris-woods", color="#B9378D", accent="#FFD9EA",
         takes=[(574, 574, "guest"), (578, 583, "guest"), (584, 587, "guest"), (589, 590, "guest")]),
    dict(id=7, slug="the-unicorn-and-the-crickets", color="#2F8FA8", accent="#D9F3FA",
         takes=[(477, 481, "guest"), (483, 486, "guest"), (490, 497, "guest")]),
    dict(id=8, slug="never-give-anyone-the-key-to-your-destiny", color="#8E2A6F", accent="#FFC9E8",
         takes=[(716, 724, "guest")]),
]

# hand-set cut points where a take starts or ends inside a sentence (found with the audio envelope and by transcribing the cut):
OVERRIDES = {
    (574, 574): (2845.49, None),   # "But the first story in that book says, [Who is your Doris Woods?]": the Short opens on the question
}


def span_words(a, b, words, sents):
    """The transcript words of sentences a..b that are in the cut (a take that starts or ends inside a sentence drops the words outside it)."""
    w = words[sents[a][0]:sents[b][1] + 1]
    ov = OVERRIDES.get((a, b))
    if ov:
        cin, cout = ov
        if cin is not None:
            w = [x for x in w if x["start"] >= cin - 0.08]
        if cout is not None:
            w = [x for x in w if x["start"] < cout - 0.12]
    return w
