# Tamni godovi oraha u kuci bez ljubicastog tona: ton iz pecenja, lokalni prosek boje ostaje isti. -> studio/detalji/{u,d}_orah_alb.png, pa node tools/assets.mjs godovi
import numpy as np,cv2,os
D=os.path.dirname(os.path.abspath(__file__)); lin=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4); srgb=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-9)**(1/2.4)-.055)
for n in('u_orah','d_orah'):
    st=lin(cv2.imread(f'{D}/../pek/web/{n}_alb.png')[...,::-1].astype('f4')/255).astype('f4'); al=np.load(f'{D}/../pek/{n}_alb.npy').astype('f4'); m=(al[...,3]>.5)&(al[...,:3].sum(-1)>=0); a=np.maximum(al[...,:3],0)
    if a.shape[0]!=st.shape[0]: print('mera',a.shape,st.shape)
    # koji smer mape odgovara vec obradjenoj slici
    k=[np.corrcoef(b[M].mean(-1).ravel()[::37],st[M].mean(-1).ravel()[::37])[0,1] for b,M in((a,m),(a[::-1],m[::-1]))]; print(n,'poklapanje',np.round(k,3))
    if k[1]>k[0]: a,m=a[::-1],m[::-1]
    assert max(k)>.9
    c=np.maximum(a*np.maximum(1,.03/np.maximum(a.max(-1,keepdims=True),1e-4)),.002); c[~m]=st[~m]; w=m.astype('f4')
    y=c@np.array([.2126,.7152,.0722],'f4'); r=cv2.GaussianBlur(c*w[...,None],(0,0),7)/np.maximum(cv2.GaussianBlur(y*w,(0,0),7),1e-5)[...,None]; c=np.where(m[...,None],y[...,None]*r,c) # god menja samo svetlinu, ton je zajednicki
    g=lambda x:cv2.GaussianBlur(x*w[...,None],(0,0),24); s=g(st)/np.maximum(g(c),1e-5); c=np.where(m[...,None],c*np.clip(s,.6,1.8),st)
    cv2.imwrite(f'{D}/{n}_alb.png',np.clip(srgb(c)*255+.5,0,255).astype('u1')[...,::-1]); print(n,'prosek pre',st[m].mean(0).round(4),'posle',c[m].mean(0).round(4))
