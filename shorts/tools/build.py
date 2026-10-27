#!/usr/bin/env python3
"""Generate the four HOPE Chat Live vertical shorts as HyperFrames projects.

    python3 shorts/tools/build.py

Reads shorts/transcripts/clipN.json (word timings from tools/transcribe.py) and
writes shorts/shortN/{index.html, compositions/*.html}. Media in shortN/assets
comes from tools/prepare_media.sh.
"""
import html
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
SHORTS = os.path.dirname(HERE)

W, H = 1080, 1920
FPS = 30
PANEL_X, PANEL_W, PANEL_H = 10, 1060, 598
TOP_Y, BOT_Y = 372, 990
SEAM = 980
SPLIT_SCALE = PANEL_W / 900  # a StreamYard panel is 900x508 in the 1080p source
LEFT_SRC, RIGHT_SRC = (40, 286), (980, 286)
END_CARD = 3.3

MAGENTA = "#D80068"
PINK = "#FF4FA3"
BLUSH = "#FFD9EA"
GOLD = "#F6CB7B"
INK = "#120A0F"

FONT_HEAD = """<link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800;900&family=Playfair+Display:ital,wght@1,600;1,700;1,800&display=swap" rel="stylesheet" />"""
GSAP = '<script src="assets/gsap.min.js"></script>'


# --------------------------------------------------------------------------- words

def load_words(n, fixes):
    words = json.load(open(os.path.join(SHORTS, "transcripts", f"clip{n}.json")))
    for idx, text in fixes.items():
        words[idx]["text"] = text
    return words


def find(words, phrase, near):
    """Index range of `phrase` (space separated, punctuation-insensitive) closest to time `near`."""
    norm = lambda s: "".join(c for c in s.lower() if c.isalnum())
    target = [norm(p) for p in phrase.split()]
    best = None
    for i in range(len(words) - len(target) + 1):
        if all(norm(words[i + k]["text"]) == target[k] for k in range(len(target))):
            d = abs(words[i]["start"] - near)
            if best is None or d < best[0]:
                best = (d, i)
    assert best is not None, phrase
    return best[1], best[1] + len(target) - 1


def t_of(words, phrase, near):
    return words[find(words, phrase, near)[0]]["start"]


def build_groups(words, heroes, max_words=3, max_chars=20):
    hero_at = {s: e for s, e in heroes}
    hero_idx = {i for s, e in heroes for i in range(s, e + 1)}
    groups, cur = [], []

    def flush(hero=False):
        if cur:
            groups.append({"s": cur[0], "e": cur[-1], "hero": hero})
            cur.clear()

    i = 0
    while i < len(words):
        if i in hero_at:
            flush()
            cur.extend(range(i, hero_at[i] + 1))
            flush(hero=True)
            i = hero_at[i] + 1
            continue
        w = words[i]
        if cur:
            prev = words[cur[-1]]
            chars = sum(len(words[j]["text"]) + 1 for j in cur) + len(w["text"])
            if (len(cur) >= max_words or chars > max_chars or prev["text"][-1] in ".?!,:;"
                    or w["start"] - prev["end"] > 0.3 or i in hero_idx):
                flush()
        cur.append(i)
        i += 1
    flush()
    for gi, g in enumerate(groups):
        first, last = words[g["s"]], words[g["e"]]
        nxt = words[groups[gi + 1]["s"]]["start"] if gi + 1 < len(groups) else last["end"] + 1.0
        g["start"] = round(max(0.15, first["start"] - 0.06), 3)
        end = min(nxt - 0.04, last["end"] + (0.9 if g["hero"] else 0.6))
        if end - g["start"] < 0.45:
            end = min(nxt - 0.04, g["start"] + 0.45)
        g["end"] = round(end, 3)
    return groups


# --------------------------------------------------------------------------- shared css

PANEL_CSS = f"""
      .panel {{
        position: absolute;
        left: {PANEL_X}px;
        width: {PANEL_W}px;
        height: {PANEL_H}px;
        border-radius: 30px;
        overflow: hidden;
        background: #050304;
        box-shadow: 0 24px 60px rgba(216, 0, 104, 0.22), 0 0 0 2px rgba(255, 255, 255, 0.10);
      }}
      .cam {{
        position: absolute;
        inset: 0;
      }}
      .cam video {{
        position: absolute;
      }}"""


def video_box(src_xy, scale):
    x, y = src_xy
    return (f"left: {-x * scale:.1f}px; top: {-y * scale:.1f}px; "
            f"width: {1920 * scale:.1f}px; height: {1080 * scale:.1f}px")


# --------------------------------------------------------------------------- index.html

def write_index(cfg, out):
    dur, total = cfg["dur"], cfg["dur"] + END_CARD
    videos_top, videos_bot = [], []
    track = 1
    for v in cfg["top_videos"]:
        audio = 'data-has-audio="true"' if v.get("audio", True) else "muted"
        videos_top.append(
            f'<video id="{v["id"]}" class="clip" src="assets/clip.mp4" playsinline {audio} '
            f'data-start="{v["start"]}" data-duration="{v["end"] - v["start"]:.3f}" '
            f'data-media-start="{v["start"]}" data-track-index="{track}" '
            f'data-layout-allow-overflow style="{video_box(v["src"], v["scale"])}"></video>')
        track += 1
    for v in cfg["bot_videos"]:
        videos_bot.append(
            f'<video id="{v["id"]}" class="clip" src="assets/clip-silent.mp4" playsinline muted '
            f'data-start="{v["start"]}" data-duration="{v["end"] - v["start"]:.3f}" '
            f'data-media-start="{v["start"]}" data-track-index="{track}" '
            f'data-layout-allow-overflow style="{video_box(v["src"], v["scale"])}"></video>')
        track += 1

    punches = []
    for panel, t_in, t_out, scale in cfg["punches"]:
        cam = f"#cam-{panel}"
        punches.append(f'tl.set("{cam}", {{ scale: {scale} }}, {t_in:.3f});')
        punches.append(f'tl.to("{cam}", {{ scale: 1, duration: 0.45, ease: "power2.inOut" }}, {t_out:.3f});')

    def host(cid, start, duration, z, kind="graphics", extra=""):
        return (f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" '
                f'data-start="{start}" data-duration="{duration:.3f}" data-track-index="{z + 10}" '
                f'data-track-kind="{kind}" data-width="{W}" data-height="{H}" '
                f'style="z-index: {z}"{extra}></div>')

    page = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    {GSAP}
    <style>
      * {{
        margin: 0;
        padding: 0;
        box-sizing: border-box;
      }}
      html,
      body {{
        margin: 0;
        width: {W}px;
        height: {H}px;
        overflow: hidden;
        background: {INK};
      }}{PANEL_CSS}
      #panel-top {{
        top: {TOP_Y}px;
        z-index: 2;
      }}
      #panel-bot {{
        top: {BOT_Y}px;
        z-index: 2;
      }}
      #cam-top {{
        transform-origin: {cfg["focus_top"]};
      }}
      #cam-bot {{
        transform-origin: {cfg["focus_bot"]};
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{total:.3f}"
      data-width="{W}"
      data-height="{H}"
    >
      {host("backdrop", 0, total, 0, extra=' data-no-timeline')}

      <div id="panel-top" class="panel">
        <div id="cam-top" class="cam">
          {chr(10).join("          " + v for v in videos_top).strip()}
        </div>
      </div>
      <div id="panel-bot" class="panel">
        <div id="cam-bot" class="cam">
          {chr(10).join("          " + v for v in videos_bot).strip()}
        </div>
      </div>

      {host("hook", 0, dur, 5)}
      {host("beats", 0, dur, 6)}
      {host("captions", 0, dur, 7, kind="captions")}
      {host("endcard", f"{dur - 0.15:.3f}", END_CARD + 0.15, 9)}
    </div>

    <script>
      const tl = gsap.timeline({{ paused: true }});
      // punch-ins on emphasis: hard cut in, ease back out
      tl.set(["#cam-top", "#cam-bot"], {{ scale: 1 }}, 0);
      {chr(10).join("      " + p for p in punches).strip()}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    open(os.path.join(out, "index.html"), "w").write(page)


# --------------------------------------------------------------------------- backdrop

def write_backdrop(cfg, out):
    page = f"""<template>
  <style>
    #root {{
      position: absolute;
      inset: 0;
      overflow: hidden;
      background: {INK};
    }}
    #bd-glow {{
      position: absolute;
      inset: 0;
      background:
        radial-gradient(900px 620px at 8% 4%, rgba(216, 0, 104, 0.42), transparent 70%),
        radial-gradient(800px 700px at 100% 58%, rgba(216, 0, 104, 0.20), transparent 70%),
        radial-gradient(700px 520px at 20% 100%, rgba(246, 203, 123, 0.10), transparent 70%),
        linear-gradient(180deg, #1a0a13 0%, {INK} 45%, #0c0609 100%);
    }}
    #bd-tagline {{
      position: absolute;
      left: 0;
      width: {W}px;
      top: 1640px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 30px;
      letter-spacing: 0.32em;
      color: rgba(255, 79, 163, 0.75);
    }}
    #bd-series {{
      position: absolute;
      left: 0;
      width: {W}px;
      top: 1696px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 600;
      font-size: 28px;
      letter-spacing: 0.16em;
      color: rgba(255, 255, 255, 0.5);
    }}
  </style>
  <div id="root" data-composition-id="backdrop" data-width="{W}" data-height="{H}" data-no-timeline>
    <div id="bd-glow" data-layout-ignore></div>
    <div id="bd-tagline" data-layout-allow-caption-zone>BOLD · BRILLIANT · BEAUTIFUL</div>
    <div id="bd-series" data-layout-allow-caption-zone>HOPE CHAT LIVE · THE ART OF LIVING WELL</div>
  </div>
</template>
"""
    open(os.path.join(out, "compositions", "backdrop.html"), "w").write(page)


# --------------------------------------------------------------------------- hook

def write_hook(cfg, out):
    dur = cfg["dur"]
    l1, l2 = cfg["hook"]
    variables = json.dumps([
        {"id": "hookLine1", "type": "string", "label": "Hook line 1", "default": l1},
        {"id": "hookLine2", "type": "string", "label": "Hook line 2", "default": l2},
    ])
    page = f"""<template>
  <style>
    #root {{
      position: absolute;
      inset: 0;
    }}
    #hk-block {{
      position: absolute;
      left: 40px;
      width: 1000px;
      top: 176px;
      height: 184px;
    }}
    #hk-inner {{
      position: absolute;
      inset: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
    }}
    #hk-l1 {{
      font-family: "Montserrat", sans-serif;
      font-weight: 900;
      font-size: {cfg.get("hook_size", 54)}px;
      line-height: 1.05;
      text-transform: uppercase;
      letter-spacing: 0.01em;
      color: #ffffff;
    }}
    #hk-l2 {{
      margin-top: 4px;
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      font-size: 74px;
      line-height: 1.08;
      color: {PINK};
    }}
    #hk-swash {{
      position: absolute;
      left: 250px;
      top: 168px;
      width: 500px;
      height: 26px;
      overflow: visible;
    }}
    #hk-bug {{
      position: absolute;
      left: 806px;
      top: {TOP_Y + 18}px;
      width: 246px;
      height: 69px;
    }}
    #hk-bug-img {{
      width: 246px;
      height: auto;
      display: block;
      filter: drop-shadow(0 4px 10px rgba(0, 0, 0, 0.25));
    }}
  </style>
  <div id="root" data-composition-id="hook" data-width="{W}" data-height="{H}"
    data-composition-variables='{variables}'>
    <div id="hk-block" class="clip" data-start="0" data-duration="{dur:.3f}">
      <div id="hk-inner">
        <div id="hk-l1" data-var-text="hookLine1">{html.escape(l1)}</div>
        <div id="hk-l2" data-var-text="hookLine2">{html.escape(l2)}</div>
      </div>
      <svg id="hk-swash" viewBox="0 0 500 26" data-layout-ignore>
        <path id="hk-swash-path" d="M6 18 C 120 4, 300 4, 494 14" fill="none" stroke="{GOLD}"
          stroke-width="6" stroke-linecap="round" />
      </svg>
    </div>
    <div id="hk-bug" class="clip" data-start="0" data-duration="{dur:.3f}">
      <img id="hk-bug-img" src="assets/logo.png" alt="HOPE Chat Live" />
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    // frame 0 is the thumbnail: the hook and the logo are already on screen; the swash draws in
    tl.fromTo("#hk-swash-path", {{ strokeDasharray: 520, strokeDashoffset: 520 }},
      {{ strokeDashoffset: 0, duration: 0.6, ease: "power2.inOut" }}, 0.3);
    window.__timelines["hook"] = tl;
  </script>
</template>
"""
    open(os.path.join(out, "compositions", "hook.html"), "w").write(page)


# --------------------------------------------------------------------------- captions

def write_captions(cfg, out):
    words, groups = cfg["words"], cfg["groups"]
    transcript = json.dumps([{"text": w["text"], "start": w["start"], "end": w["end"]} for w in words])
    groups_js = json.dumps([{k: g[k] for k in ("s", "e", "start", "end", "hero")} for g in groups])
    page = f"""<template>
  <style>
    #root {{
      position: absolute;
      inset: 0;
    }}
    #cap-layer {{
      position: absolute;
      inset: 0;
    }}
    .caption-group {{
      position: absolute;
      left: 0;
      width: {W}px;
      top: {SEAM - 80}px;
      height: 160px;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: visible;
      opacity: 0;
      visibility: hidden;
    }}
    .caption-line {{
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      align-items: center;
      max-width: 1000px;
      padding: 10px 16px 12px;
      border-radius: 26px;
      background: rgba(16, 6, 11, 0.62);
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }}
    .caption-word {{
      display: inline-block;
      margin: 0 3px;
      padding: 2px 12px 6px;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      line-height: 1.12;
      color: #ffffff;
    }}
    .cw-bg {{
      position: absolute;
      inset: 0;
      border-radius: 14px;
      background: {MAGENTA};
      box-shadow: 0 6px 18px rgba(216, 0, 104, 0.45);
    }}
    .cw-t {{
      position: relative;
    }}
    .caption-word.has-bg {{
      position: relative;
    }}
    .hero .caption-line {{
      background: {MAGENTA};
      box-shadow: 0 16px 40px rgba(216, 0, 104, 0.5), 0 0 0 4px rgba(255, 255, 255, 0.9);
      padding: 14px 26px 18px;
    }}
    .hero .caption-word {{
      font-weight: 900;
      margin: 0 6px;
    }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
    <div id="cap-layer"></div>
  </div>
  <script>
    (function () {{
      var TRANSCRIPT = {transcript};
      var GROUPS = {groups_js};

      var fitCanvas = document.createElement("canvas").getContext("2d");
      function fit(text, weight, base, maxWidth) {{
        if (window.__hyperframes && window.__hyperframes.fitTextFontSize) {{
          return window.__hyperframes.fitTextFontSize(text, {{
            fontFamily: "Montserrat", fontWeight: weight, maxWidth: maxWidth,
            baseFontSize: base, minFontSize: 46, step: 2 }}).fontSize;
        }}
        for (var size = base; size > 46; size -= 2) {{
          fitCanvas.font = weight + " " + size + "px Montserrat";
          if (fitCanvas.measureText(text).width <= maxWidth) return size;
        }}
        return 46;
      }}

      var layer = document.getElementById("cap-layer");
      var tl = gsap.timeline({{ paused: true }});

      GROUPS.forEach(function (g, gi) {{
        var groupEl = document.createElement("div");
        groupEl.className = "caption-group" + (g.hero ? " hero" : "");
        groupEl.id = "cg-" + gi;
        var line = document.createElement("div");
        line.className = "caption-line";
        line.id = "cg-line-" + gi;
        groupEl.appendChild(line);

        var ws = TRANSCRIPT.slice(g.s, g.e + 1);
        var text = ws.map(function (w) {{ return w.text; }}).join(" ");
        var size = g.hero ? fit(text, 900, 82, 860) : fit(text, 800, 66, 880);

        ws.forEach(function (w, k) {{
          var wi = g.s + k;
          var word = document.createElement("span");
          word.className = "caption-word" + (g.hero ? "" : " has-bg");
          word.id = "cw-" + wi;
          word.style.fontSize = size + "px";
          if (!g.hero) {{
            var bg = document.createElement("span");
            bg.className = "cw-bg";
            bg.id = "cw-bg-" + wi;
            word.appendChild(bg);
          }}
          var t = document.createElement("span");
          t.className = "cw-t";
          t.id = "cw-t-" + wi;
          t.textContent = w.text;
          word.appendChild(t);
          line.appendChild(word);
        }});
        layer.appendChild(groupEl);

        tl.set(groupEl, {{ visibility: "visible" }}, g.start);
        if (g.hero) {{
          tl.fromTo(groupEl, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1, ease: "power2.out" }}, g.start);
          tl.fromTo(line, {{ scale: 0.55, rotation: -7 }},
            {{ scale: 1, rotation: -2, duration: 0.5, ease: "back.out(1.7)" }}, g.start);
        }} else {{
          tl.fromTo(groupEl, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12, ease: "power2.out" }}, g.start);
          tl.fromTo(line, {{ y: 14, scale: 0.97 }},
            {{ y: 0, scale: 1, duration: 0.22, ease: "power3.out" }}, g.start);
        }}

        ws.forEach(function (w, k) {{
          var wi = g.s + k;
          var next = k + 1 < ws.length ? ws[k + 1].start : g.end - 0.12;
          if (g.hero) {{
            tl.fromTo("#cw-t-" + wi, {{ color: "{BLUSH}" }},
              {{ color: "#ffffff", duration: 0.08, ease: "none" }}, w.start);
            tl.fromTo("#cw-" + wi, {{ scale: 1 }},
              {{ scale: 1.1, duration: 0.09, ease: "power2.out", yoyo: true, repeat: 1 }}, w.start);
          }} else {{
            tl.fromTo("#cw-bg-" + wi, {{ opacity: 0, scaleX: 0.4 }},
              {{ opacity: 1, scaleX: 1, duration: 0.12, ease: "power2.out" }}, w.start);
            tl.to("#cw-bg-" + wi, {{ opacity: 0, duration: 0.1, ease: "power2.in" }}, Math.max(w.start + 0.12, next));
          }}
        }});

        tl.to(groupEl, {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, g.end - 0.12);
        tl.set(groupEl, {{ opacity: 0, visibility: "hidden" }}, g.end);
      }});

      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
"""
    open(os.path.join(out, "compositions", "captions.html"), "w").write(page)


# --------------------------------------------------------------------------- beats

class Beats:
    """Collects markup + timeline lines for stickers, cards and confetti."""

    def __init__(self, dur):
        self.dur = dur
        self.html, self.js, self.css = [], [], []
        self.n = 0
        self.track = 1

    def _clip(self, bid, start, end, style, inner, extra=""):
        start = max(0.0, start)
        end = min(self.dur, end)
        self.html.append(
            f'<div id="{bid}" class="clip beat" data-start="{start:.3f}" data-duration="{end - start:.3f}" '
            f'data-track-index="{self.track}" style="{style}"{extra}>\n      {inner}\n    </div>')
        self.track = self.track % 6 + 1
        return start, end

    def enter_exit(self, sel, start, end, rot=-3):
        self.js.append(
            f'tl.fromTo("{sel}", {{ scale: 0.5, rotation: -12 }}, '
            f'{{ scale: 1, rotation: {rot}, duration: 0.55, ease: "back.out(1.8)" }}, {start:.3f});')
        self.js.append(
            f'tl.fromTo("{sel}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.18, ease: "power2.out" }}, {start:.3f});')
        self.js.append(
            f'tl.to("{sel}", {{ opacity: 0, scale: 0.88, duration: 0.22, ease: "power2.in" }}, {end - 0.24:.3f});')

    def sticker(self, start, end, x, y, w, emoji, text, rot=-3, size=34):
        self.n += 1
        bid = f"bt-st{self.n}"
        inner = (f'<div id="{bid}-in" class="sticker"><span class="st-emoji">{emoji}</span>'
                 f'<span class="st-text" style="font-size: {round(size * 1.15)}px">{text}</span></div>')
        s, e = self._clip(bid, start, end, f"left: {x}px; top: {y}px; width: {w}px", inner)
        self.enter_exit(f"#{bid}-in", s, e, rot)

    def card(self, start, end, x, y, w, title, items, kind="list", rot=-1.5, prefilled=0,
             footer=None, stamp=None):
        """items: (time, icon, text). The first `prefilled` items are on the card from the start."""
        self.n += 1
        bid = f"bt-cd{self.n}"
        rows = []
        for k, (t, icon, text) in enumerate(items):
            label = f'<span class="tx-s">{text}</span>' if kind == "cross" else text
            rows.append(f'<div id="{bid}-r{k}" class="row {kind}"><span class="ic">{icon}</span>'
                        f'<span class="tx">{label}</span></div>')
        foot = f'<div id="{bid}-ft" class="foot">{footer[1]}</div>' if footer else ""
        stp = f'<div id="{bid}-stamp" class="stamp">{stamp[1]}</div>' if stamp else ""
        inner = (f'<div id="{bid}-in" class="card"><div class="card-title">{title}</div>'
                 + "".join(rows) + foot + stp + "</div>")
        s, e = self._clip(bid, start, end, f"left: {x}px; top: {y}px; width: {w}px", inner)
        self.enter_exit(f"#{bid}-in", s, e, rot)
        for k, (t, icon, text) in enumerate(items):
            if k < prefilled:
                continue
            self.js.append(
                f'tl.fromTo("#{bid}-r{k}", {{ opacity: 0, x: -26 }}, '
                f'{{ opacity: 1, x: 0, duration: 0.35, ease: "expo.out" }}, {t:.3f});')
            self.js.append(
                f'tl.fromTo("#{bid}-r{k} .ic", {{ scale: 0.3 }}, '
                f'{{ scale: 1, duration: 0.45, ease: "back.out(2.2)" }}, {t:.3f});')
            if kind == "cross":
                self.js.append(
                    f'tl.fromTo("#{bid}-r{k} .tx", {{ "--strike": "0%" }}, '
                    f'{{ "--strike": "100%", duration: 0.35, ease: "power2.inOut" }}, {t + 0.5:.3f});')
        if footer:
            self.js.append(
                f'tl.fromTo("#{bid}-ft", {{ opacity: 0, y: 12 }}, '
                f'{{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, {footer[0]:.3f});')
        if stamp:
            self.js.append(
                f'tl.fromTo("#{bid}-stamp", {{ opacity: 0, scale: 2.2, rotation: -4 }}, '
                f'{{ opacity: 1, scale: 1, rotation: -12, duration: 0.32, ease: "power4.in" }}, {stamp[0]:.3f});')
        return bid

    def confetti_pair(self, t, y=SEAM, n=26, seed=1, dur=1.9):
        self.confetti(t, 120, y, n=n, spread=260, seed=seed, dur=dur, bias=-0.6)
        self.confetti(t, 960, y, n=n, spread=260, seed=seed + 100, dur=dur, bias=0.6)

    def confetti(self, t, x, y, n=34, spread=420, seed=1, dur=1.9, bias=0.0):
        self.n += 1
        bid = f"bt-cf{self.n}"
        rnd = random.Random(seed)
        colors = [MAGENTA, PINK, GOLD, "#ffffff", BLUSH, GOLD]
        parts, params = [], []
        for k in range(n):
            c = colors[k % len(colors)]
            wpx, hpx = rnd.choice([(12, 20), (10, 10), (14, 8), (8, 18)])
            radius = "50%" if wpx == hpx else "3px"
            parts.append(f'<span id="{bid}-p{k}" class="cf" style="width: {wpx}px; height: {hpx}px; '
                         f'background: {c}; border-radius: {radius}"></span>')
            ang = max(-1.0, min(1.0, rnd.uniform(-1, 1) * (1 - abs(bias)) + bias))
            params.append([round(ang * spread, 1), round(-rnd.uniform(200, 440), 1),
                           round(rnd.uniform(380, 760), 1), round(rnd.uniform(-540, 540), 1),
                           round(rnd.uniform(0, 0.12), 3)])
        inner = f'<div id="{bid}-in" class="cf-origin">' + "".join(parts) + "</div>"
        s, e = self._clip(bid, t, t + dur, f"left: {x}px; top: {y}px; width: 2px; height: 2px",
                          inner, extra=" data-layout-ignore")
        self.js.append(
            f"[{','.join(json.dumps(p) for p in params)}].forEach(function (p, k) {{\n"
            f'      var el = "#{bid}-p" + k;\n'
            f"      tl.fromTo(el, {{ x: 0, y: 0, rotation: 0, opacity: 1, scale: 0.4 }},\n"
            f'        {{ x: p[0], rotation: p[3], scale: 1, duration: {dur - 0.1:.2f}, ease: "power2.out" }}, {s:.3f} + p[4]);\n'
            f'      tl.to(el, {{ y: p[1], duration: 0.45, ease: "power2.out" }}, {s:.3f} + p[4]);\n'
            f'      tl.to(el, {{ y: p[1] + p[2], duration: {dur - 0.55:.2f}, ease: "power2.in" }}, {s:.3f} + p[4] + 0.45);\n'
            f'      tl.to(el, {{ opacity: 0, duration: 0.35, ease: "power1.in" }}, {s + dur - 0.45:.3f});\n'
            f"    }});")

    def raw(self, bid, start, end, style, inner, js_lines):
        self._clip(bid, start, end, style, inner)
        self.js.extend(js_lines)


BEATS_CSS = f"""
    #root {{
      position: absolute;
      inset: 0;
    }}
    .beat {{
      position: absolute;
    }}
    .sticker {{
      display: flex;
      align-items: center;
      gap: 14px;
      padding: 16px 22px;
      border-radius: 22px;
      background: #ffffff;
      color: {INK};
      box-shadow: 0 14px 34px rgba(0, 0, 0, 0.35), 0 0 0 4px {MAGENTA};
    }}
    .st-emoji {{
      font-size: 56px;
      line-height: 1;
    }}
    .st-text {{
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      line-height: 1.12;
    }}
    .st-text em {{
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      color: {MAGENTA};
    }}
    .card {{
      padding: 22px 24px 20px;
      border-radius: 26px;
      background: #fffaf6;
      color: {INK};
      box-shadow: 0 18px 44px rgba(0, 0, 0, 0.4), 0 0 0 4px {MAGENTA};
      position: relative;
    }}
    .card-title {{
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      font-size: 48px;
      line-height: 1.05;
      color: {MAGENTA};
      padding-bottom: 12px;
      margin-bottom: 8px;
      border-bottom: 3px dotted rgba(216, 0, 104, 0.35);
    }}
    .row {{
      display: flex;
      align-items: center;
      gap: 14px;
      padding: 8px 0;
      font-family: "Montserrat", sans-serif;
      font-weight: 700;
      font-size: 34px;
      line-height: 1.15;
    }}
    .row .ic {{
      flex: 0 0 auto;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 54px;
      height: 54px;
      font-size: 40px;
    }}
    .row.steps .ic {{
      border-radius: 50%;
      background: {MAGENTA};
      color: #ffffff;
      font-family: "Montserrat", sans-serif;
      font-weight: 900;
      font-size: 30px;
    }}
    .row.cross .ic {{
      border-radius: 50%;
      background: {INK};
      color: #ffffff;
      font-size: 24px;
      font-weight: 900;
    }}
    .row.cross .tx {{
      --strike: 0%;
    }}
    .row.cross .tx-s {{
      background: linear-gradient({MAGENTA}, {MAGENTA}) no-repeat 0 58% / var(--strike) 4px;
      -webkit-box-decoration-break: clone;
      box-decoration-break: clone;
    }}
    .row.chip {{
      display: inline-flex;
      margin: 5px 6px 5px 0;
      padding: 6px 16px;
      border-radius: 999px;
      background: {BLUSH};
      font-size: 31px;
    }}
    .row.chip .ic {{
      display: none;
    }}
    .foot {{
      margin-top: 10px;
      padding-top: 10px;
      border-top: 3px dotted rgba(216, 0, 104, 0.35);
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      font-size: 40px;
      color: {MAGENTA};
    }}
    .stamp {{
      position: absolute;
      right: -26px;
      bottom: -40px;
      padding: 10px 18px;
      border: 5px solid {MAGENTA};
      border-radius: 14px;
      background: rgba(255, 255, 255, 0.94);
      font-family: "Montserrat", sans-serif;
      font-weight: 900;
      font-size: 34px;
      letter-spacing: 0.04em;
      color: {MAGENTA};
      white-space: nowrap;
    }}
    .cf-origin {{
      position: absolute;
      left: 0;
      top: 0;
    }}
    .cf {{
      position: absolute;
      left: -6px;
      top: -6px;
      opacity: 0;
    }}
"""


def write_beats(cfg, out, beats, extra_css=""):
    page = f"""<template>
  <style>{BEATS_CSS}{extra_css}  </style>
  <div id="root" data-composition-id="beats" data-width="{W}" data-height="{H}">
    {chr(10).join("    " + h for h in beats.html).strip()}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + j for j in beats.js).strip()}
    window.__timelines["beats"] = tl;
  </script>
</template>
"""
    open(os.path.join(out, "compositions", "beats.html"), "w").write(page)


# --------------------------------------------------------------------------- end card

def write_endcard(cfg, out):
    total = END_CARD + 0.15
    page = f"""<template>
  <style>
    #root {{
      position: absolute;
      inset: 0;
      overflow: hidden;
    }}
    #ec-wipe1,
    #ec-wipe2 {{
      position: absolute;
      left: 0;
      top: 0;
      width: {W}px;
      height: {H}px;
    }}
    #ec-wipe1 {{
      background: {MAGENTA};
    }}
    #ec-wipe2 {{
      background:
        radial-gradient(760px 600px at 50% 30%, rgba(216, 0, 104, 0.38), transparent 70%),
        radial-gradient(700px 500px at 50% 95%, rgba(246, 203, 123, 0.14), transparent 70%),
        {INK};
    }}
    #ec-content {{
      position: absolute;
      left: 0;
      top: 0;
      width: {W}px;
      height: {H}px;
    }}
    #ec-logo {{
      position: absolute;
      left: 110px;
      top: 330px;
      width: 860px;
      height: auto;
    }}
    #ec-title {{
      position: absolute;
      left: 40px;
      width: 1000px;
      top: 650px;
      text-align: center;
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      font-size: 82px;
      line-height: 1.05;
      color: #ffffff;
    }}
    .ec-w {{
      display: inline-block;
    }}
    #ec-sub {{
      position: absolute;
      left: 40px;
      width: 1000px;
      top: 760px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 600;
      font-size: 34px;
      color: {BLUSH};
    }}
    #ec-cta {{
      position: absolute;
      left: 140px;
      width: 800px;
      top: 880px;
      height: 96px;
      border-radius: 999px;
      background: {MAGENTA};
      box-shadow: 0 18px 40px rgba(216, 0, 104, 0.45);
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 16px;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 34px;
      color: #ffffff;
    }}
    #ec-tag {{
      position: absolute;
      left: 0;
      width: {W}px;
      top: 1050px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 900;
      font-size: 40px;
      letter-spacing: 0.14em;
      color: {GOLD};
    }}
    .ec-t {{
      display: inline-block;
      margin: 0 10px;
    }}
    #ec-real {{
      position: absolute;
      left: 0;
      width: {W}px;
      top: 1130px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 600;
      font-size: 30px;
      color: rgba(255, 255, 255, 0.7);
    }}
  </style>
  <div id="root" data-composition-id="endcard" data-width="{W}" data-height="{H}">
    <div id="ec-wipe1" class="clip" data-start="0" data-duration="{total:.3f}" data-layout-ignore></div>
    <div id="ec-wipe2" class="clip" data-start="0" data-duration="{total:.3f}" data-layout-ignore></div>
    <div id="ec-content" class="clip" data-start="0" data-duration="{total:.3f}">
      <img id="ec-logo" src="assets/logo.png" alt="HOPE Chat Live" />
      <div id="ec-title"><span class="ec-w">The</span> <span class="ec-w">Art</span> <span class="ec-w">of</span> <span class="ec-w">Celebration</span></div>
      <div id="ec-sub">Embracing Milestones, Joy &amp; What's Next</div>
      <div id="ec-cta"><span>&#9654;</span><span>Watch the full conversation</span></div>
      <div id="ec-tag"><span class="ec-t">BOLD.</span><span class="ec-t">BRILLIANT.</span><span class="ec-t">BEAUTIFUL.</span></div>
      <div id="ec-real">Real Conversations. Bolder Women.</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#ec-wipe1", {{ yPercent: 100 }}, {{ yPercent: 0, duration: 0.42, ease: "power3.inOut" }}, 0);
    tl.fromTo("#ec-wipe2", {{ yPercent: 100 }}, {{ yPercent: 0, duration: 0.42, ease: "power3.inOut" }}, 0.12);
    tl.fromTo("#ec-logo", {{ opacity: 0, scale: 0.82, filter: "blur(10px)" }},
      {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }}, 0.35);
    tl.fromTo(".ec-w", {{ opacity: 0, filter: "blur(6px)" }},
      {{ opacity: 1, filter: "blur(0px)", duration: 0.14, stagger: 0.08, ease: "power2.out" }}, 0.55);
    tl.fromTo("#ec-sub", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, ease: "power2.out" }}, 0.75);
    tl.fromTo("#ec-cta", {{ opacity: 0, scale: 0.7 }},
      {{ opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.6)" }}, 0.85);
    tl.fromTo(".ec-t", {{ opacity: 0, y: 16 }},
      {{ opacity: 1, y: 0, duration: 0.3, stagger: 0.1, ease: "expo.out" }}, 0.95);
    tl.fromTo("#ec-real", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, ease: "power2.out" }}, 1.15);
    window.__timelines["endcard"] = tl;
  </script>
</template>
"""
    open(os.path.join(out, "compositions", "endcard.html"), "w").write(page)


# --------------------------------------------------------------------------- shorts

LEFT_CARD_X, CARD_Y, CARD_W = 28, 392, 472  # free wall/bookshelf area left of the host


def split_videos(dur, start=0.0):
    return ([{"id": "top-split", "start": start, "end": dur, "src": LEFT_SRC, "scale": SPLIT_SCALE}],
            [{"id": "bot-split", "start": start, "end": dur, "src": RIGHT_SRC, "scale": SPLIT_SCALE}])


def short1():
    n, dur = 1, 83.87
    words = load_words(n, {})
    w = lambda p, near: t_of(words, p, near)
    heroes = [find(words, "With a B billion.", 18.9), find(words, "Welcome, Bianca B. King.", 30.3),
              find(words, "not celebrating my success", 49.4), find(words, "You made it.", 77.9),
              find(words, "and celebrate it.", 82.6)]
    switch = 30.4
    solo_scale = PANEL_W / 1180
    top, bot = split_videos(dur, switch)
    top.insert(0, {"id": "top-solo", "start": 0, "end": switch, "src": (446, 330), "scale": solo_scale})
    top[1]["id"] = "top-split"
    b = Beats(dur)

    # guest card fills Bianca's slot until the live layout arrives
    t30, t16, tbn, tB, t13 = w("30", 1.1), w("1.6", 9.9), w("billion", 13.1), w("B", 19.3), w("13,", 23.7)
    gc = f"""<div id="gc-in" class="gcard">
        <div class="gc-top">
          <img id="gc-photo" src="assets/bianca.png" alt="Bianca B. King" />
          <div class="gc-id">
            <div class="gc-eyebrow">MEET OUR GUEST</div>
            <div class="gc-name">Bianca B. King</div>
          </div>
        </div>
        <div class="gc-stats">
          <div id="gc-s1" class="gc-stat"><div class="gc-num"><span id="gc-n1">30</span></div><div class="gc-lbl">years in business</div></div>
          <div id="gc-s2" class="gc-stat"><div class="gc-num">$<span id="gc-n2">1.6</span><span id="gc-b">B</span></div><div class="gc-lbl">in deals closed</div></div>
          <div id="gc-s3" class="gc-stat"><div class="gc-num"><span class="gc-small">age</span> 13</div><div class="gc-lbl">left home to build a new future</div></div>
        </div>
      </div>"""
    b.raw("bt-guest", 0, switch + 0.42, f"left: {PANEL_X}px; top: {BOT_Y}px; width: {PANEL_W}px; height: {PANEL_H}px", gc, [
        'tl.fromTo("#gc-photo", { scale: 1 }, { scale: 1.08, duration: 0.25, ease: "power2.out", yoyo: true, repeat: 1 }, 0.4);',
        f'tl.fromTo("#gc-s1", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "expo.out" }}, {t30:.3f});',
        f'tl.fromTo("#gc-n1", {{ innerText: 0 }}, {{ innerText: 30, snap: {{ innerText: 1 }}, duration: 0.7, ease: "power2.out" }}, {t30:.3f});',
        f'tl.fromTo("#gc-s2", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "expo.out" }}, {t16:.3f});',
        'var gcCount = { v: 0 };',
        f'tl.fromTo(gcCount, {{ v: 0 }}, {{ v: 1.6, duration: {tbn - t16:.2f}, ease: "power1.inOut", '
        'onUpdate: function () { document.getElementById("gc-n2").textContent = gcCount.v.toFixed(1); } }, '
        f'{t16:.3f});',
        f'tl.fromTo("#gc-b", {{ opacity: 0, scale: 2.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "power4.in" }}, {tbn:.3f});',
        f'tl.fromTo("#gc-s2", {{ scale: 1 }}, {{ scale: 1.16, duration: 0.18, ease: "power2.out", yoyo: true, repeat: 1 }}, {tB:.3f});',
        f'tl.fromTo("#gc-b", {{ color: "#ffffff" }}, {{ color: "{GOLD}", duration: 0.2, ease: "none" }}, {tB:.3f});',
        f'tl.fromTo("#gc-s3", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "expo.out" }}, {t13:.3f});',
        f'tl.to("#gc-in", {{ opacity: 0, scale: 1.06, filter: "blur(10px)", duration: 0.32, ease: "power3.in" }}, {switch - 0.02:.3f});',
    ])
    b.confetti(t16 + 3.2, 540, BOT_Y + 300, n=30, spread=380, seed=11)
    # host name tag over the solo framing
    b.raw("bt-host", 0.3, switch, f"left: {PANEL_X + 24}px; top: {TOP_Y + PANEL_H - 96}px", (
        '<div id="host-in" class="nametag"><span class="nt-name">Cheryl Pullins</span>'
        '<span class="nt-role">Host</span></div>'), [
        'tl.fromTo("#host-in", { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.5, ease: "expo.out" }, 0.6);',
        f'tl.to("#host-in", {{ opacity: 0, duration: 0.2, ease: "power2.in" }}, {switch - 0.25:.3f});',
    ])
    # StreamYard's layout change (30.25-30.43 s) flashes a loading box in the source: cover it
    # with a magenta wipe across the top camera
    wipe = '<div id="sw-in" class="swipe"><img src="assets/logo.png" alt="" /></div>'
    b.raw("bt-swipe", 30.08, 30.66, f"left: {PANEL_X}px; top: {TOP_Y}px; width: {PANEL_W}px; "
          f"height: {PANEL_H}px; overflow: hidden; border-radius: 30px", wipe, [
        'tl.fromTo("#sw-in", { xPercent: -101 }, { xPercent: 0, duration: 0.1, ease: "power3.in" }, 30.08);',
        'tl.to("#sw-in", { xPercent: 101, duration: 0.16, ease: "power3.out" }, 30.47);',
    ])
    tw = w("Bianca", 31.3)
    b.confetti_pair(tw, seed=3)
    b.sticker(w("sometimes", 38.2) - 0.1, 43.6, LEFT_CARD_X, CARD_Y, CARD_W, "🎉",
              "Even <em>failure</em> can be celebrated", size=33)
    b.sticker(w("next", 56.4), 58.3, LEFT_CARD_X, CARD_Y, CARD_W, "🏃🏾‍♀️",
              "Next thing → next thing → next…", size=31, rot=2)
    # future-focused road to the 10-year goal
    tf, tg, tm = w("future", 60.7), w("10-year", 64.7), w("milestone", 66.3)
    road = """<div id="rd-in" class="card road">
        <div class="card-title">Future-focused</div>
        <div class="rd-track"><div id="rd-fill" class="rd-fill"></div>
          <span class="rd-dot" style="left: 0%"></span>
          <span id="rd-m" class="rd-dot rd-mile" style="left: 30%"></span>
          <span class="rd-dot" style="left: 62%"></span>
          <span id="rd-g" class="rd-goal" style="left: 100%">🎯</span>
        </div>
        <div class="rd-labels"><span id="rd-ml" class="rd-l1">✓ one little milestone</span><span id="rd-gl" class="rd-l2">10-yr goal</span></div>
      </div>"""
    b.raw("bt-road", tf, 68.4, f"left: {LEFT_CARD_X}px; top: {CARD_Y}px; width: {CARD_W}px", road, [
        f'tl.fromTo("#rd-in", {{ scale: 0.5, rotation: -12 }}, {{ scale: 1, rotation: -1.5, duration: 0.55, ease: "back.out(1.8)" }}, {tf:.3f});',
        f'tl.fromTo("#rd-in", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.18 }}, {tf:.3f});',
        f'tl.fromTo("#rd-g", {{ scale: 0 }}, {{ scale: 1, duration: 0.45, ease: "back.out(2.4)" }}, {tg:.3f});',
        f'tl.fromTo("#rd-gl", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {tg:.3f});',
        f'tl.fromTo("#rd-fill", {{ scaleX: 0 }}, {{ scaleX: 0.3, duration: 0.6, ease: "power2.inOut" }}, {tm - 0.3:.3f});',
        f'tl.fromTo("#rd-m", {{ scale: 1, backgroundColor: "#d9c9d1" }}, {{ scale: 1.6, backgroundColor: "{MAGENTA}", duration: 0.3, ease: "back.out(3)" }}, {tm + 0.2:.3f});',
        f'tl.fromTo("#rd-ml", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }}, {tm + 0.2:.3f});',
        'tl.to("#rd-in", { opacity: 0, scale: 0.88, duration: 0.22, ease: "power2.in" }, 68.16);',
    ])
    tp, ts, trf = w("pause", 70.9), w("stop", 71.9), w("reflect.", 72.5)
    b.card(tp - 0.25, 76.6, LEFT_CARD_X, CARD_Y, CARD_W, "Take a moment",
           [(tp, "⏸️", "Pause"), (ts, "✋🏾", "Stop"), (trf, "💭", "Reflect")], kind="list")
    tmade = w("You", 77.8)
    b.confetti_pair(tmade + 0.25, seed=7)
    b.confetti_pair(w("celebrate", 82.7), seed=9, dur=1.1)

    css = f"""
    .gcard {{
      position: absolute;
      inset: 0;
      padding: 40px 44px;
      border-radius: 30px;
      background:
        radial-gradient(520px 360px at 85% 0%, rgba(216, 0, 104, 0.55), transparent 70%),
        linear-gradient(160deg, #2a0b1c 0%, #16080f 100%);
      box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.12), 0 24px 60px rgba(216, 0, 104, 0.25);
      color: #ffffff;
    }}
    .gc-top {{
      display: flex;
      align-items: center;
      gap: 34px;
    }}
    #gc-photo {{
      width: 200px;
      height: 200px;
      border-radius: 50%;
      object-fit: cover;
      box-shadow: 0 0 0 6px {MAGENTA}, 0 0 0 12px rgba(255, 255, 255, 0.85);
    }}
    .gc-eyebrow {{
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 28px;
      letter-spacing: 0.22em;
      color: {PINK};
    }}
    .gc-name {{
      margin-top: 6px;
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      font-size: 72px;
      line-height: 1;
    }}
    .gc-stats {{
      display: flex;
      gap: 18px;
      margin-top: 40px;
    }}
    .gc-stat {{
      flex: 1;
      padding: 18px 16px 20px;
      border-radius: 22px;
      background: rgba(255, 255, 255, 0.07);
      box-shadow: inset 0 0 0 2px rgba(255, 79, 163, 0.35);
      text-align: center;
    }}
    .gc-num {{
      font-family: "Montserrat", sans-serif;
      font-weight: 900;
      font-size: 74px;
      line-height: 1;
      color: #ffffff;
    }}
    #gc-b {{
      display: inline-block;
    }}
    .gc-small {{
      font-size: 34px;
      font-weight: 800;
      color: {PINK};
    }}
    .gc-lbl {{
      margin-top: 10px;
      font-family: "Montserrat", sans-serif;
      font-weight: 600;
      font-size: 28px;
      line-height: 1.18;
      color: {BLUSH};
    }}
    .swipe {{
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      background: linear-gradient(100deg, {MAGENTA} 0%, #ff2f8e 100%);
    }}
    .swipe img {{
      width: 420px;
      height: auto;
      filter: brightness(0) invert(1);
    }}
    .nametag {{
      display: inline-flex;
      flex-direction: column;
      padding: 10px 22px 12px;
      border-radius: 14px;
      background: {MAGENTA};
      color: #ffffff;
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.3);
    }}
    .nt-name {{
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 36px;
      line-height: 1.1;
    }}
    .nt-role {{
      font-family: "Montserrat", sans-serif;
      font-weight: 700;
      font-size: 28px;
      color: #ffffff;
    }}
    .rd-track {{
      position: relative;
      height: 12px;
      margin: 44px 30px 18px 14px;
      border-radius: 6px;
      background: #eadde3;
    }}
    .rd-fill {{
      position: absolute;
      left: 0;
      top: 0;
      width: 100%;
      height: 12px;
      border-radius: 6px;
      background: {MAGENTA};
      transform-origin: 0% 50%;
    }}
    .rd-dot {{
      position: absolute;
      top: -8px;
      width: 28px;
      height: 28px;
      margin-left: -14px;
      border-radius: 50%;
      background: #d9c9d1;
      box-shadow: 0 0 0 4px #fffaf6;
    }}
    .rd-goal {{
      position: absolute;
      top: -30px;
      margin-left: -30px;
      font-size: 56px;
      line-height: 1;
    }}
    .rd-labels {{
      display: flex;
      justify-content: space-between;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 28px;
    }}
    .rd-l1 {{
      color: {MAGENTA};
    }}
    .rd-l2 {{
      color: {INK};
    }}
"""
    return dict(n=n, dur=dur, words=words, heroes=heroes, top_videos=top, bot_videos=bot,
                focus_top="0% 100%", focus_bot="0% 100%",
                punches=[("bot", switch + 1.3, 34.4, 1.1), ("bot", 49.4, 54.3, 1.12),
                         ("bot", tmade, 79.6, 1.14), ("bot", 82.7, 83.75, 1.1)],
                hook=("She closed $1.6 billion", "& forgot to celebrate."),
                beats=b, css=css)


def short2():
    n, dur = 2, 41.238
    words = load_words(n, {})
    w = lambda p, near: t_of(words, p, near)
    heroes = [find(words, "don't get stuck there.", 9.3), find(words, "mourn the loss", 19.2),
              find(words, "celebratory positioning mindset,", 33.8),
              find(words, "muck of the failure.", 39.3)]
    top, bot = split_videos(dur)
    b = Beats(dur)
    tn = [w("I'm never going to do", 13.3), w("I'm never going to try", 14.2), w("I'm never going to go", 15.0)]
    b.card(tn[0] - 0.3, 18.2, LEFT_CARD_X, CARD_Y, CARD_W, "The “never again” trap",
           [(tn[0], "✕", "Never doing that again"), (tn[1], "✕", "Never trying that again"),
            (tn[2], "✕", "Never going down that path")], kind="cross")
    tm, tg, tl_, tc = w("mourn", 19.1), w("glean", 26.1), w("learn", 28.3), w("celebratory", 33.8)
    b.card(tm - 0.2, 37.6, LEFT_CARD_X, CARD_Y, CARD_W, "Failure → forward",
           [(tm, "1", "Mourn the loss"), (tg, "2", "Glean the lesson"), (tl_, "3", "Learn &amp; move on"),
            (tc, "4", "Celebrate your growth")], kind="steps", rot=1.5)
    b.confetti(tc + 0.4, 250, CARD_Y + 300, n=34, spread=330, seed=21)
    b.sticker(w("failure", 3.6), 7.9, LEFT_CARD_X, CARD_Y, CARD_W, "💔",
              "“I’ve had a lot of <em>failure</em>.”", size=32)
    return dict(n=n, dur=dur, words=words, heroes=heroes, top_videos=top, bot_videos=bot,
                focus_top="0% 100%", focus_bot="0% 100%",
                punches=[("bot", w("don't", 9.2), 11.0, 1.12), ("bot", w("muck", 39.2), 40.9, 1.12)],
                hook=("Failure isn’t final.", "Don’t get stuck there."),
                beats=b, css="")


def short3():
    n, dur = 3, 80.48
    words = load_words(n, {})
    i_help = find(words, "The things that help.", 55.1)[1]
    words[i_help]["text"] = "help"
    words[i_help + 1]["text"] = "spark"
    w = lambda p, near: t_of(words, p, near)
    heroes = [find(words, "a joy menu?", 16.5), find(words, "sound delicious?", 21.3),
              find(words, "a joyful life.", 74.0), find(words, "a joy menu,", 78.9)]
    top, bot = split_videos(dur)
    b = Beats(dur)
    title = "My Joy Menu <span class='menu-hearts'>♡</span>"
    tj = w("Joy", 18.8)
    b.card(tj, 31.4, LEFT_CARD_X, CARD_Y, CARD_W, title,
           [], footer=(w("things", 28.2), "things that bring you joy"))
    ti, tn_, tw = w("ice", 38.8), w("nail", 42.5), w("whatever", 44.1)
    b.card(ti - 0.4, 49.8, LEFT_CARD_X, CARD_Y, CARD_W, title,
           [(ti, "🍦", "An ice cream date"), (tn_, "💅🏾", "Fave nail polish"),
            (tw, "✨", "Whatever brings <em>you</em> joy")], rot=1.5)
    b.sticker(w("dopamine", 50.8), 56.6, LEFT_CARD_X, CARD_Y, CARD_W, "🧠",
              "Like a <em>dopamine</em> menu", size=34, rot=2.5)
    ts, td, tl_ = w("song?", 64.1), w("dance?", 65.2), w("joyful", 74.0)
    b.card(w("What", 62.1), 76.2, LEFT_CARD_X, CARD_Y, CARD_W, title,
           [(0, "🍦", "An ice cream date"), (0, "💅🏾", "Fave nail polish"),
            (ts, "🎶", "A favorite song"), (td, "💃🏾", "A dance break")],
           prefilled=2, footer=(tl_, "= a joyful life"))
    b.confetti_pair(tl_ + 0.3, seed=31)
    b.confetti_pair(w("joy", 79.0), seed=33, dur=1.4)
    b.sticker(w("genuine", 3.4), 9.9, LEFT_CARD_X, CARD_Y, CARD_W, "🥂",
              "What does <em>celebration</em> feel like for you?", size=30)
    css = """
    .menu-hearts {
      font-family: "Montserrat", sans-serif;
      font-style: normal;
      font-size: 34px;
    }
    .row .tx em {
      font-family: "Playfair Display", serif;
      font-style: italic;
      color: #D80068;
    }
"""
    return dict(n=n, dur=dur, words=words, heroes=heroes, top_videos=top, bot_videos=bot,
                focus_top="0% 100%", focus_bot="0% 100%",
                punches=[("bot", w("joy", 16.7) - 0.4, 18.6, 1.12), ("bot", tl_, 75.6, 1.12)],
                hook=("Every woman needs a", "Joy Menu."),
                beats=b, css=css)


def short4():
    n, dur = 4, 37.546
    words = load_words(n, {})
    w = lambda p, near: t_of(words, p, near)
    heroes = [find(words, "very lonely.", 6.9), find(words, "Everything is you.", 23.0),
              find(words, "so, so essential.", 35.6)]
    top, bot = split_videos(dur)
    b = Beats(dur)
    b.sticker(w("community", 1.8), 6.7, LEFT_CARD_X, CARD_Y, CARD_W, "🤝🏾",
              "Community is <em>essential</em>", size=34)
    b.sticker(w("solo", 16.0), 18.4, LEFT_CARD_X, CARD_Y, CARD_W, "👩🏾‍💻",
              "The solo operator", size=34, rot=2.5)
    roles = ["CEO", "Sales", "Marketing", "Finance", "Operations", "Customer care", "IT"]
    t0 = w("building", 18.7)
    items = [(t0 + 0.35 * k, "", r) for k, r in enumerate(roles)]
    b.card(t0 - 0.2, 25.4, LEFT_CARD_X, CARD_Y, CARD_W, "Your job title:", items, kind="chip",
           stamp=(w("Everything", 23.0), "ALL YOU"))
    # your circle: women joining around the words
    tc = w("community", 31.1)
    faces = ["👩🏾", "👩🏻", "👩🏽", "👩🏿", "👩🏼", "👩🏾‍🦱", "👩🏽‍🦳", "👩🏻‍🦰"]
    ring = []
    import math
    for k, f in enumerate(faces):
        a = -math.pi / 2 + k * 2 * math.pi / len(faces)
        ring.append(f'<span id="ci-f{k}" class="ci-face" style="left: {170 + 140 * math.cos(a):.0f}px; '
                    f'top: {170 + 140 * math.sin(a):.0f}px">{f}</span>')
    circle = (f'<div id="ci-in" class="circle-card"><div class="card-title">Find your circle</div>'
              f'<div class="ci-ring"><div id="ci-o" class="ci-orbit"></div>{"".join(ring)}'
              f'<div class="ci-core">YOU</div></div></div>')
    js = [
        f'tl.fromTo("#ci-in", {{ scale: 0.5, rotation: -12 }}, {{ scale: 1, rotation: -1.5, duration: 0.55, ease: "back.out(1.8)" }}, {tc - 0.2:.3f});',
        f'tl.fromTo("#ci-in", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.18 }}, {tc - 0.2:.3f});',
        f'tl.fromTo("#ci-o", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.6, ease: "expo.out" }}, {tc:.3f});',
        f'tl.fromTo(".ci-face", {{ scale: 0, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, stagger: 0.22, ease: "back.out(2.2)" }}, {tc + 0.2:.3f});',
        'tl.to("#ci-in", { opacity: 0, scale: 0.88, duration: 0.22, ease: "power2.in" }, 37.3);',
    ]
    b.raw("bt-circle", tc - 0.2, dur, f"left: {LEFT_CARD_X}px; top: {CARD_Y}px; width: {CARD_W}px", circle, js)
    b.confetti_pair(w("essential.", 36.4), seed=41, dur=1.0)
    css = f"""
    .circle-card {{
      padding: 20px 24px 18px;
      border-radius: 26px;
      background: #fffaf6;
      color: {INK};
      box-shadow: 0 18px 44px rgba(0, 0, 0, 0.4), 0 0 0 4px {MAGENTA};
    }}
    .ci-ring {{
      position: relative;
      width: 340px;
      height: 340px;
      margin: 4px auto 0;
    }}
    .ci-orbit {{
      position: absolute;
      left: 30px;
      top: 30px;
      width: 280px;
      height: 280px;
      border-radius: 50%;
      border: 4px dashed rgba(216, 0, 104, 0.45);
    }}
    .ci-face {{
      position: absolute;
      width: 76px;
      height: 76px;
      margin: -38px 0 0 -38px;
      border-radius: 50%;
      background: {BLUSH};
      box-shadow: 0 0 0 4px #ffffff, 0 6px 14px rgba(0, 0, 0, 0.18);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 48px;
    }}
    .ci-core {{
      position: absolute;
      left: 110px;
      top: 110px;
      width: 120px;
      height: 120px;
      border-radius: 50%;
      background: {MAGENTA};
      color: #ffffff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 900;
      font-size: 34px;
      letter-spacing: 0.06em;
    }}
"""
    return dict(n=n, dur=dur, words=words, heroes=heroes, top_videos=top, bot_videos=bot,
                focus_top="0% 100%", focus_bot="0% 100%",
                punches=[("bot", w("Everything", 22.9), 24.6, 1.12), ("bot", w("so", 36.1), 37.4, 1.1)],
                hook=("Building it all alone?", "You need your circle."),
                hook_size=54, beats=b, css=css)


def build(cfg):
    out = os.path.join(SHORTS, f"short{cfg['n']}")
    os.makedirs(os.path.join(out, "compositions"), exist_ok=True)
    cfg["groups"] = build_groups(cfg["words"], cfg["heroes"])
    write_index(cfg, out)
    write_backdrop(cfg, out)
    write_hook(cfg, out)
    write_captions(cfg, out)
    write_beats(cfg, out, cfg["beats"], cfg["css"])
    write_endcard(cfg, out)
    print(f"short{cfg['n']}: {cfg['dur'] + END_CARD:.2f}s, {len(cfg['groups'])} caption groups")


if __name__ == "__main__":
    import sys
    only = {int(a) for a in sys.argv[1:]}  # e.g. `build.py 1 3`; default: all four
    for k, make in enumerate((short1, short2, short3, short4), 1):
        if not only or k in only:
            build(make())
