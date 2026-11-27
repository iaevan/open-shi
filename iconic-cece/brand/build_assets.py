"""Video / thumbnail / social assets for ICONIC: HER STORY (HTML+CSS -> Chromium).
usage: python3 build_assets.py <svg_dir> <work_dir>   (writes <work_dir>/html/*.html and <work_dir>/jobs_assets.json)"""
import json, os, random, re, sys
SVG, WORK = sys.argv[1], sys.argv[2]
FONTS = os.environ.get("ICONIC_FONTS", "/tmp/claude-0/-home-user-open-shi/5b6bd6d3-d203-5f70-b220-72b16dc165ce/scratchpad/fonts")
os.makedirs(f"{WORK}/html", exist_ok=True)

CSS = f"""
@font-face{{font-family:PF;src:url('file://{FONTS}/PlayfairDisplay_700Bold.ttf');font-weight:700}}
@font-face{{font-family:PFI;src:url('file://{FONTS}/PlayfairDisplay_500Medium_Italic.ttf')}}
@font-face{{font-family:MS;src:url('file://{FONTS}/Montserrat_600SemiBold.ttf');font-weight:600}}
@font-face{{font-family:MM;src:url('file://{FONTS}/Montserrat_500Medium.ttf');font-weight:500}}
html,body{{margin:0;padding:0}} body{{position:relative;overflow:hidden}}
.abs{{position:absolute}} .logo svg{{display:block}}
.plum{{background:radial-gradient(ellipse 62% 78% at 50% 46%,#7b3b73 0%,#5c2858 40%,#2c1230 100%)}}
.kick{{font-family:MS;font-weight:600;letter-spacing:7px;color:#D6B060;white-space:nowrap}}
.title{{font-family:PFI;color:#FAEED6;white-space:nowrap}}
.sub{{font-family:MM;font-weight:500;letter-spacing:1px;color:#FAEED6;white-space:nowrap}}
"""

def svg_inline(name, width):
    s = open(f"{SVG}/{name}.svg").read(); m = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', s)
    ar = float(m.group(2)) / float(m.group(1)); h = round(width * ar)
    return re.sub(r'(<svg[^>]*?)\swidth="[^"]*"\sheight="[^"]*"', rf'\1 width="{width}" height="{h}"', s, 1), h

def specks(n, seed, w, h, color="#D6B060"):
    r = random.Random(seed); out = []
    for _ in range(n):
        s = r.choice([3, 4, 5, 7]); out.append(f'<div class="abs" style="left:{r.randint(0, w)}px;top:{r.randint(0, h)}px;width:{s}px;height:{s}px;border-radius:50%;background:{color};opacity:{r.uniform(.12, .42):.2f};filter:blur({r.choice([1, 2, 3])}px)"></div>')
    return "".join(out)

pages = {}
GRAD_BOTTOM = "linear-gradient(to bottom,rgba(20,10,22,0) 0%,rgba(20,10,22,.34) 52%,rgba(20,10,22,.86) 100%)"

# ---- video overlays (1920x1080, transparent PNG)
plate = f'<div class="abs" style="left:0;bottom:0;width:1920px;height:400px;background:{GRAD_BOTTOM}"></div><div class="abs" style="left:118px;bottom:111px;width:5px;height:106px;background:#D6B060"></div>'
pages["lower-third_plate"] = (f'<body style="width:1920px;height:1080px;background:transparent">{plate}</body>', 1920, 1080, "png")
pages["lower-third_sample_name"] = (f'<body style="width:1920px;height:1080px;background:transparent">{plate}'
    '<div class="abs kick" style="left:146px;top:852px;font-size:26px">ROLE  ·  LOCATION</div>'
    '<div class="abs title" style="left:146px;top:884px;font-size:64px;line-height:84px">Guest Name</div></body>', 1920, 1080, "png")
bug, bh = svg_inline("ICONIC_logo_horizontal_for-dark-bg", 300)
pages["corner-bug_bottom-right"] = (f'<body style="width:1920px;height:1080px;background:transparent"><div class="abs logo" style="right:64px;bottom:56px;opacity:.85">{bug}</div></body>', 1920, 1080, "png")

# ---- cards (1920x1080 JPEG)
st, sh = svg_inline("ICONIC_logo_stacked_for-dark-bg", 760)
pages["title-card"] = (f'<body style="width:1920px;height:1080px;background:transparent">{specks(9, 5, 1920, 1080)}<div class="abs logo" style="left:{(1920-760)//2}px;top:{(1080-sh)//2}px">{st}</div></body>', 1920, 1080, "png")
tg, tgh = svg_inline("ICONIC_logo_tagline_presented-by_for-dark-bg", 720)
pages["end-card"] = (f'<body style="width:1920px;height:1080px;background:transparent">{specks(9, 9, 1920, 1080)}<div class="abs logo" style="left:{(1920-720)//2}px;top:{(1080-tgh)//2}px">{tg}</div></body>', 1920, 1080, "png")
pages["chapter-card_template"] = ('<body style="width:1920px;height:1080px;background:transparent">' + specks(8, 3, 1920, 1080) +
    '<div class="abs" style="left:760px;width:400px;top:352px;height:2px;background:#D6B060"></div>'
    '<div class="abs kick" style="left:0;width:1920px;text-align:center;top:372px;font-size:32px;letter-spacing:14px">CHAPTER ONE</div>'
    '<div class="abs" style="left:210px;width:1500px;text-align:center;top:430px;font-family:PF;font-weight:700;font-size:110px;line-height:138px;color:#FAEED6">Chapter Title<br>Goes Here</div>'
    '<div class="abs" style="left:0;width:1920px;text-align:center;top:996px;font-family:MS;font-weight:600;font-size:22px;letter-spacing:12px;color:rgba(250,238,214,.7)">ICONIC: HER STORY</div></body>', 1920, 1080, "png")

# ---- thumbnails (1280x720, transparent PNG overlays). Logos are separate files in the kit: drop them on top.
pages["thumbnail-overlay_A_left-wash"] = ('<body style="width:1280px;height:720px;background:transparent"><div class="abs" style="left:0;top:0;width:1280px;height:720px;background:linear-gradient(to right,rgba(37,16,40,.96) 0%,rgba(37,16,40,.94) 22%,rgba(37,16,40,.0) 68%)"></div></body>', 1280, 720, "png")
pages["thumbnail-overlay_B_top-bottom-scrims"] = (f'<body style="width:1280px;height:720px;background:transparent"><div class="abs" style="left:0;bottom:0;width:1280px;height:300px;background:{GRAD_BOTTOM}"></div>'
    f'<div class="abs" style="left:0;top:0;width:1280px;height:200px;background:linear-gradient(to bottom,rgba(20,10,22,.84) 0%,rgba(20,10,22,.55) 55%,rgba(20,10,22,0) 100%)"></div>'
    f'<div class="abs" style="left:60px;bottom:64px;width:5px;height:96px;background:#D6B060"></div></body>', 1280, 720, "png")

# ---- YouTube channel banner (2560x1440; safe area 1546x423 centred)
bn, bnh = svg_inline("ICONIC_logo_horizontal_for-dark-bg", 1180)
pages["youtube-banner_2560x1440"] = (f'<body style="width:2560px;height:1440px;background:transparent">{specks(14, 11, 2560, 1440)}'
    f'<div class="abs logo" style="left:{(2560-1180)//2}px;top:{720-bnh-4}px">{bn}</div>'
    '<div class="abs" style="left:0;width:2560px;text-align:center;top:748px;font-family:PFI;font-size:52px;letter-spacing:3px;color:#D6B060">Bold.  Brilliant.  Beautiful.</div>'
    '<div class="abs" style="left:0;width:2560px;text-align:center;top:830px;font-family:MS;font-weight:600;font-size:30px;letter-spacing:10px;color:rgba(250,238,214,.9)">PRESENTED BY  HOPE MEDIA GROUP</div></body>', 2560, 1440, "png")

jobs = []
for name, (body, w, h, fmt) in pages.items():
    open(f"{WORK}/html/{name}.html", "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head>{body}</html>")
    ext = "png"
    jobs.append(dict(src=f"{WORK}/html/{name}.html", out=f"{WORK}/png/{name}.{ext}", w=w, h=h, type="html", format=fmt, quality=84))
json.dump(jobs, open(f"{WORK}/jobs_assets.json", "w")); print(len(jobs), "asset pages")
