import cv2,numpy as np,sys
L=[]
for n in sys.argv[1:]:
    i=cv2.imread(f'vp/{n}.png')
    L.append(np.zeros((405,720,3),'u1') if i is None else cv2.copyMakeBorder(cv2.resize(i,(338,405)),0,0,0,382,0) if n[0]=='T' else cv2.resize(i,(720,405)))
if len(L)%2: L.append(L[0]*0)
cv2.imwrite('vp/l.png',np.vstack([np.hstack(L[i:i+2]) for i in range(0,len(L),2)]))
