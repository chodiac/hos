import os
import cv2,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
L=cv2.imread(H+'/../pek/lut.png')[::-1,:,::-1].astype('f4')/255; T=L.reshape(32,32,32,3).transpose(2,0,1,3)  # [r,g,b]
def exr(f): return np.load(os.path.join(H,f[:-4]+'.npy')).astype('f4')
def agx(c):
    t=np.clip((np.log2(np.maximum(c,0)+2.**-10)+10)/16.5,0,1)*31; i=np.minimum(t.astype(int),30); f=t-i; o=0
    for k in range(8):
        d=[(k>>a)&1 for a in range(3)]; w=1
        for a in range(3): w=w*(f[...,a] if d[a] else 1-f[...,a])
        o=o+T[i[...,0]+d[0],i[...,1]+d[1],i[...,2]+d[2]]*w[...,None]
    return o
def pisi(f,a): cv2.imwrite(f,(np.clip(a*255+.5,0,255).astype('u1'))[...,::-1])
if __name__=='__main__':
    r=[]
    for k in('sirok','telefon'):
        d,l=exr(f't_{k}_dan.exr'),exr(f't_{k}_led.exr')
        for u in(1,.3): im=agx(d*u+l); r.append(im)
    h=563; x=np.zeros((h+363,1290,3),'f4'); x[:360,:640]=r[0]; x[:360,645:1285]=r[1]; x[363:363+563,:260]=r[2]; x[363:926,265:525]=r[3]; pisi(H+'/t.png',x)
