import os, sys, time, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wood7 import *
from e7common import EP
which = sys.argv[1:] or ["skyline","notebook","stage","mic","room","name","photo"]
os.makedirs(f"{EP}/qa/wd", exist_ok=True)
for k in which:
    t0=time.time(); p = Plate(k); t1=time.time(); f = p.frame(5, 8, p_reveal=1.0); print(k, round(t1-t0,2), round(time.time()-t1,3))
    cv2.imwrite(f"{EP}/qa/wd/{k}.jpg", (np.clip(f,0,1)*255).astype(np.uint8))
