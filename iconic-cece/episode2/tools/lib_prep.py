"""Episode Two v2: prepare the new Drive library (folder "Viola Davis: Media Library") for the edit.
  python3 lib_prep.py [images|clips|all]
Reads  $ICONIC_WORK/lib2/raw/...   (downloaded Drive files, same folder layout as the Drive)
Writes $ICONIC_WORK/ep2/ph/L_<name>.png     curated stills (textless / watermark-free crops), used like the original photos
       $ICONIC_WORK/ep2/clips/<name>.mp4    short cut-outs of the videos (letterbox / watermark cropped; muted unless it is an interview bite)
       $ICONIC_WORK/ep2/clips/<name>.wav    the audio of the two interview bites
       $ICONIC_WORK/ep2/lib_manifest.json   what each clip / image is, where it came from (for credits and the storyboard)
Only footage in which Viola Davis is visible is used (SOURCES.md of the library says which); clips are never longer than 20 s, and the two bites are 12-14 s."""
import glob, json, os, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import EP, PH, WORK

RAW = f"{WORK}/lib2/raw"; CL = f"{EP}/clips"; os.makedirs(CL, exist_ok=True); os.makedirs(PH, exist_ok=True)
def find(sub):
    m = sorted(glob.glob(f"{RAW}/**/*{sub}*", recursive=True)); assert m, sub; return m[0]

# ---------------------------------------------------------------------------------------------------------------- images
# name: (file substring, crop (l,t,r,b) as fractions or None, focus (fx,fy) on the face, source note)
IMAGES = {
 # portraits (TMDB person record of Viola Davis)
 "pt_pink":      ("portrait01_viola-yes_studio-headshot", None, (.46, .30), "portrait, studio headshot, teal background"),
 "pt_gown":      ("portrait02_viola-yes_red-carpet-smile", None, (.50, .27), "red carpet, white beaded gown"),
 "pt_curly":     ("portrait03_viola-yes_curly", None, (.50, .30), "event portrait, curly natural hair"),
 "pt_afro":      ("portrait04_viola-yes_editorial", None, (.50, .32), "editorial portrait, natural afro, gold background"),
 "pt_92ny":      ("portrait05_viola-yes_event-sleek-bob", None, (.50, .24), "92NY event"),
 "pt_black":     ("portrait06_viola-yes_red-carpet-wavy-bob-black", None, (.50, .25), "red carpet, black dress"),
 "pt_studio":    ("portrait07_viola-yes_studio-portrait", None, (.50, .32), "studio portrait"),
 "pt_trench":    ("portrait08_viola-yes_editorial-short-afro", None, (.50, .27), "editorial, cream coat"),
 "pt_dark":      ("portrait09_viola-yes_red-carpet-bob-smile-dark", None, (.50, .27), "red carpet, dark background"),
 # Fences (2016)
 "fe_laugh":     ("fences-2016_backdrop00_viola-yes_still-rose-and-troy", None, (.62, .30), "Fences (2016), film still: Rose and Troy"),
 "fe_family":    ("fences-2016_backdrop04_viola-yes_still-family", None, (.46, .35), "Fences (2016), film still: family in the living room"),
 "fe_bw":        ("fences-2016_backdrop10_viola-yes_bw-two-shot-textless-alt", None, (.80, .35), "Fences (2016), key art (textless)"),
 "fe_close":     ("fences-2016_backdrop06_viola-yes_bw-tight-closeup", (0, 0, 1, .74), (.32, .38), "Fences (2016), key art close-up (title cropped)"),
 "fe_embrace":   ("fences-2016_backdrop09_viola-yes_color-embrace", (0, 0, .55, 1), (.55, .45), "Fences (2016), key art: the embrace (title cropped)"),
 # Ma Rainey's Black Bottom (2020)
 "mr_stage":     ("ma-raineys-black-bottom-2020_backdrop00", None, (.62, .40), "Ma Rainey's Black Bottom (2020), film still: Ma Rainey on stage"),
 "mr_studio":    ("ma-raineys-black-bottom-2020_backdrop02", None, (.38, .30), "Ma Rainey's Black Bottom (2020), film still: studio"),
 "mr_hip":       ("ma-raineys-black-bottom-2020_backdrop10", None, (.72, .30), "Ma Rainey's Black Bottom (2020), film still: studio"),
 "mr_close":     ("ma-raineys-black-bottom-2020_backdrop11", None, (.55, .40), "Ma Rainey's Black Bottom (2020), film still: close-up"),
 "mr_bts":       ("ma-raineys-black-bottom-2020_backdrop03", None, (.45, .40), "Ma Rainey's Black Bottom (2020), behind the scenes"),
 "mr_key":       ("ma-raineys-black-bottom-2020_backdrop01", None, (.62, .40), "Ma Rainey's Black Bottom (2020), key art (textless)"),
 # The Help (2011)
 "he_aibileen":  ("the-help-2011_backdrop07", None, (.28, .35), "The Help (2011), film still: Aibileen"),
 "he_bench":     ("the-help-2011_backdrop03", None, (.30, .40), "The Help (2011), key art (textless)"),
 "he_walk":      ("the-help-2011_backdrop02", None, (.28, .45), "The Help (2011), key art (textless)"),
 # The Woman King (2022)
 "wk_blade":     ("the-woman-king-2022_backdrop01", None, (.52, .40), "The Woman King (2022), key art (textless)"),
 "wk_ensemble":  ("the-woman-king-2022_backdrop02", None, (.55, .40), "The Woman King (2022), key art (textless)"),
 "wk_sunset":    ("the-woman-king-2022_backdrop03", None, (.40, .42), "The Woman King (2022), key art (textless)"),
 "wk_charge":    ("the-woman-king-2022_backdrop04", None, (.55, .38), "The Woman King (2022), film still: Nanisca charging"),
 "wk_night":     ("the-woman-king-2022_backdrop05", None, (.50, .30), "The Woman King (2022), film still: Nanisca at night"),
 "wk_march":     ("the-woman-king-2022_backdrop06", None, (.48, .45), "The Woman King (2022), film still: the march"),
 "wk_throne":    ("the-woman-king-2022_backdrop07", None, (.28, .35), "The Woman King (2022), film still: beside the king"),
 "wk_dark":      ("the-woman-king-2022_backdrop11", None, (.50, .38), "The Woman King (2022), film still"),
 "wk_profile":   ("the-woman-king-2022_poster00", (0, 0, 1, .86), (.55, .30), "The Woman King (2022), poster (title cropped)"),
 # Widows (2018)
 "wd_funeral":   ("widows-2018_backdrop00", None, (.50, .42), "Widows (2018), film still: Veronica at the funeral"),
 "wd_white":     ("widows-2018_backdrop05", None, (.52, .35), "Widows (2018), film still: Veronica"),
 "wd_office":    ("widows-2018_backdrop06", None, (.52, .35), "Widows (2018), film still: Veronica"),
 "wd_night":     ("widows-2018_backdrop09", None, (.38, .40), "Widows (2018), film still: Veronica"),
 "wd_sauna":     ("widows-2018_backdrop11", None, (.38, .40), "Widows (2018), film still: Veronica"),
 "wd_three":     ("widows-2018_backdrop04", None, (.55, .45), "Widows (2018), film still: the three widows"),
 "wd_four":      ("widows-2018_backdrop08", None, (.50, .40), "Widows (2018), key art (textless)"),
}
# archival frames from the Goalcast compilation video: (time s, crop box in pixels of the 1280x720 frame, focus, note).  The corner logo is painted out.
ARCHIVE = {
 "gc_award":  (233.0, (165, 90, 750, 720), (.50, .28), "school photo: receiving an award"),
 "gc_boy":    (230.0, (185, 90, 632, 720), (.65, .22), "school photo, black and white"),
 "gc_man":    (235.5, (0, 0, 1280, 720), (.62, .30), "family photo"),
 "gc_family": (247.5, (0, 90, 1280, 720), (.55, .40), "family photo"),
 "gc_girl":   (330.9, (350, 90, 1000, 720), (.50, .30), "school photo, black and white"),
}
def prep_images():
    man = json.load(open(f"{EP}/lib_manifest.json")) if os.path.exists(f"{EP}/lib_manifest.json") else {}
    man.setdefault("images", {})
    for name, (sub, crop, focus, note) in IMAGES.items():
        im = cv2.imread(find(sub)); assert im is not None, name; h, w = im.shape[:2]
        if crop: im = im[int(h * crop[1]):int(h * crop[3]), int(w * crop[0]):int(w * crop[2])]
        if im.shape[1] > 2560: im = cv2.resize(im, (2560, int(im.shape[0] * 2560 / im.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.imwrite(f"{PH}/L_{name}.png", im); man["images"][f"L_{name}"] = dict(fx=focus[0], fy=focus[1], note=note, size=list(im.shape[1::-1]))
    gcv = find("goalcast_compilation")
    for name, (t, box, focus, note) in ARCHIVE.items():
        tmp = f"{EP}/_gc.png"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", gcv, "-frames:v", "1", tmp], check=True)
        fr = cv2.imread(tmp); H_, W_ = fr.shape[:2]
        # paint out the white 'Goalcast' mark (top right): mask the near-white, low-saturation pixels of that corner
        x0, y0, x1, y1 = 1120, 6, 1275, 52; roi = fr[y0:y1, x0:x1]; hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        m = ((hsv[..., 2] > 205) & (hsv[..., 1] < 60)).astype(np.uint8) * 255; m = cv2.dilate(m, np.ones((5, 5), np.uint8))
        mask = np.zeros(fr.shape[:2], np.uint8); mask[y0:y1, x0:x1] = m; fr = cv2.inpaint(fr, mask, 4, cv2.INPAINT_TELEA)
        x0, y0, x1, y1 = box; fr = fr[y0:y1, x0:x1]
        fr = cv2.resize(fr, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)                              # these are 720p video frames of old prints: enlarge gently
        cv2.imwrite(f"{PH}/L_{name}.png", fr); man["images"][f"L_{name}"] = dict(fx=focus[0], fy=focus[1], note=note, size=list(fr.shape[1::-1]), src="Goalcast compilation (video frame)")
    json.dump(man, open(f"{EP}/lib_manifest.json", "w"), indent=1)
    print(len(IMAGES) + len(ARCHIVE), "stills ->", PH)

# ---------------------------------------------------------------------------------------------------------------- clips
# name: (video substring, start s, length s, crop "w:h:x:y" or None, note)
CLIPS = {
 # Antwone Fisher (2002): the scene of Eva May Fisher meeting her son (MOVIECLIPS; letterbox cropped, watermark sits in the bar)
 "AF1": ("antwone-fisher-2002_scene", 82.0, 8.0, "1280:544:0:88", "Antwone Fisher (2002): Eva May Fisher"),
 "AF2": ("antwone-fisher-2002_scene", 92.0, 7.0, "1280:544:0:88", "Antwone Fisher (2002): Eva May Fisher"),
 "AF3": ("antwone-fisher-2002_scene", 104.0, 8.0, "1280:544:0:88", "Antwone Fisher (2002): Eva May Fisher"),
 "AF4": ("antwone-fisher-2002_scene", 112.5, 8.0, "1280:544:0:88", "Antwone Fisher (2002): Eva May Fisher"),
 # Doubt (2008): Mrs. Miller with Sister Aloysius
 "DB1": ("doubt-2008_scene", 270.0, 8.0, "1248:700:16:10", "Doubt (2008): Mrs. Miller"),
 "DB2": ("doubt-2008_scene", 302.0, 8.0, "1248:700:16:10", "Doubt (2008): Mrs. Miller"),
 "DB3": ("doubt-2008_scene", 322.0, 8.0, "1248:700:16:10", "Doubt (2008): Mrs. Miller"),
 "DB4": ("doubt-2008_scene", 398.0, 8.0, "1248:700:16:10", "Doubt (2008): Mrs. Miller"),
 "DB5": ("doubt-2008_scene", 424.0, 8.0, "1248:700:16:10", "Doubt (2008): Mrs. Miller"),
 "DB6": ("doubt-2008_scene", 437.0, 8.0, "1248:700:16:10", "Doubt (2008): Mrs. Miller"),
 "DB7": ("doubt-2008_scene", 330.0, 8.5, "1248:700:16:10", "Doubt (2008): Mrs. Miller"),
 "DB8": ("doubt-2008_scene", 344.5, 8.5, "1248:700:16:10", "Doubt (2008): Mrs. Miller"),
 "DB9": ("doubt-2008_scene", 369.7, 6.8, "1248:700:16:10", "Doubt (2008): Mrs. Miller"),
 # The Help (2011) trailer: Aibileen
 "AF5": ("antwone-fisher-2002_scene", 121.0, 9.5, "1280:544:0:88", "Antwone Fisher (2002): Eva May Fisher"),
 "OP8": ("oprah-book-club", 960.0, 8.0, None, "Oprah's Book Club: Finding Me"),
 "OP9": ("oprah-book-club", 1380.0, 8.0, None, "Oprah's Book Club: Finding Me"),
 "CB11": ("cbs-sunday-morning", 150.0, 8.0, None, "CBS Sunday Morning"),
 "CB12": ("cbs-sunday-morning", 300.0, 8.0, None, "CBS Sunday Morning"),
 "CB13": ("cbs-sunday-morning", 600.0, 8.0, None, "CBS Sunday Morning"),
 "CB14": ("cbs-sunday-morning", 825.0, 8.0, None, "CBS Sunday Morning"),
 "CB15": ("cbs-sunday-morning", 975.0, 8.0, None, "CBS Sunday Morning"),
 "CB16": ("cbs-sunday-morning", 1050.0, 8.0, None, "CBS Sunday Morning"),
 "CB17": ("cbs-sunday-morning", 1200.0, 8.0, None, "CBS Sunday Morning"),
 "CB18": ("cbs-sunday-morning", 1275.0, 8.0, None, "CBS Sunday Morning"),
 "CB19": ("cbs-sunday-morning", 1350.0, 8.0, None, "CBS Sunday Morning"),
 "CB20": ("cbs-sunday-morning", 1575.0, 8.0, None, "CBS Sunday Morning"),
 "CB21": ("cbs-sunday-morning", 1650.0, 8.0, None, "CBS Sunday Morning"),
 "CB22": ("cbs-sunday-morning", 1800.0, 8.0, None, "CBS Sunday Morning"),
 "CB23": ("cbs-sunday-morning", 1950.0, 8.0, None, "CBS Sunday Morning"),
 "CB24": ("cbs-sunday-morning", 2100.0, 8.0, None, "CBS Sunday Morning"),
 "PD1": ("good-hang-podcast", 960.0, 8.0, None, "Good Hang podcast conversation"),
 "PD2": ("good-hang-podcast", 1200.0, 8.0, None, "Good Hang podcast conversation"),
 "PD3": ("good-hang-podcast", 1440.0, 8.0, None, "Good Hang podcast conversation"),
 "PD4": ("good-hang-podcast", 1680.0, 8.0, None, "Good Hang podcast conversation"),
 "PD5": ("good-hang-podcast", 1920.0, 8.0, None, "Good Hang podcast conversation"),
 "PD6": ("good-hang-podcast", 2160.0, 8.0, None, "Good Hang podcast conversation"),
 "PD7": ("good-hang-podcast", 2400.0, 8.0, None, "Good Hang podcast conversation"),
 "PD8": ("good-hang-podcast", 2640.0, 8.0, None, "Good Hang podcast conversation"),
 "PD9": ("good-hang-podcast", 3120.0, 8.0, None, "Good Hang podcast conversation"),
 "PD10": ("good-hang-podcast", 3360.0, 8.0, None, "Good Hang podcast conversation"),
 "GC1": ("goalcast_compilation", 14.0, 7.0, "1096:616:20:70", "Viola Davis: Barnard College commencement speech"),
 "GC2": ("goalcast_compilation", 90.0, 7.0, "1096:616:20:70", "Viola Davis: Barnard College commencement speech"),
 "GC3": ("goalcast_compilation", 50.0, 7.0, "1096:616:20:70", "Viola Davis: Women in the World conversation"),
 "GC4": ("goalcast_compilation", 119.0, 7.0, "1096:616:20:70", "Viola Davis: Women in the World conversation"),
 "GC5": ("goalcast_compilation", 132.0, 7.0, "1096:616:20:70", "Viola Davis: Women in the World conversation"),
 "GC6": ("goalcast_compilation", 202.0, 7.0, "1096:616:20:70", "Viola Davis: on stage (Variety event)"),
 "GC7": ("goalcast_compilation", 255.0, 7.0, "1096:616:20:70", "Viola Davis: Women in the World conversation"),
 "GC8": ("goalcast_compilation", 190.0, 7.0, "1096:616:20:70", "Viola Davis: Critics Choice Awards (accepting an award)"),
 "CB25": ("cbs-sunday-morning", 100.0, 8.0, None, "CBS Sunday Morning"),
 "CB26": ("cbs-sunday-morning", 190.0, 8.0, None, "CBS Sunday Morning"),
 "CB27": ("cbs-sunday-morning", 260.0, 8.0, None, "CBS Sunday Morning"),
 "CB28": ("cbs-sunday-morning", 330.0, 8.0, None, "CBS Sunday Morning"),
 "CB29": ("cbs-sunday-morning", 410.0, 8.0, None, "CBS Sunday Morning"),
 "CB30": ("cbs-sunday-morning", 570.0, 8.0, None, "CBS Sunday Morning"),
 "CB31": ("cbs-sunday-morning", 640.0, 8.0, None, "CBS Sunday Morning"),
 "CB32": ("cbs-sunday-morning", 710.0, 8.0, None, "CBS Sunday Morning"),
 "CB33": ("cbs-sunday-morning", 800.0, 8.0, None, "CBS Sunday Morning"),
 "CB34": ("cbs-sunday-morning", 880.0, 8.0, None, "CBS Sunday Morning"),
 "CB35": ("cbs-sunday-morning", 940.0, 8.0, None, "CBS Sunday Morning"),
 "CB36": ("cbs-sunday-morning", 1000.0, 8.0, None, "CBS Sunday Morning"),
 "CB37": ("cbs-sunday-morning", 1100.0, 8.0, None, "CBS Sunday Morning"),
 "CB38": ("cbs-sunday-morning", 1160.0, 8.0, None, "CBS Sunday Morning"),
 "CB39": ("cbs-sunday-morning", 1240.0, 8.0, None, "CBS Sunday Morning"),
 "CB40": ("cbs-sunday-morning", 1320.0, 8.0, None, "CBS Sunday Morning"),
 "PD11": ("good-hang-podcast", 1560.0, 8.0, None, "Good Hang podcast conversation"),
 "PD12": ("good-hang-podcast", 1800.0, 8.0, None, "Good Hang podcast conversation"),
 "PD13": ("good-hang-podcast", 2280.0, 8.0, None, "Good Hang podcast conversation"),
 "PD14": ("good-hang-podcast", 2520.0, 8.0, None, "Good Hang podcast conversation"),
 "CBL1": ("cbs-sunday-morning", 100.0, 11.5, None, "CBS Sunday Morning"),
 "CBL2": ("cbs-sunday-morning", 190.0, 11.5, None, "CBS Sunday Morning"),
 "CBL3": ("cbs-sunday-morning", 260.0, 11.5, None, "CBS Sunday Morning"),
 "CBL4": ("cbs-sunday-morning", 330.0, 11.5, None, "CBS Sunday Morning"),
 "CBL5": ("cbs-sunday-morning", 570.0, 11.5, None, "CBS Sunday Morning"),
 "CBL6": ("cbs-sunday-morning", 1100.0, 11.5, None, "CBS Sunday Morning"),
 "HE1": ("the-help-2011_trailer", 29.8, 3.6, None, "The Help (2011): Aibileen and Mae Mobley"),
 "HE2": ("the-help-2011_trailer", 59.2, 2.1, None, "The Help (2011): Aibileen"),
 "HE3": ("the-help-2011_trailer", 75.2, 2.2, None, "The Help (2011): Aibileen"),
 "HE4": ("the-help-2011_trailer", 103.9, 3.0, None, "The Help (2011): Aibileen writing"),
 "HE5": ("the-help-2011_trailer", 130.6, 3.0, None, "The Help (2011): Aibileen"),
 # How to Get Away with Murder: ABC series trailer
 "HT1": ("how-to-get-away-with-murder_trailer", 40.5, 6.0, None, "How to Get Away with Murder: Annalise Keating"),
 "HT2": ("how-to-get-away-with-murder_trailer", 64.1, 12.9, None, "How to Get Away with Murder: Annalise Keating"),
 "HT3": ("how-to-get-away-with-murder_trailer", 90.4, 5.0, None, "How to Get Away with Murder: Annalise Keating"),
 "HT4": ("how-to-get-away-with-murder_trailer", 96.6, 4.4, None, "How to Get Away with Murder: Annalise Keating"),
 "HT5": ("how-to-get-away-with-murder_trailer", 103.2, 2.8, None, "How to Get Away with Murder: Annalise Keating"),
 "HT7": ("how-to-get-away-with-murder_trailer", 113.7, 3.0, None, "How to Get Away with Murder: Annalise Keating"),
 "HT6": ("how-to-get-away-with-murder_trailer", 156.8, 2.2, None, "How to Get Away with Murder: Annalise Keating"),
 # Emmys 2015 (FOX broadcast)
 "EM1": ("emmys-2015", 11.0, 8.0, "1280:718:0:2", "2015 Emmy Awards: walking to the stage"),
 "EM2": ("emmys-2015", 41.0, 7.0, "1280:718:0:2", "2015 Emmy Awards: Drama Series Lead Actress"),
 "EM3": ("emmys-2015", 106.0, 7.0, "1280:718:0:2", "2015 Emmy Awards: with the Emmy"),
 # Fences trailer
 "FE1": ("fences-2016_trailer", 1.0, 8.0, "1920:802:0:140", "Fences (2016): Rose and Troy"),
 "FE2": ("fences-2016_trailer", 29.8, 5.0, "1920:802:0:140", "Fences (2016): Rose"),
 "FE3": ("fences-2016_trailer", 76.0, 3.7, "1920:802:0:140", "Fences (2016): Rose"),
 "FE4": ("fences-2016_trailer", 91.5, 3.4, "1920:802:0:140", "Fences (2016): Rose in the kitchen"),
 "FE5": ("fences-2016_trailer", 117.0, 7.0, "1920:802:0:140", "Fences (2016): Rose"),
 "FE6": ("fences-2016_trailer", 133.5, 2.7, "1920:802:0:140", "Fences (2016): Rose"),
 # Oscars 2017
 "OS1": ("oscars-2017", 91.2, 8.0, None, "2017 Academy Awards: walking to the stage"),
 "OS2": ("oscars-2017", 131.0, 8.0, None, "2017 Academy Awards: the speech"),
 "OS3": ("oscars-2017", 204.0, 8.0, None, "2017 Academy Awards: the speech"),
 # The Woman King trailer
 "WK2": ("the-woman-king-2022_trailer", 57.5, 6.5, "1920:802:0:140", "The Woman King (2022): Nanisca"),
 "WK3": ("the-woman-king-2022_trailer", 131.0, 4.4, "1920:802:0:140", "The Woman King (2022): Nanisca"),
 "WK4": ("the-woman-king-2022_trailer", 80.2, 2.5, "1920:802:0:140", "The Woman King (2022): Nanisca training"),
 # Oprah's Book Club: the Finding Me conversation (Viola alone on screen; the 'O' bug is small and top right)
 "OP1": ("oprah-book-club", 300.0, 8.0, None, "Oprah's Book Club: Finding Me"),
 "OP2": ("oprah-book-club", 358.0, 8.0, None, "Oprah's Book Club: Finding Me"),
 "OP3": ("oprah-book-club", 660.0, 8.0, None, "Oprah's Book Club: Finding Me"),
 "OP4": ("oprah-book-club", 900.0, 4.0, None, "Oprah's Book Club: Finding Me"),
 "OP5": ("oprah-book-club", 1020.0, 3.0, None, "Oprah's Book Club: Finding Me"),
 "OP6": ("oprah-book-club", 1320.0, 8.0, None, "Oprah's Book Club: Finding Me"),
 "OP7": ("oprah-book-club", 1680.0, 8.0, None, "Oprah's Book Club: Finding Me"),
 # CBS Sunday Morning (Viola alone on screen)
 "CB1": ("cbs-sunday-morning", 80.0, 8.0, None, "CBS Sunday Morning"),
 "CB2": ("cbs-sunday-morning", 225.0, 8.0, None, "CBS Sunday Morning"),
 "CB3": ("cbs-sunday-morning", 453.0, 7.0, None, "CBS Sunday Morning"),
 "CB4": ("cbs-sunday-morning", 530.0, 8.0, None, "CBS Sunday Morning"),
 "CB5": ("cbs-sunday-morning", 675.0, 8.0, None, "CBS Sunday Morning"),
 "CB6": ("cbs-sunday-morning", 750.0, 4.0, None, "CBS Sunday Morning"),
 "CB7": ("cbs-sunday-morning", 1125.0, 6.0, None, "CBS Sunday Morning"),
 "CB8": ("cbs-sunday-morning", 1500.0, 5.5, None, "CBS Sunday Morning"),
 "CB9": ("cbs-sunday-morning", 1875.0, 8.0, None, "CBS Sunday Morning"),
 "CB10": ("cbs-sunday-morning", 2025.0, 8.0, None, "CBS Sunday Morning"),
}
# the two interview bites (picture + sound).  Window = first to last word of the sentence(s), from the ASR word times.
BITES = {
 "IV1": ("goalcast_compilation", 165.30, 13.45, "delogo=x=1005:y=4:w=265:h=72,crop=950:534:140:50", "Viola Davis, interview (via the Goalcast compilation; Yahoo News interview): 'you are invisible. Nobody sees you.'"),
 "IV2": ("cbs-sunday-morning", 488.80, 12.10, None, "Viola Davis, CBS Sunday Morning: 'the value in a human being is being seen'"),
}
def cut(name, sub, t0, dur, crop, audio):
    src = find(sub); out = f"{CL}/{name}.mp4"; vf = ([crop] if "delogo" in crop else [f"crop={crop}"]) if crop else []     # a bare "w:h:x:y" is a crop; a full filter chain (delogo,...) is used as is
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", src, "-t", f"{dur:.3f}"] + (["-vf", ",".join(vf)] if vf else []) + ["-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p"]
    cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"] if audio else ["-an"]
    subprocess.run(cmd + [out], check=True)
    if audio: subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", src, "-t", f"{dur:.3f}", "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", f"{CL}/{name}.wav"], check=True)
def info(path):
    c = cv2.VideoCapture(path); r = dict(fps=c.get(cv2.CAP_PROP_FPS), frames=int(c.get(cv2.CAP_PROP_FRAME_COUNT)), w=int(c.get(3)), h=int(c.get(4))); c.release(); r["dur"] = round(r["frames"] / r["fps"], 2); return r
def prep_clips():
    man = json.load(open(f"{EP}/lib_manifest.json")) if os.path.exists(f"{EP}/lib_manifest.json") else {}
    man.setdefault("clips", {})
    for name, (sub, t0, dur, crop, note) in {**CLIPS, **BITES}.items():
        assert dur <= 20.0, (name, dur)                                                       # hard limit from the brief
        audio = name in BITES
        if not os.path.exists(f"{CL}/{name}.mp4"): cut(name, sub, t0, dur, crop, audio)
        man["clips"][name] = dict(note=note, audio=audio, src=os.path.basename(find(sub)), t0=t0, **info(f"{CL}/{name}.mp4"))
    json.dump(man, open(f"{EP}/lib_manifest.json", "w"), indent=1); print(len(man["clips"]), "clips ->", CL, " longest:", max(c["dur"] for c in man["clips"].values()), "s")

# full frames cut from the clips: backgrounds of the chapter cards and pictures for the film cards ("L_fr_*")
FRAMES = {"fr_af1": ("AF1", 3.0), "fr_af2": ("AF3", 4.0), "fr_db1": ("DB1", 3.0), "fr_db2": ("DB5", 3.5), "fr_he": ("HE1", 0.3), "fr_ht": ("HT5", 1.0), "fr_wk": ("WK3", 2.2),
          "fr_cb1": ("CB1", 2.0), "fr_cb2": ("CB2", 3.0), "fr_op1": ("OP1", 3.0), "fr_op2": ("OP3", 4.0), "fr_em": ("EM3", 2.0), "fr_os": ("OS2", 3.0), "fr_fe": ("FE2", 2.5)}

def trim_cbs():
    """The CBS interviewer (pink cardigan) cuts in now and then: cut every CBS clip short before her first appearance (clips under 2.5 s are dropped)."""
    man = json.load(open(f"{EP}/lib_manifest.json")); changed = False
    for name in [n for n in man["clips"] if n.startswith("CB") and not man["clips"][n].get("checked")]:
        path = f"{CL}/{name}.mp4"; cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); bad = None; i = 0
        while True:
            ok, fr = cap.read()
            if not ok: break
            if i % int(fps / 2) == 0:
                hsv = cv2.cvtColor(cv2.resize(fr, (160, 90)), cv2.COLOR_BGR2HSV); m = ((hsv[..., 0] > 150) & (hsv[..., 0] < 178) & (hsv[..., 1] > 90) & (hsv[..., 2] > 150)).mean()
                if m > .04 and bad is None: bad = i / fps
            i += 1
        cap.release(); c = man["clips"][name]; c["checked"] = True
        if bad is not None:
            keep = bad - 0.2
            if keep < 2.5: c["dropped"] = True; print(name, "dropped (interviewer at", round(bad, 1), "s)")
            else:
                tmp = f"{CL}/_trim.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-t", f"{keep:.2f}", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", "-an", tmp], check=True); os.replace(tmp, path)
                c.update(info(path)); print(name, "trimmed to", round(keep, 1), "s")
        changed = True
    if changed: json.dump(man, open(f"{EP}/lib_manifest.json", "w"), indent=1)
def prep_frames():
    man = json.load(open(f"{EP}/lib_manifest.json")); man.setdefault("images", {})
    for name, (clip, t) in FRAMES.items():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f"{CL}/{clip}.mp4", "-frames:v", "1", f"{PH}/L_{name}.png"], check=True)
        im = cv2.imread(f"{PH}/L_{name}.png"); man["images"][f"L_{name}"] = dict(fx=.5, fy=.4, note=f"frame of {clip}", size=list(im.shape[1::-1]))
    json.dump(man, open(f"{EP}/lib_manifest.json", "w"), indent=1); print(len(FRAMES), "frames")
if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("images", "all"): prep_images()
    if what in ("clips", "all"): prep_clips()
    if what in ("trim", "all"): trim_cbs()
    if what in ("frames", "all"): prep_frames()
