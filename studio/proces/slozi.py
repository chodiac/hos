# pek/sto_*.npz -> pek/web/{s,t}_{alb,A,B,C}.png + sto.json : boja stola i papira, i tri svetla u logaritamskom zapisu
import numpy as np,json,os,cv2,sys
D=os.path.dirname(os.path.abspath(__file__))+'/pek/'; os.makedirs(D+'web',exist_ok=True); rng=np.random.default_rng(2); J={}
kod=lambda x,M:np.clip(np.log2(np.maximum(x,0)/.004+1)/np.log2(M/.004+1),0,1); srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
def png(n,a): cv2.imwrite(D+'web/'+n+'.png',np.clip(np.floor(a[...,::-1]*255+rng.random(a.shape[:2])[...,None]),0,255).astype('u1'))
OBL={'s':(-14.,-7.,15.,15.),'t':(-7.,-12.,13.,19.)} # isto kao u pecenje.py
def klupa(l,r): # klupa izraste kasnije od zidova; dok je nema, papir ispod nje dobija svetlo od ispred
    x0,y0,x1,y1=OBL[r]; h,w=l.shape[:2]; X=lambda x:int((x-x0)/(x1-x0)*w); Y=lambda y:int((y1-y)/(y1-y0)*h); l=l.copy(); a=X(.04); b=X(5.98); q=l[Y(3.72)-1:Y(3.72)+1,a:b].mean(0); l[Y(4.38):Y(3.78),a:b]=q; return l
for r in 'st':
    if not os.path.exists(f'{D}sto_{r}_C.npz'): continue
    a=np.load(f'{D}sto_{r}_K.npz')['a']; png(r+'_alb',srgb(a)); J['sto_'+r]={}
    for w in 'ABC':
        q=np.load(f'{D}sto_{r}_{w}.npz'); l=q['l']/np.maximum(q['a'],.004); l=np.minimum(l,8).astype('f4'); l=klupa(l,r) if w in 'BC' else l; l=cv2.bilateralFilter(l,5,.06,1.6) 
        M=float(np.percentile(l,99.98)); png(f'{r}_{w}',kod(l,M)); J['sto_'+r][w]=round(M,4); print(r,w,l.shape,round(M,2),'sredina',np.round(l.mean((0,1)),3))
json.dump(J,open(D+'web/sto.json','w'))
