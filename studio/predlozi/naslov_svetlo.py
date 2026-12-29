# Skica B: svetlo iza slova, racunato na malteru (linearno), iz maske slova. python studio/predlozi/naslov_svetlo.py
import numpy as np
from PIL import Image, ImageFilter
K='docs/naslov/kadrovi/'
lin=lambda a: np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a: np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
for w,f in ((1759,66),(1440,43),(375,42)):
    M=Image.open(f'{K}maska_{w}.png').convert('L'); C=Image.open(f'{K}cist_{w}.png').convert('RGB').resize(M.size,Image.LANCZOS); f*=2
    zid=lin(np.asarray(C,np.float32)/255); lum=zid.mean(2); meko=lin(np.asarray(C.convert('L').filter(ImageFilter.GaussianBlur(f*.5)),np.float32)/255)
    sara=np.clip(lum/np.maximum(meko,.004),.55,1.7)[...,None]                       # samo tekstura maltera, bez postojeceg svetla
    b=lambda r,dy=0: np.roll(np.asarray(M.filter(ImageFilter.GaussianBlur(f*r)),np.float32)/255,int(f*dy),0)[...,None]
    sjaj=1.05*b(.07)+.95*b(.2)+1.15*b(.55)                                          # razmak slova od zida: jezgro, prelaz, rasuto
    out=zid+sara*sjaj*np.array([.50,.315,.175],np.float32)*.62
    rub=np.clip(b(.012,.012)*1.25,0,1); out=out*(1-rub*.82)                          # ivica slova u senci, debljina lima
    Image.fromarray((srgb(out)*255+.5).clip(0,255).astype(np.uint8)).save(f'{K}svetlo_{w}.png')
