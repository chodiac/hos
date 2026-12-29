# Skica sekcije Materijali: biblioteka materijala. kuca.blend se ne dira.
# blender -b --factory-startup -P soba.py -- <zid> <kamen> <tekstil> <kadar> <izlaz.png> w h spp [maska]
import bpy,bmesh,sys,os,math,random
from mathutils import Vector,Matrix,noise as mn
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(H))
import kuca as k
from mats import *
import kamen as km
A=sys.argv[sys.argv.index('--')+1:]
M=k.M
def mermer(name):
    g=G(name); x,y,z=g.xyz(g.P()); a=x*.8+y*.5+z*.6; b=z*.8-x*.5+y*.3
    w=g.noise(g.P(),1.6,6.,.6)-.5; ob=g.noise(g.P(),2.4,8.,.65,.8)
    def zila(s,mm,sd,m0):
        f=lambda d:g.noise(g.vec((a+w*.5+d)*s,(b+w*.35)*s*.45,sd),1.,4.,.5)
        n=f(0.); gr=(f(.004)-n)/.004; d=(n-.5).absv()/(gr.absv()+.25); mk=g.smooth(g.noise(g.vec(a*1.7,b*1.7,sd+9.),1.,3.,.6),m0,m0+.16)
        return (1-g.smooth(d/(mk*mm*.001+.0003),.2,1.2))*mk
    col=g.ramp(ob,[(.30,'#15100D'),(.52,'#261C16'),(.72,'#3A2B21')]); col=g.mix(col,'#BFA084',zila(1.3,5.,3.,.42)*.8); col=g.mix(col,'#8E6F55',zila(3.6,2.2,17.,.45)*.6)
    return g.done(g.bsdf(Base_Color=col,Roughness=ob*.12+.20,Specular_IOR_Level=.5))
def materijali():
    k.mats(); M['mermer']=mermer('mermer'); M['travertin']=travertine('travertin','#8A7257','#B49C7E','#D0BC9F','z',rough=.40,pores=1.1,vein=11.)
    M['pliš']=velvet('plis','#5E3417','#A0642F',.8); M['bukle2']=bukle('bukle2','#A3876E','#C6AC92','#DCC8B1'); M['lan']=linen('lan','#37331F','#625A3C',700.)
    M['hrast']=wood('hrast','#120A06','#291910','#49321F','z',ring=.005,rough=.40); M['malter']=limewash('malter','#523D2C','#6B5240','#826852')
    g,c=km.kamen(); M['braon']=g.done(g.bsdf(Base_Color=c,Roughness=.36,Specular_IOR_Level=.5))
    # isti kamen za komade u prostoru: sara tece i po uspravnim stranama
    st=G.P; G.P=lambda g:(lambda q:g.vec(q[0]+q[1]*.6,q[1]+q[2],0.))(g.xyz(st(g))); g,c=km.kamen(); G.P=st; M['braon3']=g.done(g.bsdf(Base_Color=c,Roughness=.36,Specular_IOR_Level=.5)); M['braon3'].name='braon3'; M['braon'].name='braon'
    for n in M: M[n].use_fake_user=True
Y=9.6
def zid(v):
    for x0,x1 in((-3.4,1.50),):
        if v=='orah': k.panels('zid',x0,x1,.02,2.69,Y,'x','walnut',.56)
        elif v=='malter': k.box('zid',(x0,Y-.02,.02),(x1,Y,2.69),'malter',.001)
        else:
            s=.046; n=round((x1-x0)/s); s=(x1-x0)/n; obs=[k.box('zid',(x0,Y-.004,.02),(x1,Y,2.69),'hrast',0)]
            for i in range(n):
                c=x0+(i+.5)*s; r=s*.43; bm=bmesh.new(); P=[(c+r*math.cos(math.pi*q/10),Y-.004-.026*math.sin(math.pi*q/10)**.8) for q in range(11)]
                a=[bm.verts.new((x,y,.02)) for x,y in P]; b=[bm.verts.new((x,y,2.69)) for x,y in P]
                for q in range(10): bm.faces.new((a[q],a[q+1],b[q+1],b[q]))
                obs.append(k.finish(bm,'zid','hrast',smooth=60))
            k.join(obs,'zid')
def fotelja(x,y,rot,mat):
    W,D,T=.90,.84,.17; obs=[]; w,d=W-T,D-T; r=w/2; P=[Vector((-w/2,-d/2-.02,0)),Vector((-w/2,d/2-r,0))]+[Vector((r*math.cos(a),d/2-r+r*math.sin(a),0)) for a in [math.pi-math.pi*i/40 for i in range(1,40)]]+[Vector((w/2,d/2-r,0)),Vector((w/2,-d/2-.02,0))]
    L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+(b-a).length)
    N,K=150,48; Q=[]
    for i in range(N+1):
        s=L[-1]*i/N; j=min(max(q for q in range(len(L)) if L[q]<=s+1e-9),len(P)-2); Q.append(P[j].lerp(P[j+1],(s-L[j])/max(L[j+1]-L[j],1e-9)))
    bm=bmesh.new(); R=[]
    for i,p in enumerate(Q):
        t=(Q[min(i+1,N)]-Q[max(i-1,0)]).normalized(); n=Vector((t.y,-t.x,0)); e=min(i,N-i)/N*L[-1]; c=max(.03,math.sqrt(max(0,1-(1-min(1,e/.085))**2))); u=max(0,min(1,(p.y+d/2)/d)); top=.56+.17*u*u*(3-2*u); ring=[]
        for q in range(K):
            a=2*math.pi*q/K; U=math.copysign(abs(math.cos(a))**.5,math.cos(a))*T/2; V=math.copysign(abs(math.sin(a))**.5,math.sin(a)); z=(.09+top)/2+V*(top-.09)/2*(.86+.14*c)
            g=p+n*U*c*(1+.08*V)+Vector((0,0,z)); g+=n*.006*mn.noise(g*4)+Vector((0,0,.005*mn.noise(g*3))); ring.append(bm.verts.new(g))
        R.append(ring)
    for a,b in zip(R,R[1:]):
        for q in range(K): bm.faces.new((a[q],a[(q+1)%K],b[(q+1)%K],b[q]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); obs.append(k.finish(bm,'tekstil',mat,smooth=70))
    m=Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(rot),4,'Z')
    s=k.pad('tekstil',(.60,.66,.20),.06,.035,mat,3.1,sag=.012,pipe=mat); s.matrix_world=m@Matrix.Translation((0,-.07,.36)); obs[0].matrix_world=m
    b=k.box('tekstil',(-.31,-.36,.09),(.31,.24,.28),mat,.02,4); b.matrix_world=m
    p=k.lathe('stopa',(0,0,0),[(.0001,0),(.27,0),(.275,.005),(.275,.09),(.0001,.09)],'blackwood',96); p.matrix_world=m
def rolna(x,y,z,l,r,mat): 
    o=k.lathe('rolna',(0,0,0),[(.0001,.004),(r*.3,.004),(r*.32,.0),(r*.96,.0),(r,.005),(r,l-.005),(r*.96,l),(.0001,l)],mat,40,.02,x); o.matrix_world=Matrix.Translation((x,y,z+r))@Matrix.Rotation(-math.pi/2,4,'X')
def ploca(x,y,z,w,h,t,mat,nag=9):
    o=k.box('uz',(-w/2,-t,0),(w/2,0,h),mat,.0015,rnd=k.R.random()); o.matrix_world=Matrix.Translation((x,y,z+.001))@Matrix.Rotation(math.radians(-nag),4,'X')
def nisa():
    zs=[.90,1.36,1.80,2.24]; k.niche('n',1.52,2.18,Y,.36,.44,2.68,zs); y=Y+.17
    for i,(m,r) in enumerate((('pliš',.062),('lan',.058),('bukle2',.066),('throw',.055))): rolna(1.61+i*.135,Y+.03,.44,.28,r,m)
    for i,m in enumerate(('pil3','pliš','throw')): rolna(1.68+i*.128,Y+.03,.565,.27,.056,m)
    for i,(m,w,h) in enumerate((('travertin',.20,.30),('mermer',.17,.25),('braon',.15,.20))): ploca(1.66+i*.175,Y+.25-i*.05,.90,w,h,.018,m)
    k.brow(1.55,1.84,y-.09,1.36,.29); k.ring_vase((2.02,y,1.36),'cer1',1.2)
    for i,(m,w,h) in enumerate((('walnut',.16,.32),('hrast',.14,.28),('oakdark',.12,.22),('walnut',.10,.17))): ploca(1.62+i*.145,Y+.25-i*.04,1.80,w,h,.016,m)
    k.vase('v',(1.70,y,2.24),[(.06,0),(.10,.04),(.11,.11),(.08,.18),(.05,.21),(.056,.23)],'cer4',.03); k.bstack(1.99,y-.02,2.24,4,5,.22)
# stub od devet uzoraka na mestu police: odozgo nadole zid, kamen, tekstil. Isti raspored je u src/lib/kadar.ts (redUzorka)
UZ=dict(x0=1.545,x1=2.155,vrh=2.636,h=.21,korak=.232,grupa=.053,lice=.012,deb=.07)
def stub(tel=False):
    k.niche('n',1.52,2.18,Y,.36,.44,2.68,[]); x0,x1,h=UZ['x0'],2.095 if tel else UZ['x1'],UZ['h']; y0=Y-UZ['lice']; y1=y0+UZ['deb']; w=x1-x0; L=[]
    for i,m in enumerate(('walnut','malter','hrast','travertin','braon3','mermer','pliš','bukle2','lan')):
        z1=UZ['vrh']-i*UZ['korak']-(i//3)*UZ['grupa']; z0=z1-h
        if m=='hrast':
            n=14; q=[k.box('stub',(x0,y0+.02,z0),(x1,y1,z1),m,0)]
            for j in range(n): q.append(k.box('stub',(x0+j*w/n+.0015,y0,z0),(x0+(j+1)*w/n-.0015,y0+.03,z1),m,.009,5))
            o=k.join(q,'stub')
        elif i>5:
            bm=bmesh.new(); nx,nz=72,28; V={}
            for a in range(nx+1):
                for b in range(nz+1):
                    u,v=a/nx,b/nz; e=min(min(u,1-u)*w,min(v,1-v)*h); r=.026; d=r-math.sqrt(max(0,r*r-(r-min(e,r))**2)); X,Z=x0+u*w,z0+v*h
                    V[a,b]=bm.verts.new((X,y0+d+.002*mn.noise(Vector((X*9,i,Z*11)))+.0008*mn.noise(Vector((X*40,i,Z*40))),Z))
            for a in range(nx):
                for b in range(nz): bm.faces.new((V[a,b],V[a+1,b],V[a+1,b+1],V[a,b+1]))
            lice=k.finish(bm,'stub',m,smooth=80)
            if lice.data.polygons[0].normal.y>0: lice.data.flip_normals()
            o=k.join([lice,k.box('stub',(x0+.001,y0+.026,z0+.001),(x1-.001,y1,z1-.001),m,0)],'stub')
        else: o=k.box('stub',(x0,y0,z0),(x1,y1,z1),m,.0018,rnd=k.R.random())
        L.append(o)
    # skriveno toplo svetlo iza stuba, blag sjaj u razmacima
    k.area('n_la',(1.85,Y+.10,1.55),(.42,1.7),1.1,k.WARM,(90,0,0))
    # svetlo koje pada samo na uzorke, da se svih devet jednako vidi
    c=bpy.data.collections.new('uzorci_svetlo'); [c.objects.link(o) for o in L]; l=k.area('n_uz',(1.35,Y-1.5,2.55),(.7,.3),UZ_W,(1.,.90,.77)); l.rotation_euler=(Vector((1.85,Y,1.35))-l.location).to_track_quat('-Z','Y').to_euler(); l.light_linking.receiver_collection=c
UZ_W=float(os.environ.get('UZ_W','17'))
def soba(z,kam,tek,tel=False):
    k.ploce(.0024,zmin=4.4); k.box('podloga',(-3.7,4,-.12),(3.9,11,-.004),'niche',0); zid(z); stub(tel)
    k.box('iza',(-3.6,Y,0),(1.5,Y+.3,2.7),'niche',0); k.box('iza',(2.2,Y,0),(3.6,Y+.3,2.7),'niche',0); k.box('iza',(-3.6,Y+.37,0),(3.6,Y+.5,2.7),'niche',0); k.box('ispod',(1.5,Y+.002,0),(2.2,Y+.36,.42),'niche',0)
    for z0,z1 in((.44,1.56),(1.563,2.69)): k.box('kamen',(2.20,Y-.02,z0),(3.4,Y,z1),kam,.0015)
    # klupa od kamena, lebdi, svetlo ispod
    for a,b in((-.72,.598),(.6,1.918),(1.92,3.4)): k.box('kamen',(a,Y-.56,.20),(b,Y,.44),kam,.003,3)
    k.box('kd',(-.6,Y-.3,0),(3.4,Y,.20),'niche',0); k.box('kl',(-.6,Y-.345,.185),(3.38,Y-.335,.195),'led',0); k.area('kla',(1.4,Y-.36,.18),(3.9,.02),3.5,k.WARM)
    # levi zid sa visokim prozorom, desni, zadnji, plafon
    k.box('L',(-3.7,3,0),(-3.4,6.3,2.7),'wall',0); k.box('L',(-3.7,8.75,0),(-3.4,Y+.3,2.7),'wall',0); k.box('L',(-3.7,6.3,2.62),(-3.4,8.75,2.7),'wall',0)
    for y in(6.3,7.5,8.71): k.box('pr',(-3.6,y,0),(-3.54,y+.04,2.62),'black',.002)
    k.box('Rr',(3.4,3,0),(3.7,Y+.3,2.7),'wall',0); k.box('B',(-3.7,2.7,0),(3.7,3,2.7),'wall',0); k.box('plafon',(-3.7,2.7,2.7),(3.7,Y+.5,2.9),'ceil',0); k.box('sina',(-2.6,8.0,2.682),(3.,8.035,2.70),'black',.001)
    fotelja(*((.76,8.42,-26) if tel else (-.62,8.30,-26)),tek)
    if not tel:
     # stubic od istog kamena sa vazom i granama
     k.box('kamen',(.40,8.02,.004),(.74,8.36,.46),kam,.004,3); k.vase('vz',(.57,8.19,.46),[(.03,0),(.065,.03),(.085,.08),(.074,.135),(.035,.17),(.023,.19),(.028,.206)],'cer2',.03); k.twigs((.57,8.19,.62),4,.46,'twig','petal',.42,5)
    # na klupi
    zt=k.bstack(2.62,Y-.26,.44,3,-8,.30); k.vase('vk',(2.62,Y-.26,zt),[(.05,0),(.10,.05),(.12,.13),(.10,.22),(.05,.27),(.04,.29),(.05,.315)],'cer4',.03)
    k.world(); s=bpy.data.objects['sunce']; s.rotation_euler=Vector((.86,1.,-.62)).to_track_quat('-Z','Y').to_euler(); s.data.color=(1.,.86,.70); s.data.energy=6.5
    for n in('portal_u','portal_d'): bpy.data.objects.remove(bpy.data.objects[n])
    k.area('portal',(-3.45,7.52,1.3),(2.6,2.4),1,(1,1,1),(0,-90,0),portal=True)
    k.area('ispuna',(-3.2,5.4,1.75),(1.6,1.6),34,(1.,.90,.78)).rotation_euler=(Vector((-.2,8.6,.5))-Vector((-3.2,5.4,1.75))).to_track_quat('-Z','Y').to_euler()
    # skriveno svetlo po vrhu zida (klizi niz oblogu)
    k.area('klizac',(-1.0,Y-.10,2.67),(4.6,.03),5,k.WARM,(16,0,0),130)
if __name__=='__main__':
    z,kam,tek,kad,out,w,h,spp=A[:8]; bpy.ops.wm.read_factory_settings(use_empty=True); k.setup(); bpy.context.scene.view_settings.exposure=1.15; materijali(); soba(z,kam,tek,kad=='telefon')
    for o in bpy.data.objects:
        if o.type=='MESH': k.setattrs(o,k.R.random())
    p,mm,sh,look={'sirok':((0,4.75,1.42),27,(0,-.052),0),'telefon':((1.12,5.15,1.42),36,(0,-.085),0),'blizu':((.02,7.55,1.62),50,(0,0),0)}[kad]
    c=bpy.data.cameras.new('c'); c.lens=mm; c.sensor_width=36; c.shift_x,c.shift_y=sh; c.clip_start=.05
    if kad=='telefon': c.sensor_fit='VERTICAL'; c.sensor_height=36
    o=bpy.data.objects.new('c',c); s=bpy.context.scene; s.collection.objects.link(o); o.location=p; o.rotation_euler=(math.pi/2,0,math.radians(look)); s.camera=o
    if len(A)>8 and A[8]=='maska':
        for l in list(bpy.data.objects):
            if l.type=='LIGHT': l.hide_render=True
        s.world.node_tree.nodes['Background'].inputs[1].default_value=0; b=emit('bm',(0,0,0,1),0); 
        mk={'zid':emit('m1',(1,0,0,1),1),'kamen':emit('m2',(0,1,0,1),1),'tekstil':emit('m3',(0,0,1,1),1)}
        for q in bpy.data.objects:
            if q.type in('MESH','CURVE'):
                n=q.name.split('.')[0].replace('_pasp',''); q.data.materials.clear(); q.data.materials.append(mk.get(n,b))
        s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; s.cycles.use_denoising=False
    r=s.render; r.resolution_x,r.resolution_y,r.resolution_percentage=int(w),int(h),100; s.cycles.samples=int(spp); r.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True); print('SLIKA',out)
