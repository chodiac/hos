# crtez.py -> public/3d/nacrt.json : svaki potez je linija sa svojim vremenom, a olovka ide istim putem. python potezi.py
# potez = [debljina mm, providnost %, t0, t1, [x,y,x,y...] u mm]; t je 0..1000. zidovi = popunjeni poligoni. put = [t,x,y] vrh olovke tokom skice
import json,math,os
import crtez as C
os.chdir(os.path.dirname(os.path.abspath(__file__)))
class Hvataj(C.SVG):
    def __init__(s,ras): super().__init__(ras); s.L=[]; s.F=[]; Hvataj.z=s
    def l(s,P,w=.012,o=1,dash=None): s.L.append((P,w,o))
    def pun(s,P,o): s.F.append((P,o))
    def kraj(s,f): pass
C.SVG=Hvataj
duz=lambda P:sum(math.dist(a,b) for a,b in zip(P,P[1:]))
def proredi(P,e):
    """Douglas-Peucker, da fajl bude mali"""
    if len(P)<3: return P
    (ax,ay),(bx,by)=P[0],P[-1]; L=math.hypot(bx-ax,by-ay); m,k=0,0
    for i in range(1,len(P)-1):
        x,y=P[i]; d=abs((bx-ax)*(ay-y)-(ax-x)*(by-ay))/L if L>1e-6 else math.hypot(x-ax,y-ay)
        if d>m: m,k=d,i
    return proredi(P[:k+1],e)[:-1]+proredi(P[k:],e) if m>e else [P[0],P[-1]]
r=lambda v:int(round(v*1000))
ravno=lambda P,e:[c for p in proredi(P,e) for c in(r(p[0]),r(p[1]))]
def skica():
    C.skica('s'); L=[x for x in Hvataj.z.L if x[2]>0]
    # grupe po redosledu iz crtez.py; ponovljeni potezi iste linije idu zajedno sa prvim
    i=0; G={}
    for ime,broj,po in(('soba',4,3),('spolj',4,2),('ose',4,1),('polica',1,2),('fot',4,2),('sto',1,3),('tepih',1,2),('sraf',46,1)):
        G[ime]=[L[i+q*po:i+(q+1)*po] for q in range(broj)]; i+=broj*po
    assert i==len(L),(i,len(L))
    t=0; put=[]; out=[]; tac=None
    for ime,sp in(('ose',1.),('soba',1.),('spolj',1.),('polica',1.),('fot',1.2),('sto',1.2),('tepih',.8),('sraf',.42)):
        for g in G[ime]:
            P=g[0][0]
            if tac and ime!='sraf' and math.dist(tac,P[-1])<math.dist(tac,P[0]): g=[(Q[::-1],w,o) for Q,w,o in g]; P=g[0][0]
            if tac: t+=.06 if ime=='sraf' else .10+.22*math.sqrt(math.dist(tac,P[0]))
            t0=t; D=duz(P); Q=proredi(P,.03); pre=0; put.append((t,*P[0]))
            for a,b in zip(Q,Q[1:]): pre+=math.dist(a,b); put.append((t0+D*sp*pre/duz(Q),*b))
            t=t0+D*sp; tac=P[-1]
            for j,(q,w,o) in enumerate(g): out.append((q,w,o,t0+.12*j,t+.25*j))
    t+=.9; put.append((t,6.02,-.02)); return out,put,t
def osnova(ras):
    """tacan crtez krece od gornjeg levog ugla; svaka linija se povuce kao lenjirom, kote poslednje"""
    C.osnova(ras); z=Hvataj.z; out=[]
    for P,w,o in z.L:
        a=P if P[0][0]-P[0][1]*.8<=P[-1][0]-P[-1][1]*.8 else P[::-1]; x,y=a[0]; kota=y<-.28 or x>6.25
        s=max(0,x+.9)*.55+max(0,5.6-y)*.38+(3.2 if kota else 1.6 if w<.012 else 0); out.append((a,w,o,s,s+max(.35,duz(P)*.34)))
    T=max(x[4] for x in out); return [(p,w,o,a/T,b/T) for p,w,o,a,b in out],z.F
def pak(L,e): return [[round(w*1000,1),round(o*100),round(a*1000,1),round(min(b,1)*1000,1),ravno(P,e)] for P,w,o,a,b in L]
S,put,T=skica()
J={'skica':pak([(P,w,o,a/T,b/T) for P,w,o,a,b in S],.0022),'put':[[round(a/T*1000,1),r(x),r(y)] for a,x,y in put]}
for ras in 'st':
    O,F=osnova(ras); J['osnova_'+ras]=pak(O,.0015); J['zidovi']=[[c for p in P for c in(r(p[0]),r(p[1]))] for P,_ in F]
f='../../public/3d/nacrt.json'; json.dump(J,open(f,'w'),separators=(',',':'))
print(os.path.getsize(f)//1024,'KB',{k:len(v) for k,v in J.items()},'duzina',round(T))
# provera: pola skice
import cv2,numpy as np
im=np.full((900,1200,3),30,'u1')
for w,o,a,b,p in J['skica']:
    if a<560: q=np.array(p).reshape(-1,2)*.12; cv2.polylines(im,[np.int32(np.c_[q[:,0]+200,700-q[:,1]])],False,(int(200*o/100)+30,)*3,1,cv2.LINE_AA)
cv2.imwrite('p_pot.png',im)
