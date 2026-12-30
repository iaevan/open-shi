"""Scene generators for the S4E3 recap reel (HyperFrames, 1080x1920).

Look: bold colour-flood chapters from the HOPE magazine palette, one big speaker frame, a chapter-title slam,
a callout zone under the frame and word-synced captions. Deliberately different from the single-moment Shorts.
Templates use __NAME__ placeholders (not f-strings) so CSS and JS braces stay readable.
"""
import html
import json
import os
import random

W, H = 1080, 1920

# HOPE magazine editorial palette (brand guide)
CREAM = "#F6F3E9"
PLUM = "#5B134E"
MAGENTA = "#B9378D"
ROSE = "#DE6384"
ORANGE = "#E67133"
GOLD = "#C39540"
AQUA = "#59BFD8"
BLUE = "#476CAE"
SLATE = "#454B76"
PEACH = "#FFAE82"
BLUSH = "#FFD9EA"

CARD_X, CARD_Y, CARD_W, CARD_H = 40, 352, 1000, 563
ZONE_BOTTOM = 1156  # callouts hang up from here
CAP_TOP, CAP_H = 1184, 150
STING = 2.8
CTA_LEN = 7.2


def tpl(s, **kw):
    for k, v in kw.items():
        s = s.replace(f"__{k}__", str(v))
    return s


def esc(s):
    return html.escape(s, quote=False)


# --------------------------------------------------------------------------- words / captions

def norm(s):
    return "".join(c for c in s.lower() if c.isalnum())


def find(words, phrase, near=0.0):
    target = [norm(p) for p in phrase.split()]
    best = None
    for i in range(len(words) - len(target) + 1):
        if all(norm(words[i + k]["text"]) == target[k] for k in range(len(target))):
            d = abs(words[i]["start"] - near)
            if best is None or d < best[0]:
                best = (d, i)
    assert best is not None, f"phrase not found: {phrase!r}"
    return best[1], best[1] + len(target) - 1


def t_of(words, phrase, near=0.0):
    return words[find(words, phrase, near)[0]]["start"]


def build_groups(words, heroes, max_words=4, max_chars=24):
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
                    or w["start"] - prev["end"] > 0.3 or i in hero_idx or w.get("seg") != prev.get("seg")):
                flush()
        cur.append(i)
        i += 1
    flush()
    for gi, g in enumerate(groups):
        first, last = words[g["s"]], words[g["e"]]
        nxt = words[groups[gi + 1]["s"]]["start"] if gi + 1 < len(groups) else last["end"] + 1.0
        g["start"] = round(max(0.1, first["start"] - 0.05), 3)
        end = min(nxt - 0.04, last["end"] + (0.8 if g["hero"] else 0.5))
        if end - g["start"] < 0.45:
            end = min(nxt - 0.04, g["start"] + 0.45)
        g["end"] = round(end, 3)
    return groups


class Sfx:
    def __init__(self):
        self.events = []

    def add(self, t, name, gain):
        self.events.append((round(max(0.0, t), 3), name, gain))


# --------------------------------------------------------------------------- backdrop + chrome

def write_backdrop(cfg, out):
    """Colour floods per chapter, ghost 'HOPE', the plum floor, and the always-on header."""
    floods, js = [], []
    for k, ch in enumerate(cfg["chapters"]):
        floods.append(f'<div id="bd-c{k}" class="flood" style="background: {ch["color"]}" data-layout-ignore></div>')
        t = ch["t0"]
        if k == 0:
            js.append(f'tl.set("#bd-c{k}", {{ yPercent: 0 }}, 0);')
        else:
            js.append(f'tl.fromTo("#bd-c{k}", {{ yPercent: 100 }}, {{ yPercent: 0, duration: 0.45, ease: "power3.inOut" }}, {t - 0.2:.3f});')
    page = tpl("""<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
      overflow: hidden;
      background: __PLUM__;
    }
    .flood {
      position: absolute;
      left: 0;
      top: 0;
      width: 1080px;
      height: 1920px;
    }
    #bd-hope {
      position: absolute;
      left: -40px;
      top: 1000px;
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 440px;
      line-height: 1;
      letter-spacing: -0.02em;
      color: #ffffff;
      opacity: 0.07;
      white-space: nowrap;
    }
    #bd-floor {
      position: absolute;
      left: 0;
      top: 1392px;
      width: 1080px;
      height: 528px;
      border-radius: 64px 64px 0 0;
      background: __PLUM__;
    }
    #bd-floor-line {
      position: absolute;
      left: 40px;
      top: 1420px;
      width: 1000px;
      height: 4px;
      border-radius: 2px;
      background: __PEACH__;
    }
    #bd-tag {
      position: absolute;
      left: 0;
      width: 1080px;
      top: 1452px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 34px;
      letter-spacing: 0.16em;
      color: __CREAM__;
    }
    #bd-sub {
      position: absolute;
      left: 0;
      width: 1080px;
      top: 1512px;
      text-align: center;
      font-family: "Playfair Display", serif;
      font-style: normal;
      font-weight: 700;
      font-size: 44px;
      color: __PEACH__;
    }
    #hd-pill {
      position: absolute;
      left: 40px;
      top: 176px;
      width: 330px;
      height: 92px;
      border-radius: 22px;
      background: __CREAM__;
    }
    #hd-logo {
      position: absolute;
      left: 52px;
      top: 184px;
      width: 306px;
      height: auto;
    }
    #hd-text {
      position: absolute;
      left: 392px;
      top: 176px;
      width: 648px;
      height: 92px;
      border-radius: 22px;
      background: __PLUM__;
      padding: 8px 22px;
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: 2px;
    }
    .hd-l1,
    .hd-l2 {
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 28px;
      line-height: 1.2;
      letter-spacing: 0.03em;
      text-transform: uppercase;
      white-space: nowrap;
    }
    .hd-l1 {
      color: __CREAM__;
    }
    .hd-l2 {
      color: __PEACH__;
    }
  </style>
  <div id="root" data-composition-id="backdrop" data-width="1080" data-height="1920">
    __FLOODS__
    <div id="bd-hope" data-layout-ignore>HOPE</div>
    <div id="bd-floor" data-layout-ignore></div>
    <div id="bd-floor-line" data-layout-ignore></div>
    <div id="bd-tag" data-layout-allow-caption-zone>REAL CONVERSATIONS. BOLDER WOMEN.</div>
    <div id="bd-sub" data-layout-allow-caption-zone>HOPE Chat Live &middot; Season 4</div>
    <div id="hd-pill" data-layout-ignore></div>
    <img id="hd-logo" src="assets/logo.png" alt="HOPE Chat Live" />
    <div id="hd-text">
      <div class="hd-l1">Season 4 &middot; Episode 9</div>
      <div class="hd-l2">The Art of Reinvention</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    __JS__
    window.__timelines["backdrop"] = tl;
  </script>
</template>
""", PLUM=PLUM, CREAM=CREAM, PEACH=PEACH, FLOODS="\n    ".join(floods), JS="\n    ".join(js))
    open(os.path.join(out, "compositions", "backdrop.html"), "w").write(page)


def write_chapters(cfg, out):
    """Chapter strip (label + progress dots) and the chapter-title slam over the frame."""
    chs = cfg["chapters"]
    n = len(chs)
    html_, js = [], []
    for k, ch in enumerate(chs):
        t0, t1 = ch["t0"], ch["t1"]
        hold = max(1.4, 0.5 + 0.3 * len(ch["title"].split()) + 0.15)
        dots = "".join(f'<span class="dot{" on" if j == k else ""}"></span>' for j in range(n))
        html_.append(
            f'<div id="cs-{k}" class="clip strip" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-track-index="1">'
            f'<span class="cs-num">{ch["num"]}</span><span class="cs-title">{esc(ch["title"])}</span>'
            f'<span class="cs-dots">{dots}</span></div>')
        html_.append(
            f'<div id="sl-{k}" class="clip slam" data-start="{t0:.3f}" data-duration="{hold + 0.3:.3f}" data-track-index="2">'
            f'<div class="sl-num">{ch["num"]}</div><div class="sl-title">{esc(ch["title"])}</div></div>')
        js.append(f'tl.fromTo("#cs-{k}", {{ opacity: 0, y: -16 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, {t0 + hold - 0.3:.3f});')
        js.append(f'tl.fromTo("#sl-{k}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15, ease: "power2.out" }}, {t0:.3f});')
        js.append(f'tl.fromTo("#sl-{k} .sl-num", {{ scale: 1.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.45, ease: "power4.out" }}, {t0:.3f});')
        js.append(f'tl.fromTo("#sl-{k} .sl-title", {{ y: 40, opacity: 0, filter: "blur(8px)" }}, {{ y: 0, opacity: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }}, {t0 + 0.12:.3f});')
        js.append(f'tl.to("#sl-{k}", {{ opacity: 0, duration: 0.3, ease: "power2.in" }}, {t0 + hold:.3f});')
    page = tpl("""<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
    }
    .strip {
      position: absolute;
      left: 40px;
      top: 284px;
      width: 1000px;
      height: 52px;
      display: flex;
      align-items: center;
      gap: 18px;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      color: #ffffff;
    }
    .cs-num {
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 52px;
      line-height: 1;
    }
    .cs-title {
      flex: 1;
      font-size: 30px;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      white-space: nowrap;
    }
    .cs-dots {
      display: flex;
      gap: 10px;
    }
    .dot {
      width: 14px;
      height: 14px;
      border-radius: 7px;
      background: rgba(255, 255, 255, 0.4);
    }
    .dot.on {
      width: 40px;
      background: #ffffff;
    }
    .slam {
      position: absolute;
      left: __CX__px;
      top: __CY__px;
      width: __CW__px;
      height: __CH__px;
      border-radius: 28px;
      background: rgba(91, 19, 78, 0.82);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
    }
    .sl-num {
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 210px;
      line-height: 0.95;
      color: __PEACH__;
    }
    .sl-title {
      padding: 0 50px;
      font-family: "Playfair Display", serif;
      font-style: normal;
      font-weight: 800;
      font-size: 84px;
      line-height: 1.06;
      color: #ffffff;
    }
  </style>
  <div id="root" data-composition-id="chapters" data-width="1080" data-height="1920">
    __HTML__
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    __JS__
    window.__timelines["chapters"] = tl;
  </script>
</template>
""", CX=CARD_X, CY=CARD_Y, CW=CARD_W, CH=CARD_H, PEACH=PEACH, HTML="\n    ".join(html_), JS="\n    ".join(js))
    open(os.path.join(out, "compositions", "chapters.html"), "w").write(page)


def write_stage(cfg, out):
    """Name tags and the speaker frame ring; the frame itself (video) lives in index.html."""
    tags, js = [], []
    for k, s in enumerate(cfg["segments"]):
        who = s["who"]
        label = {"host": "CHERYL PULLINS &middot; HOST", "guest": "MICHELLE McCOY &middot; GUEST"}[who]
        tags.append(f'<div id="nt-{k}" class="clip ntag" data-start="{s["m0"]:.3f}" data-duration="{s["m1"] - s["m0"]:.3f}" '
                    f'data-track-index="{1 + k % 3}">{label}</div>')
        js.append(f'tl.fromTo("#nt-{k}", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }}, {s["m0"] + 0.35:.3f});')
        js.append(f'tl.to("#nt-{k}", {{ opacity: 0, duration: 0.2, ease: "power2.in" }}, {s["m1"] - 0.25:.3f});')
    page = tpl("""<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
    }
    .ntag {
      position: absolute;
      left: __TX__px;
      top: __TY__px;
      height: 52px;
      padding: 0 22px;
      border-radius: 26px;
      display: flex;
      align-items: center;
      background: __PLUM__;
      color: __CREAM__;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 28px;
      letter-spacing: 0.04em;
      white-space: nowrap;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.25);
    }
  </style>
  <div id="root" data-composition-id="stage" data-width="1080" data-height="1920">
    __HTML__
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    __JS__
    window.__timelines["stage"] = tl;
  </script>
</template>
""", TX=CARD_X + 22, TY=CARD_Y + 20, PLUM=PLUM, CREAM=CREAM,
        HTML="\n    ".join(tags), JS="\n    ".join(js))
    open(os.path.join(out, "compositions", "stage.html"), "w").write(page)


# --------------------------------------------------------------------------- captions

def write_captions(cfg, out):
    words, groups = cfg["words"], cfg["groups"]
    transcript = json.dumps([{"text": w["text"], "start": w["start"], "end": w["end"]} for w in words])
    groups_js = json.dumps([{k: g[k] for k in ("s", "e", "start", "end", "hero")} for g in groups])
    page = tpl("""<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
    }
    #cap-layer {
      position: absolute;
      inset: 0;
    }
    .caption-group {
      position: absolute;
      left: 0;
      width: 1080px;
      top: __TOP__px;
      height: __HGT__px;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: visible;
      opacity: 0;
      visibility: hidden;
    }
    .caption-line {
      display: flex;
      flex-wrap: nowrap;
      justify-content: center;
      align-items: center;
      max-width: 1010px;
    }
    .caption-word {
      position: relative;
      display: inline-block;
      margin: 0 12px;
      font-family: "Montserrat", sans-serif;
      font-weight: 900;
      line-height: 1.2;
      text-transform: uppercase;
      letter-spacing: 0.01em;
      color: #ffffff;
      text-shadow: 0 3px 14px rgba(91, 19, 78, 0.45);
    }
    .hero .caption-word {
      font-family: "Playfair Display", serif;
      font-style: normal;
      font-weight: 800;
      text-transform: none;
      color: __PLUM__;
      text-shadow: none;
      margin: 0 12px;
    }
    .hero .caption-line {
      padding: 8px 30px 14px;
      border-radius: 26px;
      background: __CREAM__;
      box-shadow: 0 14px 34px rgba(91, 19, 78, 0.35);
    }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
    <div id="cap-layer"></div>
  </div>
  <script>
    (function () {
      var TRANSCRIPT = __TRANSCRIPT__;
      var GROUPS = __GROUPS__;
      var fitCanvas = document.createElement("canvas").getContext("2d");
      function fit(text, weight, style, family, base, maxWidth) {
        for (var size = base; size > 42; size -= 2) {
          fitCanvas.font = style + " " + weight + " " + size + "px " + family;
          if (fitCanvas.measureText(text).width <= maxWidth) return size;
        }
        return 42;
      }
      var layer = document.getElementById("cap-layer");
      var tl = gsap.timeline({ paused: true });
      GROUPS.forEach(function (g, gi) {
        var groupEl = document.createElement("div");
        groupEl.className = "caption-group" + (g.hero ? " hero" : "");
        groupEl.id = "cg-" + gi;
        var line = document.createElement("div");
        line.className = "caption-line";
        line.id = "cg-line-" + gi;
        groupEl.appendChild(line);
        var ws = TRANSCRIPT.slice(g.s, g.e + 1);
        var text = ws.map(function (w) { return w.text; }).join(" ");
        var size = g.hero
          ? fit(text, 800, "normal", "'Playfair Display'", 80, 880)
          : fit(text.toUpperCase(), 900, "normal", "Montserrat", 64, 960);
        ws.forEach(function (w, k) {
          var wi = g.s + k;
          var word = document.createElement("span");
          word.className = "caption-word";
          word.id = "cw-" + wi;
          word.style.fontSize = size + "px";
          word.textContent = w.text;
          line.appendChild(word);
        });
        layer.appendChild(groupEl);
        tl.set(groupEl, { visibility: "visible" }, g.start);
        tl.fromTo(groupEl, { opacity: 0 }, { opacity: 1, duration: 0.1, ease: "power2.out" }, g.start);
        if (g.hero) {
          tl.fromTo(line, { scale: 0.6, rotation: 4 }, { scale: 1, rotation: -1.5, duration: 0.5, ease: "back.out(1.6)" }, g.start);
        } else {
          tl.fromTo(line, { y: 18 }, { y: 0, duration: 0.22, ease: "power3.out" }, g.start);
        }
        // the spoken word pops
        ws.forEach(function (w, k) {
          var wi = g.s + k;
          if (g.hero) {
            tl.fromTo("#cw-" + wi, { scale: 1 }, { scale: 1.08, duration: 0.09, ease: "power2.out", yoyo: true, repeat: 1 }, w.start);
          } else {
            tl.fromTo("#cw-" + wi, { scale: 1, y: 0 }, { scale: 1.07, y: -3, duration: 0.09, ease: "power2.out", yoyo: true, repeat: 1 }, w.start);
          }
        });
        tl.to(groupEl, { opacity: 0, duration: 0.12, ease: "power2.in" }, g.end - 0.12);
        tl.set(groupEl, { opacity: 0, visibility: "hidden" }, g.end);
      });
      window.__timelines["captions"] = tl;
    })();
  </script>
</template>
""", TOP=CAP_TOP, HGT=CAP_H, PLUM=PLUM, CREAM=CREAM, TRANSCRIPT=transcript, GROUPS=groups_js)
    open(os.path.join(out, "compositions", "captions.html"), "w").write(page)


# --------------------------------------------------------------------------- callouts

class Beats:
    """Callouts that hang up from just under the frame: chips, stickers, quotes, stats."""

    BOTTOM = H - ZONE_BOTTOM

    def __init__(self, dur, sfx):
        self.dur, self.sfx = dur, sfx
        self.html, self.js = [], []
        self.n = 0
        self.track = 1

    def _clip(self, bid, start, end, style, inner, extra=""):
        start, end = max(0.0, start), min(self.dur, end)
        self.html.append(
            f'<div id="{bid}" class="clip beat" data-start="{start:.3f}" data-duration="{end - start:.3f}" '
            f'data-track-index="{self.track}" style="{style}"{extra}>\n      {inner}\n    </div>')
        self.track = self.track % 6 + 1
        return start, end

    def _pos(self, w=1000):
        return f"left: {(W - w) // 2}px; width: {w}px; bottom: {self.BOTTOM}px"

    def _enter_exit(self, sel, s, e, rot=-1.0, whoosh=0.2):
        self.js.append(f'tl.fromTo("{sel}", {{ y: 70, scale: 0.92, rotation: {rot - 5} }}, '
                       f'{{ y: 0, scale: 1, rotation: {rot}, duration: 0.55, ease: "back.out(1.5)" }}, {s:.3f});')
        self.js.append(f'tl.fromTo("{sel}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.18, ease: "power2.out" }}, {s:.3f});')
        self.js.append(f'tl.to("{sel}", {{ opacity: 0, y: 30, duration: 0.22, ease: "power2.in" }}, {e - 0.24:.3f});')
        self.sfx.add(s, "whoosh_short", whoosh)

    def sticker(self, start, end, icon, text, color, w=None, size=40, rot=-1.5):
        self.n += 1
        bid = f"bt-st{self.n}"
        inner = (f'<div id="{bid}-in" class="sticker" style="background: {color}"><span class="st-icon">{icon}</span>'
                 f'<span class="st-text" style="font-size: {size}px">{text}</span></div>')
        s, e = self._clip(bid, start, end, self._pos(w or 900), inner)
        self._enter_exit(f"#{bid}-in", s, e, rot)

    def chips(self, start, end, title, items, accent, ink, rot=-1.0):
        """items: (time, text). Chips pop in as the words are said."""
        self.n += 1
        bid = f"bt-ch{self.n}"
        rows = "".join(f'<span id="{bid}-c{k}" class="chip">{esc(text)}</span>' for k, (t, text) in enumerate(items))
        inner = (f'<div id="{bid}-in" class="cc" style="border-top-color: {accent}"><div class="cc-title" style="color: {ink}">{title}</div>'
                 f'<div class="chips">{rows}</div></div>')
        s, e = self._clip(bid, start, end, self._pos(), inner)
        self._enter_exit(f"#{bid}-in", s, e, rot)
        for k, (t, text) in enumerate(items):
            self.js.append(f'tl.set("#{bid}-c{k}", {{ display: "inline-flex" }}, {t:.3f});')
            self.js.append(f'tl.fromTo("#{bid}-c{k}", {{ opacity: 0, scale: 0.6 }}, '
                           f'{{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)" }}, {t:.3f});')
            self.sfx.add(t, "pop" if k % 2 == 0 else "pop_high", 0.22)

    def quote(self, start, end, text, who, accent, ink, size=46, rot=-1.0):
        self.n += 1
        bid = f"bt-qt{self.n}"
        inner = (f'<div id="{bid}-in" class="cc quote" style="border-top-color: {accent}"><div class="qm" style="color: {accent}">&ldquo;</div>'
                 f'<div class="qt" style="font-size: {size}px">{text}</div><div class="qw" style="color: {ink}">{who}</div></div>')
        s, e = self._clip(bid, start, end, self._pos(), inner)
        self._enter_exit(f"#{bid}-in", s, e, rot)

    def stat(self, start, end, icon, big, label, accent, ink, t_big=None, rot=-1.0):
        self.n += 1
        bid = f"bt-sx{self.n}"
        inner = (f'<div id="{bid}-in" class="cc stat" style="border-top-color: {accent}"><div id="{bid}-big" class="big" style="color: {ink}">'
                 f'{icon} {big}</div><div class="lbl">{label}</div></div>')
        s, e = self._clip(bid, start, end, self._pos(760), inner)
        self._enter_exit(f"#{bid}-in", s, e, rot)
        tb = t_big if t_big is not None else s + 0.25
        self.js.append(f'tl.fromTo("#{bid}-big", {{ scale: 1.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "power4.out" }}, {tb:.3f});')
        self.sfx.add(tb, "thud", 0.2)

    def confetti(self, t, x, y, n=30, spread=360, seed=1, dur=1.5, bias=0.0, gain=0.25):
        self.n += 1
        bid = f"bt-cf{self.n}"
        rnd = random.Random(seed)
        colors = [ROSE, ORANGE, GOLD, AQUA, BLUE, MAGENTA, CREAM, PEACH]
        parts, params = [], []
        for k in range(n):
            wpx, hpx = rnd.choice([(12, 20), (10, 10), (14, 8), (8, 18)])
            radius = "50%" if wpx == hpx else "3px"
            parts.append(f'<span id="{bid}-p{k}" class="cf" style="width: {wpx}px; height: {hpx}px; '
                         f'background: {colors[k % len(colors)]}; border-radius: {radius}"></span>')
            ang = max(-1.0, min(1.0, rnd.uniform(-1, 1) * (1 - abs(bias)) + bias))
            params.append([round(ang * spread, 1), round(-rnd.uniform(200, 440), 1), round(rnd.uniform(380, 700), 1),
                           round(rnd.uniform(-540, 540), 1), round(rnd.uniform(0, 0.12), 3)])
        inner = f'<div id="{bid}-in" class="cf-origin">' + "".join(parts) + "</div>"
        s, e = self._clip(bid, t, t + dur, f"left: {x}px; top: {y}px; width: 2px; height: 2px", inner, extra=" data-layout-ignore")
        self.js.append(
            f"[{','.join(json.dumps(p) for p in params)}].forEach(function (p, k) {{\n"
            f'      var el = "#{bid}-p" + k;\n'
            f"      tl.fromTo(el, {{ x: 0, y: 0, rotation: 0, opacity: 1, scale: 0.4 }},\n"
            f'        {{ x: p[0], rotation: p[3], scale: 1, duration: {dur - 0.1:.2f}, ease: "power2.out" }}, {s:.3f} + p[4]);\n'
            f'      tl.to(el, {{ y: p[1], duration: 0.45, ease: "power2.out" }}, {s:.3f} + p[4]);\n'
            f'      tl.to(el, {{ y: p[1] + p[2], duration: {dur - 0.55:.2f}, ease: "power2.in" }}, {s:.3f} + p[4] + 0.45);\n'
            f'      tl.to(el, {{ opacity: 0, duration: 0.3, ease: "power1.in" }}, {s + dur - 0.4:.3f});\n'
            f"    }});")
        self.sfx.add(s, "crinkle", gain)


BEATS_CSS = """
    #root {
      position: absolute;
      inset: 0;
    }
    .beat {
      position: absolute;
    }
    .sticker {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 16px;
      padding: 18px 26px;
      border-radius: 26px;
      color: #ffffff;
      box-shadow: 0 14px 34px rgba(91, 19, 78, 0.35), 0 0 0 5px __CREAM__;
    }
    .st-icon {
      font-size: 60px;
      line-height: 1;
    }
    .st-text {
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      line-height: 1.14;
    }
    .st-text em {
      font-family: "Playfair Display", serif;
      font-style: normal;
      font-weight: 800;
    }
    .cc {
      position: relative;
      padding: 20px 26px 22px;
      border-radius: 28px;
      background: #fffdf8;
      color: __PLUM__;
      border-top: 14px solid __ROSE__;
      box-shadow: 0 16px 40px rgba(91, 19, 78, 0.38);
    }
    .cc-title {
      font-family: "Playfair Display", serif;
      font-style: normal;
      font-weight: 800;
      font-size: 46px;
      line-height: 1.05;
      padding-bottom: 10px;
      margin-bottom: 10px;
      border-bottom: 3px dotted rgba(91, 19, 78, 0.28);
    }
    .chips {
      display: flex;
      flex-wrap: wrap;
      gap: 8px 12px;
    }
    .chip {
      display: none;
      align-items: center;
      padding: 8px 22px 10px;
      border-radius: 999px;
      background: __BLUSH__;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 36px;
      line-height: 1.1;
    }
    .stat {
      text-align: center;
    }
    .stat .big {
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 110px;
      line-height: 1.22;
    }
    .stat .lbl {
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 34px;
      line-height: 1.15;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .quote .qm {
      position: absolute;
      left: 18px;
      top: -26px;
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 150px;
      line-height: 1;
    }
    .quote .qt {
      padding-top: 44px;
      font-family: "Playfair Display", serif;
      font-style: normal;
      font-weight: 800;
      line-height: 1.12;
    }
    .quote .qt em {
      font-style: normal;
    }
    .quote .qw {
      margin-top: 10px;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 28px;
      letter-spacing: 0.06em;
      text-transform: uppercase;
    }
    .cf-origin {
      position: absolute;
      left: 0;
      top: 0;
    }
    .cf {
      position: absolute;
      left: -6px;
      top: -6px;
      opacity: 0;
    }
"""


def write_beats(cfg, out, beats):
    css = tpl(BEATS_CSS, PLUM=PLUM, ROSE=ROSE, CREAM=CREAM, BLUSH=BLUSH)
    page = tpl("""<template>
  <style>__CSS__  </style>
  <div id="root" data-composition-id="beats" data-width="1080" data-height="1920">
    __HTML__
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    __JS__
    window.__timelines["beats"] = tl;
  </script>
</template>
""", CSS=css, HTML="\n    ".join(beats.html).strip(), JS="\n    ".join(beats.js).strip())
    open(os.path.join(out, "compositions", "beats.html"), "w").write(page)


# --------------------------------------------------------------------------- sting + CTA

def write_sting(cfg, out):
    page = tpl("""<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
      overflow: hidden;
    }
    #st-bg {
      position: absolute;
      inset: 0;
      background: __PLUM__;
    }
    #st-glow {
      position: absolute;
      inset: 0;
      background:
        radial-gradient(800px 700px at 85% 15%, rgba(222, 99, 132, 0.55), rgba(91, 19, 78, 0) 70%),
        radial-gradient(760px 700px at 10% 90%, rgba(230, 113, 51, 0.35), rgba(91, 19, 78, 0) 70%);
    }
    #st-card {
      position: absolute;
      left: 110px;
      top: 330px;
      width: 860px;
      height: 280px;
      border-radius: 40px;
      background: __CREAM__;
      box-shadow: 0 30px 70px rgba(0, 0, 0, 0.35);
    }
    #st-logo {
      position: absolute;
      left: 150px;
      top: 360px;
      width: 780px;
      height: auto;
    }
    #st-recap {
      position: absolute;
      left: 0;
      width: 1080px;
      top: 700px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 40px;
      letter-spacing: 0.3em;
      color: __PEACH__;
    }
    #st-title {
      position: absolute;
      left: 40px;
      width: 1000px;
      top: 790px;
      text-align: center;
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 104px;
      line-height: 1.0;
      color: #ffffff;
    }
    #st-title em {
      font-style: normal;
      color: __PEACH__;
    }
    #st-ep {
      position: absolute;
      left: 0;
      width: 1080px;
      top: 1130px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 38px;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: __CREAM__;
    }
  </style>
  <div id="root" data-composition-id="sting" data-width="1080" data-height="1920">
    <div id="st-bg" class="clip" data-start="0" data-duration="__LEN__" data-layout-ignore></div>
    <div id="st-glow" class="clip" data-start="0" data-duration="__LEN__" data-layout-ignore></div>
    <div id="st-content" class="clip" data-start="0" data-duration="__LEN__">
      <div id="st-card" data-layout-ignore></div>
      <img id="st-logo" src="assets/logo.png" alt="HOPE Chat Live" />
      <div id="st-recap">THE RECAP</div>
      <div id="st-title">The Art of<br /><em>Reinvention</em></div>
      <div id="st-ep">Season 4 &middot; Episode 9</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    // frame 0 is the thumbnail: title, logo and episode are already on screen; they just settle in
    tl.fromTo("#st-card", { y: 40, scale: 0.94 }, { y: 0, scale: 1, duration: 0.7, ease: "expo.out" }, 0);
    tl.fromTo("#st-logo", { scale: 0.94 }, { scale: 1, duration: 0.7, ease: "expo.out" }, 0);
    tl.fromTo("#st-recap", { y: 16 }, { y: 0, duration: 0.7, ease: "power3.out" }, 0.1);
    tl.fromTo("#st-title", { y: 30 }, { y: 0, duration: 0.7, ease: "expo.out" }, 0.1);
    tl.to("#st-content", { opacity: 0, y: -30, duration: 0.3, ease: "power2.in" }, __LEN__ - 0.45);
    window.__timelines["sting"] = tl;
  </script>
</template>
""", PLUM=PLUM, CREAM=CREAM, PEACH=PEACH, LEN=f"{STING:.3f}")
    open(os.path.join(out, "compositions", "sting.html"), "w").write(page)


def write_cta(cfg, out):
    t0 = cfg["dur"] - CTA_LEN
    page = tpl("""<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
      overflow: hidden;
    }
    #cta-wipe1,
    #cta-wipe2 {
      position: absolute;
      left: 0;
      top: 0;
      width: 1080px;
      height: 1920px;
    }
    #cta-wipe1 {
      background: __ROSE__;
    }
    #cta-wipe2 {
      background: __PLUM__;
    }
    #cta-glow {
      position: absolute;
      inset: 0;
      background:
        radial-gradient(800px 700px at 85% 12%, rgba(222, 99, 132, 0.5), rgba(91, 19, 78, 0) 70%),
        radial-gradient(760px 700px at 5% 95%, rgba(230, 113, 51, 0.3), rgba(91, 19, 78, 0) 70%);
    }
    #cta-card {
      position: absolute;
      left: 70px;
      top: 300px;
      width: 940px;
      height: 250px;
      border-radius: 40px;
      background: __CREAM__;
      box-shadow: 0 30px 70px rgba(0, 0, 0, 0.35);
    }
    #cta-logo {
      position: absolute;
      left: 140px;
      top: 326px;
      width: 800px;
      height: auto;
    }
    #cta-watch {
      position: absolute;
      left: 40px;
      width: 1000px;
      top: 630px;
      text-align: center;
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 108px;
      line-height: 1.02;
      color: #ffffff;
    }
    #cta-watch em {
      font-style: normal;
      color: __PEACH__;
    }
    #cta-ep {
      position: absolute;
      left: 60px;
      width: 960px;
      top: 880px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 34px;
      line-height: 1.3;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: __CREAM__;
    }
    #cta-btn {
      position: absolute;
      left: 150px;
      width: 780px;
      top: 1010px;
      height: 112px;
      border-radius: 56px;
      background: __ROSE__;
      box-shadow: 0 20px 44px rgba(0, 0, 0, 0.4);
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 18px;
      font-family: "Montserrat", sans-serif;
      font-weight: 900;
      font-size: 40px;
      color: #ffffff;
    }
    #cta-live {
      position: absolute;
      left: 0;
      width: 1080px;
      top: 1160px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 34px;
      color: __PEACH__;
    }
    #cta-web {
      position: absolute;
      left: 0;
      width: 1080px;
      top: 1232px;
      text-align: center;
      font-family: "Playfair Display", serif;
      font-style: normal;
      font-weight: 700;
      font-size: 46px;
      color: __CREAM__;
    }
  </style>
  <div id="root" data-composition-id="cta" data-width="1080" data-height="1920">
    <div id="cta-wipe1" class="clip" data-start="0" data-duration="__LEN__" data-layout-ignore></div>
    <div id="cta-wipe2" class="clip" data-start="0" data-duration="__LEN__" data-layout-ignore></div>
    <div id="cta-glow" class="clip" data-start="0" data-duration="__LEN__" data-layout-ignore></div>
    <div id="cta-content" class="clip" data-start="0" data-duration="__LEN__">
      <div id="cta-card" data-layout-ignore></div>
      <img id="cta-logo" src="assets/logo.png" alt="HOPE Chat Live" />
      <div id="cta-watch">Watch the <em>full conversation</em></div>
      <div id="cta-ep">Season 4 &middot; Episode 9<br />The Art of Reinvention</div>
      <div id="cta-btn"><span>&#9654;</span><span>Watch the live replay</span></div>
      <div id="cta-live">Streamed live on HOPE Chat Live</div>
      <div id="cta-web">myhopemag.com</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#cta-wipe1", { yPercent: 100 }, { yPercent: 0, duration: 0.42, ease: "power3.inOut" }, 0);
    tl.fromTo("#cta-wipe2", { yPercent: 100 }, { yPercent: 0, duration: 0.42, ease: "power3.inOut" }, 0.12);
    tl.fromTo("#cta-card", { opacity: 0, y: 60, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "expo.out" }, 0.4);
    tl.fromTo("#cta-logo", { opacity: 0, scale: 0.88 }, { opacity: 1, scale: 1, duration: 0.55, ease: "expo.out" }, 0.5);
    tl.fromTo("#cta-watch", { opacity: 0, y: 36, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, 0.8);
    tl.fromTo("#cta-ep", { opacity: 0 }, { opacity: 1, duration: 0.4, ease: "power2.out" }, 1.15);
    tl.fromTo("#cta-btn", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.6)" }, 1.4);
    tl.fromTo("#cta-live", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 1.8);
    tl.fromTo("#cta-web", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 2.1);
    window.__timelines["cta"] = tl;
  </script>
</template>
""", PLUM=PLUM, CREAM=CREAM, PEACH=PEACH, ROSE=ROSE, LEN=f"{CTA_LEN + 0.15:.3f}")
    open(os.path.join(out, "compositions", "cta.html"), "w").write(page)


# --------------------------------------------------------------------------- index.html

BUB_D = 250   # the host's circle, riding on the speaker frame's bottom-right corner (bigger than in the S4E8 recap, so her whole face reads)


def write_index(cfg, out):
    dur = cfg["dur"]
    bub_x, bub_y = CARD_X + CARD_W - BUB_D + 22, CARD_Y + CARD_H - BUB_D + 10
    bubble_js = ["tl.set(\"#bub\", { opacity: 0 }, 0);"]
    # the chapter-title card (write_chapters: the slam, `hold` s from each chapter's start) is wider than the space left
    # beside the circle, so the circle waits for it to fade out and pops in right after (otherwise it cuts the title short)
    slams = [(ch["t0"], ch["t0"] + max(1.4, 0.5 + 0.3 * len(ch["title"].split()) + 0.15)) for ch in cfg["chapters"]]
    windows = []
    for a, b in cfg.get("bubble", []):      # (start, end) while the guest is on the big frame, minus the title cards inside it
        cur = a
        for s0, s1 in slams:
            if s1 <= cur or s0 >= b:
                continue
            if s0 - cur > 0.5:              # the circle runs until the title card opens
                windows.append((cur, s0))
            cur = max(cur, s1 + 0.25)       # the title card fades over 0.3 s after `hold`; the circle pops in once it is gone
        if b - cur > 0.5:
            windows.append((cur, b))
    for a, b in windows:                    # the host's face pops in, and out again
        bubble_js.append(f'tl.fromTo("#bub", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.2)" }}, {a + 0.05:.3f});')
        bubble_js.append(f'tl.to("#bub", {{ opacity: 0, scale: 0.8, duration: 0.2, ease: "power2.in" }}, {b - 0.2:.3f});')
    # the speaker frame: one montage video (already cropped and cut), shown in a rounded card
    punches = []
    for t_in, t_out, scale in cfg.get("punches", []):
        punches.append(f'tl.set("#cam", {{ scale: {scale} }}, {t_in:.3f});')
        punches.append(f'tl.to("#cam", {{ scale: 1, duration: 0.5, ease: "power2.inOut" }}, {t_out:.3f});')

    def host(cid, start, duration, z, kind="graphics"):
        return (f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" '
                f'data-start="{start:.3f}" data-duration="{duration:.3f}" data-track-index="{z + 10}" '
                f'data-track-kind="{kind}" data-width="1080" data-height="1920" style="z-index: {z}"></div>')

    first = cfg["chapters"][0]["t0"]
    last_end = cfg["chapters"][-1]["t1"]
    page = tpl("""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
      }
      html,
      body {
        margin: 0;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: __PLUM__;
      }
      #frame {
        position: absolute;
        left: __CX__px;
        top: __CY__px;
        width: __CW__px;
        height: __CH__px;
        border-radius: 28px;
        overflow: hidden;
        background: #1b0c18;
        box-shadow: 0 20px 48px rgba(0, 0, 0, 0.35), 0 0 0 6px __CREAM__;
        z-index: 2;
      }
      #cam {
        position: absolute;
        inset: 0;
        transform-origin: 50% 40%;
      }
      #cam video {
        position: absolute;
        left: 0;
        top: 0;
        width: __CW__px;
        height: __CH__px;
        object-fit: cover;
      }
      #bub {
        position: absolute;
        left: __BX__px;
        top: __BY__px;
        width: __BD__px;
        height: __BD__px;
        border-radius: 50%;
        z-index: 6;
        background: #1b0c18;
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45), 0 0 0 6px __CREAM__;
        opacity: 0;
      }
      #bubcam {
        position: absolute;
        inset: 0;
        border-radius: 50%;
        overflow: hidden;
      }
      #bubcam video {
        position: absolute;
        left: 0;
        top: 0;
        width: __BD__px;
        height: __BD__px;
        object-fit: cover;
      }
      #bubtag {
        position: absolute;
        left: 50%;
        bottom: -16px;
        transform: translateX(-50%);
        height: 38px;
        padding: 0 18px;
        border-radius: 18px;
        background: __PLUM__;
        color: __CREAM__;
        display: flex;
        align-items: center;
        font-family: "Montserrat", sans-serif;
        font-weight: 800;
        font-size: 24px;
        letter-spacing: 0.06em;
        white-space: nowrap;
      }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-width="1080" data-height="1920">
      __BACKDROP__

      <div id="frame">
        <div id="cam">
          <video id="v-montage" class="clip" src="assets/montage.mp4" playsinline data-has-audio="true"
            data-start="__FIRST__" data-duration="__MONTAGE__" data-track-index="1"></video>
        </div>
      </div>

      <div id="bub">
        <div id="bubcam">
          <video id="v-andrea" class="clip" src="assets/andrea.mp4" muted playsinline
            data-start="__FIRST__" data-duration="__MONTAGE__" data-track-index="2"></video>
        </div>
        <div id="bubtag">__BUBNAME__</div>
      </div>

      __CHAPTERS__
      __BEATS__
      __CAPTIONS__
      __STING__
      __CTA__

      <audio id="music" src="assets/music.m4a" data-start="0" data-duration="__DUR__" data-volume="__MUSIC_VOL__" data-track-index="3"></audio>
      <audio id="sfx" src="assets/sfx.m4a" data-start="0" data-duration="__DUR__" data-volume="0.3" data-track-index="4"></audio>
    </div>

    <script>
      const tl = gsap.timeline({ paused: true });
      tl.set("#cam", { scale: 1 }, 0);
      __BUBBLE__
      __PUNCHES__
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""", PLUM=PLUM, CX=CARD_X, CY=CARD_Y, CW=CARD_W, CH=CARD_H, CREAM=CREAM, DUR=f"{dur:.3f}",
        FIRST=f"{first:.3f}", MONTAGE=f"{cfg['montage_dur']:.3f}", MUSIC_VOL=cfg.get("music_vol", 0.4),
        BACKDROP=host("backdrop", 0, dur, 0),
        CHAPTERS=host("chapters", 0, dur, 5),
        BEATS=host("beats", 0, dur, 6),
        CAPTIONS=host("captions", 0, dur, 7, kind="captions"),
        STING=host("sting", 0, STING, 9),
        CTA=host("cta", dur - CTA_LEN - 0.15, CTA_LEN + 0.15, 9),
        BX=bub_x, BY=bub_y, BD=BUB_D, BUBNAME=cfg.get("bubble_name", "ANDREA"), BUBBLE="\n      ".join(bubble_js),
        PUNCHES="\n      ".join(punches))
    open(os.path.join(out, "index.html"), "w").write(page)
