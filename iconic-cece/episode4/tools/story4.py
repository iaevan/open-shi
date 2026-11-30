"""Episode Four (B. Smith, the holiday episode): the whole storyboard as data.  plan4.py turns it into timeline.json (film times, Remotion jobs, sound cues, credits).

Two recordings carry the film (both supplied in the Drive folder "voiceover"):
  A = Intro B Smith.mp3      108.8 s  the cold open (a HOPE host introduces the episode)
  B = Episode 4 B Smith.mp3  525.7 s  the narration, six chapters; the chapter titles are spoken in the recording ("... a woman with a vision", "Creating her own table", ...)

A storyboard item is (time_in_that_recording, spec).  An item lasts until the next item (or the end of the recording).
  spec  "P:<key>"        a photograph (PH below), shown once, on a blurred plate in a frame, slow push-in
        "V06:29:00"      continuous footage of that video from m:ss (a *run*: the source's own cuts are kept; no window is ever used twice - plan4 checks)
        "M:<id>"         a Remotion scene (MOGS below)
        "C:<n>"          a chapter card
Nothing is invented: every scene's wording is the narration's own, every year / name is in the narration or in SOURCES.md.  No generated imagery."""

# ----------------------------------------------------------------------------------------------------------------------- photographs (src/photos/...), once each
PH = {
    "jet":      ("P01_b_smith_jet_cover_pittsburgh_model_1969.jpg", "JET / Johnson Publishing"),
    "mlle":     ("P03_b_smith_mademoiselle_cover_undated.jpg", "Mademoiselle / Condé Nast"),
    "essence":  ("P05_b_smith_essence_cover_march_1982.jpg", "ESSENCE"),
    "ebony":    ("extras/PX_b_smith_ebony_cover_april_1983.png", "EBONY / Johnson Publishing"),
    "awning":   ("P07_b_smith_restaurant_exterior_awning_nyc_undated.jpg", None),
    "table":    ("P08_b_smith_restaurant_table_undated.jpg", None),
    "alper":    ("P09_b_smith_portrait_restaurant_sign_bw_alper_2001.jpg", "Barbara Alper / Getty Images"),
    "dc2011":   ("P11_b_smith_dc_union_station_entrance_2011.jpg", "PoPville / Prince of Petworth"),
    "vega":     ("P14_b_smith_memphis_cocktail_launch_vega_2011.jpg", "Omar Tobias Vega / Getty Images"),
    "barboza":  ("P16_b_smith_portrait_lavender_home_barboza_1990s.jpg", "Anthony Barboza / Getty Images"),
    "candles":  ("P18_b_smith_table_setting_candles_undated.png", None),
    "roses":    ("P19_b_smith_table_rose_petals_undated.jpg", None),
    "turkey":   ("P20_b_smith_holiday_turkey_undated.jpg", None),
    "cooks":    ("P23_b_smith_cooks_southern_style_cover.jpg", "Book cover: publisher"),
    "gala":     ("P27_b_smith_gala_purple_coat_undated.jpg", None),
    "alz":      ("P28_b_smith_alzheimers_association_event_undated.jpg", None),
    "hancock":  ("P29_b_smith_restaurant_holiday_event_2011.jpg", "Lisa Hancock / WireImage"),
    "silver":   ("P30_b_smith_portrait_silver_suit_barboza_undated.png", None),
    "bif":      ("extras/PX_b_smith_before_i_forget_book_cover.png", "Book cover: publisher"),
    "bet_red":  ("extras/PX_b_smith_bet_honors_red_dress.jpg", None),
    "cream":    ("extras/PX_b_smith_cream_jacket_portrait.jpg", None),
    "dc_int":   ("extras/PX_b_smith_dc_union_station_interior_entrance_2013.jpg", "PoPville / Prince of Petworth"),
    "gilded":   ("extras/PX_b_smith_gilded_armchair_blue_satin.jpg", None),
    "lime":     ("extras/PX_b_smith_lime_outfit_sofa.jpg", None),
    "mint":     ("extras/PX_b_smith_mint_sweater_sofa.jpg", None),
    "orange_c": ("extras/PX_b_smith_orange_sweater_cheek.png", None),
    "orange_h": ("extras/PX_b_smith_orange_sweater_hands_bsmith_com.jpg", "bsmith.com"),
    "mezz":     ("extras/PX_b_smith_restaurant_interior_mezzanine.jpg", None),
    "silver_s": ("extras/PX_b_smith_silver_suit_sofa_same_shoot_as_P30.png", None),
    "pillows":  ("extras/PX_b_smith_sofa_pillows.jpg", None),
    "stylemag": ("extras/PX_b_smith_style_magazine_premiere_holiday_issue.png", "B. Smith Style magazine"),
    "textile":  ("extras/PX_b_smith_textile_art_blue_turtleneck.jpg", None),
    "today":    ("extras/PX_b_smith_today_show_interview_2015.jpg", "NBC TODAY"),
    "blazer":   ("extras/PX_b_smith_tv_studio_blue_blazer_later_years.jpg", None),
    "aretha":   ("extras/PX_b_smith_with_aretha_franklin_connor_2012.jpg", "Kris Connor / Getty Images"),
    "dan":      ("extras/PX_b_smith_with_dan_gasby_circle_of_sisters.jpg", None),
}

# ----------------------------------------------------------------------------------------------------------------------- footage (src/video/<id>_*.mkv)
#   crop: (bottom_fraction_removed) hides a burned-in channel bug; "auto" = letterbox bars detected with cropdetect
VID = {
    "V01": dict(credit="B. Smith with Style (1998): cooking with Dionne Warwick", auto=True),
    "V02": dict(credit="CBS News (2014)"),
    "V06": dict(credit="B. Smith's Christmas Style (2004)", bug=.115),
    "V07": dict(credit="B. Smith's Thanksgiving Style (2004)", bug=.115),
    "V08": dict(credit="B. Smith with Style, episode 409", auto=True),
    "V12": dict(credit="At Home with B. Smith (furniture collection)", auto=True),
    "V18": dict(credit="B. Smith with Style (1997)", auto=True),
    "V20": dict(credit="Foundation Digital Media: B. Smith's Restaurant, Union Station", auto=True),
    "V21": dict(credit="WETA All Access: Union Station", auto=True),
    "V23": dict(credit="African Voices (2011): Sag Harbor fundraiser", bug=.15),
    "V24": dict(credit="Bed Bath & Beyond", auto=True),
    "V26": dict(credit="Simon & Schuster", auto=True),
    "V29": dict(credit="NBC TODAY (2016)"),
}

# ----------------------------------------------------------------------------------------------------------------------- storyboard
# ---- A: the cold open (times in Intro B Smith.mp3)
A = [
    (0.0,  "V06:0:00"), (3.0, "V06:0:45"), (8.6, "V07:1:15"), (14.1, "V06:1:45"), (20.0, "V06:2:00"),
    (26.7, "M:pa"),                                       # "...grew up in Western Pennsylvania..."
    (30.9, "M:intro_title"),                              # "...celebrate the beautiful, brilliant B. Smith" - the host's voice drives the waveform
    (44.4, "M:roles"),                                    # fashion model, restaurateur, television personality, author, designer, entrepreneur
    (57.8, "P:gala"), (62.0, "V20:1:12"), (65.3, "P:roses"),
    (71.5, "P:barboza"), (75.8, "P:hancock"), (80.1, "P:cream"),
    (83.4, "V06:27:30"), (89.7, "P:silver"), (94.7, "V06:45:00"), (102.6, "P:vega"),
]
# ---- B: the six chapters (times in Episode 4 B Smith.mp3)
B = [
    (0.2,   "C:1"),
    (3.6,   "V06:29:00"), (12.1, "V06:31:00"), (15.1, "V01:1:36"), (17.4, "V06:30:30"), (21.1, "P:candles"),
    (26.9,  "V07:31:00"), (34.4, "V18:0:44"), (41.5, "P:orange_c"), (46.9, "P:orange_h"),
    (49.8,  "V01:0:18"), (59.4, "V08:0:00"), (65.9, "V08:9:00"), (71.6, "V08:11:20"),
    (80.1,  "P:gilded"),
    (85.9,  "C:2"),
    (89.3,  "V02:1:30"), (92.0, "P:jet"), (97.0, "P:ebony"),
    (101.4, "M:mlle"),                                    # July 1976, the Mademoiselle cover
    (109.5, "P:essence"), (116.5, "V02:0:24"), (122.2, "P:bet_red"), (126.2, "P:textile"),
    (130.1, "V08:2:40"), (134.2, "V08:4:00"), (140.3, "V07:3:00"),
    (146.8, "P:mint"), (151.0, "P:lime"), (156.3, "P:pillows"), (160.6, "P:awning"),
    (168.2, "C:3"),
    (171.6, "M:restaurants"),                             # 1986 Manhattan, then Washington D.C. and Sag Harbor
    (180.1, "V20:0:42"), (186.2, "P:dc2011"), (195.0, "P:alper"), (200.0, "V21:0:36"), (206.3, "V20:1:18"),
    (211.1, "V26:1:12"), (212.8, "V21:1:12"), (219.1, "P:table"), (222.4, "V20:0:18"), (227.1, "P:mezz"), (231.9, "P:turkey"),
    (235.9, "V20:1:30"), (239.3, "V20:1:54"), (245.8, "V23:0:06"), (251.4, "V20:0:06"), (255.9, "P:dc_int"),
    (259.8, "C:4"),
    (263.2, "V18:0:00"), (266.8, "V01:1:30"), (268.7, "V08:9:30"), (270.6, "V07:2:15"), (272.4, "V01:3:00"), (277.1, "V01:3:36"),
    (286.3, "P:cooks"),
    (289.2, "M:books"),
    (300.8, "V24:0:44"),
    (303.7, "M:bbb"),                                     # 2001, Bed Bath & Beyond: bedrooms, bathrooms, the table
    (312.8, "V12:2:00"),
    (316.6, "M:doors"),                                   # a magazine photograph, a restaurant visit, a television programme, a cookbook, an item in the home
    (329.4, "V12:4:24"), (336.9, "V08:10:00"), (341.5, "V12:1:00"), (346.6, "P:silver_s"),
    (350.6, "C:5"),
    (354.0, "V07:30:00"), (363.4, "V06:7:00"),
    (375.3, "V06:16:30"), (380.3, "V06:21:00"), (384.5, "V06:22:30"), (388.3, "V06:24:30"), (394.2, "V06:8:00"),
    (398.8, "M:questions"),
    (406.9, "V07:32:30"),
    (411.8, "M:smallacts"),
    (419.0, "V06:30:00"), (426.9, "V06:12:00"), (430.9, "V06:45:30"),
    (438.2, "C:6"),
    (441.6, "P:alz"),
    (446.4, "M:bif"),                                     # Before I Forget, with Dan Gasby and Michael Shnayerson
    (458.2, "V29:0:37"), (464.1, "P:today"), (468.1, "P:blazer"),
    (472.3, "M:whole"),                                   # the model, the entrepreneur, the host, the author and designer
    (490.1, "V07:33:30"), (495.2, "V07:34:30"),
    (500.9, "P:stylemag"), (505.2, "P:aretha"), (508.5, "V20:2:06"), (511.8, "P:dan"),
    (515.1, "M:closing"),
]

# ----------------------------------------------------------------------------------------------------------------------- first-person audio that interrupts the narration (a gap where she speaks)
#   at = (lo, hi): the narration's pause lies in here (plan4 finds its centre); src/ss/dur: the excerpt; words come from the transcript of the excerpt
GAPS = [
    dict(id="npr1", at=(374.4, 375.4), kind="wave", src="V03", ss=128.45, dur=16.6, portrait="V26@62", who="B. SMITH", source="NPR · Weekend Edition Sunday · Oct. 25, 2009"),
    dict(id="npr2", at=(379.5, 380.4), kind="wave", src="V03", ss=361.3, dur=8.1, portrait="V24@34", who="B. SMITH", source="NPR · Weekend Edition Sunday · Oct. 25, 2009"),
    dict(id="npr3", at=(430.0, 431.0), kind="wave", src="V03", ss=469.0, dur=8.2, portrait="V20@145", who="B. SMITH", source="NPR · Weekend Edition Sunday · Oct. 25, 2009"),
    dict(id="cbs1", at=(471.6, 472.4), kind="video", src="V02", ss=351.2, dur=13.2, lt=("B. SMITH", "CBS NEWS · 2014")),
]

# ----------------------------------------------------------------------------------------------------------------------- Remotion scenes (comp, props, cue phrases)
#   cue values: a phrase in the recording (the time its first word is spoken) -> seconds from the start of the scene
MOGS = {
    "pa":   dict(rec="A", comp="MapPins", props=dict(kicker="B. SMITH", lit=["42"], headline="", routes=[], pins=[dict(label="Western Pennsylvania", lon=-79.99, lat=40.44, cue="p0", dx=46)],
                 cam=[dict(t=0, lon=-78.0, lat=40.9, z=9.0)]), cues=dict(p0="grew up in Western")),
    "intro_title": dict(rec="A", comp="Waveform", props=dict(variant="title", words=[], source="", who="B. SMITH", portrait="", kicker="ICONIC: HER STORY  ·  EPISODE FOUR", title="B. Smith", sub="A Place at the Table"), viz=dict(rec="A")),
    "roles": dict(rec="A", comp="Words", props=dict(kicker="B. SMITH", heading="Barbara Elaine Smith", items=[dict(text="fashion model"), dict(text="restaurateur"), dict(text="television personality"), dict(text="author"), dict(text="designer"), dict(text="entrepreneur")]),
                  cues=dict(w0="ground breaking", w1="restaurateur", w2="television personality", w3="author", w4="designer", w5="entrepreneur")),
    "mlle": dict(rec="B", comp="BigYear", props=dict(kicker="Mademoiselle  ·  July", big="1976", line="One of the first Black women on the cover", image="photos/mlle.jpg"), cues=dict(big="In July 1976", line="becoming one of")),
    "restaurants": dict(rec="B", comp="MapPins", props=dict(kicker="CREATING HER OWN TABLE", lit=["36", "11"],
                 pins=[dict(label="Manhattan", sub="1986", lon=-73.98, lat=40.76, cue="p0", side="l", dx=46), dict(label="Washington, D.C.", lon=-77.04, lat=38.9, cue="p1", side="l", dx=46), dict(label="Sag Harbor", lon=-72.29, lat=41.0, cue="p2", dx=46)],
                 routes=[dict(**{"from": 0, "to": 1, "cue": "p1"}), dict(**{"from": 0, "to": 2, "cue": "p2"})], cam=[dict(t=0, lon=-75.0, lat=40.5, z=5.0)]),
                 cues=dict(p0="Manhattan.", p1="Washington", p2="Sag Harbor")),
    "books": dict(rec="B", comp="Books", props=dict(titles=["Entertaining and Cooking for Friends", "Rituals and Celebrations", "B. Smith Cooks Southern-Style"]), cues=dict(b0="Entertaining and Cooking", b1="Rituals and", b2="Cook's Southern")),
    "bbb": dict(rec="B", comp="BigYear", props=dict(kicker="Her first home collection", big="2001", line="Bed Bath & Beyond", chips=["Bedrooms", "Bathrooms", "The table"]), cues=dict(big="two thousand one", line="Bed Bath", c0="bedrooms", c1="bathrooms", c2="and the table")),
    "doors": dict(rec="B", comp="Words", props=dict(kicker="B. SMITH", heading="Each offered a different doorway into her work", items=[dict(text="a magazine photograph"), dict(text="a restaurant visit"), dict(text="a television programme"), dict(text="a cookbook"), dict(text="an item in the home")]),
                  cues=dict(w0="magazine photograph", w1="restaurant visit", w2="television programme", w3="a cookbook", w4="item in the")),
    "questions": dict(rec="B", comp="Questions", props=dict(kicker="THE ART OF GATHERING", qs=["What do we want to preserve?", "What can we create?", "How do we make the people around us feel included?"]), cues=dict(q0="What do we want", q1="What can we create", q2="How do we make")),
    "smallacts": dict(rec="B", comp="Words", props=dict(kicker="THE ART OF GATHERING", heading="An expression of care", items=[dict(text="asking someone to bring a dish"), dict(text="accepting help"), dict(text="time to sit down with our guests")]),
                  cues=dict(w0="asking someone", w1="accepting help", w2="leaving enough")),
    "bif": dict(rec="B", comp="BigYear", props=dict(kicker="Through advocacy and the book", big="Before I Forget", line="B. Smith and Dan Gasby, with Michael Shnayerson", image="photos/bif.jpg"), cues=dict(big="Before I Forget", line="written with")),
    "whole": dict(rec="B", comp="Words", props=dict(kicker="REMEMBERING THE WHOLE WOMAN", heading="", items=[dict(text="the model", sub="whose image expanded the pages of fashion"), dict(text="the entrepreneur", sub="whose name welcomed people into a restaurant"), dict(text="the host", sub="who invited viewers to spend time with her"), dict(text="the author and designer", sub="whose work reached into everyday homes")]),
                  cues=dict(w0="the model", w1="the entrepreneur", w2="the host", w3="the author")),
    "closing": dict(rec="B", comp="Closing", props=dict(), cues=dict(smile="a welcoming smile", occasion="a sense of occasion", place="a place in the story")),
}
CHAPTERS = {1: "Before the Guests Arrive", 2: "A Woman With a Vision", 3: "Creating Her Own Table", 4: "At Home With B.", 5: "The Art of Gathering", 6: "Remembering the Whole Woman"}
CHAPTER_BG = {1: "roses", 2: "mlle", 3: "awning", 4: "cooks", 5: "turkey", 6: "silver"}      # the photograph each chapter card blurs behind its title
