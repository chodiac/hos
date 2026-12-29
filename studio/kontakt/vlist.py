import cv2,numpy as np,glob
D='../../docs/kontakt/pitanja/'; V=[cv2.resize(cv2.imread(f),(960,540),interpolation=3) for f in sorted(glob.glob(D+'[1-6]-*.png'))]; T=[cv2.resize(cv2.imread(f),(330,715),interpolation=3) for f in sorted(glob.glob(D+'t[1-6]-*.png'))]
cv2.imwrite('vp/lv.png',np.vstack([np.hstack(V[i:i+2]) for i in(0,2,4)])); cv2.imwrite('vp/lt.png',np.hstack(T))
