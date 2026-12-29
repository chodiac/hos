# film/f + natpisi sajta -> film/v/*.png, pa MP4 kroz Blender: python spoji.py
import cv2,numpy as np,os
W,H=960,540; os.makedirs('film/v',exist_ok=True)
# boje se mesaju premnozene
ui={f:cv2.resize(cv2.imread(f'film/ui_{f}.png',-1).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA) for f in('P0','P1a','V1')}   # vec premnozeno? vidi dole
kraj=cv2.imread('film/f/095.png').astype(np.float32)
m=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def sloj(im,f,o): a=ui[f][...,3:]/255*o; return im*(1-a)+ui[f][...,:3]*a
S=[(0,0)]*22+[(i,i) for i in range(96)]+[(95,95)]*34   # stanka, pokret, stanka
for n,(i,_) in enumerate(S):
    im=cv2.imread(f'film/f/{min(i,80):03d}.png').astype(np.float32); z=m(i,76,94); im=im*(1-z)+kraj*z
    a,b=1-m(i,3,14),m(i,78,95)
    if b<=0: U=ui['P0']*a+ui['P1a']*(1-a)
    else:
        U=ui['P1a']*(1-b)+ui['V1']*b; U[390:,815:]=(ui['P1a']*max(0,1-2*b)+ui['V1']*max(0,2*b-1))[390:,815:]   # natpis prostorije: prvo jedan nestane, pa drugi dodje
    al=U[...,3:]/255; im=im*(1-al)+np.divide(U[...,:3],1)*al; cv2.imwrite(f'film/v/{n:03d}.png',np.clip(im,0,255).astype(np.uint8))
print(len(S))
