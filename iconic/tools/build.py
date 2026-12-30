"""Write the four HyperFrames projects (video only) for ICONIC: Her Story from build/plan.json and build/media.json.

    python3 -I iconic/tools/build.py [act1 act2 ...]    ->  $ICONIC_WORK/build/<act>/{index.html, compositions/pic.html, compositions/fx.html, assets/}

Each act has two scenes: `pic` (the pictures: stills with a slow move over a soft backdrop, and the clips, cross-dissolving) and `fx`
(chapter cards, the title, lower thirds, kinetic words, the bites' captions, the sign-off). Sound is mixed separately (mix.py) and muxed on.
"""
import html
import json
import os
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film  # noqa: E402

BUILD = film.BUILD
MEDIA = os.path.join(BUILD, "media")
W, H = film.W, film.H
GSAP = "/home/user/open-shi/s4e4/recap/assets/gsap.min.js"
FONT_SERIF = "'Playfair Display', Georgia, serif"
FONT_SANS = "'Inter', 'Helvetica Neue', Arial, sans-serif"
ARCHIVE = {"i3796", "i3797", "i3798", "i3799", "i3808", "i3809", "i3805", "i3812", "i3806", "i3803"}   # small prints: shown whole with a paper edge


def r2(x):
    return round(float(x), 3)


def esc(t):
    return html.escape(t, quote=True)


def clip_len(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    return float(out)


# --------------------------------------------------------------------------------------------- picture layer
def kb_js(mode, kb, eid, dur, start, f):
    """GSAP for the slow move; returns JS lines. Targets are the picture element (cover) or its frame wrapper (frame)."""
    fx, fy = f
    lines = []
    if mode == "cover":
        s0, s1 = 1.0, 1.1
        if kb == "out":
            s0, s1 = 1.1, 1.0
        base = {"scale": s0}
        to = {"scale": s1, "duration": r2(dur), "ease": "none"}
        if kb == "l":
            base = {"scale": 1.1, "xPercent": 2.5}
            to = {"scale": 1.1, "xPercent": -2.5, "duration": r2(dur), "ease": "none"}
        elif kb == "r":
            base = {"scale": 1.1, "xPercent": -2.5}
            to = {"scale": 1.1, "xPercent": 2.5, "duration": r2(dur), "ease": "none"}
        elif kb == "u":
            base = {"scale": 1.1, "yPercent": 2.5}
            to = {"scale": 1.1, "yPercent": -2.5, "duration": r2(dur), "ease": "none"}
        elif kb == "d":
            base = {"scale": 1.1, "yPercent": -2.5}
            to = {"scale": 1.1, "yPercent": 2.5, "duration": r2(dur), "ease": "none"}
    else:
        s0, s1 = 1.0, 1.055
        if kb == "out":
            s0, s1 = 1.055, 1.0
        base = {"scale": s0}
        to = {"scale": s1, "duration": r2(dur), "ease": "none"}
        if kb in ("l", "r"):
            sign = 1 if kb == "l" else -1
            base = {"scale": 1.04, "xPercent": 1.2 * sign}
            to = {"scale": 1.04, "xPercent": -1.2 * sign, "duration": r2(dur), "ease": "none"}
    lines.append(f'tl.fromTo("#{eid}", {json.dumps(base)}, {json.dumps(to)}, {r2(start)});')
    return lines


def build_pic(act, cuts, media, texts=()):
    a0, a1 = act["t0"], act["t1"]
    dur = a1 - a0
    els, js = [], []
    z = 1
    n = len(cuts)
    for i, c in enumerate(cuts):
        m = c["media"]
        xf = c["xf"]
        nxt_xf = cuts[i + 1]["xf"] if i + 1 < n else 0.0
        ls = c["t0"] - a0                       # local cut time
        start = ls - xf / 2
        first_in_act = start <= 0.001 or i == 0
        if start < 0:
            start = 0.0
        end = (c["t1"] - a0) + nxt_xf / 2 + 0.05
        end = min(end, dur)
        d = end - start
        if d <= 0.05:
            continue
        eid = f"p{z:03d}"
        z += 1
        fade = 0.0 if (first_in_act and m["kind"] != "wave" and ls <= 0.001 and a0 > 0) else xf
        if m["kind"] in ("black",):
            els.append(f'<div id="{eid}" class="clip blk" data-start="{r2(start)}" data-duration="{r2(d)}" data-track-index="1" style="z-index:{z}"></div>')
            if fade > 0 and start > 0:
                js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:{r2(fade)}, ease:"power1.inOut"}}, {r2(start)});')
            continue
        if m["kind"] == "wave":
            els.append(f'<div id="{eid}" class="clip blk" data-start="{r2(start)}" data-duration="{r2(d)}" data-track-index="1" style="z-index:{z}"></div>')
            continue
        if m["kind"] in ("clip", "bite"):
            info = media[m["key"]]
            path = os.path.join(MEDIA, info["file"])
            d = min(d, clip_len(path) - 0.03)
            els.append(f'<video id="{eid}" class="clip vid" src="assets/{info["file"]}" muted playsinline data-start="{r2(start)}" data-duration="{r2(d)}" '
                       f'data-track-index="1" style="z-index:{z}"></video>')
            if fade > 0 and start > 0:
                js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:{r2(fade)}, ease:"power1.inOut"}}, {r2(start)});')
            continue
        # still
        info = media[m["key"]]
        opts = c["opts"]
        mode = opts.get("mode") or ("cover" if abs(info["w"] / info["h"] - W / H) < 0.3 else "frame")
        kb = opts.get("kb", "in")
        f = opts.get("f", (0.5, 0.42))
        if mode == "cover":
            els.append(f'<div id="{eid}" class="clip still" data-start="{r2(start)}" data-duration="{r2(d)}" data-track-index="1" style="z-index:{z}">'
                       f'<img id="{eid}i" class="cov" src="assets/{info["fg"]}" style="object-position:{f[0] * 100:.0f}% {f[1] * 100:.0f}%;transform-origin:{f[0] * 100:.0f}% {f[1] * 100:.0f}%"></div>')
            js += kb_js("cover", kb, eid + "i", d, start, f)
        else:
            aspect = info["w"] / info["h"]
            hd = max(560, min(940, info["h"] * 2.0)) if not m.get("shot") else 940
            wd = hd * aspect
            if wd > 1560:
                wd, hd = 1560, 1560 / aspect
            pos = opts.get("pos", "c")
            busy = sum(max(0.0, min(c["t1"], t["t0"] + t["dur"]) - max(c["t0"], t["t0"])) for t in texts if t["kind"] in ("name", "stamp", "line", "kw", "year", "songs"))
            if pos == "c" and busy > 1.6:
                pos = "r"
            left = {"c": (W - wd) / 2, "l": 230, "r": W - wd - 210}[pos]
            top = (H - hd) / 2
            cls = "fgw print" if m["key"] in ARCHIVE else "fgw"
            els.append(f'<div id="{eid}" class="clip still" data-start="{r2(start)}" data-duration="{r2(d)}" data-track-index="1" style="z-index:{z}">'
                       f'<img id="{eid}b" class="bgi" src="assets/{info["bg"]}">'
                       f'<div id="{eid}f" class="{cls}" style="left:{left:.0f}px;top:{top:.0f}px;width:{wd:.0f}px;height:{hd:.0f}px"><img src="assets/{info["fg"]}"></div></div>')
            js += kb_js("frame", kb, eid + "f", d, start, f)
            js.append(f'tl.fromTo("#{eid}b", {{scale:1.06}}, {{scale:1.0, duration:{r2(d)}, ease:"none"}}, {r2(start)});')
        if fade > 0 and start > 0:
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:{r2(fade)}, ease:"power1.inOut"}}, {r2(start)});')
    css = f"""
    #root {{ position:absolute; inset:0; background:{film.INK}; overflow:hidden; isolation:isolate; }}
    .blk {{ position:absolute; inset:0; background:{film.INK}; }}
    .vid {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; object-fit:cover; }}
    .still {{ position:absolute; inset:0; overflow:hidden; background:{film.INK}; }}
    .still img.cov {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; }}
    .still img.bgi {{ position:absolute; left:0; top:0; width:100%; height:100%; transform-origin:50% 50%; }}
    .fgw {{ position:absolute; transform-origin:50% 50%; box-shadow:0 34px 90px rgba(0,0,0,.55), 0 4px 18px rgba(0,0,0,.4); }}
    .fgw img {{ width:100%; height:100%; display:block; object-fit:cover; }}
    .fgw.print {{ border:14px solid #F1EADB; box-sizing:content-box; margin:-14px 0 0 -14px; }}
    """
    return css, "\n    ".join(els), "\n    ".join(js)


# --------------------------------------------------------------------------------------------- overlay layer
FX_CSS = f"""
    #root {{ position:absolute; inset:0; overflow:hidden; isolation:isolate; font-family:{FONT_SANS}; color:{film.CREAM}; }}
    .vig {{ position:absolute; inset:0; background:radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 52%, rgba(10,4,8,.42) 100%); }}
    .abs {{ position:absolute; }}
    .scrim-b {{ position:absolute; left:0; right:0; bottom:0; height:430px; background:linear-gradient(to top, rgba(14,6,12,.82), rgba(14,6,12,.5) 55%, rgba(14,6,12,0)); }}
    .scrim-t {{ position:absolute; left:0; right:0; top:0; height:380px; background:linear-gradient(to bottom, rgba(14,6,12,.78), rgba(14,6,12,.42) 55%, rgba(14,6,12,0)); }}
    .scrim-l {{ position:absolute; left:0; top:0; bottom:0; width:1100px; background:linear-gradient(to right, rgba(14,6,12,.86), rgba(14,6,12,.55) 60%, rgba(14,6,12,0)); }}
    .scrim-a {{ position:absolute; inset:0; background:rgba(14,6,12,.58); }}
    .rule {{ position:absolute; height:3px; width:96px; background:{film.GOLD}; transform-origin:0 50%; }}
    .serif {{ font-family:{FONT_SERIF}; font-weight:400; }}
    .lab {{ font-family:{FONT_SANS}; font-weight:700; text-transform:uppercase; letter-spacing:.2em; }}
    .gold {{ color:{film.GOLD}; }}
    .card {{ position:absolute; inset:0; background:{film.INK}; overflow:hidden; }}
    .card .glow {{ position:absolute; left:50%; top:50%; width:1500px; height:1500px; margin:-750px 0 0 -750px;
        background:radial-gradient(circle, rgba(176,42,122,.30), rgba(74,15,63,.16) 38%, rgba(14,6,12,0) 66%); }}
    .ctr {{ position:absolute; left:0; right:0; text-align:center; }}
"""


def block(eid, start, dur, inner, extra=""):
    return f'<div id="{eid}" class="clip abs" data-start="{r2(start)}" data-duration="{r2(dur)}" data-track-index="2" style="left:0;top:0;width:{W}px;height:{H}px;{extra}">{inner}</div>'


def words_html(text, cls="w"):
    return "".join(f'<span class="{cls}" style="display:inline-block;white-space:pre">{esc(w)} </span>' for w in text.split(" "))


def build_fx(act, plan, media, narr_env):
    a0, a1 = act["t0"], act["t1"]
    dur = a1 - a0
    els, js = [], []
    k = [0]

    def nid(p):
        k[0] += 1
        return f"{p}{k[0]:03d}"

    def span(t0, d):
        s = max(0.0, t0 - a0)
        e = min(dur, t0 + d - a0)
        return s, e - s

    els.append(f'<div class="vig" data-layout-ignore></div>')
    # ---- chapter cards
    for c in plan["cards"]:
        s, d = span(c["t0"], c["dur"])
        if d <= 0.3:
            continue
        eid = nid("card")
        title = c["title"]
        fs = 112 if len(title) <= 30 else 88
        inner = (f'<div class="card"><div class="glow"></div>'
                 f'<div class="ctr lab gold" id="{eid}n" style="top:352px;font-size:26px">Chapter {c["num"]}</div>'
                 f'<div class="rule" id="{eid}r" style="left:912px;top:408px;width:96px"></div>'
                 f'<div class="ctr serif" id="{eid}t" style="top:452px;font-size:{fs}px;line-height:1.12;padding:0 200px">{esc(title)}</div></div>')
        els.append(block(eid, s, d, inner))
        js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.out"}}, {r2(s)});')
        js.append(f'tl.fromTo("#{eid}n", {{opacity:0, y:14}}, {{opacity:1, y:0, duration:0.55, ease:"power2.out"}}, {r2(s + 0.2)});')
        js.append(f'tl.fromTo("#{eid}r", {{scaleX:0}}, {{scaleX:1, duration:0.6, ease:"power2.out"}}, {r2(s + 0.3)});')
        js.append(f'tl.fromTo("#{eid}t", {{opacity:0, y:26}}, {{opacity:1, y:0, duration:0.7, ease:"power3.out"}}, {r2(s + 0.38)});')
        js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.45, ease:"power1.in"}}, {r2(s + d - 0.45)});')
    # ---- title
    if plan["title"]:
        t = plan["title"]
        s, d = span(t["t0"], t["dur"])
        if d > 0.3:
            eid = nid("title")
            ip = media["ipink"]
            inner = (f'<div class="card"><div class="glow" style="left:70%"></div>'
                     f'<div class="abs lab" id="{eid}a" style="left:200px;top:232px;font-size:24px;color:{film.GOLD}">Hope Media Group presents</div>'
                     f'<div class="abs serif" id="{eid}i" style="left:192px;top:276px;font-size:236px;line-height:1;letter-spacing:.04em">ICONIC</div>'
                     f'<div class="abs lab" id="{eid}h" style="left:204px;top:536px;font-size:44px;letter-spacing:.5em">Her Story</div>'
                     f'<div class="rule" id="{eid}r" style="left:204px;top:624px;width:120px"></div>'
                     f'<div class="abs serif" id="{eid}c" style="left:200px;top:664px;font-size:84px">CeCe Winans</div>'
                     f'<div class="abs" id="{eid}p" style="left:1176px;top:120px;width:560px;height:840px;overflow:hidden;box-shadow:0 0 0 3px {film.GOLD}, 0 40px 100px rgba(0,0,0,.6)">'
                     f'<img src="assets/{ip["fg"]}" style="width:100%;height:100%;object-fit:cover;object-position:46% 26%;transform-origin:50% 30%" id="{eid}pi"></div></div>')
            els.append(block(eid, s, d, inner))
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.9, ease:"power1.out"}}, {r2(s)});')
            js.append(f'tl.fromTo("#{eid}a", {{opacity:0, y:12}}, {{opacity:1, y:0, duration:0.7, ease:"power2.out"}}, {r2(s + 0.5)});')
            js.append(f'tl.fromTo("#{eid}i", {{opacity:0, y:34}}, {{opacity:1, y:0, duration:1.1, ease:"power3.out"}}, {r2(s + 0.8)});')
            js.append(f'tl.fromTo("#{eid}h", {{opacity:0, x:-24}}, {{opacity:1, x:0, duration:0.9, ease:"power3.out"}}, {r2(s + 1.7)});')
            js.append(f'tl.fromTo("#{eid}r", {{scaleX:0}}, {{scaleX:1, duration:0.7, ease:"power2.out"}}, {r2(s + 2.3)});')
            js.append(f'tl.fromTo("#{eid}c", {{opacity:0, y:18}}, {{opacity:1, y:0, duration:0.9, ease:"power3.out"}}, {r2(s + 2.5)});')
            js.append(f'tl.fromTo("#{eid}p", {{opacity:0, x:40}}, {{opacity:1, x:0, duration:1.2, ease:"power3.out"}}, {r2(s + 1.2)});')
            js.append(f'tl.fromTo("#{eid}pi", {{scale:1.0}}, {{scale:1.08, duration:{r2(d)}, ease:"none"}}, {r2(s)});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.7, ease:"power1.in"}}, {r2(s + d - 0.7)});')
    # ---- text overlays
    for t in plan["texts"]:
        s, d = span(t["t0"], t["dur"])
        if d <= 0.25:
            continue
        kind = t["kind"]
        eid = nid("t")
        if kind in ("name", "stamp"):
            parts = t["text"].split("|")
            head = parts[0]
            sub = parts[1] if len(parts) > 1 else ""
            if kind == "name":
                inner = (f'<div class="scrim-b"></div><div class="rule" id="{eid}r" style="left:200px;top:846px"></div>'
                         f'<div class="abs serif" id="{eid}h" style="left:200px;top:868px;font-size:58px;letter-spacing:.03em">{esc(head)}</div>'
                         + (f'<div class="abs lab gold" id="{eid}s" style="left:204px;top:944px;font-size:21px">{esc(sub)}</div>' if sub else ""))
            else:
                inner = (f'<div class="scrim-b" style="height:330px"></div><div class="rule" id="{eid}r" style="left:200px;top:884px;width:64px"></div>'
                         f'<div class="abs lab" id="{eid}h" style="left:200px;top:908px;font-size:30px">{esc(head)}</div>'
                         + (f'<div class="abs lab gold" id="{eid}s" style="left:204px;top:958px;font-size:19px">{esc(sub)}</div>' if sub else ""))
            els.append(block(eid, s, d, inner))
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.out"}}, {r2(s)});')
            js.append(f'tl.fromTo("#{eid}r", {{scaleX:0}}, {{scaleX:1, duration:0.55, ease:"power2.out"}}, {r2(s + 0.1)});')
            js.append(f'tl.fromTo("#{eid}h", {{opacity:0, y:18}}, {{opacity:1, y:0, duration:0.6, ease:"power3.out"}}, {r2(s + 0.18)});')
            if sub:
                js.append(f'tl.fromTo("#{eid}s", {{opacity:0, y:12}}, {{opacity:1, y:0, duration:0.6, ease:"power3.out"}}, {r2(s + 0.36)});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.45, ease:"power1.in"}}, {r2(s + d - 0.45)});')
        elif kind == "namet":
            parts = t["text"].split("|")
            inner = (f'<div class="scrim-t"></div><div class="rule" id="{eid}r" style="left:200px;top:112px"></div>'
                     f'<div class="abs serif" id="{eid}h" style="left:200px;top:134px;font-size:58px;letter-spacing:.03em">{esc(parts[0])}</div>'
                     f'<div class="abs lab gold" id="{eid}s" style="left:204px;top:212px;font-size:21px">{esc(parts[1]) if len(parts) > 1 else ""}</div>')
            els.append(block(eid, s, d, inner))
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.out"}}, {r2(s)});')
            js.append(f'tl.fromTo("#{eid}r", {{scaleX:0}}, {{scaleX:1, duration:0.55, ease:"power2.out"}}, {r2(s + 0.1)});')
            js.append(f'tl.fromTo("#{eid}h", {{opacity:0, y:18}}, {{opacity:1, y:0, duration:0.6, ease:"power3.out"}}, {r2(s + 0.18)});')
            js.append(f'tl.fromTo("#{eid}s", {{opacity:0, y:12}}, {{opacity:1, y:0, duration:0.6, ease:"power3.out"}}, {r2(s + 0.36)});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.45, ease:"power1.in"}}, {r2(s + d - 0.45)});')
        elif kind == "line":
            inner = (f'<div class="scrim-b"></div><div class="rule" id="{eid}r" style="left:200px;top:812px"></div>'
                     f'<div class="abs serif" id="{eid}h" style="left:196px;top:838px;font-size:84px;letter-spacing:.01em">{esc(t["text"])}</div>')
            els.append(block(eid, s, d, inner))
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.out"}}, {r2(s)});')
            js.append(f'tl.fromTo("#{eid}r", {{scaleX:0}}, {{scaleX:1, duration:0.55, ease:"power2.out"}}, {r2(s + 0.1)});')
            js.append(f'tl.fromTo("#{eid}h", {{opacity:0, y:22}}, {{opacity:1, y:0, duration:0.7, ease:"power3.out"}}, {r2(s + 0.16)});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.45, ease:"power1.in"}}, {r2(s + d - 0.45)});')
        elif kind == "kw":
            inner = (f'<div class="scrim-l" style="opacity:.8"></div><div class="rule" id="{eid}r" style="left:200px;top:610px"></div>'
                     f'<div class="abs serif" id="{eid}h" style="left:194px;top:640px;font-size:132px;line-height:1.02">{esc(t["text"])}</div>')
            els.append(block(eid, s, d, inner))
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.3, ease:"power1.out"}}, {r2(s)});')
            js.append(f'tl.fromTo("#{eid}r", {{scaleX:0}}, {{scaleX:1, duration:0.45, ease:"power2.out"}}, {r2(s + 0.05)});')
            js.append(f'tl.fromTo("#{eid}h", {{opacity:0, y:34}}, {{opacity:1, y:0, duration:0.55, ease:"power3.out"}}, {r2(s + 0.1)});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.35, ease:"power1.in"}}, {r2(s + d - 0.35)});')
        elif kind == "big":
            lines = t["text"].split("|")
            n = len(" ".join(lines))
            fs = 104 if n < 30 else (88 if n < 52 else 74)
            body = "".join(f'<div class="serif" style="font-size:{fs}px;line-height:1.16">{words_html(l, "bw")}</div>' for l in lines)
            inner = (f'<div class="scrim-a" id="{eid}s"></div>'
                     f'<div class="abs" style="left:240px;right:240px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center" id="{eid}b">{body}</div>')
            els.append(block(eid, s, d, inner))
            total_w = len(t["text"].replace("|", " ").split())
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.5, ease:"power1.out"}}, {r2(s)});')
            js.append(f'tl.fromTo("#{eid}b .bw", {{opacity:0, y:22}}, {{opacity:1, y:0, duration:0.55, ease:"power3.out", stagger:{r2(min(0.22, max(0.07, (d * 0.45) / max(1, total_w))))}}}, {r2(s + 0.2)});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.5, ease:"power1.in"}}, {r2(s + d - 0.5)});')
        elif kind == "year":
            inner = (f'<div class="scrim-l"></div><div class="abs serif gold" id="{eid}y" style="left:186px;top:300px;font-size:{300 if len(t["text"]) <= 4 else 190}px;line-height:1;letter-spacing:.02em">{esc(t["text"])}</div>'
                     f'<div class="rule" id="{eid}r" style="left:200px;top:660px"></div>')
            els.append(block(eid, s, d, inner))
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.out"}}, {r2(s)});')
            js.append(f'tl.fromTo("#{eid}y", {{opacity:0, y:40, scale:.97}}, {{opacity:1, y:0, scale:1, duration:0.9, ease:"power3.out"}}, {r2(s + 0.1)});')
            js.append(f'tl.fromTo("#{eid}r", {{scaleX:0}}, {{scaleX:1, duration:0.6, ease:"power2.out"}}, {r2(s + 0.5)});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.5, ease:"power1.in"}}, {r2(s + d - 0.5)});')
        elif kind == "songs":
            lines = t["lines"]
            row = 92
            top = 540 - row * len(lines) / 2
            rows = "".join(f'<div class="abs serif" id="{eid}l{i}" style="left:236px;top:{top + i * row:.0f}px;font-size:66px;line-height:1.1;white-space:nowrap">{esc(l)}</div>'
                           f'<div class="abs" id="{eid}d{i}" style="left:196px;top:{top + i * row + 32:.0f}px;width:14px;height:14px;border-radius:7px;background:{film.GOLD}"></div>' for i, l in enumerate(lines))
            inner = f'<div class="scrim-l"></div>{rows}'
            els.append(block(eid, s, d, inner))
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.4, ease:"power1.out"}}, {r2(s)});')
            for i, tt in enumerate(t["times"]):
                ts = max(0.0, tt - a0)
                js.append(f'tl.fromTo("#{eid}l{i}", {{opacity:0, x:-26}}, {{opacity:1, x:0, duration:0.55, ease:"power3.out"}}, {r2(ts)});')
                js.append(f'tl.fromTo("#{eid}d{i}", {{opacity:0, scale:0}}, {{opacity:1, scale:1, duration:0.35, ease:"back.out(2)"}}, {r2(ts)});')
                if i + 1 < len(t["times"]):
                    tn = max(0.0, t["times"][i + 1] - a0)
                    js.append(f'tl.to("#{eid}l{i}", {{opacity:0.42, duration:0.4, ease:"power1.inOut"}}, {r2(tn)});')
                    js.append(f'tl.to("#{eid}d{i}", {{opacity:0.42, duration:0.4, ease:"power1.inOut"}}, {r2(tn)});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.5, ease:"power1.in"}}, {r2(s + d - 0.5)});')
        elif kind == "wordmark":
            inner = (f'<div class="card"><div class="glow"></div>'
                     f'<div class="ctr serif" id="{eid}i" style="top:290px;font-size:250px;line-height:1;letter-spacing:.08em">ICONIC</div>'
                     f'<div class="ctr lab" id="{eid}h" style="top:560px;font-size:44px;letter-spacing:.5em;padding-left:.5em">Her Story</div>'
                     f'<div class="rule" id="{eid}r" style="left:912px;top:650px"></div>'
                     f'<div class="ctr lab gold" id="{eid}c" style="top:690px;font-size:26px">CeCe Winans · Hope Media Group</div></div>')
            els.append(block(eid, s, dur - s, inner))
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.8, ease:"power1.out"}}, {r2(s)});')
            js.append(f'tl.fromTo("#{eid}i", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:1.0, ease:"power3.out"}}, {r2(s + 0.2)});')
            js.append(f'tl.fromTo("#{eid}h", {{opacity:0}}, {{opacity:1, duration:0.9, ease:"power2.out"}}, {r2(s + 0.7)});')
            js.append(f'tl.fromTo("#{eid}r", {{scaleX:0}}, {{scaleX:1, duration:0.6, ease:"power2.out"}}, {r2(s + 1.0)});')
            js.append(f'tl.fromTo("#{eid}c", {{opacity:0, y:12}}, {{opacity:1, y:0, duration:0.7, ease:"power2.out"}}, {r2(s + 1.2)});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:1.2, ease:"power1.in"}}, {r2(dur - 1.4)});')
        elif kind == "tagline":
            ws = t["words"]
            spans_ = "".join(f'<span id="{eid}w{i}" class="serif gold" style="display:inline-block;margin:0 28px;font-size:64px">{esc(w)}</span>' for i, w in enumerate(ws))
            inner = f'<div class="ctr" style="top:812px">{spans_}</div>'
            els.append(block(eid, s, dur - s, inner, "z-index:3"))
            for i, tt in enumerate(t["times"]):
                js.append(f'tl.fromTo("#{eid}w{i}", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.55, ease:"power3.out"}}, {r2(max(0.0, tt - a0))});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:1.2, ease:"power1.in"}}, {r2(dur - 1.4)});')
    # ---- bite captions
    for b in plan["bites"]:
        words = b["words"]
        groups, cur = [], []
        for w in words:
            if cur and (len(cur) >= 7 or w["start"] - cur[-1]["end"] > 0.45 or cur[-1]["text"].rstrip()[-1:] in ".?!"):
                groups.append(cur)
                cur = []
            cur.append(w)
        if cur:
            groups.append(cur)
        for gi, g in enumerate(groups):
            s0 = b["t0"] + g[0]["start"] - 0.08
            s1 = b["t0"] + g[-1]["end"] + 0.3
            if gi + 1 < len(groups):
                s1 = min(s1, b["t0"] + groups[gi + 1][0]["start"] - 0.1)
            s, d = span(s0, s1 - s0)
            if d <= 0.2:
                continue
            eid = nid("cap")
            spans_ = "".join(f'<span id="{eid}w{i}" style="display:inline-block;white-space:pre;opacity:.5">{esc(w["text"])} </span>' for i, w in enumerate(g))
            inner = (f'<div class="scrim-b" style="height:300px"></div><div class="ctr" style="top:900px;font-size:48px;font-weight:700;line-height:1.2;padding:0 260px;text-shadow:0 2px 14px rgba(0,0,0,.8)">{spans_}</div>')
            els.append(block(eid, s, d, inner))
            js.append(f'tl.fromTo("#{eid}", {{opacity:0}}, {{opacity:1, duration:0.18, ease:"power1.out"}}, {r2(s)});')
            for i, w in enumerate(g):
                ts = max(0.0, b["t0"] + w["start"] - a0)
                js.append(f'tl.to("#{eid}w{i}", {{opacity:1, duration:0.12, ease:"none"}}, {r2(ts)});')
            js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.2, ease:"power1.in"}}, {r2(s + d - 0.2)});')
    # ---- opening waveform (act 1 only)
    if a0 == 0.0 and narr_env is not None:
        bars, t_a, t_b = narr_env
        n = len(bars)
        bw, gap = 9, 6
        wtot = n * (bw + gap)
        x0 = (W - wtot) / 2
        rects = "".join(f'<rect x="{x0 + i * (bw + gap):.0f}" y="{540 - max(4, v) / 2:.0f}" width="{bw}" height="{max(4, v):.0f}" rx="4" fill="{film.GOLD}"/>' for i, v in enumerate(bars))
        eid = nid("wave")
        inner = (f'<svg id="{eid}s" width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="position:absolute;left:0;top:0">{rects}</svg>'
                 f'<div class="ctr lab" id="{eid}c" style="top:880px;font-size:22px;color:{film.CREAM};opacity:.8">A Hope Media Group production</div>')
        els.append(block(eid, 0.0, t_b + 0.4, inner))
        js.append(f'tl.fromTo("#{eid}s", {{clipPath:"inset(0 100% 0 0)"}}, {{clipPath:"inset(0 0% 0 0)", duration:{r2(t_b - t_a)}, ease:"none"}}, {r2(t_a)});')
        js.append(f'tl.fromTo("#{eid}c", {{opacity:0}}, {{opacity:.8, duration:1.2, ease:"power1.out"}}, 2.0);')
        js.append(f'tl.to("#{eid}", {{opacity:0, duration:0.5, ease:"power1.in"}}, {r2(t_b - 0.1)});')
    return FX_CSS, "\n    ".join(els), "\n    ".join(js)


def narr_envelope(t_a=1.15, t_b=6.05, n=88):
    import wave
    w = wave.open(os.path.join(film.OUT, "narration.wav"))
    sr, ch = w.getframerate(), w.getnchannels()
    a, b = int(t_a * sr), int(t_b * sr)
    w.setpos(a)
    x = np.frombuffer(w.readframes(b - a), np.int16).astype(np.float32)
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    seg = len(x) // n
    rms = np.array([np.sqrt((x[i * seg:(i + 1) * seg] ** 2).mean()) for i in range(n)])
    rms = rms / (rms.max() + 1e-9)
    bars = (rms ** 0.6) * 520 + 6
    return list(bars), t_a, t_b


# --------------------------------------------------------------------------------------------- project writer
def write_act(act, plan, media):
    a0, a1 = act["t0"], act["t1"]
    dur = r2(a1 - a0)
    pd = os.path.join(BUILD, act["id"])
    os.makedirs(os.path.join(pd, "compositions"), exist_ok=True)
    os.makedirs(os.path.join(pd, "assets"), exist_ok=True)
    shutil.copy(GSAP, os.path.join(pd, "assets", "gsap.min.js"))
    for fn in ("package.json", "hyperframes.json"):
        shutil.copy(os.path.join("/home/user/open-shi/s4e4/recap", fn), os.path.join(pd, fn))
    json.dump({"id": act["id"], "name": f"ICONIC Her Story {act['id']}"}, open(os.path.join(pd, "meta.json"), "w"))
    # cuts overlapping the act
    cuts = [c for c in plan["cuts"] if c["t1"] > a0 + 0.001 and c["t0"] < a1 - 0.001]
    used = set()
    for c in cuts:
        m = c["media"]
        if m["kind"] in ("still", "clip", "bite"):
            used.add(m["key"])
    for k in sorted(used):
        info = media[k]
        for fn in (info.get("fg"), info.get("bg"), info.get("file")):
            if fn:
                dst = os.path.join(pd, "assets", fn)
                if not os.path.exists(dst):
                    os.link(os.path.join(MEDIA, fn), dst)
    if any(c["t0"] <= a0 for c in cuts if False):
        pass
    ipink = media["ipink"]
    for fn in (ipink["fg"],):
        dst = os.path.join(pd, "assets", fn)
        if not os.path.exists(dst):
            os.link(os.path.join(MEDIA, fn), dst)
    pcss, pels, pjs = build_pic(act, cuts, media, plan["texts"])
    env = narr_envelope() if a0 == 0.0 else None
    fcss, fels, fjs = build_fx(act, plan, media, env)
    scene = lambda sid, css, els, js: f"""<template>
  <style>{css}</style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
    {els}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""
    open(os.path.join(pd, "compositions", "pic.html"), "w").write(scene("pic", pcss, pels, pjs))
    open(os.path.join(pd, "compositions", "fx.html"), "w").write(scene("fx", fcss, fels, fjs))
    index = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width={W}, height={H}">
<script src="assets/gsap.min.js"></script>
<style>*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{film.INK}}}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{W}" data-height="{H}">
  <div id="pic" data-composition-id="pic" data-composition-src="compositions/pic.html" data-start="0" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="position:absolute;inset:0;z-index:1"></div>
  <div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" data-duration="{dur}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="position:absolute;inset:0;z-index:2"></div>
</div>
<script>window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
</body></html>
"""
    open(os.path.join(pd, "index.html"), "w").write(index)
    print(f"{act['id']}: {dur}s, {len(cuts)} cuts, {len(used)} media")


def main():
    plan = json.load(open(os.path.join(BUILD, "plan.json")))
    media = json.load(open(os.path.join(BUILD, "media.json")))
    want = set(sys.argv[1:])
    for act in plan["acts"]:
        if not want or act["id"] in want:
            write_act(act, plan, media)


if __name__ == "__main__":
    main()
