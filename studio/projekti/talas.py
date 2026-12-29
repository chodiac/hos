import cv2,numpy as np,os
H=os.path.dirname(os.path.abspath(__file__))+'/'
rng=np.random.default_rng(4)
def sum_(n): return cv2.resize(rng.random((n*2//3+1,n)).astype('f4'),(1400,960),interpolation=cv2.INTER_CUBIC)-.5
s=cv2.imread(H+'boys_slika.png').astype('f4')/255; l=cv2.imread(H+'boys_linije.png',0).astype('f4')[...,None]/255
y,x=np.mgrid[:960,:1400]; d=np.hypot(x-60,(y-930)*1.0)/1400+sum_(8)*.10+sum_(40)*.035
t=.60; m=np.clip((t-d)/.05,0,1)[...,None]; m=m*m*(3-2*m)
esp=np.array([13,20,30])/255; kr=np.array([195,205,224])/255
c=esp*1.15+(kr-esp)*l*.8; iv=(np.clip(m/.05,0,1)*(1-np.clip((m-.05)/.4,0,1)))
cv2.imwrite(H+'boys_talas.png',np.clip((c*(1-m)+s*m+kr*iv*.22)*255,0,255).astype('u1'))
