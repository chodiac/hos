# crtezi na papiru za Proces: skica (rukom) i osnova (tacno). Mere u metrima, soba 6 x 4,4; papir po rasporedu. python crtez.py -> crtez_{s,t}_{1,2}.svg
import math,random
PAP={'s':(-9.4,-4.2,7.9,6.9),'t':(-1.0,-13.,7.0,9.4)}; K=240; C='#E9D9CB'
def rucno(P,r,amp=.018,ov=.12):
    """prava povucena rukom: blag luk, drhtaj, malo preko kraja"""
    (x0,y0),(x1,y1)=P; L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; a,b=r.uniform(-ov,ov*1.6),r.uniform(0,ov*1.8); x0-=ux*a; y0-=uy*a; L+=a+b; n=max(6,int(L/.18)); lu=r.uniform(-1,1)*amp*1.6; f=[r.uniform(0,6.28) for _ in range(3)]
    return [(x0+ux*L*i/n-uy*d,y0+uy*L*i/n+ux*d) for i in range(n+1) for d in [lu*math.sin(math.pi*i/n)+amp*(.45*math.sin(L*i/n*2.1+f[0])+.25*math.sin(L*i/n*5.3+f[1]))]]
def luk(cx,cy,rx,ry,a0,a1,n=40): return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def pr(x0,y0,x1,y1): return [((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))]
def rot(P,cx,cy,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return [(cx+x*c-y*s,cy+x*s+y*c) for x,y in P]
FOT=[(1.55,1.75,-28),(4.45,1.75,30)]
def fotelja(cx,cy,a):
    sp=[(-.45,-.42)]+[(-.45,.0)]+luk(0,0,.45,.42,180,0,24)+[(.45,-.42),(.28,-.42),(.28,0)]+luk(0,0,.28,.25,0,180,18)+[(-.28,-.42),(-.45,-.42)]; return [rot(sp,cx,cy,a),rot([(-.28,-.40),(.28,-.40)],cx,cy,a)]
class SVG:
    def __init__(s,ras): s.x0,s.y0,s.x1,s.y1=PAP[ras]; s.o=[]
    def l(s,P,w=.012,o=1,dash=None): s.o.append('<path d="M'+'L'.join(f'{(x-s.x0)*K:.1f} {(s.y1-y)*K:.1f}' for x,y in P)+f'" stroke-width="{w*K:.2f}" opacity="{o:.2f}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def pun(s,P,o): s.o.append('<path d="M'+'L'.join(f'{(x-s.x0)*K:.1f} {(s.y1-y)*K:.1f}' for x,y in P)+f'Z" fill="{C}" stroke="none" opacity="{o}"/>')
    def kraj(s,f): W,H=(s.x1-s.x0)*K,(s.y1-s.y0)*K; open(f,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}"><g fill="none" stroke="{C}" stroke-linecap="round" stroke-linejoin="round">'+''.join(s.o)+'</g></svg>')
def skica(ras):
    r=random.Random(4); s=SVG(ras)
    def potez(P,w=.02,n=2,o=.9):
        for i in range(n): s.l(rucno(P,r),w*r.uniform(.7,1.15),o*(1 if i==0 else .45))
    for q in pr(0,0,6,4.4): potez(q,.026,3)
    for q in pr(-.2,-.2,6.2,4.6): potez(q,.018,2,.65)
    # pomocne ose, lagano
    for P in(((3,-1.1),(3,5.4)),((-.9,2.2),(6.9,2.2)),((0,0),(6,4.4)),((0,4.4),(6,0))): s.l(rucno(P,r,.012,.3),.009,.3)
    potez(((0,3.85),(6,3.85)),.018)
    for f in FOT:
        for P in fotelja(*f):
            for q in range(2): j=[(x+r.uniform(-.012,.012)+.02*q,y+r.uniform(-.012,.012)-.015*q) for x,y in P]; s.l(j,.018,.9-.4*q)
    for q in range(3): s.l([(x+.02*math.sin(i*.7+q),y+.02*math.cos(i*.5+q)) for i,(x,y) in enumerate(luk(3,1.55,.34+.012*q,.33,10*q,380+20*q))],.017,.8-.2*q)
    for q in range(2): s.l([(x+.05*math.sin(i*.35+q),y+.04*math.cos(i*.3+q)) for i,(x,y) in enumerate(luk(3,1.75,2.35,1.25,20*q,372+9*q,90))],.013,.5)
    # senka srafurom uz zadnji zid
    for i in range(46): x=.1+i*.128; s.l(rucno(((x,4.36),(x-.20,3.92)),r,.006,.03),.010,.42)
    s.l(rucno(((0,2.9),(0,1.1)),r),.03,.0); s.kraj(f'crtez_{ras}_1.svg')
def osnova(ras):
    s=SVG(ras); t=.2
    # zidovi: dve linije i ispuna, prozor levo, vrata dole desno
    Z=[[(-t,-t),(4.55,-t),(4.55,0),(0,0),(0,.95),(-t,.95)],[(-t,3.25),(0,3.25),(0,4.4),(6,4.4),(6,0),(5.5,0),(5.5,-t),(6+t,-t),(6+t,4.4+t),(-t,4.4+t)]]
    for P in Z: s.pun(P,.26); s.l(P+[P[0]],.022)
    for x in(-t,-.13,-.07,0): s.l([(x,.95),(x,3.25)],.011,.9)
    s.l([(4.55,0),(4.55,.95)],.016); s.l(luk(4.55,0,.95,.95,90,0),.009,.7)
    # susedne prostorije se nastavljaju i blede
    for x in(-t,6+t):
        for y0,y1,o in((4.6,5.3,.6),(5.3,5.9,.25)): s.l([(x,y0),(x,y1)],.018,o)
    for y in(4.4+t,):
        for a,b,o in((6.2,6.8,.6),(6.8,7.3,.25)): s.l([(a,y),(b,y)],.018,o)
    for P in pr(0,3.84,6,4.4): s.l(P,.014)
    for x in(2.,4.): s.l([(x,3.84),(x,4.4)],.009,.8)
    for f in FOT:
        for P in fotelja(*f): s.l(P,.015)
    for q in pr(2.83,1.38,3.17,1.72): s.l(q,.015)
    for q in pr(.75,.55,5.25,2.75): s.l(q,.009,.75)
    s.l(luk(5.35,3.2,.17,.17,0,360),.013); s.l([(5.35,2.98),(5.35,3.42)],.007); s.l([(5.13,3.2),(5.57,3.2)],.007)
    # raster ploca 120 cm
    for i in range(1,5): s.l([(i*1.2,0),(i*1.2,3.84)],.006,.30)
    for i in range(1,4): s.l([(0,i*1.2),(6,i*1.2)],.006,.30)
    # kote bez brojki
    for y,xs in((-.75,(-t,0,4.55,5.5,6,6+t)),(-1.1,(-t,6+t))):
        if ras=='t' or y>-1: s.l([(xs[0]-.12,y),(xs[-1]+.12,y)],.008,.75); [(s.l([(x-.06,y-.06),(x+.06,y+.06)],.014,.9),s.l([(x,y+.08),(x,-.3)],.005,.4)) for x in xs if ras=='t' or y>-1]
    X=6.72; ys=(-t,0,3.84,4.4,4.4+t)
    if ras=='s':
        s.l([(X,ys[0]-.12),(X,ys[-1]+.12)],.008,.75); [s.l([(X-.06,y-.06),(X+.06,y+.06)],.014,.9) for y in ys]; [s.l([(X-.08,y),(6.3,y)],.005,.4) for y in ys]
    s.kraj(f'crtez_{ras}_2.svg')
if __name__=='__main__':
    for ras in PAP: skica(ras); osnova(ras)
