"""Scene generators for the S4E3 Shorts (1080x1920).

Third look in the HOPE magazine palette: one saturated brand colour per Short, a big speaker frame (the full 16:9 tile,
sharper than a portrait crop), a small circular reaction bubble of the other person, callouts hanging under the frame
and word-synced captions. Callouts, captions and the backdrop come from recap_lib.
"""
import json
import os

from recap_lib import (CARD_H, CARD_W, CARD_X, CREAM, PEACH, PLUM, ROSE, W, H, esc, tpl)

END_S = 3.4
FRAME_Y = 452
PIP = 220  # reaction bubble diameter


def write_hook(cfg, out):
    dur = cfg["dur"]
    l1, l2 = cfg["hook"]
    variables = json.dumps([
        {"id": "hookLine1", "type": "string", "label": "Hook line 1", "default": l1},
        {"id": "hookAccent", "type": "string", "label": "Hook accent words", "default": l2},
    ]).replace("'", "&#39;")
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
      top: 282px;
      height: 158px;
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: 4px;
    }
    #hk-l1 {
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: __SIZE__px;
      line-height: 1.0;
      letter-spacing: -0.01em;
      color: #ffffff;
    }
    #hk-l2 {
      align-self: flex-start;
      padding: 4px 22px 10px;
      border-radius: 18px;
      background: __PLUM__;
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-style: italic;
      font-size: __SIZE__px;
      line-height: 1.0;
      color: __PEACH__;
      box-shadow: 0 10px 24px rgba(91, 19, 78, 0.35);
    }
    #hk-track {
      position: absolute;
      left: 40px;
      top: 268px;
      width: 1000px;
      height: 8px;
      border-radius: 4px;
      background: rgba(255, 255, 255, 0.25);
    }
    #hk-fill {
      position: absolute;
      left: 0;
      top: 0;
      width: 1000px;
      height: 8px;
      border-radius: 4px;
      background: #ffffff;
      transform-origin: 0% 50%;
    }
  </style>
  <div id="root" data-composition-id="hook" data-width="1080" data-height="1920"
    data-composition-variables='__VARS__'>
    <div id="hk-track" class="clip" data-start="0" data-duration="__DUR__" data-layout-ignore><div id="hk-fill"></div></div>
    <div id="hk-block" class="clip" data-start="0" data-duration="__DUR__">
      <div id="hk-l1" data-var-text="hookLine1">__L1__</div>
      <div id="hk-l2" data-var-text="hookAccent">__L2__</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    // frame 0 is the thumbnail: the headline is already on screen; the accent label slides home and the bar fills
    tl.fromTo("#hk-l2", { x: -24 }, { x: 0, duration: 0.6, ease: "expo.out" }, 0);
    tl.fromTo("#hk-fill", { scaleX: 0 }, { scaleX: 1, duration: __DUR__, ease: "none" }, 0);
    window.__timelines["hook"] = tl;
  </script>
</template>
""", PEACH=PEACH, PLUM=PLUM, VARS=variables, DUR=f"{dur:.3f}", L1=esc(l1), L2=esc(l2), SIZE=cfg.get("hook_size", 66))
    open(os.path.join(out, "compositions", "hook.html"), "w").write(page)


def write_endcard(cfg, out):
    total = END_S + 0.15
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
      background: __COLOR__;
    }
    #ec-wipe2 {
      background: __PLUM__;
    }
    #ec-glow {
      position: absolute;
      inset: 0;
      background:
        radial-gradient(800px 700px at 85% 12%, rgba(222, 99, 132, 0.5), rgba(91, 19, 78, 0) 70%),
        radial-gradient(760px 700px at 5% 95%, rgba(230, 113, 51, 0.3), rgba(91, 19, 78, 0) 70%);
    }
    #ec-card {
      position: absolute;
      left: 70px;
      top: 300px;
      width: 940px;
      height: 250px;
      border-radius: 40px;
      background: __CREAM__;
      box-shadow: 0 30px 70px rgba(0, 0, 0, 0.35);
    }
    #ec-logo {
      position: absolute;
      left: 140px;
      top: 326px;
      width: 800px;
      height: auto;
    }
    #ec-title {
      position: absolute;
      left: 40px;
      width: 1000px;
      top: 620px;
      text-align: center;
      font-family: "Playfair Display", serif;
      font-weight: 800;
      font-size: 100px;
      line-height: 1.02;
      color: #ffffff;
    }
    #ec-title em {
      font-style: italic;
      color: __PEACH__;
    }
    #ec-ep {
      position: absolute;
      left: 60px;
      width: 960px;
      top: 860px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 34px;
      line-height: 1.3;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: __CREAM__;
    }
    #ec-btn {
      position: absolute;
      left: 150px;
      width: 780px;
      top: 990px;
      height: 108px;
      border-radius: 54px;
      background: __COLOR__;
      box-shadow: 0 20px 44px rgba(0, 0, 0, 0.4);
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 18px;
      font-family: "Montserrat", sans-serif;
      font-weight: 900;
      font-size: 38px;
      color: #ffffff;
    }
    #ec-live {
      position: absolute;
      left: 0;
      width: 1080px;
      top: 1136px;
      text-align: center;
      font-family: "Montserrat", sans-serif;
      font-weight: 800;
      font-size: 32px;
      color: __PEACH__;
    }
    #ec-web {
      position: absolute;
      left: 0;
      width: 1080px;
      top: 1204px;
      text-align: center;
      font-family: "Playfair Display", serif;
      font-style: italic;
      font-weight: 700;
      font-size: 44px;
      color: __CREAM__;
    }
  </style>
  <div id="root" data-composition-id="endcard" data-width="1080" data-height="1920">
    <div id="ec-wipe1" class="clip" data-start="0" data-duration="__TOTAL__" data-layout-ignore></div>
    <div id="ec-wipe2" class="clip" data-start="0" data-duration="__TOTAL__" data-layout-ignore></div>
    <div id="ec-glow" class="clip" data-start="0" data-duration="__TOTAL__" data-layout-ignore></div>
    <div id="ec-content" class="clip" data-start="0" data-duration="__TOTAL__">
      <div id="ec-card" data-layout-ignore></div>
      <img id="ec-logo" src="assets/logo.png" alt="HOPE Chat Live" />
      <div id="ec-title">The Art of <em>Mentorship</em></div>
      <div id="ec-ep">HOPE Chat Live &middot; Season 4 &middot; Episode 3</div>
      <div id="ec-btn"><span>&#9654;</span><span>Watch the full episode</span></div>
      <div id="ec-live">Streamed live Tue, Oct 27 &middot; 12:30 PM ET</div>
      <div id="ec-web">myhopemag.com</div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#ec-wipe1", { yPercent: 100 }, { yPercent: 0, duration: 0.4, ease: "power3.inOut" }, 0);
    tl.fromTo("#ec-wipe2", { yPercent: 100 }, { yPercent: 0, duration: 0.4, ease: "power3.inOut" }, 0.1);
    tl.fromTo("#ec-card", { opacity: 0, y: 60, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "expo.out" }, 0.35);
    tl.fromTo("#ec-logo", { opacity: 0, scale: 0.88 }, { opacity: 1, scale: 1, duration: 0.5, ease: "expo.out" }, 0.45);
    tl.fromTo("#ec-title", { opacity: 0, y: 36, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "expo.out" }, 0.6);
    tl.fromTo("#ec-ep", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 0.85);
    tl.fromTo("#ec-btn", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.6)" }, 1.0);
    tl.fromTo("#ec-live", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 0.95);
    tl.fromTo("#ec-web", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 1.1);
    window.__timelines["endcard"] = tl;
  </script>
</template>
""", COLOR=cfg["color"], PLUM=PLUM, CREAM=CREAM, PEACH=PEACH, TOTAL=f"{total:.3f}")
    open(os.path.join(out, "compositions", "endcard.html"), "w").write(page)


def write_index(cfg, out):
    dur = cfg["dur"]
    total = dur + END_S
    punches = []
    # jump cuts: alternate the frame between 100% and a slight punch-in so each cut reads as intentional
    for k, t in enumerate(cfg["cuts"]):
        punches.append(f'tl.set("#cam", {{ scale: {1.07 if (k + 1) % 2 else 1.0} }}, {t:.3f});')
    for t_in, t_out, scale in cfg.get("punches", []):
        punches.append(f'tl.set("#cam", {{ scale: {scale} }}, {t_in:.3f});')
        punches.append(f'tl.to("#cam", {{ scale: 1, duration: 0.5, ease: "power2.inOut" }}, {t_out:.3f});')

    def host(cid, start, duration, z, kind="graphics"):
        return (f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" '
                f'data-start="{start:.3f}" data-duration="{duration:.3f}" data-track-index="{z + 10}" '
                f'data-track-kind="{kind}" data-width="1080" data-height="1920" style="z-index: {z}"></div>')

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
        top: __FY__px;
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
      #pip {
        position: absolute;
        left: __PX__px;
        top: __PY__px;
        width: __PD__px;
        height: __PD__px;
        border-radius: 50%;
        overflow: hidden;
        background: #1b0c18;
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.4), 0 0 0 6px __CREAM__;
        z-index: 3;
      }
      #pip video {
        position: absolute;
        left: 0;
        top: 0;
        width: __PD__px;
        height: __PD__px;
        object-fit: cover;
      }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="__TOTAL__" data-width="1080" data-height="1920">
      __BACKDROP__

      <div id="frame">
        <div id="cam" data-layout-allow-overflow>
          <video id="v-main" class="clip" src="assets/main.mp4" playsinline data-has-audio="true"
            data-start="0" data-duration="__DUR__" data-track-index="1"></video>
        </div>
      </div>
      <div id="pip">
        <video id="v-pip" class="clip" src="assets/pip.mp4" playsinline muted
          data-start="0" data-duration="__DUR__" data-track-index="2"></video>
      </div>

      __HOOK__
      __BEATS__
      __CAPTIONS__
      __ENDCARD__

      <audio id="music" src="assets/music.m4a" data-start="0" data-duration="__TOTAL__" data-volume="__MUSIC_VOL__" data-track-index="3"></audio>
      <audio id="sfx" src="assets/sfx.m4a" data-start="0" data-duration="__TOTAL__" data-volume="1" data-track-index="4"></audio>
    </div>

    <script>
      const tl = gsap.timeline({ paused: true });
      tl.set("#cam", { scale: 1 }, 0);
      __PUNCHES__
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""", PLUM=PLUM, CX=CARD_X, FY=FRAME_Y, CW=CARD_W, CH=CARD_H, CREAM=CREAM, DUR=f"{dur:.3f}", TOTAL=f"{total:.3f}",
        PX=CARD_X + CARD_W - PIP + 4, PY=FRAME_Y - 14, PD=PIP, MUSIC_VOL=cfg.get("music_vol", 0.4),
        BACKDROP=host("backdrop", 0, total, 0), HOOK=host("hook", 0, dur, 5), BEATS=host("beats", 0, dur, 6),
        CAPTIONS=host("captions", 0, dur, 7, kind="captions"), ENDCARD=host("endcard", dur - 0.15, END_S + 0.15, 9),
        PUNCHES="\n      ".join(punches))
    open(os.path.join(out, "index.html"), "w").write(page)
