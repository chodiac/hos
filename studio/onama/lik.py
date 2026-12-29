# Opsti lik za skice (NIJE portret osnivaca): poprsje iz jednostavnih oblika, samo raspored svetla. python lik.py -> lik.npy, lik.png
import numpy as np; from PIL import Image,ImageFilter
W,H=264,336; X,Z=np.meshgrid(np.linspace(-1.1,1.1,W),np.linspace(1.35,-1.45,H))
v=lambda *a:np.array(a,float)
def el(p,c,r): q=(p-v(*c))/v(*r); n=np.linalg.norm(q,axis=-1); return (n-1)*min(r)
def sm(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def rot(p,a): c,s=np.cos(a),np.sin(a); return np.stack([c*p[...,0]+s*p[...,1],-s*p[...,0]+c*p[...,1],p[...,2]],-1)
def sdf(p):
    q=rot(p,.42)      # glava blago okrenuta
    g=sm(el(q,(0,0,.42),(.40,.46,.50)),el(q,(0,-.12,.14),(.29,.32,.34)),.18)
    g=sm(g,el(q,(0,-.47,.30),(.055,.10,.13)),.07)
    for s in(-1,1): g=-sm(-g,el(q,(s*.155,-.47,.41),(.085,.07,.055)),.07)
    g=sm(g,el(q,(0,-.415,.115),(.10,.05,.035)),.04)
    k=sm(el(q,(0,.10,.56),(.47,.50,.46)),el(q,(0,.26,.18),(.42,.30,.52)),.16); k=np.maximum(k,-(el(q,(.03,-.50,.24),(.36,.46,.50))))
    vr=np.maximum(np.hypot(p[...,0],p[...,1]-.08)-.175,np.abs(p[...,2]+.28)-.42)
    t=sm(el(p,(0,.12,-1.42),(.88,.40,.86)),el(p,(0,.08,-.66),(.40,.26,.16)),.30); koza=sm(g,vr,.10)
    return koza,k,t
sve=lambda p:np.minimum.reduce(sdf(p))
P=np.stack([X,np.full_like(X,-2.2),Z],-1); d=np.zeros_like(X)
for _ in range(90): d+=np.clip(sve(P+np.stack([0*d,d,0*d],-1)),-.1,.3)*.8
Q=P+np.stack([0*d,d,0*d],-1); hit=(sve(Q)<.012)&(d<3.6); e=.004
N=np.stack([sve(Q+v(*a)*e)-sve(Q-v(*a)*e) for a in np.eye(3)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9
L=v(-.62,-.62,.50); L/=np.linalg.norm(L); s=np.ones_like(d); t=.05
for _ in range(40): h=sve(Q+N*.02+L*t); s=np.minimum(s,np.clip(9*h/t,0,1)); t+=.04
i=np.argmin(np.stack(sdf(Q),0),0); alb=np.choose(i,[1.,.20,.42]); f=np.clip((N@L),0,1)*s
lum=np.where(hit,alb*(.10+.95*f+.10*np.clip(N[...,0]*.8+.1,0,1)),-1.); lum[hit]=np.clip(lum[hit],0,1)**.62
np.save('lik.npy',np.stack([lum,i],0)); print(np.percentile(lum[(i==0)&hit&(Z>-.05)],[2,10,25,50,75,90,98]).round(2)); im=np.where(hit,lum,.10+.10*np.clip(1-np.hypot(X+.5,Z-.2)/1.6,0,1)); c=np.stack([im*250+6,im*214+4,im*180+2],-1).clip(0,255).astype('uint8'); Image.fromarray(c).resize((792,1008),3).save('lik.png'); Image.fromarray(c).resize((792,1008),3).filter(ImageFilter.GaussianBlur(9)).save('lik_mek.png')
