"""HyperFrames scenes for the S4E8 Shorts (1080x1920): the "Spotlight" layout.

    brand row                      y  268-326   (the end pill covers it for the last 2.6 s)
    hook headline                  y  342-590   frame 0 is the cover; it is re-hooked (swapped for a new line) at the turns of the story
    speaker card                   y  606-1036  whoever is talking, big (886 x 430); a cut + punch every take
    listener bubble                x 701-931, y 921-1151  the other person, round, overlapping the card's corner
    caption block                  y 1130-1420  big karaoke words, hero lines, Apple emoji stickers

Safe zone (Reels / Shorts): x 64-950, y 250-1520. Nothing but the background is drawn outside it.

Why this layout (vs the S4E4/S4E5 "Duet Sandwich"): the stacked tiles made both faces small. Here the speaker fills the frame width, the listener's
reaction stays on screen as a bubble, the captions are bigger and the headline changes with the story so the first line is not the only hook.
Templates use __NAME__ placeholders so CSS / JS braces stay readable.
"""
import html
import json
import os

W, H = 1080, 1920
CREAM = "#F6F3E9"
PLUM = "#5B134E"
DEEP = "#2E0A29"
MAGENTA = "#B9378D"
ROSE = "#DE6384"
ORANGE = "#E67133"
PEACH = "#FFAE82"
GOLD = "#C39540"
AQUA = "#59BFD8"

BIG_X, BIG_W, BIG_Y, BIG_H = 64, 886, 640, 430
BUB_X, BUB_Y, BUB_D = 650, 990, 300    # the listener's circle: the whole head reads, and it sits below the speaker's chin (overlapping only the big card's bottom-right corner), above the captions
CAP_Y, CAP_H = 1335, 185
HOOK_Y = 342
BRAND_Y = 268


def tpl(s, **kw):
    for k, v in kw.items():
        s = s.replace(f"__{k}__", str(v))
    return s


def esc(s):
    return html.escape(s, quote=False)


# ------------------------------------------------------------------------------------------------------------------ backdrop
def write_backdrop(cfg, out):
    dur = cfg["dur"]
    c1, c2 = cfg["color"], cfg["accent"]
    blobs = [("b1", c1, 760, -180, 120, 0.55), ("b2", ROSE, 700, 620, 1120, 0.35), ("b3", c1, 820, 340, 1650, 0.45), ("b4", PEACH, 520, 820, 380, 0.22)]
    blob_divs = [
        f'<div id="{i}" class="blob" style="width:{d}px;height:{d}px;left:{x}px;top:{y}px;background:radial-gradient(circle,{c} 0%,rgba(0,0,0,0) 68%);opacity:{o}"></div>'
        for i, c, d, x, y, o in blobs]
    js = []
    for k, (i, c, d, x, y, o) in enumerate(blobs):
        seg = 5.5 + k
        n = int(dur / seg) + 2
        js.append(f'tl.to("#{i}", {{ x: {(-1) ** k * 130}, y: {(-1) ** (k + 1) * 160}, scale: 1.18, duration: {seg}, ease: "sine.inOut", yoyo: true, repeat: {n} }}, 0);')
    sparks = []
    import random
    r = random.Random(cfg["id"] * 17)
    for k in range(16):
        x, y, s = r.randint(30, 1040), r.randint(300, 1850), r.choice([8, 10, 14])
        sparks.append(f'<div id="sp{k}" class="spark" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px"></div>')
        dur_k = r.uniform(5, 9)
        js.append(f'tl.fromTo("#sp{k}", {{ y: 0, opacity: 0 }}, {{ y: -{r.randint(140, 320)}, opacity: 0.85, duration: {dur_k:.2f}, ease: "sine.inOut", yoyo: true, repeat: {int(dur / dur_k) + 1} }}, {r.uniform(0, 3):.2f});')
    page = tpl("""<template>
  <style>
    #root { position: absolute; inset: 0; overflow: hidden; background: linear-gradient(180deg, __DEEP__ 0%, __PLUM__ 52%, __DEEP__ 100%); }
    .blob { position: absolute; border-radius: 50%; }
    .spark { position: absolute; border-radius: 50%; background: #fff; opacity: 0; box-shadow: 0 0 14px 4px rgba(255, 255, 255, 0.55); }
    #vig { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(20,0,18,0.55) 100%); }
  </style>
  <div id="root" data-composition-id="backdrop" data-width="1080" data-height="1920">
    __BLOBS__
    __SPARKS__
    <div id="vig" data-layout-ignore></div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    __JS__
    window.__timelines["backdrop"] = tl;
  </script>
</template>
""", DEEP=DEEP, PLUM=PLUM, BLOBS="\n    ".join(blob_divs),
        SPARKS="\n    ".join(sparks), JS="\n    ".join(js))
    open(os.path.join(out, "compositions", "backdrop.html"), "w").write(page)


# ------------------------------------------------------------------------------------------------------------------ hook + brand
def write_hook(cfg, out):
    """Brand row + the headline. Variant 0 is on screen at t=0 (the frame is the cover); later variants swap in at the turns of the story (re-hooks)."""
    color = cfg["color"]
    variants = cfg["hooks"]       # [dict(t, lines)], a line = list of tokens: str word, ("hl", str), ("emoji", name)
    blocks, js, sizes = [], [], []
    for v, hv in enumerate(variants):
        rows = []
        for li, line in enumerate(hv["lines"]):
            toks = []
            for ti, t in enumerate(line):
                wid = f"hk{v}-{li}-{ti}"
                if isinstance(t, tuple) and t[0] == "hl":
                    toks.append(f'<span id="{wid}" class="hw hl">{esc(t[1])}</span>')
                elif isinstance(t, tuple) and t[0] == "emoji":
                    toks.append(f'<img id="{wid}" class="hw hemo" src="assets/emoji/{t[1]}.png" alt="" />')
                else:
                    toks.append(f'<span id="{wid}" class="hw">{esc(t)}</span>')
            rows.append(f'<div class="hrow">{"".join(toks)}</div>')
        blocks.append(f'<div id="hv{v}" class="hv" style="opacity:{1 if v == 0 else 0}">{"".join(rows)}</div>')
        sizes.append([[(t[1] if isinstance(t, tuple) else t) if not (isinstance(t, tuple) and t[0] == "emoji") else "WW" for t in line] for line in hv["lines"]])
        if v == 0:
            js.append('tl.fromTo("#hv0 .hw", { y: 14, scale: 1.035 }, { y: 0, scale: 1, duration: 0.5, ease: "expo.out", stagger: 0.035 }, 0);')
        else:
            t = hv["t"]
            js.append(f'tl.to("#hv{v - 1}", {{ opacity: 0, duration: 0.1, ease: "power1.in" }}, {t - 0.03:.3f});')
            js.append(f'tl.set("#hv{v}", {{ opacity: 1 }}, {t:.3f});')
            js.append(f'tl.fromTo("#hv{v} .hw", {{ y: 34, scale: 1.12, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.34, ease: "back.out(2.2)", stagger: 0.05, immediateRender: false }}, {t:.3f});')
            js.append(f'tl.fromTo("#shine", {{ x: -200, opacity: 0.9 }}, {{ x: 1100, opacity: 0.9, duration: 0.7, ease: "power2.inOut", immediateRender: false }}, {t + 0.1:.3f});')
    page = tpl("""<template>
  <style>
    #root { position: absolute; inset: 0; }
    #brand { position: absolute; left: 64px; top: __BY__px; width: 886px; height: 58px; display: flex; align-items: center; gap: 14px; }
    #pill { width: 220px; height: 58px; border-radius: 18px; background: __CREAM__; display: flex; align-items: center; justify-content: center; box-shadow: 0 10px 26px rgba(0,0,0,0.3); }
    #pill img { width: 196px; height: auto; }
    #ep { flex: 1; height: 58px; border-radius: 18px; background: rgba(91, 19, 78, 0.9); padding: 0 20px; display: flex; flex-direction: column; justify-content: center;
          font-family: "Montserrat", sans-serif; font-weight: 800; text-transform: uppercase; letter-spacing: 0.04em; box-shadow: 0 10px 26px rgba(0,0,0,0.3); }
    #ep .l1 { font-size: 21px; line-height: 1.15; color: __CREAM__; }
    #ep .l2 { font-size: 21px; line-height: 1.15; color: __PEACH__; }
    #hook { position: absolute; left: 64px; top: __HY__px; width: 886px; height: 250px; }
    .hv { position: absolute; left: 0; top: 0; width: 886px; display: flex; flex-direction: column; align-items: flex-start; gap: 4px; }
    .hrow { display: flex; align-items: center; gap: 0 22px; white-space: nowrap; }
    .hw { font-family: "Montserrat", sans-serif; font-weight: 900; text-transform: uppercase; color: #ffffff; letter-spacing: -0.005em; line-height: 1.04; display: inline-block;
          text-shadow: 0 6px 22px rgba(30, 0, 26, 0.55); }
    .hl { background: __COLOR__; color: #ffffff; padding: 0 20px 4px; border-radius: 18px; text-shadow: none; box-shadow: 0 10px 26px rgba(0,0,0,0.3); transform-origin: 50% 60%; }
    .hemo { height: 1.0em; width: auto; display: inline-block; }
    #shine { position: absolute; left: 0; top: 0; width: 160px; height: 260px; background: linear-gradient(100deg, rgba(255,255,255,0), rgba(255,255,255,0.55), rgba(255,255,255,0)); transform: skewX(-18deg); opacity: 0; mix-blend-mode: overlay; }
  </style>
  <div id="root" data-composition-id="hook" data-width="1080" data-height="1920">
    <div id="brand">
      <div id="pill"><img src="assets/logo.png" alt="HOPE Chat Live" /></div>
      <div id="ep"><div class="l1">Season 4 &middot; Episode 8</div><div class="l2">The Art of Giving</div></div>
    </div>
    <div id="hook">
      __BLOCKS__
      <div id="shine" data-layout-ignore></div>
    </div>
  </div>
  <script>
    (function () {
      var tl = gsap.timeline({ paused: true });
      function est(text, size) { var sp = (text.match(/ /g) || []).length; return size * (0.80 * (text.length - sp) + 0.30 * sp); }
      var ALL = __SIZES__;
      ALL.forEach(function (lines, v) {
        var size = 80;
        lines.forEach(function (words) {
          var s = 80;
          for (; s > 52; s -= 2) { if (est(words.join(" ").toUpperCase(), s) + 24 * words.length <= 870) break; }
          size = Math.min(size, s);
        });
        document.querySelectorAll("#hv" + v + " .hw").forEach(function (el) { el.style.fontSize = size + "px"; });
      });
      tl.fromTo("#brand", { y: -10 }, { y: 0, duration: 0.5, ease: "expo.out" }, 0);
      tl.fromTo("#shine", { x: -200, opacity: 0.9 }, { x: 1100, opacity: 0.9, duration: 0.9, ease: "power2.inOut" }, 0.55);
      __JS__
      window.__timelines["hook"] = tl;
    })();
  </script>
</template>
""", CREAM=CREAM, PEACH=PEACH, COLOR=color, HY=HOOK_Y, BY=BRAND_Y, BLOCKS="\n      ".join(blocks), SIZES=json.dumps(sizes), JS="\n      ".join(js))
    open(os.path.join(out, "compositions", "hook.html"), "w").write(page)


# ------------------------------------------------------------------------------------------------------------------ captions
def build_groups(words, heroes, max_words=3, max_chars=22):
    """Caption groups of <= 3 words (one line, 100 px) split at punctuation and pauses; hero phrases get their own big group."""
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
            if (len(cur) >= max_words or chars > max_chars or prev["text"][-1] in ".?!,:;" or w["start"] - prev["end"] > 0.35 or i in hero_idx):
                flush()
        cur.append(i)
        i += 1
    flush()
    for gi, g in enumerate(groups):
        first, last = words[g["s"]], words[g["e"]]
        nxt = words[groups[gi + 1]["s"]]["start"] if gi + 1 < len(groups) else last["end"] + 1.0
        g["start"] = round(max(0.0, first["start"] - 0.04), 3)
        end = min(nxt - 0.03, last["end"] + (0.6 if g["hero"] else 0.4))
        if end - g["start"] < 0.4:
            end = min(nxt - 0.03, g["start"] + 0.4)
        g["end"] = round(end, 3)
    return groups


def write_captions(cfg, out):
    words, groups = cfg["words"], cfg["groups"]
    transcript = json.dumps([{"text": w["text"].rstrip(".,;:").replace(" ", ""), "start": w["start"], "end": w["end"]} for w in words])
    groups_js = json.dumps([{k: g[k] for k in ("s", "e", "start", "end", "hero")} for g in groups])
    page = tpl("""<template>
  <style>
    #root { position: absolute; inset: 0; }
    #cap-layer { position: absolute; inset: 0; }
    .cg { position: absolute; left: 64px; width: 886px; top: __TOP__px; height: __HGT__px; display: flex; align-items: center; justify-content: center; opacity: 0; visibility: hidden; }
    .cs { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 0; }
    .cl { display: flex; flex-wrap: nowrap; justify-content: center; align-items: center; max-width: 886px; }
    .cw { position: relative; display: inline-block; margin: 0 9px; padding: 0 16px 4px; border-radius: 20px; font-family: "Montserrat", sans-serif; font-weight: 900;
          line-height: 1.12; text-transform: uppercase; letter-spacing: 0.005em; color: #ffffff; text-shadow: 0 4px 16px rgba(30, 0, 26, 0.6); background: rgba(0,0,0,0); }
    .hero .cw { color: __ACCENT__; text-shadow: 0 6px 24px rgba(30, 0, 26, 0.7); }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
    <div id="cap-layer"></div>
  </div>
  <script>
    (function () {
      var T = __TRANSCRIPT__;
      var G = __GROUPS__;
      var HOT = "__COLOR__";
      function est(text, size) { var sp = (text.match(/ /g) || []).length; return size * (0.80 * (text.length - sp) + 0.30 * sp) + 44 * (sp + 1); }
      function fit(text, base, maxw) { for (var s = base; s > 40; s -= 2) { if (est(text.toUpperCase(), s) <= maxw) return s; } return 40; }
      var layer = document.getElementById("cap-layer");
      var tl = gsap.timeline({ paused: true });
      G.forEach(function (g, gi) {
        var el = document.createElement("div");
        el.className = "cg" + (g.hero ? " hero" : "");
        el.id = "cg-" + gi;
        var ws = T.slice(g.s, g.e + 1);
        var text = ws.map(function (w) { return w.text; }).join(" ");
        var base = g.hero ? 120 : 96;
        var rows = [ws];
        if (fit(text, base, 880) < (g.hero ? 88 : 72) && ws.length > 1) {   // too long for one big line: balance two lines
          var best = 1, bestd = 1e9;
          for (var c = 1; c < ws.length; c++) {
            var l1 = ws.slice(0, c).map(function (w) { return w.text; }).join(" "), l2 = ws.slice(c).map(function (w) { return w.text; }).join(" ");
            var d = Math.abs(l1.length - l2.length);
            if (d < bestd) { bestd = d; best = c; }
          }
          rows = [ws.slice(0, best), ws.slice(best)];
        }
        var size = Math.min.apply(null, rows.map(function (r) { return fit(r.map(function (w) { return w.text; }).join(" "), rows.length > 1 ? base * 0.86 : base, 880); }));
        var holder = document.createElement("div");
        holder.className = "cs";
        holder.id = "cl-" + gi;
        el.appendChild(holder);
        var line = holder;
        var wi0 = g.s;
        rows.forEach(function (r) {
          var rowEl = document.createElement("div");
          rowEl.className = "cl";
          r.forEach(function (w) {
            var sp = document.createElement("span");
            sp.className = "cw";
            sp.id = "cw-" + wi0;
            sp.style.fontSize = size + "px";
            sp.textContent = w.text;
            rowEl.appendChild(sp);
            wi0++;
          });
          holder.appendChild(rowEl);
        });
        layer.appendChild(el);
        tl.set(el, { visibility: "visible" }, g.start);
        tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.08, ease: "power1.out" }, g.start);
        if (g.hero) {
          tl.fromTo(line, { scale: 1.45, rotation: -3 }, { scale: 1, rotation: -1.2, duration: 0.42, ease: "back.out(2.2)" }, g.start);
        } else {
          tl.fromTo(line, { y: 22, scale: 0.9 }, { y: 0, scale: 1, duration: 0.2, ease: "back.out(2.2)" }, g.start);
        }
        // the spoken word lights up: a box jumps in behind it, the word pops
        ws.forEach(function (w, k) {
          var id = "#cw-" + (g.s + k);
          var on = g.hero ? "rgba(0,0,0,0)" : HOT;
          tl.fromTo(id, { backgroundColor: "rgba(0,0,0,0)", scale: 1 }, { backgroundColor: on, scale: g.hero ? 1.06 : 1.1, duration: 0.07, ease: "power2.out" }, w.start);
          var off = Math.max(w.end - 0.02, w.start + 0.12);
          tl.to(id, { backgroundColor: "rgba(0,0,0,0)", scale: 1, duration: 0.1, ease: "power1.in" }, off);
        });
        tl.to(el, { opacity: 0, duration: 0.08, ease: "power1.in" }, g.end - 0.08);
        tl.set(el, { opacity: 0, visibility: "hidden" }, g.end);
      });
      window.__timelines["captions"] = tl;
    })();
  </script>
</template>
""", TOP=CAP_Y, HGT=CAP_H, ACCENT=cfg["accent"], COLOR=cfg["color"], TRANSCRIPT=transcript, GROUPS=groups_js)
    open(os.path.join(out, "compositions", "captions.html"), "w").write(page)


# ------------------------------------------------------------------------------------------------------------------ emoji stickers
SLOTS = {   # centre x, y: stickers straddle the caption block's corners; the right side of the top row is the bubble's, so "tr" sits at the bottom right
    "tl": (140, 1195), "tr": (500, 1215), "bl": (140, CAP_Y + CAP_H + 8), "br": (878, CAP_Y + CAP_H + 8),   # tl/tr float in the gap under the card, left of the listener's circle
    "cl": (110, CAP_Y + CAP_H // 2), "cr": (904, CAP_Y + CAP_H // 2),
}


def write_emoji(cfg, out, sfx):
    """cfg['emoji']: list of dict(t, name, slot, size, hold, rot). Each pops in (squash and stretch), bobs, and pops out."""
    parts, js = [], []
    for k, e in enumerate(cfg["emoji"]):
        x, y = SLOTS[e["slot"]]
        s = e.get("size", 140)
        t0, hold = e["t"], e.get("hold", 2.0)
        rot = e.get("rot", -10 if x < 540 else 10)
        parts.append(f'<img id="em{k}" class="em" src="assets/emoji/{e["name"]}.png" alt="" style="left:{x - s // 2}px;top:{y - s // 2}px;width:{s}px;height:{s}px" />')
        js.append(f'tl.set("#em{k}", {{ visibility: "visible" }}, {t0:.3f});')
        js.append(f'tl.fromTo("#em{k}", {{ scale: 0.1, rotation: {rot - 24}, opacity: 0, y: 40 }}, {{ scale: 1.14, rotation: {rot}, opacity: 1, y: 0, duration: 0.26, ease: "back.out(2.6)" }}, {t0:.3f});')
        js.append(f'tl.to("#em{k}", {{ scale: 1, duration: 0.18, ease: "sine.inOut" }}, {t0 + 0.26:.3f});')
        js.append(f'tl.to("#em{k}", {{ y: -14, rotation: {rot + 5}, duration: {max(hold - 0.8, 0.4):.2f}, ease: "sine.inOut", yoyo: true, repeat: 1, overwrite: "auto" }}, {t0 + 0.4:.3f});')
        js.append(f'tl.to("#em{k}", {{ scale: 0, rotation: {rot + 30}, opacity: 0, duration: 0.2, ease: "back.in(2)", overwrite: "auto" }}, {t0 + hold:.3f});')
        js.append(f'tl.set("#em{k}", {{ visibility: "hidden" }}, {t0 + hold + 0.2:.3f});')
        sfx.append((t0 - 0.02, "bloop", 1.0))
    page = tpl("""<template>
  <style>
    #root { position: absolute; inset: 0; }
    .em { position: absolute; visibility: hidden; filter: drop-shadow(0 10px 18px rgba(20, 0, 18, 0.5)); transform-origin: 50% 60%; }
  </style>
  <div id="root" data-composition-id="emoji" data-width="1080" data-height="1920">
    __PARTS__
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    __JS__
    window.__timelines["emoji"] = tl;
  </script>
</template>
""", PARTS="\n    ".join(parts), JS="\n    ".join(js))
    open(os.path.join(out, "compositions", "emoji.html"), "w").write(page)


# ------------------------------------------------------------------------------------------------------------------ end pill
CTA_LEN = 2.6


def write_cta(cfg, out):
    dur = cfg["dur"]
    t0 = dur - CTA_LEN
    page = tpl("""<template>
  <style>
    #root { position: absolute; inset: 0; }
    #cta { position: absolute; left: 64px; top: __BY__px; width: 886px; height: 58px; border-radius: 18px; background: __CREAM__; display: flex; align-items: center; justify-content: center; gap: 16px;
           font-family: "Montserrat", sans-serif; font-weight: 900; font-size: 25px; letter-spacing: 0.03em; color: __PLUM__; text-transform: uppercase; box-shadow: 0 14px 34px rgba(0,0,0,0.4); opacity: 0; }
    #cta img { height: 38px; width: auto; }
    #cta b { color: __COLOR__; }
  </style>
  <div id="root" data-composition-id="cta" data-width="1080" data-height="1920">
    <div id="cta" data-layout-allow-overlap data-layout-allow-occlusion><img src="assets/emoji/arrow_forward.png" alt="" /><span>Full episode &middot; <b>link below</b></span><img src="assets/emoji/point_down.png" alt="" /></div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#cta", { opacity: 0, y: -40, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.8)" }, __T0__);
    tl.to("#cta", { scale: 1.04, duration: 0.45, ease: "sine.inOut", yoyo: true, repeat: 3 }, __T1__);
    window.__timelines["cta"] = tl;
  </script>
</template>
""", CREAM=CREAM, PLUM=PLUM, COLOR=cfg["color"], BY=BRAND_Y, T0=f"{t0:.3f}", T1=f"{t0 + 0.6:.3f}")
    open(os.path.join(out, "compositions", "cta.html"), "w").write(page)
    return t0


# ------------------------------------------------------------------------------------------------------------------ index
def lib_punches(a, b, step=3.4, edge=1.1):
    """cut times inside a long reaction shot (alternate punch-in 1.14 / back to 1.0)"""
    out, t, k = [], a + step, 1
    while t < b - edge:
        out.append((round(t, 3), 1.14 if k % 2 else 1.0))
        t += step
        k += 1
    return out


def write_index(cfg, out):
    dur = cfg["dur"]
    takes = cfg["takes"]
    names = cfg["names"]
    js = []
    for i, t in enumerate(takes):
        m0, m1, who = t["m0"], t["m1"], t["who"]
        act, lis = ("G", "H") if who == "guest" else ("H", "G")
        immediate = "true" if i == 0 else "false"
        js.append(f'tl.set("#vB{act}", {{ opacity: 1 }}, {m0:.3f}); tl.set("#vB{lis}", {{ opacity: 0 }}, {m0:.3f}); '
                  f'tl.set("#vS{lis}", {{ opacity: 1 }}, {m0:.3f}); tl.set("#vS{act}", {{ opacity: 0 }}, {m0:.3f});')
        js.append(f'tl.set("#tagB{act}", {{ opacity: 1 }}, {m0:.3f}); tl.set("#tagB{lis}", {{ opacity: 0 }}, {m0:.3f}); '
                  f'tl.set("#tagS{lis}", {{ opacity: 1 }}, {m0:.3f}); tl.set("#tagS{act}", {{ opacity: 0 }}, {m0:.3f});')
        js.append(f'tl.fromTo("#cam", {{ scale: 1.0 }}, {{ scale: 1.05, duration: {m1 - m0:.3f}, ease: "none", immediateRender: {immediate} }}, {m0:.3f});')
        # a freeze window that starts with the take: two sets at the same time resolve in the wrong order, so the bubble would stay on (showing the guest's still)
        bub0 = 0 if any(a <= m0 + 0.001 for a, _ in t.get("freeze", [])) else 1
        js.append(f'tl.set("#bub", {{ opacity: {bub0} }}, {m0:.3f}); tl.set("#vBH", {{ scale: 1 }}, {m0:.3f});')
        for a, b in t.get("freeze", []):
            # the guest's picture is a still here (the stream refreshes it every ~2 s): the host, live, fills the big card and the guest bubble steps aside;
            # in a long stretch the shot punches in and out every ~3.4 s so it still moves like a cut
            js.append(f'tl.set("#vBH", {{ opacity: 1 }}, {a:.3f}); tl.set("#vBG", {{ opacity: 0 }}, {a:.3f}); tl.set("#tagBH", {{ opacity: 1 }}, {a:.3f}); '
                      f'tl.set("#tagBG", {{ opacity: 0 }}, {a:.3f}); tl.set("#bub", {{ opacity: 0 }}, {a:.3f});')
            for t_cut, sc in lib_punches(a, b):
                js.append(f'tl.set("#vBH", {{ scale: {sc}, transformOrigin: "50% 40%" }}, {t_cut:.3f}); '
                          f'tl.fromTo("#whip", {{ x: {-26 if sc > 1 else 26}, scale: 1.05 }}, {{ x: 0, scale: 1, duration: 0.28, ease: "expo.out", immediateRender: false }}, {t_cut:.3f}); '
                          f'tl.fromTo("#flash", {{ opacity: 0.35 }}, {{ opacity: 0, duration: 0.14, ease: "power2.out", immediateRender: false }}, {t_cut:.3f});')
            if b < m1 - 0.02:       # the guest is live again: back to the take's own framing
                js.append(f'tl.set("#vBH", {{ scale: 1 }}, {b:.3f}); tl.set("#vB{act}", {{ opacity: 1 }}, {b:.3f}); tl.set("#vB{lis}", {{ opacity: 0 }}, {b:.3f}); '
                          f'tl.set("#tagB{act}", {{ opacity: 1 }}, {b:.3f}); tl.set("#tagB{lis}", {{ opacity: 0 }}, {b:.3f}); tl.set("#bub", {{ opacity: 1 }}, {b:.3f});')
        if i:
            js.append(f'tl.fromTo("#whip", {{ x: {-34 if i % 2 else 34}, scale: 1.09 }}, {{ x: 0, scale: 1, duration: 0.32, ease: "expo.out", immediateRender: false }}, {m0:.3f});')
            js.append(f'tl.fromTo("#bub", {{ scale: 0.8 }}, {{ scale: 1, duration: 0.34, ease: "back.out(2.4)", immediateRender: false }}, {m0:.3f});')
            js.append(f'tl.fromTo("#flash", {{ opacity: 0.5 }}, {{ opacity: 0, duration: 0.16, ease: "power2.out", immediateRender: false }}, {m0:.3f});')
    for g in cfg["groups"]:
        if g["hero"]:   # a hero line lands with a small jolt of the card
            js.append(f'tl.fromTo("#whip", {{ y: -9 }}, {{ y: 0, duration: 0.4, ease: "elastic.out(1, 0.35)", immediateRender: false }}, {g["start"]:.3f});')
    js.append(f'tl.fromTo("#bar-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur:.3f}, ease: "none" }}, 0);')

    def host(cid, start, duration, z, kind="graphics"):
        return (f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{start:.3f}" data-duration="{duration:.3f}" '
                f'data-track-index="{z + 10}" data-track-kind="{kind}" data-width="1080" data-height="1920" style="z-index: {z}"></div>')

    def vid(vid_id, src, tr):
        return f'<video id="{vid_id}" class="clip" src="assets/{src}.mp4" muted playsinline data-start="0" data-duration="{dur:.3f}" data-track-index="{tr}"></video>'

    page = tpl("""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: __DEEP__; }
      #big { position: absolute; left: __BX__px; top: __BY__px; width: __BW__px; height: __BH__px; border-radius: 36px; background: #1b0c18; z-index: 2; box-shadow: 0 22px 50px rgba(10, 0, 8, 0.55); }
      #whip { position: absolute; inset: 0; border-radius: 36px; overflow: hidden; }
      #cam { position: absolute; inset: 0; transform-origin: 50% 50%; }
      #cam video { position: absolute; left: 0; top: 0; width: __BW__px; height: __BH__px; object-fit: cover; opacity: 0; }
      #ringBig { position: absolute; inset: -6px; border-radius: 42px; border: 6px solid __CREAM__; box-shadow: 0 0 0 4px __COLOR__, 0 0 40px 8px rgba(255, 255, 255, 0.35); pointer-events: none; }
      .tag { position: absolute; height: 44px; padding: 0 18px; border-radius: 22px; background: rgba(46, 10, 41, 0.88); color: __CREAM__; display: flex; align-items: center;
             font-family: "Montserrat", sans-serif; font-weight: 800; font-size: 24px; letter-spacing: 0.04em; white-space: nowrap; opacity: 0; }
      #bigtags .tag { left: 20px; top: 18px; }
      #bub { position: absolute; left: __UX__px; top: __UY__px; width: __UD__px; height: __UD__px; border-radius: 50%; z-index: 4; background: #1b0c18; box-shadow: 0 16px 40px rgba(10, 0, 8, 0.6); }
      #bubcam { position: absolute; inset: 0; border-radius: 50%; overflow: hidden; }
      #bubcam video { position: absolute; left: 0; top: 0; width: __UD__px; height: __UD__px; object-fit: cover; opacity: 0; }
      #bubdim { position: absolute; inset: 0; border-radius: 50%; background: rgba(46, 10, 41, 0.08); pointer-events: none; }
      #bubring { position: absolute; inset: -5px; border-radius: 50%; border: 5px solid __PEACH__; pointer-events: none; }
      #bubtags .tag { left: 50%; bottom: -22px; transform: translateX(-50%); height: 42px; font-size: 22px; padding: 0 18px; }
      #bar { position: absolute; left: 64px; top: 250px; width: 886px; height: 8px; border-radius: 4px; background: rgba(255, 255, 255, 0.28); z-index: 8; overflow: hidden; }
      #bar-fill { position: absolute; inset: 0; border-radius: 4px; background: #ffffff; transform-origin: 0 50%; transform: scaleX(0); }
      #flash { position: absolute; inset: 0; background: #ffffff; opacity: 0; z-index: 7; pointer-events: none; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-width="1080" data-height="1920">
      __BACKDROP__
      <div id="bar" data-layout-ignore><div id="bar-fill"></div></div>
      <div id="big">
        <div id="whip"><div id="cam">
          __VBG__
          __VBH__
        </div></div>
        <div id="ringBig"></div>
        <div id="bigtags">
          <div id="tagBG" class="tag">__NG__</div>
          <div id="tagBH" class="tag">__NH__</div>
        </div>
      </div>
      <div id="bub">
        <div id="bubcam">
          __VSG__
          __VSH__
        </div>
        <div id="bubdim"></div>
        <div id="bubring"></div>
        <div id="bubtags">
          <div id="tagSG" class="tag">__FG__</div>
          <div id="tagSH" class="tag">__FH__</div>
        </div>
      </div>
      <div id="flash" data-layout-ignore></div>
      __HOOK__
      __CAPTIONS__
      __EMOJI__
      __CTA__
      <audio id="voice" src="assets/voice.m4a" data-start="0" data-duration="__VDUR__" data-volume="1" data-track-index="2"></audio>
      <audio id="music" src="assets/music.m4a" data-start="0" data-duration="__DUR__" data-volume="1" data-track-index="3"></audio>
      <audio id="sfx" src="assets/sfx.m4a" data-start="0" data-duration="__DUR__" data-volume="__SFXVOL__" data-track-index="4"></audio>
    </div>
    <script>
      const tl = gsap.timeline({ paused: true });
      __JS__
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""", DEEP=DEEP, BX=BIG_X, BY=BIG_Y, BW=BIG_W, BH=BIG_H, UX=BUB_X, UY=BUB_Y, UD=BUB_D, COLOR=cfg["color"], CREAM=CREAM, PEACH=PEACH, DUR=f"{dur:.3f}",
        VDUR=f"{cfg.get('voice_dur', dur):.3f}", SFXVOL=cfg.get("sfx_vol", 0.4), BACKDROP=host("backdrop", 0, dur, 0),
        VBG=vid("vBG", "guest_big", 1), VBH=vid("vBH", "host_big", 5), VSG=vid("vSG", "guest_sq", 6), VSH=vid("vSH", "host_sq", 7),
        NG=names["guest"][0], NH=names["host"][0], FG=names["guest"][1], FH=names["host"][1],
        HOOK=host("hook", 0, dur, 6), CAPTIONS=host("captions", 0, dur, 7, kind="captions"), EMOJI=host("emoji", 0, dur, 8), CTA=host("cta", 0, dur, 9),
        JS="\n      ".join(js))
    open(os.path.join(out, "index.html"), "w").write(page)
