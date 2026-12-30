"""Cover images for the six S4E4 Shorts (1080x1920): a Higgsfield portrait of the guest/host plus HOPE-branded type and Apple emoji.

    python3 -I shorts/thumbs/make_thumbs.py [ids...]   ->  shorts/thumbs/out/short<N>-cover.png / .jpg

The portraits are Higgsfield (nano_banana_pro, 4K, 9:16) renders made from face references cut from the episode video; the prompts
and job ids are in shorts/thumbs/portraits.json (the images themselves are not in git). Type is added here, in HTML (Montserrat 900,
Playfair Display for the one accent word), so it is always sharp and easy to change.

Thumbnail design rules used: one idea per cover; <= 5 words of big type; the face large, looking at the camera; one saturated
brand colour per cover so the six look like a set but never like each other; type never over the eyes; Apple emoji as the
"punctuation" (they are the one thing that reads at 180 px); everything important inside the centre 1080x1440 so Instagram's 4:5
grid crop and YouTube's 9:16 shelf both work.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
RAW = os.environ.get("PORTRAITS", "/tmp/claude-0/-home-user-open-shi/b0bdb4ef-9efa-502f-b9ca-635239799857/scratchpad/s4e4/thumbs/raw")
FONTS = os.environ.get("FONTS", "/tmp/claude-0/-home-user-open-shi/b0bdb4ef-9efa-502f-b9ca-635239799857/scratchpad/thumb/fonts/node_modules/@fontsource")
EMOJI = os.path.join(ROOT, "shorts", "emoji")
LOGO = os.path.join(ROOT, "project_template", "logo.png")
OUT = os.path.join(HERE, "out")

PLUM, DEEP, CREAM, MAGENTA, ROSE, ORANGE, PEACH = "#5B134E", "#2E0A29", "#F6F3E9", "#B9378D", "#DE6384", "#E67133", "#FFAE82"


def emo(name, x, y, s, rot=0, extra=""):
    return (f'<img class="emo" src="file://{EMOJI}/{name}.png" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;transform:rotate({rot}deg);{extra}" />')


def inline_emo(name):
    return f'<img src="file://{EMOJI}/{name}.png" style="height:.95em;width:auto;vertical-align:-.12em;margin-left:.12em" />'


def T(text, top, size, mx=1000, color="#fff", extra=""):
    """Big centred type; shrinks until it is <= mx px wide."""
    return f'<div class="t fit" data-max="{mx}" style="top:{top}px;font-size:{size}px;color:{color};{extra}">{text}</div>'


def L(text, top, size, bg, color, rot=-3, cx=540, mx=960, extra=""):
    """A label (rounded box) centred on cx, rotated, shrinking to <= mx px wide."""
    return (f'<div class="lab fit" data-max="{mx}" style="left:{cx}px;top:{top}px;font-size:{size}px;background:{bg};color:{color};'
            f'transform:translateX(-50%) rotate({rot}deg);{extra}">{text}</div>')


def base(img, bgy, accent, top_grad=0.78, bottom_grad=0.55, tint=None, body=""):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:M;font-weight:900;src:url(file://{FONTS}/montserrat/files/montserrat-latin-900-normal.woff2)}}
@font-face{{font-family:M;font-weight:800;src:url(file://{FONTS}/montserrat/files/montserrat-latin-800-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;background:{DEEP};font-family:M}}
.bg0{{position:absolute;inset:-80px;background:url(file://{img}) 50% 0/cover;filter:blur(36px) saturate(1.1)}}
.bg{{position:absolute;left:0;top:{bgy}px;width:1080px;height:1920px;background:url(file://{img}) 50% 50%/cover}}
.tg{{position:absolute;left:0;right:0;top:0;height:900px;background:linear-gradient(180deg,rgba(30,4,28,{top_grad}) 0%,rgba(30,4,28,{top_grad * 0.55:.2f}) 45%,rgba(30,4,28,0) 100%)}}
.bgr{{position:absolute;left:0;right:0;bottom:0;height:560px;background:linear-gradient(0deg,rgba(30,4,28,{bottom_grad}) 0%,rgba(30,4,28,0) 100%)}}
.tint{{position:absolute;inset:0;background:{tint or 'transparent'};mix-blend-mode:soft-light}}
.t{{position:absolute;left:50%;transform:translateX(-50%);white-space:nowrap;text-align:center;font-weight:900;text-transform:uppercase;color:#fff;line-height:.98;letter-spacing:-.01em;text-shadow:0 8px 30px rgba(20,0,18,.55)}}
.lab{{position:absolute;white-space:nowrap;font-weight:900;text-transform:uppercase;line-height:1;border-radius:26px;box-shadow:0 14px 34px rgba(0,0,0,.35);padding:10px 34px 18px}}
.emo{{position:absolute;filter:drop-shadow(0 12px 22px rgba(20,0,18,.5))}}
.pill{{position:absolute;left:44px;top:70px;width:262px;height:74px;border-radius:20px;background:{CREAM};display:flex;align-items:center;justify-content:center;box-shadow:0 10px 26px rgba(0,0,0,.3)}}
.pill img{{width:232px}}
.ep{{position:absolute;right:44px;top:70px;height:74px;padding:0 24px;border-radius:20px;background:rgba(91,19,78,.92);display:flex;align-items:center;font-weight:800;font-size:28px;letter-spacing:.06em;color:{CREAM};text-transform:uppercase}}
.ep b{{color:{PEACH};margin-left:10px;font-weight:800}}
</style></head><body>
<div class="bg0"></div><div class="bg"></div><div class="tint"></div><div class="tg"></div><div class="bgr"></div>
{body}
<div class="pill"><img src="file://{LOGO}"></div><div class="ep">S4 &middot; E4<b>Restoring Your Energy</b></div>
<script>document.fonts.ready.then(function(){{document.querySelectorAll('.fit').forEach(function(el){{var s=parseFloat(getComputedStyle(el).fontSize),mx=+el.dataset.max;while(el.offsetWidth>mx&&s>36){{s-=3;el.style.fontSize=s+'px'}}}});document.body.setAttribute('data-ready','1')}})</script>
</body></html>"""


def t1(img):   # 1-4 AM: doom-scrolling in bed at night
    body = (T("Why you wake up", 190, 100) +
            T("at 3 am", 296, 330, color=PEACH, extra="text-shadow:0 0 46px rgba(255,174,130,.75),0 10px 30px rgba(20,0,18,.6);letter-spacing:-.03em") +
            L("every single night?", 690, 82, CREAM, PLUM, rot=-3, cx=520) +
            emo("sleeping", 850, 800, 170, 14) + emo("zzz", 60, 590, 130, -14))
    return base(img, 0, PEACH, body=body, tint="rgba(60,50,160,.30)", top_grad=0.55)


def t2(img):   # labs look fine
    body = (T("Your labs are", 190, 92) +
            L("normal", 290, 230, CREAM, PLUM, rot=-3, extra="padding:6px 44px 24px") +
            '<div style="position:absolute;left:150px;top:432px;width:780px;height:22px;background:#E5252A;border-radius:11px;transform:rotate(-3deg);box-shadow:0 6px 18px rgba(0,0,0,.4)"></div>' +
            T("but you feel off?", 520, 78, color=PEACH) +
            emo("test_tube", 34, 700, 150, -16) + emo("thinking_face", 880, 700, 150, 12))
    return base(img, 0, ROSE, body=body)


def t3(img):   # 3 pm crash
    body = (T("3 pm", 140, 380, mx=960, extra=f"letter-spacing:-.04em;line-height:.9;text-shadow:0 12px 0 {PLUM},0 20px 40px rgba(20,0,18,.5)") +
            L("crash?", 470, 190, PLUM, "#fff", rot=-2.5) +
            emo("coffee", 44, 960, 160, -12) + emo("doughnut", 880, 960, 160, 14))
    return base(img, 110, ORANGE, top_grad=0.5, bottom_grad=0.5, body=body)


def t4(img):   # water before coffee
    body = (T("water", 140, 300, mx=980, extra="letter-spacing:-.035em;text-shadow:0 0 50px rgba(89,191,216,.75),0 12px 0 rgba(20,60,90,.55),0 22px 40px rgba(0,30,50,.45)") +
            L("before coffee", 470, 104, CREAM, PLUM, rot=-2) +
            emo("droplet", 840, 640, 170, 10) + emo("x", 40, 1190, 180, -10) + emo("white_check_mark", 850, 1130, 160, 10))
    return base(img, 60, PEACH, top_grad=0.42, bottom_grad=0.4, body=body, tint="rgba(0,70,110,.25)")


def t5(img):   # how are you? maintaining
    tail1 = f'<div style="position:absolute;left:190px;top:318px;width:0;height:0;border-left:34px solid transparent;border-right:34px solid transparent;border-top:70px solid {CREAM};transform:rotate(14deg);filter:drop-shadow(0 10px 14px rgba(0,0,0,.3))"></div>'
    tail2 = f'<div style="position:absolute;left:800px;top:520px;width:0;height:0;border-left:34px solid transparent;border-right:34px solid transparent;border-top:70px solid {PLUM};transform:rotate(-12deg);filter:drop-shadow(0 10px 14px rgba(0,0,0,.3))"></div>'
    body = (tail1 + tail2 + L("\u201chow are you?\u201d" + inline_emo("wave"), 200, 100, CREAM, PLUM, rot=-3, cx=500, extra="border-radius:48px 48px 48px 8px") +
            L("\u201cmaintaining.\u201d" + inline_emo("sweat_smile"), 410, 112, PLUM, "#fff", rot=2.5, cx=560, extra=f"border:6px solid {PEACH};border-radius:48px 48px 8px 48px"))
    return base(img, 70, ROSE, top_grad=0.35, bottom_grad=0.45, body=body)


def t6(img):   # pushing through is not leadership
    body = (T("Pushing through", 168, 120) +
            L("is not", 290, 150, "#E5252A", "#fff", rot=-2, extra="padding:6px 36px 20px") +
            T("leadership", 470, 200, color=PEACH, extra=f"letter-spacing:-.03em;text-shadow:0 10px 0 {PLUM},0 22px 40px rgba(20,0,18,.55)") +
            emo("warning", 850, 300, 150, 12) + emo("fire", 36, 1000, 170, -12))
    return base(img, 290, ORANGE, top_grad=0.62, bottom_grad=0.5, body=body)


MAKERS = {1: t1, 2: t2, 3: t3, 4: t4, 5: t5, 6: t6}
SRC = {1: "c1b.png", 2: "c2.png", 3: "c3.png", 4: "c4.png", 5: "c5.png", 6: "c6b.png"}
SLUG = {1: "wake-up-1-to-4-am", 2: "labs-look-fine", 3: "3pm-crash", 4: "water-before-coffee", 5: "how-are-you-maintaining", 6: "pushing-through-is-not-leadership"}


def render(ids):
    os.makedirs(OUT, exist_ok=True)
    js = ["const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"]
    for i in ids:
        src = os.path.join(RAW, SRC[i])
        if not os.path.exists(src):
            src = os.path.join(RAW, f"c{i}.png")
        html = MAKERS[i](src)
        hp = os.path.join(OUT, f"short{i}.html")
        open(hp, "w").write(html)
        js.append(f"{{const p=await b.newPage({{viewport:{{width:1080,height:1920}},deviceScaleFactor:1}});await p.goto('file://{hp}');await p.waitForSelector('body[data-ready]');await p.waitForTimeout(500);"
                  f"await p.screenshot({{path:'{OUT}/short{i}-cover.png'}});await p.close();}}")
    js.append("await b.close()})()")
    sp = os.path.join(OUT, "_shot.js")
    open(sp, "w").write("\n".join(js))
    subprocess.run(["node", sp], check=True, cwd=OUT)
    from PIL import Image
    for i in ids:
        im = Image.open(os.path.join(OUT, f"short{i}-cover.png")).convert("RGB")
        im.save(os.path.join(OUT, f"short{i}-{SLUG[i]}-cover.jpg"), quality=92)


if __name__ == "__main__":
    ids = [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4, 5, 6]
    render(ids)
    print("covers:", ids)
