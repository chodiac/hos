# platno/*_ivice.png -> *_linije.png : crtez linijom na tamnom platnu
import cv2,numpy as np,os
H=os.path.dirname(os.path.abspath(__file__))+'/platno/'
for k in('alter','boys','porodicni','stan','spavaca'):
    a=cv2.imread(f'{H}{k}_ivice.png',-1)[...,:3].astype('f4')/65535
    g=np.zeros(a.shape[:2],'f4')
    for c in range(3): g=np.maximum(g,np.maximum(np.abs(cv2.Sobel(a[...,c],cv2.CV_32F,1,0,scale=.25)),np.abs(cv2.Sobel(a[...,c],cv2.CV_32F,0,1,scale=.25))))
    l=np.clip((g-.035)/.09,0,1); l=cv2.GaussianBlur(l,(0,0),.95); l=np.clip(l*1.2,0,1); cv2.imwrite(f'{H}{k}_linije.png',(l*255).astype('u1'))
