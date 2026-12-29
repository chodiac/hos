# B1 + B1i -> B1k: soba je jos crtez, namestaj krem linijom (isti postupak kao crtez biblioteke)
import cv2,numpy as np
for a,b,k in(('B1','B1i','B1k'),('BT','BTi','BTk')):
    if not __import__('os').path.exists(b+'.png'): continue
    s=cv2.imread(a+'.png').astype('f4'); i=cv2.imread(b+'.png')[...,:3].astype('f4')/255; i=cv2.GaussianBlur(i,(0,0),.7); g=np.zeros(i.shape[:2],'f4')
    for c in range(3): g=np.maximum(g,np.maximum(np.abs(cv2.Sobel(i[...,c],cv2.CV_32F,1,0,scale=.25)),np.abs(cv2.Sobel(i[...,c],cv2.CV_32F,0,1,scale=.25))))
    l=np.clip((g-.035)/.09,0,1); l=np.clip(cv2.GaussianBlur(l,(0,0),.6)*1.15,0,1)*.95; l=cv2.resize(l,(s.shape[1],s.shape[0]),interpolation=cv2.INTER_AREA)[...,None]; cv2.imwrite(k+'.png',s*(1-l)+np.array([203,219,234],'f4')*l)
