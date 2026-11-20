"""Episode Three (Marla Gibbs): cut the footage library from the 15 downloaded videos ($ICONIC_WORK/ep3/raw_clips; AV1/VP9 ones re-encoded to $ICONIC_WORK/ep3/h264).
  python3 clips3.py [clips|bites|all]
Writes $ICONIC_WORK/ep3/clips/<name>.mp4 (silent b-roll cut-outs, logo/bug cropped out, never longer than 12 s; interview bites keep their sound + .wav)
       $ICONIC_WORK/ep3/lib_manifest.json  (clips: note, src, t0, w, h, dur, audio, tags;  images: focus per still)
Names: V<n>_<second in the source video>, so a clip can always be found again."""
import cv2, json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2common import EP, WORK

RAW = f"{EP}/raw_clips"; H264 = f"{EP}/h264"; CL = f"{EP}/clips"; os.makedirs(CL, exist_ok=True)
def src(v):
    p = f"{H264}/{v}.mp4"
    return p if os.path.exists(p) else f"{RAW}/{v}.mp4"
FILES = dict(V1a="V1a_name_0000-0130", V1b="V1b_jeffersons_1520-1710", V1c="V1c_theater_6225-6340", V1d="V1d_aging_6650-6750", V1e="V1e_losangeles_0925-1025", V2="V2_PBS_2015_interview",
             V3="V3_ET_Jeffersons_Lear", V4="V4_ET_Lear_memoir", V5="V5_Emmys2024", V6="V6_ABFF2025_ReginaKing", V7="V7_WalkOfFame2021", V9="V9_ABC2019_Florence_return", V10="V10_227_clip",
             V11="V11_ReelUrban2018_NeverTooLate", V12="V12_ET_HollywoodTales_airline")
SRC_NOTE = dict(V1a="Television Academy Foundation interview, 2006", V1b="Television Academy Foundation interview, 2006", V1c="Television Academy Foundation interview, 2006", V1d="Television Academy Foundation interview, 2006",
                V1e="Television Academy Foundation interview, 2006", V2="PBS American Masters archive interview, 28 Jan 2015", V3="Entertainment Tonight, TV Greats: Marla Gibbs (2024)", V4="Entertainment Tonight, Emmys 2024 red carpet",
                V5="75th Primetime Emmys, 15 Jan 2024", V6="ABFF Honors, Feb 2025", V7="ABC7: Hollywood Walk of Fame star ceremony, 20 July 2021", V9="ABC: Live in Front of a Studio Audience, All in the Family and The Jeffersons (2019)",
                V10="227 opening credits (1985-90)", V11="Reel Urban News interview, 2018", V12="Entertainment Tonight, Hollywood Tales (2024)")
# crop that removes the broadcaster's bug (None = keep the frame).  16:9 where possible so the clip fills the screen
CROP = dict(V1a="1060:596:0:0", V1b="1060:596:0:0", V1c="1060:596:0:0", V1d="1060:596:0:0", V1e="1060:596:0:0", V3="1058:595:111:0", V12="1058:595:111:0", V11="1080:608:0:0", V4="1058:595:111:0", V5="1067:575:120:22", V7="640:306:0:0",
            V9="1090:613:0:0", V10=None, V2=None, V6=None)

# ---------------------------------------------------------------------------------------------------- manual windows  (source, start, end, tags, note)
def seg(v, a, b, tags, note): return (v, a, b, tags, note)
SEGS = [
 # --- The Jeffersons (show footage and Jeffersons-era pictures)
 seg("V3", 18.4, 27.3, "jeff", "The Jeffersons: Florence and George"), seg("V3", 116.9, 125.4, "jeff", "The Jeffersons: Florence and George"), seg("V3", 145.3, 150.5, "jeff", "The Jeffersons: Florence"),
 seg("V3", 168.8, 174.9, "jeff", "The Jeffersons: Florence in the maid's uniform with George"), seg("V3", 190.1, 192.1, "jeff", "The Jeffersons: George"), seg("V3", 194.8, 216.1, "jeff photo", "The Jeffersons: cast, colour photographs"),
 seg("V3", 10.9, 13.9, "jeff photo", "The Jeffersons: cast, b/w photographs"), seg("V3", 60.7, 63.5, "jeff photo", "The Jeffersons: cast photograph"), seg("V3", 72.7, 77.1, "jeff photo", "Marla Gibbs as Florence, publicity portrait"),
 seg("V3", 103.7, 106.4, "jeff photo", "The Jeffersons: cast photograph"), seg("V3", 139.2, 142.0, "jeff photo", "The Jeffersons: cast photograph, b/w"), seg("V3", 177.6, 186.7, "jeff photo", "Sherman Hemsley and Marla Gibbs"),
 seg("V3", 135.9, 139.2, "jeff photo", "Marla Gibbs and Norman Lear"), seg("V3", 81.0, 83.3, "jeff interview", "Marla Gibbs interviewed in the Jeffersons years"), seg("V3", 89.7, 93.0, "jeff interview", "Marla Gibbs interviewed in the Jeffersons years"),
 seg("V3", 100.1, 103.3, "jeff interview", "Marla Gibbs interviewed in the Jeffersons years"),
 seg("V12", 1.6, 4.9, "jeff", "The Jeffersons: Florence in the maid's cap"), seg("V12", 6.6, 8.4, "jeff", "The Jeffersons: Florence"), seg("V12", 9.5, 14.3, "jeff", "The Jeffersons: Florence and George, close"),
 seg("V12", 19.5, 22.2, "jeff", "The Jeffersons: Florence, 'the line that changed it all'"), seg("V12", 110.9, 114.5, "jeff", "The Jeffersons: Florence"), seg("V12", 114.5, 118.1, "jeff", "The Jeffersons: Florence"),
 seg("V12", 313.4, 324.3, "jeff", "The Jeffersons: Florence in the kitchen"), seg("V12", 0.0, 1.6, "jeff", "The Jeffersons: George"), seg("V12", 4.9, 6.6, "jeff", "The Jeffersons: George and Florence"),
 seg("V12", 188.2, 190.0, "photo", "Marla Gibbs, b/w portrait"), seg("V12", 73.5, 79.0, "jeff photo", "Marla Gibbs as Florence, publicity portrait"),
 seg("V9", 2.0, 6.0, "jeff", "ABC 2019: Marla Gibbs returns as Florence"), seg("V9", 14.0, 19.0, "jeff", "ABC 2019: Marla Gibbs returns as Florence"),
 seg("V11", 69.9, 74.2, "jeff", "The Jeffersons (clip in the Reel Urban News interview)"), seg("V11", 88.6, 93.6, "jeff", "The Jeffersons (clip in the Reel Urban News interview)"), seg("V11", 561.6, 575.0, "jeff", "The Jeffersons (clip in the Reel Urban News interview)"),
 # --- 227
 seg("V10", 7.0, 11.0, "227", "227 opening credits: the title"), seg("V10", 11.5, 15.5, "227", "227 opening credits"), seg("V10", 15.5, 19.5, "227", "227 opening credits: Starring Marla Gibbs"), seg("V10", 19.5, 24.0, "227", "227 opening credits: Hal Williams"),
 seg("V10", 24.0, 28.0, "227", "227 opening credits"), seg("V10", 28.0, 32.0, "227", "227 opening credits"), seg("V10", 36.0, 41.0, "227", "227 opening credits: Regina King"), seg("V10", 43.0, 48.0, "227", "227 opening credits"), seg("V10", 50.0, 55.0, "227", "227 opening credits"),
 seg("V3", 240.9, 244.2, "227", "227: Mary Jenkins"), seg("V3", 244.3, 250.9, "227", "227: Pearl"), seg("V3", 277.0, 279.3, "227", "227: Sandra"), seg("V3", 279.3, 285.7, "227", "227"), seg("V3", 291.7, 296.6, "227", "227: Sandra"),
 seg("V3", 321.6, 329.0, "227", "227: Sandra"), seg("V3", 329.2, 332.8, "227", "227: Mary and Sandra"), seg("V3", 355.9, 362.7, "227", "227: Mary and Lester"), seg("V3", 232.9, 234.3, "227 photo", "227: cast photograph, b/w"),
 seg("V3", 234.6, 240.8, "227 photo", "Marla Gibbs with a 227 co-star"), seg("V12", 141.5, 145.7, "227", "227: Pearl"), seg("V12", 145.7, 152.4, "227", "227"), seg("V12", 163.8, 173.3, "227", "227: Sandra"),
 # --- later television and film
 seg("V3", 370.8, 373.4, "later", "later television: Marla Gibbs"), seg("V3", 376.9, 379.1, "later", "later television: Marla Gibbs"), seg("V3", 407.1, 411.9, "later", "later television: Marla Gibbs"),
 seg("V3", 411.9, 414.3, "later", "later television"), seg("V3", 414.3, 417.2, "later", "later television: Marla Gibbs"), seg("V3", 424.3, 426.6, "later", "later television: Marla Gibbs"),
 seg("V12", 220.2, 222.7, "later", "Marla Gibbs, 'surprising revelations'"),
 # --- events, honours, recent
 seg("V3", 0.0, 2.8, "event", "Marla Gibbs at a premiere"), seg("V3", 445.0, 453.1, "event", "Marla Gibbs at a premiere"), seg("V3", 490.1, 496.1, "event", "Marla Gibbs at a premiere"), seg("V3", 521.6, 524.6, "event", "Marla Gibbs on a red carpet"),
 seg("V3", 531.5, 537.0, "event emmys", "Marla Gibbs, Emmys red carpet"), seg("V3", 157.4, 164.0, "walkoffame", "Walk of Fame: Norman Lear seated beside Marla Gibbs"), seg("V3", 130.7, 132.2, "event", "Norman Lear and Marla Gibbs"),
 seg("V3", 541.3, 544.1, "event", "ET TV Greats: Marla Gibbs"), seg("V12", 238.2, 245.6, "event", "Marla Gibbs at an event"), seg("V12", 280.3, 284.6, "walkoffame", "Walk of Fame: the star plaque"),
 seg("V12", 294.2, 296.9, "walkoffame", "Walk of Fame: Marla Gibbs with her star"), seg("V12", 326.1, 331.8, "walkoffame", "Walk of Fame: Marla Gibbs waving"),
 seg("V7", 30.0, 38.0, "walkoffame", "Walk of Fame ceremony: Marla Gibbs at the podium"), seg("V7", 38.0, 48.0, "walkoffame", "Walk of Fame ceremony"), seg("V7", 54.0, 60.0, "walkoffame", "Walk of Fame ceremony: Norman Lear kneeling beside Marla Gibbs"),
 seg("V7", 60.0, 66.0, "walkoffame", "Walk of Fame: the star"), seg("V7", 66.0, 74.0, "walkoffame", "Walk of Fame: Marla Gibbs interviewed"), seg("V7", 78.0, 90.0, "walkoffame", "Walk of Fame: Norman Lear and Marla Gibbs"),
 seg("V7", 105.0, 114.0, "walkoffame", "Walk of Fame: Norman Lear"), seg("V7", 130.0, 136.0, "jeff", "Marla Gibbs in a 1980s NBC sitcom clip shown in the ABC7 report (NBC bug visible)"), seg("V7", 144.0, 156.0, "walkoffame", "Walk of Fame: Marla Gibbs interviewed"),
 seg("V4", 0.0, 6.0, "event emmys", "Emmys 2024 red carpet: Marla Gibbs"), seg("V5", 21.0, 31.0, "emmys", "75th Emmys: Marla Gibbs presents"), seg("V5", 32.0, 42.0, "emmys", "75th Emmys: Marla Gibbs presents"),
 seg("V5", 43.0, 54.0, "emmys", "75th Emmys: Marla Gibbs presents"), seg("V6", 0.0, 9.0, "event", "ABFF Honors, Feb 2025"),
]
# talking-head windows (b-roll, silent): V1 (2006), V3 studio (2024), V12 (2024)
V1_SPLIT = {"V1a": (90.0, 9.5), "V1b": (110.0, 9.5), "V1c": (75.0, 9.5), "V1d": (60.0, 9.5), "V1e": (60.0, 9.5)}
V3_STUDIO = [(2.8, 4.0), (16.1, 18.4), (27.3, 29.4), (34.5, 37.5), (63.7, 66.9), (68.6, 72.5), (77.1, 80.9), (97.5, 100.0), (108.9, 116.8), (125.4, 128.9), (142.3, 145.3), (152.5, 155.3), (186.9, 189.9), (192.2, 194.8),
             (216.1, 226.4), (250.9, 255.9), (265.6, 268.6), (285.7, 291.7), (296.7, 299.1), (303.2, 307.3), (316.8, 321.5), (333.0, 342.4), (373.6, 376.9), (384.8, 395.5), (399.4, 406.5), (427.8, 431.5), (435.8, 437.9),
             (457.3, 459.7), (463.3, 466.9), (478.2, 490.1), (504.6, 509.0), (510.9, 518.6), (528.4, 531.5), (539.4, 541.2)]
V12_STUDIO = [(24.2, 26.2), (40.0, 42.1), (43.5, 45.4), (47.2, 52.9), (52.9, 70.7), (79.0, 81.8), (84.4, 95.9), (100.1, 110.9), (152.4, 159.4), (176.0, 188.2), (192.6, 195.0), (196.9, 198.3), (198.4, 205.7), (205.7, 208.8),
              (212.8, 216.1), (217.2, 219.0), (224.1, 225.2), (226.5, 230.2), (258.9, 260.9)]

MAXLEN = 11.0
def windows(a, b, maxlen=MAXLEN, pad=0.2):
    """cut [a,b] into clips of <= maxlen s (a clip is never shorter than 2.2 s)"""
    a += pad; b -= pad; out = []; n = max(1, int(np.ceil((b - a) / maxlen))); L = (b - a) / n
    for i in range(n):
        if L >= 2.2: out.append((round(a + i * L, 2), round(L, 2)))
    return out

def info(path):
    c = cv2.VideoCapture(path); r = dict(fps=c.get(cv2.CAP_PROP_FPS), frames=int(c.get(cv2.CAP_PROP_FRAME_COUNT)), w=int(c.get(3)), h=int(c.get(4))); c.release(); r["dur"] = round(r["frames"] / r["fps"], 2); return r
ARCH_CROP = "1050:590:230:0"           # archival b-roll in the ET videos carries a source label at the top left: cropped away
def cut(name, v, t0, dur, crop, audio=False, vf_extra=None):
    out = f"{CL}/{name}.mp4"
    if os.path.exists(out): return
    vf = ([f"crop={crop}"] if crop else []) + (vf_extra or [])
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", src(FILES[v]), "-t", f"{dur:.3f}"] + (["-vf", ",".join(vf)] if vf else []) + ["-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p"]
    cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"] if audio else ["-an"]
    subprocess.run(cmd + [out], check=True)
    if audio: subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", src(FILES[v]), "-t", f"{dur:.3f}", "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", f"{CL}/{name}.wav"], check=True)

def v11_closeups():
    """V11: the two-camera interview; keep the segments that are Marla alone (no blue suit of the interviewer in the frame) and not a show clip"""
    segs = json.load(open(f"{EP}/sheets/V11sc.json")); cap = cv2.VideoCapture(src(FILES["V11"])); res = []
    for a, b in segs:
        if b - a < 3.4: continue
        cap.set(cv2.CAP_PROP_POS_MSEC, (a + b) / 2 * 1000); ok, f = cap.read()
        if not ok: continue
        hsv = cv2.cvtColor(cv2.resize(f, (320, 180)), cv2.COLOR_BGR2HSV); blue = ((hsv[..., 0] > 100) & (hsv[..., 0] < 130) & (hsv[..., 1] > 110) & (hsv[..., 2] > 70)).mean()
        pink = ((hsv[..., 0] > 150) & (hsv[..., 0] < 178) & (hsv[..., 1] > 40) & (hsv[..., 2] > 120)).mean()
        if blue < .05 and pink > .12 and a > 40: res.append((a, b))
    cap.release(); return res

def prep_pbs():
    """V2 (PBS 2015, 480x270 inside a letterboxed 4:3 frame, dark): lifted, cropped to the picture, used small over the blurred plate; windows every ~100 s, never over the crew cut-away (7-8.5 min)"""
    man = json.load(open(f"{EP}/lib_manifest.json")); t = 70.0; n = 0
    while t < 2980:
        if not (400 < t < 560):
            name = f"V2_{int(t * 10):05d}"
            cut(name, "V2", t, 9.0, "480:264:0:48", False, ["eq=gamma=1.35:contrast=1.12", "hqdn3d=2:2:5:5"]); man["clips"][name] = dict(note=f"Marla Gibbs, interview ({SRC_NOTE['V2']})", audio=False, src=FILES["V2"] + ".mp4", t0=t, tags="pbs", **info(f"{CL}/{name}.mp4")); n += 1
        t += 93.0
    json.dump(man, open(f"{EP}/lib_manifest.json", "w"), indent=1); print(n, "PBS windows")

def prep_clips():
    man = json.load(open(f"{EP}/lib_manifest.json")) if os.path.exists(f"{EP}/lib_manifest.json") else {}
    man.setdefault("clips", {}); man.setdefault("images", json.load(open(f"{EP}/ph_manifest.json")))
    def add(name, v, t0, dur, tags, note, audio=False, crop=None):
        cut(name, v, t0, dur, crop or CROP.get(v), audio); man["clips"][name] = dict(note=f"{note} ({SRC_NOTE[v]})", audio=audio, src=FILES[v] + ".mp4", t0=t0, tags=tags, **info(f"{CL}/{name}.mp4"))
    for v, a, b, tags, note in SEGS:
        for t0, d in windows(a, b): add(f"{v}_{int(t0 * 10):05d}", v, t0, d, tags, note, crop=ARCH_CROP if v in ("V3", "V12") else None)
    for v, (total, L) in V1_SPLIT.items():
        t = 0.3
        while t + 5.0 < total: add(f"{v}_{int(t * 10):05d}", v, t, min(L, total - t - 0.3), "tv2006 close", "Marla Gibbs, interview"); t += L + 0.9
    for a, b in V3_STUDIO:
        for t0, d in windows(a, b, 10.0, 0.15): add(f"V3_{int(t0 * 10):05d}", "V3", t0, d, "studio close", "Marla Gibbs, interview")
    for a, b in V12_STUDIO:
        for t0, d in windows(a, b, 10.0, 0.15): add(f"V12_{int(t0 * 10):05d}", "V12", t0, d, "studio close", "Marla Gibbs, interview")
    for a, b in v11_closeups():
        for t0, d in windows(a, b, 10.0, 0.3): add(f"V11_{int(t0 * 10):05d}", "V11", t0, d, "home close", "Marla Gibbs, interview")
    json.dump(man, open(f"{EP}/lib_manifest.json", "w"), indent=1); print(len(man["clips"]), "clips; longest", max(c["dur"] for c in man["clips"].values()), "s")

# interview bites (picture + sound): name: (video, start, duration, note)  -- filled in after the transcripts were read
BITES = {}
def prep_bites():
    man = json.load(open(f"{EP}/lib_manifest.json")); extra = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bites3.json"))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bites3.json")) else {}
    for name, (v, t0, dur, note, vf) in extra.items():
        assert dur <= 20.0, name
        out = f"{CL}/{name}.mp4"
        if os.path.exists(out): os.remove(out)
        cut(name, v, t0, dur, CROP.get(v), True, vf or None)
        man["clips"][name] = dict(note=f"{note} ({SRC_NOTE[v]})", audio=True, src=FILES[v] + ".mp4", t0=t0, tags="bite", **info(out))
    json.dump(man, open(f"{EP}/lib_manifest.json", "w"), indent=1); print("bites:", list(extra))

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("clips", "all"): prep_clips()
    if what in ("pbs", "all"): prep_pbs()
    if what in ("bites", "all"): prep_bites()
    if what == "all": prep_frames()


# frames cut from the sources: blurred backgrounds of the chapter cards ("L_fr_*", like Episode Two)
FRAMES = {"fr_c1": ("V1a", 25.0), "fr_c2": ("V11", 100.0), "fr_c3": ("V1e", 20.0), "fr_c4": ("V3", 22.0), "fr_c5": ("V10", 8.5), "fr_c6": ("V1c", 30.0), "fr_c7": ("V11", 700.0), "fr_c8": ("V3", 449.0),
          "fr_c9": ("V12", 191.3), "fr_c10": ("V7", 80.0), "fr_c11": ("V4", 3.0), "fr_c12": ("V5", 40.0), "fr_title": ("V3", 543.0)}
def prep_frames():
    man = json.load(open(f"{EP}/lib_manifest.json")); man.setdefault("images", {})
    for name, (v, t) in FRAMES.items():
        vf = f"crop={CROP[v]}" if CROP.get(v) else "null"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src(FILES[v]), "-frames:v", "1", "-vf", vf, f"{EP}/ph/L_{name}.png"], check=True)
        im = cv2.imread(f"{EP}/ph/L_{name}.png"); man["images"][f"L_{name}"] = dict(fx=.5, fy=.4, note=f"frame of {FILES[v]} at {t} s", size=list(im.shape[1::-1]))
    json.dump(man, open(f"{EP}/lib_manifest.json", "w"), indent=1); print(len(FRAMES), "frames")
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] in ("frames",): prep_frames()
