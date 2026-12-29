# slojevi + slika na platnu -> pozadine skica
import cv2,numpy as np,math,sys
from slozi import exr,agx,pisi,H
cv=lambda f:cv2.imread(H+'/'+f)[...,::-1].astype('f4')/255
KAM={'sirok':(-.42,6.25,1.46,27,0,-.015,1600,900),'telefon':(-.95,5.35,1.45,36,0,-.15,585,1266)}
def rect(k):
    x,y,z,mm,sx,sy,w,h=KAM[k]; m=max(w,h); f=mm/36*m; d=10.4-.038-y
    X=lambda a:w/2+(a-x)/d*f-sx*m; Y=lambda c:h/2-(c-z)/d*f+sy*m
    return X(-1.938),Y(2.388),X(.038),Y(1.032)
def kadar(k,sl,slika,dan,led,pl,out):
    c=exr(f's_{k}_dan.npy')*np.array(dan)+exr(f's_{k}_led.npy')*led+exr(f's_{k}_{sl}.npy')*pl; im=agx(c); w,h=KAM[k][6:]
    x0,y0,x1,y1=rect(k); A=np.array([[1,0,x0-.5],[0,1,y0-.5],[0,0,1]])@np.diag([(x1-x0)/1400,(y1-y0)/960,1]); s=cv(slika); s=cv2.GaussianBlur(s,(0,0),.45*1400/(x1-x0)/2)
    p=cv2.warpAffine(s,A[:2],(w,h),flags=cv2.INTER_AREA); m=cv2.warpAffine(np.ones((960,1400),'f4'),A[:2],(w,h))[...,None]
    im=im*(1-m)+p*m; pisi(H+'/'+out,im); print(out,[round(v) for v in(x0,y0,x1,y1)])
if __name__=='__main__':
    import json; json.dump({n:rect(k) for n,k in dict(k_alter='sirok',k_boys='sirok',k_tel='telefon').items()},open(H+'/pravougaonici.json','w'))
    kadar('sirok','alter','alter_slika.png',(.11,.135,.18),.6,np.array([3.6,7.2,15.]),'k_alter.png')
    kadar('sirok','boys','boys_talas.png',(.17,.20,.24),.7,np.array([2.6,5.,8.5]),'k_boys.png')
    kadar('telefon','alter','alter_slika.png',(.11,.135,.18),.6,np.array([1.6,2.6,4.6]),'k_tel.png')
