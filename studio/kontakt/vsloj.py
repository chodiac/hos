# slojevi za skice: crtez linijom preko rendera, talas izmedju dva stanja, rec "ideja" kao cist crtez. vk/*.png -> vk/s_*.png
import cv2,numpy as np
R=lambda n:cv2.imread(f'vk/{n}.png').astype('f4')
def linije(n):
    i=cv2.GaussianBlur(R(n)/255,(0,0),.7); g=np.zeros(i.shape[:2],'f4')
    for c in range(3): g=np.maximum(g,np.maximum(np.abs(cv2.Sobel(i[...,c],cv2.CV_32F,1,0,scale=.25)),np.abs(cv2.Sobel(i[...,c],cv2.CV_32F,0,1,scale=.25))))
    l=np.clip(cv2.GaussianBlur(np.clip((g-.035)/.09,0,1),(0,0),.6)*1.15,0,1)*.95; return cv2.resize(l,(i.shape[1]//2,i.shape[0]//2),interpolation=cv2.INTER_AREA)[...,None]
C=np.array([203,219,234],'f4'); T=np.array([174,217,255],'f4'); W=lambda n,i:cv2.imwrite(f'vk/s_{n}.png',np.clip(i,0,255).astype('u1'))
def talas(a,b,cx,cy,r):   # a unutra (vec materijal), b napolju (jos crtez)
    h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w].astype('f4'); u=np.arctan2(y-cy,x-cx); d=np.hypot(x-cx,y-cy)-r-r*.03*np.sin(u*7+1)-r*.018*np.sin(u*17); m=np.clip(.5-d/3,0,1)[...,None]
    s=np.exp(-np.abs(d+7)/9)[...,None]*.28; o=a*m+b*(1-m); return o,s,m
for p,lin,cx,cy,r in(('','i',555,470,400),('T','Ti',90,560,400)):
    L=linije(lin); rk=R(p+'R')*(1-L)+C*L; W((p or 'V')+'R',rk)
    o,s,m=talas(R(p+'D'),rk,cx,cy,r); soba=(np.abs(R(p+'D')-R(p+'D')[3,3]).sum(2)>26).astype('f4'); soba=cv2.morphologyEx(soba,cv2.MORPH_CLOSE,np.ones((61,61)))[...,None]; W((p or 'V')+'D',o+T*s*soba)
    if p: continue
    W('VG',R('G')*(1-L)+C*L); bg=np.full_like(R('K'),0)+R('K')[3,3]; U=4; z=np.zeros((810*U,1440*U),'u1'); X=lambda x,s:867+(x-3)*s; Z=lambda h,s:320-(h-1.2)*s; A,B,P1,P2=119.5,84.3,108.2,91.
    def pl(*q,zat=False,w=1.5): cv2.polylines(z,[np.int32([[x*U,y*U] for x,y in q])],zat,255,int(w*U),cv2.LINE_AA)
    pl((X(-.2,A),Z(-.2,A)),(X(6.2,A),Z(-.2,A)),(X(6.2,A),Z(2.45,A)),(X(-.2,A),Z(2.45,A)),zat=True,w=2.2); f=[(X(0,A),Z(0,A)),(X(6,A),Z(0,A)),(X(6,A),Z(2.25,A)),(X(0,A),Z(2.25,A))]; b=[(X(0,B),Z(0,B)),(X(6,B),Z(0,B)),(X(6,B),Z(2.43,B)),(X(0,B),Z(2.43,B))]
    pl(*f,zat=True,w=2.2); pl(*b,zat=True); [pl(i,j) for i,j in zip(f,b)]; pl((X(0,P1),Z(.28,P1)),(X(0,P2),Z(.28,P2)),(X(0,P2),Z(2.2,P2)),(X(0,P1),Z(2.2,P1)),zat=True)
    n=cv2.imread('vk/i.png').max(2); n=cv2.morphologyEx((n>8).astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9))); n=cv2.resize(n,(1440,810),interpolation=cv2.INTER_NEAREST)[...,None]; q=cv2.resize(z,(1440,810),interpolation=cv2.INTER_AREA)[...,None]/255*(1-n); L2=np.maximum(L,q); W('VI',bg*(1-L2)+C*L2)
