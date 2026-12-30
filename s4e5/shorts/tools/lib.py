"""HyperFrames scenes for the S4E5 Shorts (1080x1920): the "Duet Sandwich" layout.

    brand row                      y  272-334   (the end pill covers it for the last 3.4 s)
    hook headline                  y  350-600   on screen from frame 0 (frame 0 is the cover)
    guest tile (Erica)             y  616-956   the speaker lights up, the listener dims
    caption block                  y  964-1164  karaoke words, hero lines, Apple emoji stickers
    host tile (Andrea)             y 1172-1512

Everything sits inside the Reels / Shorts safe zone: x 64-950 (the right 130 px belong to the like / comment / share buttons), y 250-1520
(the top 250 px and the bottom 400 px belong to the app's own header, caption and audio bar).

Why this layout: the Zoom footage is two 16:9 tiles. Stacking them uses every pixel of the vertical frame, keeps the conversation
visible (the listener's reactions are content), and puts the captions between the faces, at the centre of attention. The older Shorts
used one big card with a reaction bubble. Templates use __NAME__ placeholders so CSS / JS braces stay readable.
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

TILE_X, TILE_W, TILE_H = 64, 886, 340
GUEST_Y, HOST_Y = 616, 1172
CAP_Y, CAP_H = 964, 200
HOOK_Y = 350
BRAND_Y = 272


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
    """Brand row + the hook headline. Everything is on screen at t=0 (the frame is the cover); the motion is a settle and a shine."""
    lines = cfg["hook"]   # list of lines; each a list of tokens: str word, ("hl", str), ("emoji", name)
    color = cfg["color"]
    rows = []
    for li, line in enumerate(lines):
        toks = []
        for ti, t in enumerate(line):
            wid = f"hk-{li}-{ti}"
            if isinstance(t, tuple) and t[0] == "hl":
                toks.append(f'<span id="{wid}" class="hw hl">{esc(t[1])}</span>')
            elif isinstance(t, tuple) and t[0] == "emoji":
                toks.append(f'<img id="{wid}" class="hw hemo" src="assets/emoji/{t[1]}.png" alt="" />')
            else:
                toks.append(f'<span id="{wid}" class="hw">{esc(t)}</span>')
        rows.append(f'<div id="hr-{li}" class="hrow" data-line="{li}">{"".join(toks)}</div>')
    page = tpl("""<template>
  <style>
    #root { position: absolute; inset: 0; }
    #brand { position: absolute; left: 64px; top: 272px; width: 886px; height: 62px; display: flex; align-items: center; gap: 14px; }
    #pill { width: 232px; height: 62px; border-radius: 18px; background: __CREAM__; display: flex; align-items: center; justify-content: center; box-shadow: 0 10px 26px rgba(0,0,0,0.3); }
    #pill img { width: 206px; height: auto; }
    #ep { flex: 1; height: 62px; border-radius: 18px; background: rgba(91, 19, 78, 0.9); padding: 0 20px; display: flex; flex-direction: column; justify-content: center;
          font-family: "Montserrat", sans-serif; font-weight: 800; text-transform: uppercase; letter-spacing: 0.04em; box-shadow: 0 10px 26px rgba(0,0,0,0.3); }
    #ep .l1 { font-size: 22px; line-height: 1.15; color: __CREAM__; }
    #ep .l2 { font-size: 22px; line-height: 1.15; color: __PEACH__; }
    #hook { position: absolute; left: 64px; top: __HY__px; width: 886px; display: flex; flex-direction: column; align-items: flex-start; gap: 4px; }
    .hrow { display: flex; align-items: center; gap: 0 22px; white-space: nowrap; }
    .hw { font-family: "Montserrat", sans-serif; font-weight: 900; text-transform: uppercase; color: #ffffff; letter-spacing: -0.005em; line-height: 1.04; display: inline-block;
          text-shadow: 0 6px 22px rgba(30, 0, 26, 0.55); }
    .hl { background: __COLOR__; color: #ffffff; padding: 0 20px 4px; border-radius: 18px; text-shadow: none; box-shadow: 0 10px 26px rgba(0,0,0,0.3); transform-origin: 50% 60%; }
    .hemo { height: 1.0em; width: auto; display: inline-block; }
    #shine { position: absolute; left: 0; top: 0; width: 160px; height: 340px; background: linear-gradient(100deg, rgba(255,255,255,0), rgba(255,255,255,0.55), rgba(255,255,255,0)); transform: skewX(-18deg); opacity: 0; mix-blend-mode: overlay; }
  </style>
  <div id="root" data-composition-id="hook" data-width="1080" data-height="1920">
    <div id="brand">
      <div id="pill"><img src="assets/logo.png" alt="HOPE Chat Live" /></div>
      <div id="ep"><div class="l1">Season 4 &middot; Episode 5</div><div class="l2">The Art of Gathering</div></div>
    </div>
    <div id="hook">
      __ROWS__
      <div id="shine" data-layout-ignore></div>
    </div>
  </div>
  <script>
    (function () {
      var tl = gsap.timeline({ paused: true });
      // Montserrat 900 capitals average ~0.80 em, a space ~0.30 em (an estimate, so it does not depend on the font having loaded)
      function est(text, size) { var sp = (text.match(/ /g) || []).length; return size * (0.80 * (text.length - sp) + 0.30 * sp); }
      var LINES = __LINES_JSON__;
      var size = 80;
      LINES.forEach(function (words) {
        var s = 80;
        for (; s > 60; s -= 2) { if (est(words.join(" ").toUpperCase(), s) + 24 * words.length <= 870) break; }
        size = Math.min(size, s);
      });
      document.querySelectorAll(".hw").forEach(function (el) { el.style.fontSize = size + "px"; });
      // frame 0 is complete; the headline settles, then a shine sweeps across it
      tl.fromTo("#hook .hw", { y: 14, scale: 1.035 }, { y: 0, scale: 1, duration: 0.5, ease: "expo.out", stagger: 0.035 }, 0);
      tl.fromTo("#brand", { y: -10 }, { y: 0, duration: 0.5, ease: "expo.out" }, 0);
      tl.fromTo("#shine", { x: -200, opacity: 0.9 }, { x: 1100, opacity: 0.9, duration: 0.9, ease: "power2.inOut" }, 0.55);
      __EMO_JS__
      window.__timelines["hook"] = tl;
    })();
  </script>
</template>
""", CREAM=CREAM, PEACH=PEACH, COLOR=color, HY=HOOK_Y, ROWS="\n      ".join(rows),
        LINES_JSON=json.dumps([[(t[1] if isinstance(t, tuple) else t) if not (isinstance(t, tuple) and t[0] == "emoji") else "WW" for t in line] for line in lines]),
        EMO_JS="")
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
        var base = g.hero ? 104 : 84;
        var rows = [ws];
        if (fit(text, base, 880) < (g.hero ? 78 : 66) && ws.length > 1) {   // too long for one big line: balance two lines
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
SLOTS = {   # centre x, y: they straddle the caption block's edges so they overlap the tiles a little, like stickers on a call
    "tl": (136, CAP_Y - 6), "tr": (878, CAP_Y - 6), "bl": (136, CAP_Y + CAP_H + 6), "br": (878, CAP_Y + CAP_H + 6),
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
def write_cta(cfg, out):
    dur = cfg["dur"]
    t0 = dur - 3.4
    page = tpl("""<template>
  <style>
    #root { position: absolute; inset: 0; }
    #cta { position: absolute; left: 64px; top: 272px; width: 886px; height: 62px; border-radius: 18px; background: __CREAM__; display: flex; align-items: center; justify-content: center; gap: 16px;
           font-family: "Montserrat", sans-serif; font-weight: 900; font-size: 25px; letter-spacing: 0.03em; color: __PLUM__; text-transform: uppercase; box-shadow: 0 14px 34px rgba(0,0,0,0.4); opacity: 0; }
    #cta img { height: 38px; width: auto; }
    #cta b { color: __COLOR__; }
  </style>
  <div id="root" data-composition-id="cta" data-width="1080" data-height="1920">
    <div id="cta"><img src="assets/emoji/arrow_forward.png" alt="" /><span>Full episode &middot; <b>link below</b></span><img src="assets/emoji/point_down.png" alt="" /></div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#cta", { opacity: 0, y: -40, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)" }, __T0__);
    tl.to("#cta", { scale: 1.04, duration: 0.45, ease: "sine.inOut", yoyo: true, repeat: 5 }, __T1__);
    window.__timelines["cta"] = tl;
  </script>
</template>
""", CREAM=CREAM, PLUM=PLUM, COLOR=cfg["color"], T0=f"{t0:.3f}", T1=f"{t0 + 0.6:.3f}")
    open(os.path.join(out, "compositions", "cta.html"), "w").write(page)
    return t0


# ------------------------------------------------------------------------------------------------------------------ index
def write_index(cfg, out):
    dur = cfg["dur"]
    takes = cfg["takes"]
    js = []
    # speaker state per take (active tile lights up, the other dims); a whip + punch on every cut; a slow push-in during each take
    prev_who = None
    for i, t in enumerate(takes):
        m0, m1, who = t["m0"], t["m1"], t["who"]
        act, ina = ("G", "H") if who == "guest" else ("H", "G")
        if i == 0:
            js.append(f'tl.to("#dim{ina}", {{ opacity: 0.45, duration: 0.01 }}, 0); tl.to("#ring{act}", {{ opacity: 1, duration: 0.01 }}, 0);')
            js.append(f'tl.set("#t{ina}", {{ scale: 0.965 }}, 0);')
        elif who != prev_who:
            js.append(f'tl.to("#dim{act}", {{ opacity: 0, duration: 0.25, ease: "power2.out" }}, {m0:.3f}); tl.to("#ring{act}", {{ opacity: 1, duration: 0.25 }}, {m0:.3f});')
            js.append(f'tl.to("#dim{ina}", {{ opacity: 0.45, duration: 0.25, ease: "power2.out" }}, {m0:.3f}); tl.to("#ring{ina}", {{ opacity: 0, duration: 0.2 }}, {m0:.3f});')
            js.append(f'tl.to("#t{act}", {{ scale: 1, duration: 0.3, ease: "back.out(2)" }}, {m0:.3f}); tl.to("#t{ina}", {{ scale: 0.965, duration: 0.3, ease: "power2.out" }}, {m0:.3f});')
        prev_who = who
        for tile in ("G", "H"):
            js.append(f'tl.fromTo("#cam{tile}", {{ scale: 1.0 }}, {{ scale: {1.05 if tile == act else 1.025}, duration: {m1 - m0:.3f}, ease: "none", immediateRender: {"true" if i == 0 else "false"} }}, {m0:.3f});')
            if i:
                js.append(f'tl.fromTo("#whip{tile}", {{ x: {-34 if i % 2 else 34}, scale: 1.09 }}, {{ x: 0, scale: 1, duration: 0.32, ease: "expo.out", immediateRender: false }}, {m0:.3f});')
        if i:
            js.append(f'tl.fromTo("#flash", {{ opacity: 0.5 }}, {{ opacity: 0, duration: 0.16, ease: "power2.out", immediateRender: false }}, {m0:.3f});')
    for g in cfg["groups"]:
        if g["hero"]:   # a hero line lands with a small jolt of the whole stage
            for tile in ("G", "H"):
                js.append(f'tl.fromTo("#whip{tile}", {{ y: -9 }}, {{ y: 0, duration: 0.4, ease: "elastic.out(1, 0.35)", immediateRender: false }}, {g["start"]:.3f});')
    js.append(f'tl.fromTo("#bar-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur:.3f}, ease: "none" }}, 0);')

    def host(cid, start, duration, z, kind="graphics"):
        return (f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{start:.3f}" data-duration="{duration:.3f}" '
                f'data-track-index="{z + 10}" data-track-kind="{kind}" data-width="1080" data-height="1920" style="z-index: {z}"></div>')

    def tile(name, y, label, vid):
        ident = "G" if name == "guest" else "H"
        return f"""<div id="t{ident}" class="tile" style="top:{y}px">
        <div id="whip{ident}" class="whip"><div id="cam{ident}" class="cam">
          <video id="v-{name}" class="clip" src="assets/{name}.mp4" muted playsinline data-start="0" data-duration="{dur:.3f}" data-track-index="{vid}"></video>
        </div></div>
        <div id="dim{ident}" class="dim"></div>
        <div id="ring{ident}" class="ring"></div>
        <div class="tag">{label}</div>
      </div>"""

    page = tpl("""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: __DEEP__; }
      .tile { position: absolute; left: __TX__px; width: __TW__px; height: __TH__px; border-radius: 40px; background: #1b0c18; z-index: 2; box-shadow: 0 22px 50px rgba(10, 0, 8, 0.55); transform-origin: 50% 50%; }
      .whip { position: absolute; inset: 0; border-radius: 40px; overflow: hidden; }
      .cam { position: absolute; inset: 0; transform-origin: 50% 50%; }
      .cam video { position: absolute; left: 0; top: 0; width: __TW__px; height: __TH__px; object-fit: cover; }
      .dim { position: absolute; inset: 0; border-radius: 40px; background: rgba(46, 10, 41, 1); opacity: 0; pointer-events: none; }
      .ring { position: absolute; inset: -6px; border-radius: 46px; border: 6px solid __CREAM__; box-shadow: 0 0 0 4px __COLOR__, 0 0 40px 8px rgba(255, 255, 255, 0.35); opacity: 0; pointer-events: none; }
      .tag { position: absolute; right: 18px; top: 16px; height: 44px; padding: 0 18px; border-radius: 22px; background: rgba(46, 10, 41, 0.88); color: __CREAM__; display: flex; align-items: center;
             font-family: "Montserrat", sans-serif; font-weight: 800; font-size: 24px; letter-spacing: 0.04em; white-space: nowrap; }
      #bar { position: absolute; left: 64px; top: 250px; width: 886px; height: 8px; border-radius: 4px; background: rgba(255, 255, 255, 0.28); z-index: 8; overflow: hidden; }
      #bar-fill { position: absolute; inset: 0; border-radius: 5px; background: #ffffff; transform-origin: 0 50%; transform: scaleX(0); }
      #flash { position: absolute; inset: 0; background: #ffffff; opacity: 0; z-index: 7; pointer-events: none; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="__DUR__" data-width="1080" data-height="1920">
      __BACKDROP__
      <div id="bar" data-layout-ignore><div id="bar-fill"></div></div>
      __TILE_G__
      __TILE_H__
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
""", DEEP=DEEP, TX=TILE_X, TW=TILE_W, TH=TILE_H, COLOR=cfg["color"], CREAM=CREAM, DUR=f"{dur:.3f}", VDUR=f"{cfg.get('voice_dur', dur):.3f}", SFXVOL=cfg.get("sfx_vol", 0.4),
        BACKDROP=host("backdrop", 0, dur, 0),
        TILE_G=tile("guest", GUEST_Y, "ERICA McLAIN &middot; GUEST", 1), TILE_H=tile("host", HOST_Y, "ANDREA HARRISON &middot; HOST", 5),
        HOOK=host("hook", 0, dur, 6), CAPTIONS=host("captions", 0, dur, 7, kind="captions"), EMOJI=host("emoji", 0, dur, 8), CTA=host("cta", 0, dur, 9),
        JS="\n      ".join(js))
    open(os.path.join(out, "index.html"), "w").write(page)
