import os, sys, time, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coll7 import *
from e7common import EP
os.makedirs(f"{EP}/qa/cl", exist_ok=True)
def save(n, f): cv2.imwrite(f"{EP}/qa/cl/{n}.jpg", (np.clip(f,0,1)*255).astype(np.uint8))
t0=time.time()
f = table_base()
torn(f, [(0,0),(1100,0),(1000,1080),(0,1080)], PAPERS["plum"], seed=3)
torn(f, [(900,0),(1920,0),(1920,1080),(1000,1080)], PAPERS["teal"], seed=4)
torn(f, blob(1000,600,420,300,seed=9), PAPERS["cream"], seed=6)
cols = dict(kettle="mustard", cup="cream", domino="cream", lamp="red", chair="sage", clock="cream", calendar="cream", holly="teal", bubble="mustard", bubble2="pink")
pos = dict(kettle=(300,260), cup=(640,260), domino=(980,260), lamp=(1300,260), chair=(1620,260), clock=(300,720), calendar=(640,720), holly=(980,720), bubble=(1300,720), bubble2=(1620,720))
for n,(x,y) in pos.items():
    sp = Sprite(n, cols[n], seed=3, scale=.8); blit(f, sp.rgb, sp.a, x, y, rot=(x%7)-3)
print("sprites", time.time()-t0)
ransom(f, "VIVID", 960, 930, 5, 0, size=100)
typed_slip(f, "ARE WE MAKING ROOM TO ENJOY THE PEOPLE AND EXPERIENCES WE VALUE?", 960, 540, 5, 0, 3, size=40)
save("sheet", f)
f2 = table_base(); clipping(f2, "H04", (.52,.14,.55), 960, 540, 640, 860, .0, 0); save("clip0", f2)
f3 = table_base(); clipping(f3, "H04", (.52,.14,.55), 960, 540, 640, 860, 1.0, 0); save("clip1", f3)
print("done", time.time()-t0)
