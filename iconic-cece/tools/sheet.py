"""contact sheet of QA stills: python3 sheet.py <dir> <out.jpg> [cols]"""
import sys, glob, os, cv2, numpy as np
fs = sorted(glob.glob(sys.argv[1] + "/t*.jpg")); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 2
tw = 960 if cols <= 2 else 640; th = tw * 9 // 16; tiles = []
for f in fs:
    im = cv2.resize(cv2.imread(f), (tw, th), interpolation=cv2.INTER_AREA)
    t = float(os.path.basename(f)[1:-4]); cv2.putText(im, f"{int(t//60)}:{t%60:05.2f}", (10, 28), cv2.FONT_HERSHEY_SIMPLEX, .8, (0, 255, 255), 2, cv2.LINE_AA)
    tiles.append(im)
while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
cv2.imwrite(sys.argv[2], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
