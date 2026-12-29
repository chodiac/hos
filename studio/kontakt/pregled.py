import cv2,sys,numpy as np
L=[cv2.resize(cv2.imread(f),(960,540),interpolation=cv2.INTER_AREA) for f in sys.argv[2:]]
if len(L)%2: L.append(L[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(L[i:i+2]) for i in range(0,len(L),2)]))
