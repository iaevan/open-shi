import os, sys, time, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half7 import *
from e7common import EP
os.makedirs(f"{EP}/qa/ht", exist_ok=True)
def save(n, f): cv2.imwrite(f"{EP}/qa/ht/{n}.jpg", (np.clip(f,0,1)*255).astype(np.uint8))
t0=time.time()
n = Numerals([1.0, 3.0, 5.0]); save("num", n.frame(6.0)); print("num", time.time()-t0)
t0=time.time(); p = Newsprint("H10", (.50,.30,.60)); save("news", p.frame(3, 1.0)); print("news", time.time()-t0)
t0=time.time(); z = SnapZoom("H10", (.50,.30,.60), .47, .26); save("zoomA", z.frame(1, 1.0)); save("zoomB", z.frame(1, 7.0)); save("zoomC", z.frame(1, 12.0, ignite=1, gold_r=300)); print("zoom", time.time()-t0)
t0=time.time(); pr = Proofs("H12", (.52,.40,.70)); save("proof", pr.frame(0, 0)); save("proof2", pr.frame(0, 700)); print("proof", time.time()-t0)
t0=time.time(); st = Stamp("H02", (.52,.30,.62)); save("stamp", st.frame(2, 1.0)); print("stamp", time.time()-t0)
