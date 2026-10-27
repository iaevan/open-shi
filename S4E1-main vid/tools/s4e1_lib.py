"""Scene generators for the S4E1 shorts (HyperFrames projects, 1080x1920).

The look: cream paper, the HOPE magazine palette, Playfair headlines, two portrait speaker cards,
highlighter-style captions, and one accent colour per Short. Templates use __NAME__ placeholders
(not f-strings) so CSS and JS braces stay readable.
"""
import html
import json
import math
import os
import random

W, H = 1080, 1920

# --- HOPE magazine editorial palette (brand guide) -------------------------------------------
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
MINT = "#C1E1DC"
SKY = "#BFD4FA"
ORCHID = "#E2AED1"
BLUSH = "#D8939C"

# --- stage geometry -----------------------------------------------------------------------------
CARD_W, CARD_H = 488, 645
CARD_Y = 500
CARD_X = {"host": 40, "guest": 552}
CAP_TOP, CAP_H = 1172, 160  # caption band (cream), inside the Shorts safe area
END_CARD = 3.4
HEADER_Y = 176


def tpl(s, **kw):
    for k, v in kw.items():
        s = s.replace(f"__{k}__", str(v))
    return s


def esc(s):
    return html.escape(s, quote=False)


# --------------------------------------------------------------------------- words and captions

def local_words(all_words, ranges, fixes=None):
    """Words inside the clip's ranges [(a, b), ...] (global s), on a clip-local clock with the ranges joined."""
    out, off = [], 0.0
    for a, b in ranges:
        for w in all_words:
            if w["start"] >= a - 0.001 and w["start"] < b - 0.2:  # a word's tail may run past the cut; its start decides
                out.append({"text": w["text"], "start": round(w["start"] - a + off, 3),
                            "end": round(min(w["end"], b) - a + off, 3)})
        off += b - a
    for k, w in enumerate(out):
        for bad, good in (fixes or {}).items():
            if w["text"].strip(".,?!").lower() == bad.lower():
                tail = w["text"][len(w["text"].rstrip(".,?!")):]
                out[k]["text"] = good + tail
    return out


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


def build_groups(words, heroes, max_words=4, max_chars=26):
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
                    or w["start"] - prev["end"] > 0.35 or i in hero_idx):
                flush()
        cur.append(i)
        i += 1
    flush()
    for gi, g in enumerate(groups):
        first, last = words[g["s"]], words[g["e"]]
        nxt = words[groups[gi + 1]["s"]]["start"] if gi + 1 < len(groups) else last["end"] + 1.0
        g["start"] = round(max(0.12, first["start"] - 0.05), 3)
        end = min(nxt - 0.04, last["end"] + (0.9 if g["hero"] else 0.55))
        if end - g["start"] < 0.45:
            end = min(nxt - 0.04, g["start"] + 0.45)
        g["end"] = round(end, 3)
    return groups


# --------------------------------------------------------------------------- sfx collector

class Sfx:
    def __init__(self):
        self.events = []

    def add(self, t, name, gain):
        self.events.append((round(max(0.0, t), 3), name, gain))


# --------------------------------------------------------------------------- scene files

def write_backdrop(cfg, out):
    page = tpl("""<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
      overflow: hidden;
      background: __CREAM__;
    }
    #bd-wash {
      position: absolute;
      inset: 0;
      background:
        radial-gradient(760px 620px at 100% 14%, __TINT__ 0%, rgba(246, 243, 233, 0) 70%),
        radial-gradient(640px 560px at 0% 62%, rgba(226, 174, 209, 0.38) 0%, rgba(246, 243, 233, 0) 70%);
    }
    #bd-hope {
      position: absolute;
      left: -34px;
      top: 1130px;
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 420px;
      line-height: 1;
      letter-spacing: -0.02em;
      color: __PLUM__;
      opacity: 0.045;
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
      background: __ACCENT__;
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
      font-style: italic;
      font-weight: 700;
      font-size: 44px;
      color: __PEACH__;
    }
    #hd-logo {
      position: absolute;
      left: 40px;
      top: __HEADER_Y__px;
      width: 300px;
      height: auto;
    }
    #hd-text {
      position: absolute;
      left: 372px;
      top: __HEADER_Y__px;
      width: 668px;
      height: 84px;
      border-radius: 18px;
      background: __PLUM__;
      padding: 8px 20px;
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
      line-height: 1.18;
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
  <div id="root" data-composition-id="backdrop" data-width="1080" data-height="1920" data-no-timeline>
    <div id="bd-wash" data-layout-ignore></div>
    <div id="bd-hope" data-layout-ignore>HOPE</div>
    <div id="bd-floor" data-layout-ignore></div>
    <div id="bd-floor-line" data-layout-ignore></div>
    <div id="bd-tag" data-layout-allow-caption-zone>REAL CONVERSATIONS. BOLDER WOMEN.</div>
    <div id="bd-sub" data-layout-allow-caption-zone>HOPE Chat Live &middot; The Art of Living Well</div>
    <img id="hd-logo" src="assets/logo.png" alt="HOPE Chat Live" />
    <div id="hd-text">
      <div class="hd-l1">Season 4 &middot; The Art of Living Well</div>
      <div class="hd-l2">Episode 1 &middot; The Art of Healing</div>
    </div>
  </div>
</template>
""", CREAM=CREAM, PLUM=PLUM, PEACH=PEACH, ACCENT=cfg["accent"], TINT=cfg["tint"], HEADER_Y=HEADER_Y)
    open(os.path.join(out, "compositions", "backdrop.html"), "w").write(page)


def write_hook(cfg, out):
    dur = cfg["dur"]
    l1, l2 = cfg["hook"]
    variables = json.dumps([
        {"id": "hookLine1", "type": "string", "label": "Hook line 1", "default": l1},
        {"id": "hookAccent", "type": "string", "label": "Hook accent words", "default": l2},
    ])
    page = tpl("""<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
    }
    #hk-block {
      position: absolute;
      left: 40px;
      width: 1000px;
      top: 296px;
      height: 176px;
      display: flex;
      flex-direction: column;
      justify-content: center;
    }
    #hk-l1,
    #hk-l2 {
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: __SIZE__px;
      line-height: 1.04;
      color: __PLUM__;
      letter-spacing: -0.01em;
    }
    #hk-l2 {
      position: relative;
      align-self: flex-start;
      font-style: italic;
      color: __INK__;
    }
    #hk-mark {
      position: absolute;
      left: -10px;
      right: -10px;
      bottom: 6px;
      height: 22px;
      border-radius: 11px;
      background: __TINT__;
      z-index: 0;
      transform-origin: 0% 50%;
    }
    #hk-l2 .hk-txt {
      position: relative;
      z-index: 1;
    }
    #hk-track {
      position: absolute;
      left: 40px;
      top: 268px;
      width: 1000px;
      height: 8px;
      border-radius: 4px;
      background: rgba(91, 19, 78, 0.13);
    }
    #hk-fill {
      position: absolute;
      left: 0;
      top: 0;
      width: 1000px;
      height: 8px;
      border-radius: 4px;
      background: __ACCENT__;
      transform-origin: 0% 50%;
    }
  </style>
  <div id="root" data-composition-id="hook" data-width="1080" data-height="1920"
    data-composition-variables='__VARS__'>
    <div id="hk-track" class="clip" data-start="0" data-duration="__DUR__" data-layout-ignore><div id="hk-fill"></div></div>
    <div id="hk-block" class="clip" data-start="0" data-duration="__DUR__">
      <div id="hk-l1" data-var-text="hookLine1">__L1__</div>
      <div id="hk-l2"><span id="hk-mark" data-layout-ignore></span><span class="hk-txt" data-var-text="hookAccent">__L2__</span></div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    // frame 0 is the thumbnail: headline already on screen; the marker sweeps in and the progress bar runs
    tl.fromTo("#hk-mark", { scaleX: 0 }, { scaleX: 1, duration: 0.55, ease: "power3.out" }, 0.25);
    tl.fromTo("#hk-fill", { scaleX: 0.0 }, { scaleX: 1, duration: __DUR__, ease: "none" }, 0);
    window.__timelines["hook"] = tl;
  </script>
</template>
""", PLUM=PLUM, ACCENT=cfg["accent"], INK=cfg["ink"], TINT=cfg["tint"], VARS=variables.replace("'", "&#39;"),
        DUR=f"{dur:.3f}", L1=esc(l1), L2=esc(l2), SIZE=cfg.get("hook_size", 74))
    open(os.path.join(out, "compositions", "hook.html"), "w").write(page)


def write_speaker(cfg, out):
    """Active-speaker rings, name tags and a veil over whoever is listening."""
    segs = cfg["speakers"]  # [(start, end, "host"|"guest")]
    js = []
    first = segs[0][2]
    for k in range(1, len(segs)):
        t, who = segs[k][0], segs[k][2]
        other = "guest" if who == "host" else "host"
        js.append(f'tl.to("#sp-{who}-ring", {{ opacity: 1, duration: 0.2, ease: "power2.out" }}, {t:.3f});')
        js.append(f'tl.to("#sp-{other}-ring", {{ opacity: 0, duration: 0.2, ease: "power2.out" }}, {t:.3f});')
        js.append(f'tl.to("#sp-{who}-veil", {{ opacity: 0, duration: 0.25, ease: "power2.out" }}, {t:.3f});')
        js.append(f'tl.to("#sp-{other}-veil", {{ opacity: 0.22, duration: 0.25, ease: "power2.out" }}, {t:.3f});')
        js.append(f'tl.to("#sp-{who}-tag", {{ backgroundColor: "{cfg["accent"]}", duration: 0.2 }}, {t:.3f});')
        js.append(f'tl.to("#sp-{other}-tag", {{ backgroundColor: "{PLUM}", duration: 0.2 }}, {t:.3f});')
    if not js:  # one speaker throughout: a gentle pulse on the ring keeps the card alive without moving it
        js.append('tl.fromTo("#sp-guest-ring", { opacity: 0.75 }, { opacity: 1, duration: 0.6, ease: "power2.out" }, 0.3);')

    def init(who):
        on = who == first
        return (f'opacity: {1 if on else 0}', f'opacity: {0 if on else 0.22}', f'background-color: {cfg["accent"] if on else PLUM}')

    hr, hv, ht = init("host")
    gr, gv, gt = init("guest")
    page = tpl("""<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
    }
    .sp-ring {
      position: absolute;
      top: __CY__px;
      width: __CW__px;
      height: __CH__px;
      border-radius: 30px;
      border: 8px solid __ACCENT__;
      box-shadow: 0 0 0 4px __CREAM__, 0 18px 40px rgba(91, 19, 78, 0.32);
    }
    .sp-veil {
      position: absolute;
      top: __CY__px;
      width: __CW__px;
      height: __CH__px;
      border-radius: 30px;
      background: __CREAM__;
    }
    .sp-tag {
      position: absolute;
      top: __TAGY__px;
      height: 46px;
      padding: 0 18px;
      border-radius: 23px;
      display: flex;
      align-items: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 28px;
      letter-spacing: 0.04em;
      color: __CREAM__;
      white-space: nowrap;
    }
  </style>
  <div id="root" data-composition-id="speaker" data-width="1080" data-height="1920">
    <div id="sp-host-veil" class="sp-veil" style="left: __HX__px; __HV__" data-layout-ignore></div>
    <div id="sp-guest-veil" class="sp-veil" style="left: __GX__px; __GV__" data-layout-ignore></div>
    <div id="sp-host-ring" class="sp-ring" style="left: __HX__px; __HR__" data-layout-ignore></div>
    <div id="sp-guest-ring" class="sp-ring" style="left: __GX__px; __GR__" data-layout-ignore></div>
    <div id="sp-host-tag" class="sp-tag" style="left: __HTX__px; __HT__">CHERYL PULLINS &middot; HOST</div>
    <div id="sp-guest-tag" class="sp-tag" style="left: __GTX__px; __GT__">DR. LINJO &middot; GUEST</div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    __JS__
    window.__timelines["speaker"] = tl;
  </script>
</template>
""", CY=CARD_Y - 4, CW=CARD_W, CH=CARD_H, ACCENT=cfg["accent"], CREAM=CREAM,
        TAGY=CARD_Y + 18, HX=CARD_X["host"], GX=CARD_X["guest"], HTX=CARD_X["host"] + 16, GTX=CARD_X["guest"] + 16,
        HR=hr, HV=hv, HT=ht, GR=gr, GV=gv, GT=gt, JS="\n    ".join(js))
    open(os.path.join(out, "compositions", "speaker.html"), "w").write(page)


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
      max-width: 1000px;
    }
    .caption-word {
      position: relative;
      display: inline-block;
      margin: 0 3px;
      padding: 0 12px 4px;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      line-height: 1.2;
      color: __PLUM__;
    }
    .cw-bg {
      position: absolute;
      inset: 2px 0 0 0;
      border-radius: 14px;
      background: __HL__;
      transform-origin: 0% 50%;
    }
    .cw-t {
      position: relative;
    }
    .hero .caption-line {
      padding: 10px 30px 16px;
      border-radius: 26px;
      background: __PLUM__;
      box-shadow: 0 14px 34px rgba(91, 19, 78, 0.35);
    }
    .hero .caption-word {
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      color: __CREAM__;
      margin: 0 5px;
    }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
    <div id="cap-layer"></div>
  </div>
  <script>
    (function () {
      var TRANSCRIPT = __TRANSCRIPT__;
      var GROUPS = __GROUPS__;
      var ACCENT = "__ACCENT__";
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
          ? fit(text, 800, "italic", "'Playfair Display'", 84, 840)
          : fit(text, 800, "normal", "Montserrat", 66, 930);
        ws.forEach(function (w, k) {
          var wi = g.s + k;
          var word = document.createElement("span");
          word.className = "caption-word";
          word.id = "cw-" + wi;
          word.style.fontSize = size + "px";
          if (!g.hero) {
            var bg = document.createElement("span");
            bg.className = "cw-bg";
            bg.id = "cw-bg-" + wi;
            word.appendChild(bg);
          }
          var t = document.createElement("span");
          t.className = "cw-t";
          t.id = "cw-t-" + wi;
          t.textContent = w.text;
          word.appendChild(t);
          line.appendChild(word);
        });
        layer.appendChild(groupEl);
        tl.set(groupEl, { visibility: "visible" }, g.start);
        if (g.hero) {
          tl.fromTo(groupEl, { opacity: 0 }, { opacity: 1, duration: 0.1, ease: "power2.out" }, g.start);
          tl.fromTo(line, { scale: 0.6, rotation: 4 },
            { scale: 1, rotation: -1.5, duration: 0.5, ease: "back.out(1.6)" }, g.start);
        } else {
          tl.fromTo(groupEl, { opacity: 0 }, { opacity: 1, duration: 0.1, ease: "power2.out" }, g.start);
          tl.fromTo(line, { y: 16 }, { y: 0, duration: 0.22, ease: "power3.out" }, g.start);
        }
        ws.forEach(function (w, k) {
          var wi = g.s + k;
          var next = k + 1 < ws.length ? ws[k + 1].start : g.end - 0.12;
          if (g.hero) {
            tl.fromTo("#cw-" + wi, { scale: 1 }, { scale: 1.08, duration: 0.09, ease: "power2.out", yoyo: true, repeat: 1 }, w.start);
          } else {
            tl.fromTo("#cw-bg-" + wi, { opacity: 0, scaleX: 0.3 },
              { opacity: 1, scaleX: 1, duration: 0.12, ease: "power2.out" }, w.start);
            tl.to("#cw-bg-" + wi, { opacity: 0, duration: 0.1, ease: "power2.in" }, Math.max(w.start + 0.12, next));
          }
        });
        tl.to(groupEl, { opacity: 0, duration: 0.12, ease: "power2.in" }, g.end - 0.12);
        tl.set(groupEl, { opacity: 0, visibility: "hidden" }, g.end);
      });
      window.__timelines["captions"] = tl;
    })();
  </script>
</template>
""", TOP=CAP_TOP, HGT=CAP_H, PLUM=PLUM, CREAM=CREAM, ACCENT=cfg["accent"], HL=cfg["hl"],
        TRANSCRIPT=transcript, GROUPS=groups_js)
    open(os.path.join(out, "compositions", "captions.html"), "w").write(page)


# --------------------------------------------------------------------------- callouts, stickers, confetti

class Beats:
    """Collects markup + timeline lines for callouts; every beat also registers its sound effects."""

    SLOT_X = {"L": CARD_X["host"] + 20, "R": CARD_X["guest"] + 20}
    SLOT_W = CARD_W - 40
    BOTTOM = H - (CARD_Y + CARD_H - 14)  # callouts hang from just above the card's bottom edge

    def __init__(self, dur, sfx, accent, ink, tint):
        self.dur, self.sfx = dur, sfx
        self.accent, self.ink, self.tint = accent, ink, tint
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

    def _pos(self, slot):
        if slot == "W":
            return f"left: 40px; width: 1000px; bottom: {self.BOTTOM}px"
        return f"left: {self.SLOT_X[slot]}px; width: {self.SLOT_W}px; bottom: {self.BOTTOM}px"

    def _enter_exit(self, sel, s, e, rot=-1.5, whoosh=0.26):
        self.js.append(
            f'tl.fromTo("{sel}", {{ y: 70, scale: 0.9, rotation: {rot - 6} }}, '
            f'{{ y: 0, scale: 1, rotation: {rot}, duration: 0.55, ease: "back.out(1.5)" }}, {s:.3f});')
        self.js.append(f'tl.fromTo("{sel}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.18, ease: "power2.out" }}, {s:.3f});')
        self.js.append(f'tl.to("{sel}", {{ opacity: 0, y: 30, duration: 0.22, ease: "power2.in" }}, {e - 0.24:.3f});')
        self.sfx.add(s, "whoosh_short", whoosh)

    def sticker(self, start, end, slot, icon, text, rot=-2, size=34):
        self.n += 1
        bid = f"bt-st{self.n}"
        inner = (f'<div id="{bid}-in" class="sticker"><span class="st-icon">{icon}</span>'
                 f'<span class="st-text" style="font-size: {size}px">{text}</span></div>')
        s, e = self._clip(bid, start, end, self._pos(slot), inner)
        self._enter_exit(f"#{bid}-in", s, e, rot)

    def listcard(self, start, end, slot, title, items, kind="steps", rot=-1.5, prefilled=0, footer=None):
        """items: (time, icon, text)."""
        self.n += 1
        bid = f"bt-ls{self.n}"
        rows = []
        for k, (t, icon, text) in enumerate(items):
            rows.append(f'<div id="{bid}-r{k}" class="row {kind}"><span class="ic">{icon}</span>'
                        f'<span class="tx">{text}</span></div>')
        foot = f'<div id="{bid}-ft" class="foot">{footer[1]}</div>' if footer else ""
        inner = f'<div id="{bid}-in" class="cc"><div class="cc-title">{title}</div>' + "".join(rows) + foot + "</div>"
        s, e = self._clip(bid, start, end, self._pos(slot), inner)
        self._enter_exit(f"#{bid}-in", s, e, rot)
        for k, (t, icon, text) in enumerate(items):
            if k < prefilled:
                continue
            if kind == "chip":
                self.js.append(f'tl.set("#{bid}-r{k}", {{ display: "inline-flex" }}, {t:.3f});')
                self.js.append(f'tl.fromTo("#{bid}-r{k}", {{ opacity: 0, scale: 0.6 }}, '
                               f'{{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)" }}, {t:.3f});')
            else:
                self.js.append(f'tl.fromTo("#{bid}-r{k}", {{ height: 0, opacity: 0, x: -24 }}, '
                               f'{{ height: "auto", opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }}, {t:.3f});')
                self.js.append(f'tl.fromTo("#{bid}-r{k} .ic", {{ scale: 0.3 }}, '
                               f'{{ scale: 1, duration: 0.45, ease: "back.out(2.2)" }}, {t:.3f});')
            self.sfx.add(t, "pop" if k % 2 == 0 else "pop_high", 0.22)
        if footer:
            self.js.append(f'tl.fromTo("#{bid}-ft", {{ opacity: 0, y: 10 }}, '
                           f'{{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, {footer[0]:.3f});')
            self.sfx.add(footer[0], "pop_high", 0.22)

    def stat(self, start, end, slot, big, label, t_big=None, rot=-1.5):
        self.n += 1
        bid = f"bt-sx{self.n}"
        inner = (f'<div id="{bid}-in" class="cc stat"><div id="{bid}-big" class="big">{big}</div>'
                 f'<div class="lbl">{label}</div></div>')
        s, e = self._clip(bid, start, end, self._pos(slot), inner)
        self._enter_exit(f"#{bid}-in", s, e, rot)
        tb = t_big if t_big is not None else s + 0.25
        self.js.append(f'tl.fromTo("#{bid}-big", {{ scale: 1.7, opacity: 0 }}, '
                       f'{{ scale: 1, opacity: 1, duration: 0.4, ease: "power4.out" }}, {tb:.3f});')
        self.sfx.add(tb, "thud", 0.2)

    def quote(self, start, end, slot, text, who, rot=-1.5, size=40):
        self.n += 1
        bid = f"bt-qt{self.n}"
        inner = (f'<div id="{bid}-in" class="cc quote"><div class="qm">&ldquo;</div>'
                 f'<div class="qt" style="font-size: {size}px">{text}</div><div class="qw">{who}</div></div>')
        s, e = self._clip(bid, start, end, self._pos(slot), inner)
        self._enter_exit(f"#{bid}-in", s, e, rot)

    def confetti(self, t, x, y, n=30, spread=360, seed=1, dur=1.7, bias=0.0, gain=0.3):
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
        s, e = self._clip(bid, t, t + dur, f"left: {x}px; top: {y}px; width: 2px; height: 2px", inner,
                          extra=" data-layout-ignore")
        self.js.append(
            f"[{','.join(json.dumps(p) for p in params)}].forEach(function (p, k) {{\n"
            f'      var el = "#{bid}-p" + k;\n'
            f"      tl.fromTo(el, {{ x: 0, y: 0, rotation: 0, opacity: 1, scale: 0.4 }},\n"
            f'        {{ x: p[0], rotation: p[3], scale: 1, duration: {dur - 0.1:.2f}, ease: "power2.out" }}, {s:.3f} + p[4]);\n'
            f'      tl.to(el, {{ y: p[1], duration: 0.45, ease: "power2.out" }}, {s:.3f} + p[4]);\n'
            f'      tl.to(el, {{ y: p[1] + p[2], duration: {dur - 0.55:.2f}, ease: "power2.in" }}, {s:.3f} + p[4] + 0.45);\n'
            f'      tl.to(el, {{ opacity: 0, duration: 0.35, ease: "power1.in" }}, {s + dur - 0.45:.3f});\n'
            f"    }});")
        self.sfx.add(s, "crinkle", gain)

    def confetti_pair(self, t, y=CAP_TOP - 40, **kw):
        self.confetti(t, 110, y, spread=250, bias=-0.6, **kw)
        self.confetti(t + 0.02, 970, y, spread=250, bias=0.6, seed=kw.get("seed", 1) + 100,
                      **{k: v for k, v in kw.items() if k != "seed"})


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
      gap: 14px;
      padding: 16px 22px;
      border-radius: 24px;
      background: __ACCENT__;
      color: #ffffff;
      box-shadow: 0 14px 34px rgba(91, 19, 78, 0.3);
    }
    .st-icon {
      font-size: 54px;
      line-height: 1;
    }
    .st-text {
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      line-height: 1.14;
    }
    .st-text em {
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
    }
    .cc {
      position: relative;
      padding: 18px 22px 18px;
      border-radius: 26px;
      background: #fffdf8;
      color: __PLUM__;
      border-top: 12px solid __ACCENT__;
      box-shadow: 0 16px 40px rgba(91, 19, 78, 0.34);
    }
    .cc-title {
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      font-size: 42px;
      line-height: 1.05;
      color: __INK__;
      padding-bottom: 10px;
      margin-bottom: 6px;
      border-bottom: 3px dotted rgba(91, 19, 78, 0.28);
    }
    .row {
      display: flex;
      align-items: center;
      gap: 14px;
      padding: 0;
      overflow: hidden;
      font-family: "Montserrat", sans-serif;
      font-weight: 700;
      font-size: 31px;
      line-height: 1.15;
    }
    .row .ic {
      flex: 0 0 auto;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 52px;
      height: 52px;
      margin: 7px 0;
      font-size: 36px;
    }
    .row .tx {
      padding: 7px 0;
    }
    .row.steps .ic {
      border-radius: 50%;
      background: __ACCENT__;
      color: #ffffff;
      font-weight: 900;
      font-size: 29px;
    }
    .row.chip {
      display: none;
      margin: 4px 6px 4px 0;
      padding: 6px 16px;
      border-radius: 999px;
      background: __TINT__;
      font-size: 30px;
    }
    .row.chip .ic {
      display: none;
    }
    .foot {
      margin-top: 8px;
      padding-top: 8px;
      border-top: 3px dotted rgba(91, 19, 78, 0.28);
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      font-size: 38px;
      color: __INK__;
    }
    .stat {
      text-align: center;
    }
    .stat .big {
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 120px;
      line-height: 1.22;
      color: __INK__;
    }
    .stat .lbl {
      margin-top: 4px;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 32px;
      line-height: 1.15;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .quote .qm {
      position: absolute;
      left: 16px;
      top: -22px;
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 140px;
      line-height: 1;
      color: __ACCENT__;
    }
    .quote .qt {
      padding-top: 40px;
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      line-height: 1.12;
    }
    .quote .qw {
      margin-top: 10px;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 28px;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: __INK__;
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
    css = tpl(BEATS_CSS, ACCENT=cfg["accent"], INK=cfg["ink"], TINT=cfg["tint"], PLUM=PLUM)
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


# --------------------------------------------------------------------------- end card

def write_endcard(cfg, out):
    total = END_CARD + 0.15
    page = tpl("""<template>
  <style>
    #root {
      position: absolute;
      inset: 0;
      overflow: hidden;
    }
    #ec-wipe1,
    #ec-wipe2 {
      position: absolute;
      left: 0;
      top: 0;
      width: 1080px;
      height: 1920px;
    }
    #ec-wipe1 {
      background: __ACCENT__;
    }
    #ec-wipe2 {
      background: __PLUM__;
    }
    #ec-content {
      position: absolute;
      left: 0;
      top: 0;
      width: 1080px;
      height: 1920px;
    }
    #ec-card {
      position: absolute;
      left: 70px;
      top: 330px;
      width: 940px;
      height: 760px;
      border-radius: 44px;
      background: __CREAM__;
      box-shadow: 0 30px 70px rgba(0, 0, 0, 0.35);
    }
    #ec-logo {
      position: absolute;
      left: 130px;
      top: 410px;
      width: 820px;
      height: auto;
    }
    #ec-season {
      position: absolute;
      left: 100px;
      width: 880px;
      top: 682px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 34px;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: __PLUM__;
    }
    #ec-ep {
      position: absolute;
      left: 100px;
      width: 880px;
      top: 744px;
      text-align: center;
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 800;
      font-size: 80px;
      line-height: 1.04;
      color: __INK__;
    }
    #ec-cta {
      position: absolute;
      left: 190px;
      width: 700px;
      top: 984px;
      height: 92px;
      border-radius: 46px;
      background: __PLUM__;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 14px;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 32px;
      color: __CREAM__;
    }
    #ec-real {
      position: absolute;
      left: 0;
      width: 1080px;
      top: 1160px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 34px;
      letter-spacing: 0.12em;
      color: __PEACH__;
    }
    #ec-web {
      position: absolute;
      left: 0;
      width: 1080px;
      top: 1230px;
      text-align: center;
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 700;
      font-size: 46px;
      color: __CREAM__;
    }
  </style>
  <div id="root" data-composition-id="endcard" data-width="1080" data-height="1920">
    <div id="ec-wipe1" class="clip" data-start="0" data-duration="__TOTAL__" data-layout-ignore></div>
    <div id="ec-wipe2" class="clip" data-start="0" data-duration="__TOTAL__" data-layout-ignore></div>
    <div id="ec-content" class="clip" data-start="0" data-duration="__TOTAL__">
      <div id="ec-card" data-layout-ignore></div>
      <img id="ec-logo" src="assets/logo.png" alt="HOPE Chat Live" />
      <div id="ec-season">Season 4 &middot; The Art of Living Well</div>
      <div id="ec-ep">Episode 1: The Art of Healing</div>
      <div id="ec-cta"><span>&#9654;</span><span>Watch the full episode</span></div>
      <div id="ec-real">REAL CONVERSATIONS. BOLDER WOMEN.</div>
      <div id="ec-web">myhopemag.com</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#ec-wipe1", { yPercent: 100 }, { yPercent: 0, duration: 0.42, ease: "power3.inOut" }, 0);
    tl.fromTo("#ec-wipe2", { yPercent: 100 }, { yPercent: 0, duration: 0.42, ease: "power3.inOut" }, 0.12);
    tl.fromTo("#ec-card", { opacity: 0, y: 60, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "expo.out" }, 0.4);
    tl.fromTo("#ec-logo", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.55, ease: "expo.out" }, 0.5);
    tl.fromTo("#ec-season", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 0.7);
    tl.fromTo("#ec-ep", { opacity: 0, y: 24, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, 0.8);
    tl.fromTo("#ec-cta", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.6)" }, 1.0);
    tl.fromTo("#ec-real", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 1.0);
    tl.fromTo("#ec-web", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 1.15);
    window.__timelines["endcard"] = tl;
  </script>
</template>
""", ACCENT=cfg["accent"], INK=cfg["ink"], PLUM=PLUM, CREAM=CREAM, PEACH=PEACH, TOTAL=f"{total:.3f}")
    open(os.path.join(out, "compositions", "endcard.html"), "w").write(page)


# --------------------------------------------------------------------------- index.html

def write_index(cfg, out):
    dur = cfg["dur"]
    total = dur + END_CARD
    punches = []
    for who, t_in, t_out, scale in cfg["punches"]:
        punches.append(f'tl.set("#cam-{who}", {{ scale: {scale} }}, {t_in:.3f});')
        punches.append(f'tl.to("#cam-{who}", {{ scale: 1, duration: 0.5, ease: "power2.inOut" }}, {t_out:.3f});')

    def host(cid, start, duration, z, kind="graphics", extra=""):
        return (f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" '
                f'data-start="{start}" data-duration="{duration:.3f}" data-track-index="{z + 10}" '
                f'data-track-kind="{kind}" data-width="1080" data-height="1920" style="z-index: {z}"{extra}></div>')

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
        background: __CREAM__;
      }
      .card {
        position: absolute;
        top: __CY__px;
        width: __CW__px;
        height: __CH__px;
        border-radius: 30px;
        overflow: hidden;
        background: #e9e3d6;
        box-shadow: 0 18px 40px rgba(91, 19, 78, 0.28), 0 0 0 4px __CREAM__;
        z-index: 2;
      }
      .cam {
        position: absolute;
        inset: 0;
        transform-origin: 50% 36%;
      }
      .cam video {
        position: absolute;
        left: 0;
        top: 0;
        width: __CW__px;
        height: __CH__px;
        object-fit: cover;
      }
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="__TOTAL__"
      data-width="1080"
      data-height="1920"
    >
      __BACKDROP__

      <div id="card-host" class="card" style="left: __HX__px">
        <div id="cam-host" class="cam">
          <video id="v-host" class="clip" src="assets/host.mp4" playsinline data-has-audio="true"
            data-start="0" data-duration="__DUR__" data-track-index="1"></video>
        </div>
      </div>
      <div id="card-guest" class="card" style="left: __GX__px">
        <div id="cam-guest" class="cam">
          <video id="v-guest" class="clip" src="assets/guest.mp4" playsinline muted
            data-start="0" data-duration="__DUR__" data-track-index="2"></video>
        </div>
      </div>

      __SPEAKER__
      __HOOK__
      __BEATS__
      __CAPTIONS__
      __ENDCARD__

      <audio id="music" src="assets/music.m4a" data-start="0" data-duration="__TOTAL__" data-volume="__MUSIC_VOL__" data-track-index="3"></audio>
      <audio id="sfx" src="assets/sfx.m4a" data-start="0" data-duration="__TOTAL__" data-volume="1" data-track-index="4"></audio>
    </div>

    <script>
      const tl = gsap.timeline({ paused: true });
      // punch-ins on emphasis: hard cut in, ease back out
      tl.set(["#cam-host", "#cam-guest"], { scale: 1 }, 0);
      __PUNCHES__
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""", CREAM=CREAM, CY=CARD_Y, CW=CARD_W, CH=CARD_H, HX=CARD_X["host"], GX=CARD_X["guest"],
        TOTAL=f"{total:.3f}", DUR=f"{dur:.3f}", MUSIC_VOL=cfg.get("music_vol", 0.2),
        BACKDROP=host("backdrop", 0, total, 0, extra=" data-no-timeline"),
        SPEAKER=host("speaker", 0, dur, 4),
        HOOK=host("hook", 0, dur, 5),
        BEATS=host("beats", 0, dur, 6),
        CAPTIONS=host("captions", 0, dur, 7, kind="captions"),
        ENDCARD=host("endcard", f"{dur - 0.15:.3f}", END_CARD + 0.15, 9),
        PUNCHES="\n      ".join(punches))
    open(os.path.join(out, "index.html"), "w").write(page)
