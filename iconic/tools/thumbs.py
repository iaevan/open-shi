"""Two YouTube thumbnail candidates for ICONIC: Her Story, built as one-frame HyperFrames pages (HOPE palette, the provided CeCe photos).

    python3 -I iconic/tools/thumbs.py     ->  $ICONIC_WORK/build/thumb{A,B}/ and the 1280x720 JPEGs in $ICONIC_WORK/out/thumb_{A,B}.jpg
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film  # noqa: E402

MEDIA = os.path.join(film.BUILD, "media")
GSAP = "/home/user/open-shi/s4e4/recap/assets/gsap.min.js"
SERIF = "'Playfair Display', Georgia, serif"
SANS = "'Inter', Arial, sans-serif"

PAGES = {
    "A": f"""
  <div class="bg"></div>
  <div class="photo" style="left:940px;top:0;width:980px;height:1080px"><img src="assets/fg_ipink.jpg" style="object-position:46% 22%"></div>
  <div class="fade" style="left:920px;width:400px;background:linear-gradient(to right, {film.INK}, rgba(14,6,12,0))"></div>
  <div class="abs lab" style="left:118px;top:112px;font-size:34px;color:{film.GOLD}">Hope Media Group presents</div>
  <div class="abs" style="left:104px;top:178px;font-family:{SERIF};font-size:268px;line-height:1;letter-spacing:.02em;color:{film.CREAM}">ICONIC</div>
  <div class="abs lab" style="left:124px;top:512px;font-size:64px;letter-spacing:.46em;color:{film.CREAM}">Her Story</div>
  <div class="abs" style="left:124px;top:626px;width:170px;height:6px;background:{film.GOLD}"></div>
  <div class="abs" style="left:116px;top:672px;font-family:{SERIF};font-size:156px;line-height:1.02;color:{film.GOLD}">CeCe<br>Winans</div>
""",
    "B": f"""
  <div class="bg"></div>
  <div class="photo" style="left:0;top:0;width:960px;height:1080px"><img src="assets/fg_i3796.jpg" style="object-position:50% 30%;filter:sepia(.35) contrast(1.05)"></div>
  <div class="photo" style="left:960px;top:0;width:960px;height:1080px"><img src="assets/fg_ipink.jpg" style="object-position:50% 22%"></div>
  <div class="abs" style="left:955px;top:0;width:10px;height:1080px;background:{film.GOLD}"></div>
  <div class="fade" style="left:0;width:960px;top:560px;height:520px;background:linear-gradient(to top, rgba(14,6,12,.92), rgba(14,6,12,0))"></div>
  <div class="fade" style="left:960px;width:960px;top:560px;height:520px;background:linear-gradient(to top, rgba(14,6,12,.92), rgba(14,6,12,0))"></div>
  <div class="abs" style="left:0;width:960px;text-align:center;top:800px;font-family:{SERIF};font-size:150px;line-height:1;color:{film.CREAM}">Priscilla</div>
  <div class="abs" style="left:960px;width:960px;text-align:center;top:800px;font-family:{SERIF};font-size:150px;line-height:1;color:{film.GOLD}">CeCe</div>
  <div class="abs" style="left:884px;top:468px;width:152px;height:152px;border-radius:76px;background:{film.GOLD};color:{film.INK};font-family:{SANS};font-weight:700;font-size:96px;line-height:146px;text-align:center">→</div>
  <div class="fade" style="left:0;width:1920px;top:0;height:260px;background:linear-gradient(to bottom, rgba(14,6,12,.85), rgba(14,6,12,0))"></div>
  <div class="abs lab" style="left:0;width:1920px;text-align:center;top:62px;font-size:46px;letter-spacing:.34em;color:{film.CREAM};text-shadow:0 2px 18px rgba(0,0,0,.7)">ICONIC · Her Story</div>
""",
}

CSS = f"""
  *{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1920px;height:1080px;overflow:hidden;background:{film.INK}}}
  .bg{{position:absolute;inset:0;background:radial-gradient(circle at 78% 40%, rgba(176,42,122,.55), rgba(74,15,63,.55) 40%, {film.INK} 78%)}}
  .abs{{position:absolute;white-space:nowrap}}
  .lab{{font-family:{SANS};font-weight:700;text-transform:uppercase;letter-spacing:.2em}}
  .photo{{position:absolute;overflow:hidden}} .photo img{{width:100%;height:100%;object-fit:cover}}
  .fade{{position:absolute;top:0;bottom:0}}
"""


def main():
    for key, body in PAGES.items():
        d = os.path.join(film.BUILD, f"thumb{key}")
        os.makedirs(os.path.join(d, "assets"), exist_ok=True)
        shutil.copy(GSAP, os.path.join(d, "assets", "gsap.min.js"))
        for fn in ("package.json", "hyperframes.json"):
            shutil.copy(os.path.join("/home/user/open-shi/s4e4/recap", fn), os.path.join(d, fn))
        open(os.path.join(d, "meta.json"), "w").write(f'{{"id":"thumb{key}","name":"thumb {key}"}}')
        for fn in ("fg_ipink.jpg", "fg_i3796.jpg"):
            dst = os.path.join(d, "assets", fn)
            if not os.path.exists(dst):
                shutil.copy(os.path.join(MEDIA, fn), dst)
        html = f"""<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080">
<script src="assets/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="1920" data-height="1080" data-no-timeline>{body}</div>
</body></html>"""
        open(os.path.join(d, "index.html"), "w").write(html)


if __name__ == "__main__":
    main()
