# ivice_<r>.png -> linije_<r>.png -> public/projekti/biblioteka-<r>-linije-*.webp
import cv2,numpy as np
for k in 'st':
    a=cv2.imread(f'ivice_{k}.png',-1)[...,:3].astype('f4')/65535; g=np.zeros(a.shape[:2],'f4')
    for c in range(3): g=np.maximum(g,np.maximum(np.abs(cv2.Sobel(a[...,c],cv2.CV_32F,1,0,scale=.25)),np.abs(cv2.Sobel(a[...,c],cv2.CV_32F,0,1,scale=.25))))
    l=np.clip((g-.03)/.09,0,1); l=cv2.GaussianBlur(l,(0,0),.95); l=np.clip(l*1.2,0,1); cv2.imwrite(f'linije_{k}.png',(l*255).astype('u1'))
    for w in(1050,2100): cv2.imwrite(f'../../public/projekti/biblioteka-{k}-linije-{w}.webp',cv2.resize((l*255).astype('u1'),(w,round(w*1441/2100)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,82])
