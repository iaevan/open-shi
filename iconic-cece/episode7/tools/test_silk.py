import os, sys, time, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from silk7 import *
from e7common import EP, PH
os.makedirs(f"{EP}/qa/sk", exist_ok=True)
def save(n, f): cv2.imwrite(f"{EP}/qa/sk/{n}.jpg", (np.clip(f,0,1)*255).astype(np.uint8))
posters = [Poster(poster_rabbit()), Poster(poster_show()), Poster(poster_settles())]
t0=time.time()
imgs=[]
for i,p in enumerate(posters):
    im = p.render(prog=len(p.layers), reg_scale=0.0); imgs.append(im); print(i, time.time()-t0)
    save(f"p{i}", cv2.resize(im,(540,810),interpolation=cv2.INTER_AREA))
art = cv2.imread(f"{PH}/D05.jpg").astype(np.float32)/255
c = imgs[1].copy(); tipin(c, art, posters[1].spec["shots"]["frame"], 1.0); imgs[1]=c
frame = shop_bg()
for k,(im,cx) in enumerate(zip(imgs,(420,960,1500))): place_poster(frame, im, cx, 540, .62)
save("wall", frame)
c2 = posters[0].render(prog=3.4, reg_scale=1.0); save("build", cv2.resize(c2,(540,810)))
