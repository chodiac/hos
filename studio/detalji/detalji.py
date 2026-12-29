# Sitan reljef u stvarnoj razmeri, bez savova: 0 malter (1 m), 1 plis (.40 m), 2 lan (.20 m), 3 bukle (.25 m). -> studio/detalji/detalj.png (4 kvadrata jedan ispod drugog), pa node tools/assets.mjs detalj
import numpy as np,cv2,os
N=1024; D=os.path.dirname(os.path.abspath(__file__)); rng=np.random.default_rng(7); K=np.fft.fftfreq(N)*N; KX,KY=np.meshgrid(K,K); R=np.hypot(KX,KY)
nor=lambda a:(a-a.mean())/a.std()
def sum_(f): return nor(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N,N)))*f).real)
pojas=lambda k,s=.35:np.exp(-(np.log(np.maximum(R,.5)/k)/s)**2)      # sum oko k talasa po plocici
rav=lambda kx,ky:np.exp(-(KX/kx)**2-(KY/ky)**2)                         # izduzen sum
def meko(a,s): return np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi*s*R/N)**2)).real
def uzmi(a,dx,dy):
    x,y=np.meshgrid(np.arange(N),np.arange(N)); return cv2.remap(np.tile(a,(1,1)).astype('f4'),((x+dx)%N).astype('f4'),((y+dy)%N).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def malter():
    n=N//2; h=np.zeros((n,n),'f4'); x,y=np.meshgrid(np.arange(n,dtype='f4'),np.arange(n,dtype='f4')); og=sum_(rav(9,9))[::2,::2]*4
    for i in range(520): # potezi gletarice: blag nagib preko poteza i jedva vidljiv greben na ivici
        cx,cy=rng.random(2)*n; a=rng.choice([.55,-.65,1.35])+rng.normal(0,.4); l,w=rng.uniform(50,130),rng.uniform(16,42); kr=rng.uniform(-.003,.003)
        dx=(x-cx+n/2)%n-n/2; dy=(y-cy+n/2)%n-n/2; u=dx*np.cos(a)+dy*np.sin(a); v=-dx*np.sin(a)+dy*np.cos(a)+kr*u*u+og
        m=np.clip((w-np.abs(v))/rng.uniform(1.5,9),0,1)*np.clip((l-np.abs(u)+og)/30,0,1); q=rng.normal(0,.30)+v/w*rng.uniform(-.5,.5)+.22*np.exp(-((w-np.abs(v))/1.8)**2); k=m*rng.uniform(.25,.7); h=h*(1-k)+q*k
    h=nor(cv2.resize(np.tile(h,(3,3)),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)[N:2*N,N:2*N]); h=nor(h-meko(h,70)*.6)
    ogr=sum_(rav(5,230))*.5+sum_(rav(230,5))*.5; zrno=sum_(pojas(300,.6)); sr=sum_(pojas(90,.8)); rupe=np.clip(sum_(pojas(120,.4))-2.5,0,1)*2
    return h*.50+zrno*.24+sr*.30+ogr*.12-rupe*1.5
def plis():
    legla=sum_(pojas(7,.6)); smer=sum_(pojas(15,.6)); dl=sum_(rav(330,150)); mrv=sum_(pojas(70,.6))
    return legla*.42+smer*.30+meko(dl,.8)*1.0+mrv*.34
def lan():
    n=60; x,y=np.meshgrid(np.arange(N)/N,np.arange(N)/N); a=sum_(rav(3,26))*.0011+sum_(pojas(12))*.0006; b=sum_(rav(26,3))*.0011+sum_(pojas(12))*.0006; u=(x+a)*n; v=(y+b)*n
    du=np.repeat(rng.normal(0,1,n),N//n+1)[:N]; iu=np.floor(u).astype(int)%n; iv=np.floor(v).astype(int)%n; tu,tv=rng.normal(0,1,n),rng.normal(0,1,n)
    pu=np.sqrt(np.clip(1-((u%1-.5)*2/(.93+.05*tu[iu]))**2,0,1)); pv=np.sqrt(np.clip(1-((v%1-.5)*2/(.93+.05*tv[iv]))**2,0,1)); pre=((iu+iv)%2).astype(float)
    ku=.5+.5*np.sin(np.pi*(v%1))*(pre*2-1); kv=.5-.5*np.sin(np.pi*(u%1))*(pre*2-1); hu=pu*(.45+.55*ku)+tu[iu]*.05*pu; hv=pv*(.45+.55*kv)+tv[iv]*.05*pv
    vl=np.where(hu>hv,sum_(rav(260,40)),sum_(rav(40,260))); cv=np.clip(sum_(rav(5,60))-1.7,0,1)*np.where(hv>=hu,1,.2)+np.clip(sum_(rav(60,5))-1.7,0,1)*np.where(hu>hv,1,.2)
    return nor(np.maximum(hu,hv))*.95+vl*.26+cv*.8
def bukle():
    from scipy.spatial import cKDTree
    def celije(m):
        g=(np.stack(np.meshgrid(np.arange(m),np.arange(m)),-1).reshape(-1,2)+rng.uniform(.05,.95,(m*m,2)))/m; t=cKDTree(np.vstack([g+[i,j] for i in(-1,0,1) for j in(-1,0,1)])); x,y=np.meshgrid(np.arange(N)/N,np.arange(N)/N)
        q=np.stack([x+wa,y+wb],-1).reshape(-1,2); d,i=t.query(q,k=2,workers=4); return (d*m).reshape(N,N,2),(i[:,0]%(m*m)).reshape(N,N)
    wa,wb=sum_(pojas(45,.5))*.0032,sum_(pojas(45,.5))*.0032; (d,i),r=celije(38),rng.normal(0,1,38*38); f=d[...,0]; pup=np.clip(1-(f/.62)**2,0,1); rub=np.clip((d[...,1]-f)/.22,0,1)
    uvoj=np.cos(f*17+r[i]*3)*.5; (d2,i2)=celije(71); sitne=np.clip(1-(d2[...,0]/.6)**2,0,1); vl=sum_(pojas(240,.5))
    return pup*rub*2.2+uvoj*rub*.55+sitne*.8+r[i]*.22+vl*.22+sum_(pojas(6))*.2
S=[]
for f in(malter,plis,lan,bukle):
    h=nor(f()); h=np.tanh(h*.55); S.append(np.clip(127.5+h*120,0,255).astype('u1')); print(f.__name__,S[-1].mean().round(1),S[-1].std().round(1))
cv2.imwrite(D+'/detalj.png',np.vstack(S)); cv2.imwrite(D+'/pregled.png',np.vstack([np.hstack(S[:2]),np.hstack(S[2:])]))
