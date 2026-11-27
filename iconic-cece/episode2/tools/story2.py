"""Version 2 of the edit decision list for Episode Two - ICONIC: HER STORY - Viola Davis - "The Power of Being Seen".
v2 = the same narration and overlays as v1 (story.py), but picture from the 36 original photos PLUS the new Drive library (44 more stills, 57 film/interview clips),
no still or clip used twice, and two interview inserts of Viola's own voice (GAPS).

Two parts, each cut to its own narration file (Cheryl Pullins' recording):
  A  cold open   <- Viola_Davis_Intro.mp3  (2:29, ends "...And this is the story of Viola Davis.")  -> then the series intro sting
  B  chapters    <- Viola_Davis_Full.mp3   (18:12: eight spoken chapter headings + closing)       -> then the series outro sting
Every shot / overlay is anchored to a WORD of the narration (ASR word timings), never to a hard-coded time.
Stills: ids "67".."03" = the 36 originals (IMG_53xx / IMG_54xx); "L_*" = curated stills from the new library (tools/lib_prep.py).
"""
def ph(a, p, **kw): return dict(k="ph", a=a, p=p, **kw)
def pair(a, p1, p2, **kw): return dict(k="pair", a=a, p=[p1, p2], **kw)
def ch(a, title, bg, **kw): return dict(k="chap", a=a, title=title, bg=bg, **kw)
def film(a, title, kick, sub, p, **kw): return dict(k="film", a=a, title=title, kick=kick, sub=sub, p=p, **kw)
def names(a, kick, lines, bg, **kw): return dict(k="names", a=a, kick=kick, lines=lines, bg=bg, **kw)
def egot(a, **kw): return dict(k="egot", a=a, **kw)
def credits(**kw): return dict(k="credits", a="credits", **kw)
def txt(a, kind, **kw): return dict(k=kind, a=a, **kw)
def scene(a, b, items, **kw): return dict(k="scene", a=a, b=b, items=items, **kw)      # a run of stills / clips spread over the narration from phrase a to phrase b
def P(p, **kw): return dict(kind="p", id=p, **kw)                                       # a still
def V(c, **kw): return dict(kind="v", id=c, **kw)                                       # a silent clip (b-roll)
def gap(a, clip, kicker=None, title=None, sub=None, **kw): return dict(a=a, clip=clip, kicker=kicker, title=title, sub=sub, **kw)   # interview insert before the phrase a
# overlays -------------------------------------------------------------------------------------------------
def tag(a, kicker=None, title=None, sub=None, a2=None, d=4.6, **kw): return dict(k="tag", a=a, a2=a2, d=d, kicker=kicker, title=title, sub=sub, **kw)
def words(items, a2=None, d=2.5, **kw): return dict(k="words", items=items, a2=a2, d=d, **kw)          # items: [(anchor, text, gold)]
def stack(items, a2=None, d=2.5, **kw): return dict(k="stack", items=items, a2=a2, d=d, **kw)          # big words, one under the other (right half)
def quote(a, a2, text, **kw): return dict(k="quote", a=a, a2=a2, text=text, **kw)                      # kinetic text, words appear as spoken
def big(a, text, small, sub=None, a2=None, d=5.0, **kw): return dict(k="big", a=a, a2=a2, d=d, big=text, small=small, sub=sub, **kw)

# ============================================================================================ PART A - COLD OPEN
A_SHOTS = [
    txt("the power of being seen", "title0", off=-0.3),
    scene("what does it mean", "our team remembers", [P("L_pt_curly", z="in", fx=.5, fy=.3), P("73", z="out"), P("L_pt_92ny", z="in"), P("75", z="in", fx=.46, fy=.36)]),
    film("our team remembers", "ANTWONE FISHER", "THE FIRST TIME WE SAW VIOLA DAVIS", "2002", "L_fr_af1"),
    scene("there was something about her", "she reminded us", [V("AF1", fx=.4, fy=.4), V("AF2", fx=.45, fy=.4), V("AF3", fx=.45, fy=.45)]),
    names("she reminded us", "SHE REMINDED US OF THE LEGENDARY", ["CICELY TYSON", "RUBY DEE"], "L_fr_cb2", t_lines=["cicely", "ruby"]),
    scene("but there was something uniquely", "years later", [P("L_pt_studio", z="in"), P("78", z="in", fx=.45, fy=.17)]),
    film("years later", "DOUBT", "YEARS LATER, WHEN WE WATCHED HER IN", "2008  ·  MRS. MILLER", "L_fr_db1"),
    scene("there she was again", "and that is what makes", [V("DB1"), V("DB2"), V("DB3")]),
    scene("and that is what makes", "but before the world truly", [P("L_pt_dark", z="in"), P("79", z="in", fx=.57, fy=.2)]),
    scene("but before the world truly", "a girl who would one day", [P("L_gc_girl", z="in"), P("02", z="in", fx=.45, fy=.5)]),
    scene("a girl who would one day", "this is iconic", [P("76", z="in", fx=.32, fy=.22), V("EM1"), P("91", z="in", fx=.55, fy=.3)]),
    scene("this is iconic", None, [P("L_pt_gown", z="out")]),
]
A_GAPS = []
A_OVER = [
    words([("truly", "truly"), ("seen", "seen.", True)], d=3.0, after="but truly seen"),
    words([("uniquely", "uniquely"), ("viola about", "Viola", True)], d=2.6, after="but there was something uniquely"),
    quote("extraordinary story telling", "make us feel", "Extraordinary storytelling isn't measured by how long someone appears on screen.\nIt's measured by *how deeply they make us feel.*", dim=.62),
    tag("this is iconic", kicker="ICONIC: HER STORY", title="Viola Davis", sub="The Power of Being Seen", d=7.5),
]

# ============================================================================================ PART B - CHAPTERS
B_SHOTS = [
    # ------------------------------------------------------------------ 1 A Dream Beyond Circumstance
    ch("a dream beyond circumstance", "A Dream Beyond Circumstance", "L_fr_cb1", pre=.4, d=4.3),
    scene("viola davis was born", "her family later moved", [P("99", z="in", fx=.5, fy=.45, z0=1.0, z1=1.25)], off=1.6),
    scene("her family later moved", "the world she grew up in", [P("68", mode="fill", z="in")]),
    scene("the world she grew up in", "her family struggled with poverty", [P("67", z="in", fx=.5, fy=.2), P("92", z="in", fx=.5, fy=.3, at="award ceremonies")]),
    scene("her family struggled with poverty", "in her memoir", [P("L_gc_family", z="in"), P("L_gc_man", z="in")]),
    scene("in her memoir", "and sometimes telling the truth", [P("74", z="in", fx=.37, fy=.14), V("OP1")]),
    scene("and sometimes telling the truth", "but viola's journey offers", [P("L_gc_boy", z="in"), P("00", z="in", fx=.45, fy=.35), V("CB1")]),
    scene("but viola's journey offers", "she began to discover", [P("L_pt_trench", z="in"), P("01", z="in", fx=.45, fy=.22), V("CB2")]),
    scene("she began to discover", "and somewhere in that discovery", [P("L_mr_stage", z="in"), P("L_mr_close", z="in")]),
    scene("and somewhere in that discovery", "discovering her gift", [P("03", z="in", fx=.5, fy=.3), P("89", z="in"), V("OP2")]),
    # ------------------------------------------------------------------ 2 Discovering Her Gift
    ch("discovering her gift", "Discovering Her Gift", "L_fr_op2", pre=.4, d=3.9),
    scene("acting became more than an interest", "later she continued her training", [P("L_pt_afro", z="in", off=-.1), V("CB3")]),
    scene("later she continued her training", "but education alone", [P("98", z="in", fx=.5, fy=.2)]),
    scene("but education alone", "viola learned her craft", [P("L_wd_white", z="in"), V("OP3")]),
    scene("viola learned her craft", "her early professional career", [P("69", z="in", fx=.45, fy=.15, z0=1.0, z1=1.25), V("CB4")]),
    scene("her early professional career", "these achievements were not sudden", [P("L_pt_black", z="in"), V("CB5"), P("L_fe_embrace", z="in")]),
    scene("these achievements were not sudden", "we often celebrate", [P("L_gc_award", z="in"), V("CB13")]),
    scene("we often celebrate", "viola continued", [V("CB7"), P("L_wd_office", z="in"), V("CB8"), P("L_wd_night", z="in")]),
    scene("viola continued", "becoming unforgetable", [V("OP4"), P("L_wd_sauna", z="in")]),
    # ------------------------------------------------------------------ 3 Becoming Unforgettable
    ch("becoming unforgetable", "Becoming Unforgettable", "L_fr_af2", pre=.4, d=3.9),
    film("then came", "ANTWONE FISHER", "THEN CAME", "2002  ·  EVA MAY FISHER", "L_fr_af2", off=1.2),
    scene("her appearance was brief", "years later viola appeared", [V("AF4"), V("CB25"), V("PD1", z0=1.3, z1=1.4, fx=.56, fy=.3), V("AF5"), V("GC4"), V("CB31")]),
    film("years later viola appeared", "DOUBT", "YEARS LATER", "2008  ·  OPPOSITE MERYL STREEP", "L_fr_db2"),
    scene("again she demonstrated", "we remember watching", [V("DB4"), V("DB5"), V("DB6"), V("DB7")]),
    scene("we remember watching", "viola davis was unforgettable", [P("85", z="in", fx=.5, fy=.4), V("DB8")]),
    film("viola davis was unforgettable", "THE HELP", "VIOLA DAVIS WAS UNFORGETTABLE", "2011  ·  AIBILEEN CLARK", "L_fr_he", off=0.9),
    scene("the role brought her another", "but even as her career grew", [V("HE1"), V("HE4"), V("HE5")]),
    scene("but even as her career grew", "because being seen in one role", [P("80", mode="fill", fx=.40, fy=.33), P("L_he_aibileen", z="in"), P("82", mode="fill", fx=.47, fy=.3), P("L_he_bench", z="in")]),
    scene("because being seen in one role", "a woman who changed", [P("L_he_walk", z="in"), V("CB10")]),
    # ------------------------------------------------------------------ 4 A Woman Who Changed the Room
    ch("a woman who changed", "A Woman Who Changed the Room", "L_fr_em", pre=.5, d=3.9),
    film("in twenty fourteen", "HOW TO GET AWAY WITH MURDER", "TELEVISION", "2014  ·  ANNALISE KEATING", "L_fr_ht", off=0.4, small=True),
    scene("annalise was brilliant", "in 2015", [V("HT1"), V("HT2"), V("HT3"), V("HT4"), V("HT5"), V("HT6"), V("HT7")]),
    scene("in 2015", "it was a historic moment", [V("EM2"), P("90", z="in", fx=.5, fy=.13)]),
    scene("it was a historic moment", "then came fences", [V("EM3"), V("GC8"), V("CB26"), P("L_wd_four", z="in")]),
    scene("then came fences", "her performance earned", [V("FE1"), P("L_fe_family", z="in"), V("FE2")]),
    scene("her performance earned", "in the woman king", [V("OS1"), V("OS2")]),
    film("in the woman king", "THE WOMAN KING", "RELEASED 2022", "GENERAL NANISCA", "L_fr_wk"),
    scene("the leader of an elite group", "powerful", [V("WK2"), P("87", mode="fill", fx=.52, fy=.28)]),
    scene("powerful", "for women who have spent", [V("WK3"), P("L_wk_blade", z="in")]),
    scene("for women who have spent", "what if age is not", [P("L_wk_sunset", z="in")]),
    scene("what if age is not", "viola's career reminds us", [P("L_wk_night", z="in"), P("L_wk_throne", z="in")]),
    scene("viola's career reminds us", "building her own table", [P("L_wk_march", z="in"), P("88", mode="fill", fx=.47, fy=.3)]),
    # ------------------------------------------------------------------ 5 Building Her Own Table
    ch("building her own table", "Building Her Own Table", "L_fr_fe", pre=.5, d=3.7),
    scene("there comes a point", "for viola davis that question", [P("71", z="in", fx=.55, fy=.22), V("CB12")], off=0.2),
    scene("for viola davis that question", "the company was created", [P("94", z="in", fx=.4, fy=.35), V("CB9")]),
    scene("the company was created", "because there is power in achieving", [P("97", z="in", fx=.5, fy=.3), V("PD3", z0=1.3, z1=1.4, fx=.56, fy=.3), P("L_mr_key", z="in"), V("GC3"), P("L_mr_hip", z="in")]),
    scene("because there is power in achieving", "viola's influence extends", [V("PD4", z0=1.3, z1=1.4, fx=.56, fy=.3), P("L_wd_funeral", z="in")]),
    scene("viola's influence extends", "she has shown that a woman", [V("GC5"), V("GC1"), P("L_mr_bts", z="in")]),
    scene("she has shown that a woman", "and for women who are still building", [V("PD6", z0=1.3, z1=1.4, fx=.56, fy=.3), P("L_mr_studio", z="in")]),
    scene("and for women who are still building", "finding me in", [V("CB18"), P("L_wd_three", z="in")]),
    # ------------------------------------------------------------------ 6 Finding Me
    ch("finding me in", "Finding Me", "L_fr_op1", pre=.4, d=3.5),
    scene("viola davis released her memoir", "and there is something especially", [P("72", z="in", fx=.5, fy=.5)]),
    txt("and there is something especially", "txtfm"),
    scene("after decades", "in 2023", [P("77", mode="fill", fx=.42, fy=.22, z0=1.0, z1=1.12), V("OP6"), V("OP7"), P("L_fe_bw", z="in")]),
    scene("in 2023", "with that achievement", [V("OP8"), V("OP5")]),
    egot("with that achievement"),
    scene("think about that", "what do i believe", [V("CB20"), P("L_fe_close", z="in"), V("OP9"), V("CB27"), P("L_wk_charge", z="in"), V("CB22")]),
    scene("what do i believe", "the woman beyond", [V("CB23"), P("81", mode="fill", fx=.47, fy=.3), V("GC7"), V("CB24")]),
    # ------------------------------------------------------------------ 7 The Woman Beyond the Awards
    ch("the woman beyond", "The Woman Beyond the Awards", "L_fr_os", pre=.4, d=3.8),
    scene("it would be easy", "but a woman is always more", [V("OS3"), P("L_wk_ensemble", z="in"), V("FE3")], off=0.3),
    scene("but a woman is always more", "viola is also a wife", [P("L_wk_dark", z="in")]),
    scene("viola is also a wife", "together they have built", [P("96", z="in", fx=.5, fy=.3), P("95", z="in", fx=.7, fy=.25)]),
    scene("together they have built", "but life keeps moving", [P("L_fe_laugh", z="in"), V("PD7", z0=1.3, z1=1.4, fx=.56, fy=.3), V("CB34"), V("FE4"), V("GC2")]),
    scene("but life keeps moving", "the power of being seen", [P("L_wk_profile", z="in"), V("PD8", z0=1.3, z1=1.4, fx=.56, fy=.3), V("CB14")]),
    # ------------------------------------------------------------------ 8 The Power of Being Seen
    ch("the power of being seen", "The Power of Being Seen", "L_fr_cb2", pre=.4, d=3.7),
    scene("when our team thinks", "to the woman watching", [V("DB9"), V("PD10", z0=1.3, z1=1.4, fx=.56, fy=.3), V("FE5"), V("CB15"), V("GC6"), V("CB16"), V("CB35"), V("CB37")], off=0.2),
    scene("to the woman watching", None, [V("CBL1"), V("CB38"), V("CBL3"), V("CB40"), V("CBL6"), V("CB17"), V("CBL2"), P("L_pt_pink", z="in")]),
    # closing credits (Drive production notes): Executive Producers Angelia Stone and Cheryl Pullins, presented by HOPE Media Group
    credits(),
]
B_GAPS = [
    gap("in her memoir", "IV1", kicker="IN HER OWN WORDS", title="Viola Davis", sub="Interview", fmin=0.33, z0=1.0, z1=1.0),
    gap("to the woman watching", "IV2", kicker="IN HER OWN WORDS", title="Viola Davis", sub="CBS Sunday Morning"),
]
B_OVER = [
    # chapter 1
    tag("viola davis was born", kicker="BORN AUGUST 11, 1965", title="St. Matthews, South Carolina", d=5.2, off=1.0),
    tag("her family later moved", kicker="CHILDHOOD", title="Central Falls, Rhode Island", d=6.0),
    stack([("poverty", "poverty"), ("hunger", "hunger"), ("insecurity", "insecurity"), ("racism", "racism"), ("hardship", "hardship", True)], a2="in her memoir", name="s1", shot="her family struggled with poverty"),
    tag("in her memoir", kicker="MEMOIR", title="Finding Me", sub="2022", d=5.5),
    quote("telling the truth about where", "never admitting what hurt", "Telling the truth about where we began is one of the most courageous things we can do.", dim=.6, name="q1", only=(0, 15.5)),
    quote("the ability to acknowledge", "who you are", "The ability to acknowledge what happened without allowing it to become *the final definition of who you are.*", dim=.62),
    quote("somewhere in that discovery", "believe it deserves to live", "A dream began to grow.", dim=.35, only=(0, 4.2), big=True),
    # chapter 2
    tag("eventually studying theater", kicker="STUDIED THEATER AT", title="Rhode Island College", d=4.4),
    tag("later she continued", kicker="THEN TRAINED AT", title="The Juilliard School", sub="New York City", d=5.4),
    stack([("discipline", "discipline"), ("patience", "patience"), ("the willingness to work", "the willingness to work\nwhen nobody is watching", True)], a2="and the courage", name="s2"),
    quote("every expression matters", "demands presence", "Every expression matters.\nEvery silence matters.\n*Every moment demands presence.*", dim=.55, lines_at=["every expression", "every silence", "every moment"]),
    tag("in king", kicker="TONY AWARD", title="King Hedley II", sub="August Wilson", d=4.6),
    tag("later she would earn another", kicker="TONY AWARD", title="Fences", sub="August Wilson", d=4.6),
    stack([("studying", "studying"), ("preparing", "preparing"), ("auditioning", "auditioning"), ("performing", "performing"), ("refining her gift", "refining her gift", True)], a2="and that is something worth remembering", name="s3", shot="these achievements were not sudden"),
    quote("the rehearsals", "easier than continuing", "The rehearsals.\nThe disappointments.\nThe doors that didn't open.", dim=.7, lines_at=["the rehearsals", "the disappointments", "the doors"]),
    # chapter 3
    tag("her appearance was brief", kicker="EVA MAY FISHER", title="Antwone Fisher", sub="2002", d=5.0),
    quote("we were simply watching", "made us feel something", "We were simply watching a performance that made us *feel something.*", dim=.62),
    tag("the role earned her", kicker="DOUBT  ·  2008", title="Academy Award Nomination", d=4.8),
    words([("remarkable restraint", "restraint"), ("vulnerability", "vulnerability"), ("emotional intelligence", "emotional intelligence", True)], a2="viola transformed", name="w3"),
    tag("the role brought her another", kicker="THE HELP  ·  2011", title="Academy Award Nomination", d=5.2),
    stack([("the narrow roles", "the narrow roles"), ("the expectations", "the expectations")], a2="the difficulty of finding", name="s4", shot="but even as her career grew"),
    quote("because being seen in one role", "every kind of story", "Being seen in one role is not the same as being given *the freedom to tell every kind of story.*", dim=.65),
    words([("visibility", "visibility"), ("possibility", "possibility", True)], a2="a woman who changed", name="w4", d=3.5),
    # chapter 4
    stack([("brilliant", "brilliant"), ("commanding", "commanding"), ("complicated", "complicated"), ("sometimes vulnerable", "vulnerable"), ("sometimes difficult", "difficult"), ("deeply human", "deeply human", True)], a2="she was not a character", name="s5", shot="annalise was brilliant"),
    stack([("power", "power"), ("contradictions", "contradictions"), ("flaws", "flaws"), ("intelligence", "intelligence", True)], a2="and viola brought every", name="s6", shot="she was a woman with power"),
    big("in 2015", "2015", "PRIMETIME EMMY AWARD", sub="First Black woman to win Outstanding Lead Actress in a Drama Series", d=9.0),
    quote("black women had always", "the opportunity", "Black women had always possessed the talent to lead.\n*What had too often been missing was the opportunity.*", dim=.62, lines_at=["black women had always", "what had too often"]),
    tag("in the twenty sixteen film", kicker="FENCES", title="Rose Maxson", d=5.0),
    tag("her performance earned", kicker="ACADEMY AWARD", title="Best Supporting Actress", sub="Fences", d=5.2),
    stack([("powerful", "powerful"), ("physically demanding", "physically\ndemanding"), ("emotionally", "emotionally\ncomplex"), ("unmistakably", "unmistakably"), ("the leader", "the leader", True)], a2="for women who have spent", name="s8"),
    quote("what if age", "authority to lead", "What if age is not the end of our power?\nWhat if experience makes us more compelling?\nWhat if the years we have lived are part of what gives us *the authority to lead?*", dim=.66, lines_at=["what if age", "what if experience", "what if the years"]),
    # chapter 5
    quote("being invited into the room", "to make that possible", "Being invited into the room is no longer enough.", dim=.62, only=(0, 7.5)),
    tag("together with her husband", kicker="JUVEE PRODUCTIONS", title="Viola Davis & Julius Tennon", d=7.0),
    quote("in recognizing that the doors", "someone else", "The doors you have walked through can become *doors you help open for someone else.*", dim=.62),
    stack([("representation", "representation"), ("fairness", "fairness"), ("opportunity", "opportunity"), ("humanity", "humanity in all\nits complexity", True)], a2="she has shown that a woman", name="s7", shot="viola's influence extends"),
    stack([("both an artist", "an artist\n+ a business leader"), ("both a performer", "a performer\n+ a producer"), ("both the face", "the face of a story\n+ the one deciding\nwhich stories get told", True)], a2="and for women who are still building", name="s9"),
    quote("we do not have to wait", "give us", "We do not have to wait forever for permission.", dim=.6, only=(0, 6.5)),
    # chapter 6
    tag("in 2023", kicker="GRAMMY AWARD  ·  2023", title="Finding Me, the audiobook", sub="Narrated by Viola Davis", d=6.5),
    quote("what do i believe", "woman i have become", "What do I believe about myself?\nWhat parts of my story have I been afraid to acknowledge?\n*What would it mean to stop apologizing for the woman I have become?*", dim=.68, lines_at=["what do i believe", "what parts of my story", "what would it mean"]),
    # chapter 7
    words([("the tony awards", "Tony"), ("the emmy", "Emmy"), ("the oscar", "Oscar"), ("the grammy", "Grammy", True)], a2="the films", name="w7", d=1),
    quote("but a woman is always more", "the honors she receives", "A woman is always more than the honors she receives.", dim=.6, only=(0, 6.5)),
    tag("her marriage to julius", kicker="MARRIAGE", title="Viola Davis & Julius Tennon", d=5.5),
    quote("but life keeps moving", "could never have imagined", "Life keeps moving. We keep learning. Our priorities change. Our understanding deepens.\n*The woman we are at sixty may have wisdom the woman we were at thirty could never have imagined.*", dim=.55),
    # chapter 8
    quote("sometimes we recognize greatness", "recognize in ourselves", "Sometimes we recognize greatness in another woman before the world has fully acknowledged it.\n*And sometimes, watching that woman rise reminds us of the greatness we have yet to recognize in ourselves.*", dim=.66),
    quote("to the woman watching", "life she once imagined", "To the woman who has ever felt overlooked.\nTo the woman who has worked hard without the recognition she deserves.\nTo the woman who has wondered whether she is too old, too late, or too far removed from the life she once imagined.", dim=.74, lines_at=["to the woman watching", "to the woman who has worked", "to the woman who has wondered"]),
    quote("your beginning does not", "how to recognize it", "Your beginning does not have to determine your ending.\nYour past does not have to silence your future.\nYour worth has never depended on whether the world knew how to recognize it.", dim=.74, lines_at=["your beginning", "your past", "and your worth"]),
    quote("there is still room for your voice", "you are becoming", "There is still room for your voice.\nStill room for your dreams.\n*Still room for the woman you are becoming.*", dim=.5, lines_at=["there is still room", "still room for your dreams", "still room for the woman"]),
    quote("because being seen is not", "you have always been", "Because being seen is not simply about the world recognizing who you are.\n*It is about finally recognizing the power of the woman you have always been.*", dim=.62),
]
