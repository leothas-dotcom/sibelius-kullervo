"""Arkki maalatuista ruuduista: arkki1.py <otos> <kansio> <ulos.jpg> [sarakkeita leveys] [y0 y1 x0 x1 rajaus]"""
import glob, sys
import cv2, numpy as np, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import otokset1 as O
o, k, u = sys.argv[1:4]; s, lev = (int(x) for x in sys.argv[4:6]) if len(sys.argv) > 5 else (3, 640); r = [int(x) for x in sys.argv[6:10]]; F = sorted(glob.glob(k + "/0*.jpg")); A = []
for f in F:
    a = cv2.imread(f); a = a[r[0]:r[1], r[2]:r[3]] if r else a; a = cv2.resize(a, (lev, int(a.shape[0] * lev / a.shape[1])), interpolation=cv2.INTER_AREA if lev < a.shape[1] else cv2.INTER_CUBIC); cv2.putText(a, "%.2f" % (O.OTOKSET[o][0] + int(f[-9:-4]) / 24), (8, 26), 0, .8, (0, 0, 220), 2); A.append(a)
while len(A) % s: A.append(A[-1] * 0)
cv2.imwrite(u, np.vstack([np.hstack(A[i:i + s]) for i in range(0, len(A), s)]))
