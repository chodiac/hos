# pek/sto_*.npz -> pek/web: s_D, t_D = svetlo na papiru kad soba stoji zatvorena; sir = ceo sto (gotova boja) za pogled nadaleko
import numpy as np,json,os,cv2
D=os.path.dirname(os.path.abspath(__file__))+'/pek/'; rng=np.random.default_rng(2); J={}
kod=lambda x,M:np.clip(np.log2(np.maximum(x,0)/.004+1)/np.log2(M/.004+1),0,1)
def png(n,a): cv2.imwrite(D+'web/'+n+'.png',np.clip(np.floor(a[...,::-1]*255+rng.random(a.shape[:2])[...,None]),0,255).astype('u1'))
OBL={'s':(-14.,-7.,15.,15.),'t':(-7.,-12.,13.,19.)}
for r in 'st':
    q=np.load(f'{D}sto_{r}_D.npz'); l=np.minimum(q['l']/np.maximum(q['a'],.004),8).astype('f4'); x0,y0,x1,y1=OBL[r]; h,w=l.shape[:2]
    X=lambda x:int((x-x0)/(x1-x0)*w); Y=lambda y:int((y1-y)/(y1-y0)*h); a,b=X(.04),X(5.98); l[Y(4.38):Y(3.78),a:b]=l[Y(3.72)-1:Y(3.72)+1,a:b].mean(0)
    l=cv2.bilateralFilter(l,5,.06,1.6); M=float(np.percentile(l,99.98)); png(f'{r}_D',kod(l,M)); J[f'{r}_D']=round(M,4)
q=np.load(D+'sto_sir_D.npz')['l'].astype('f4'); M=float(np.percentile(q,99.98)); png('sir',kod(q,M)); J['sir']=round(M,4); json.dump(J,open(D+'web/sto.json','w')); print(J)
