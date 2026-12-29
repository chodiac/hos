# crtez linijom za fazu: R = namestaj, G = soba (sakrivena iza namestaja). vk/{i,z,Ti,Tz}.png -> pek_faze/web/linije_{s,t}.png + linije.json (okvir isecka u tangensima od ose kamere: levo, dole, desno, gore)
import cv2,numpy as np,json
J={}
def L(n,prag=.035):
    i=cv2.GaussianBlur(cv2.imread(f'vk/{n}.png').astype('f4')/255,(0,0),.9); g=np.zeros(i.shape[:2],'f4')
    for c in range(3): g=np.maximum(g,np.hypot(cv2.Sobel(i[...,c],cv2.CV_32F,1,0,scale=.25),cv2.Sobel(i[...,c],cv2.CV_32F,0,1,scale=.25)))
    return np.clip(cv2.GaussianBlur(np.clip((g-prag)/.09,0,1),(0,0),.7)*1.15,0,1)
for r,a,b,f,cx,cy in(('s','i','z',2629.,1734,640),('t','Ti','Tz',3058.,750,864)):
    n=L(a); m=cv2.imread(f'vk/{a}.png').max(2)>8; m=cv2.morphologyEx(m.astype('u1'),cv2.MORPH_CLOSE,np.ones((9,9))); s=L(b,.03)*(1-cv2.GaussianBlur(m.astype('f4'),(0,0),.6))
    y,x=np.where(np.maximum(n,s)>.1); x0,y0,x1,y1=(x.min()-6)//4*4,(y.min()-6)//4*4,(x.max()+10)//4*4,(y.max()+10)//4*4; x0,y0=max(0,x0),max(0,y0)
    o=np.zeros((y1-y0,x1-x0,3),'f4'); o[...,2]=n[y0:y1,x0:x1]; o[...,1]=s[y0:y1,x0:x1]; cv2.imwrite(f'pek_faze/web/linije_{r}.png',np.uint8(o*255+.5)); J[r]=[round(float(v),5) for v in((x0-cx)/f,(cy-y1)/f,(x1-cx)/f,(cy-y0)/f)]; print(r,o.shape,J[r])
    cv2.imwrite(f'pek_faze/l_{r}.png',np.uint8(np.maximum(o[...,1],o[...,2])*200+20))
json.dump(J,open('pek_faze/web/linije.json','w'))
