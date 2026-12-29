# list.py izlaz.png sl1 sl2 ... : kontrolni list, visina 400
import cv2,sys,numpy as np
im=[cv2.imread(f) for f in sys.argv[2:]]; r=[]; red=[]; w=0
for a in im:
    a=cv2.resize(a,(round(a.shape[1]*400/a.shape[0]),400))
    if w+a.shape[1]>1500: r.append(red); red=[]; w=0
    red.append(a); w+=a.shape[1]
r.append(red); W=max(sum(a.shape[1] for a in q) for q in r); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(q+[np.zeros((400,W-sum(a.shape[1] for a in q),3),'u1')]) for q in r]))
