# Skice za "O nama" (radna soba). Postojeci .blend i skripte se samo citaju.
# blender -b --factory-startup -P soba.py -- <1a|1b|1T|2a|2b|2T|3a|3b|3T> <izlaz.png> w h spp
import sys,os,math,random,importlib.util
import bpy; from mathutils import Vector,Matrix
D=os.path.dirname(os.path.abspath(__file__)); ST=os.path.dirname(D); A=sys.argv[sys.argv.index('--')+1:]
sp=importlib.util.spec_from_file_location('kon',os.path.join(ST,'kontakt','soba.py')); q=importlib.util.module_from_spec(sp); sp.loader.exec_module(q)
k,so,M=q.k,q.so,q.M; from mats import *; from mats import S as S_
q.V=3.0; V=3.0; KROZ=A[0]; tel='T' in KROZ
def slika_mat(ime,put,x0,z0,w,h,jac=1.,sjaj=.5):
    g=G(ime); x,y,z=g.xyz(g.P()); t=g.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(put,check_existing=True); t.extension='EXTEND'; g.link(g.vec((x-x0)/w,(z-z0)/h,0.),t.inputs[0]); c=S_(g,t.outputs[0])
    return g.done(g.bsdf(Base_Color=c,Roughness=sjaj,Specular_IOR_Level=.3))
# ---------- soba sa papira, umanjena 20 puta, na pravom stolu
def minijatura(cx,cy,z,rz=0):
    pre=set(bpy.data.objects); st=k.R.getstate(); src=open(os.path.join(ST,'proces','sto.py'),encoding='utf8').read().split("if __name__=='__main__'")[0]
    av=sys.argv; sys.argv=['x','--','5','s']; sys.path.insert(0,os.path.join(ST,'proces')); sys.modules.pop('crtez',None); g={'__name__':'sto','__file__':os.path.join(ST,'proces','sto.py')}; exec(compile(src,'sto','exec'),g); sys.argv=av
    M['papir']=g['papir']('crtez_s_2.png'); M['papir0']=g['papir'](None); x0,y0,x1,y1=g['PAP']['s']; k.box('list',(x0,y0,-.03),(x1,y1,0),'papir',.004,2); g['soba'](); g['olovka']((-5.4,6.75,.08),4)
    T=Matrix.Translation((cx,cy,z+.0017))@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Scale(1/20,4)@Matrix.Translation((-3,-2.2,0)); bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-pre:
        if o.name.startswith('tepih'): o.modifiers.clear()   # dlaka se ne umanjuje sa sobom
        if o.type=='LIGHT':
            l=o.data; l.energy*=1/400*3
            if l.type=='AREA': l.size/=20; l.size_y/=20
            else: l.shadow_soft_size/=20
            m=T@o.matrix_world; o.matrix_world=Matrix.LocRotScale(m.translation,m.to_quaternion(),None)
        else: o.matrix_world=T@o.matrix_world
def sto(x0,x1,y0,y1,z=.74):
    M['stod']=wood('stod','#23160D','#3A2616','#4B3220','x',ring=.0022,rough=.46,figure=.5); n=round((y1-y0)/.3)
    for i in range(n): k.box('sto',(x0,y0+i*(y1-y0)/n,z-.04),(x1,y0+(i+1)*(y1-y0)/n-.0006,z),'stod',.0010)
    for a in(x0+.12,x1-.18): k.box('noga',(a,y0+.1,0),(a+.06,y1-.1,z-.04),'orah_noga',.004)
def okvir(x0,x1,z0,z1,y,nag=0,mat='portret'):
    o=[k.box('pt',(x0+.03,y-.020,z0+.03),(x1-.03,y-.012,z1-.03),mat,0)]
    for a,b in(((x0,z0),(x1,z0+.03)),((x0,z1-.03),(x1,z1)),((x0,z0+.03),(x0+.03,z1-.03)),((x1-.03,z0+.03),(x1,z1-.03))): o.append(k.box('okv',(a[0],y-.042,a[1]),(b[0],y,b[1]),'walnut_x' if b[0]-a[0]>.1 else 'walnut',.002))
    m=Matrix.Translation((0,y,z0))@Matrix.Rotation(math.radians(-nag),4,'X')@Matrix.Translation((0,-y,-z0))
    for i in o: i.matrix_world=m@i.matrix_world
def ljuska(x0,x1,yb=-6.4):
    q.ljuska(x0,x1,'zidt','braon'); q.prozor(x0,-3.9,-1.5)
def popodne(e=5.,v=(1.,.50,-.36),nebo_j=.30): q.nebo((.50,.42,.40),nebo_j); q.sunce(v,e,(1.,.62,.36))
def ispuna(p=26): q.ka(k.area('ispuna',(-1.2,-6.2,2.7),(2.4,1.2),p,(1.,.80,.62)),(.5,-.6,1.))
# ---------- 1: podignite pogled
def ideja1(f):
    M['portret']=slika_mat('portret',os.path.join(D,'mesto.png'),.76,.47,1.08,1.40)
    ljuska(-3.4,3.5); k.panels('obl',.05,3.5,.0,2.98,0,'x','walnut',.58); k.box('ivica',(.035,-.03,0),(.05,0,2.98),'bronze',.001); k.area('klizac',(1.75,-.09,2.97),(3.3,.03),11,k.WARM,(14,0,0),130)
    for a,b in((.0,1.75),(1.752,3.5)): k.box('klupa',(a,-.46,.24),(b,0,.44),'travertin',.004)
    k.box('kd',(.02,-.30,.02),(3.5,0,.24),'niche',0); k.area('kla',(1.75,-.36,.23),(3.3,.03),5,k.WARM)
    okvir(.73,1.87,.44,1.90,-.13,-4); k.area('por',(1.30,-1.1,2.75),(.5,.2),16 if f!='1b' else 7,(1.,.82,.62),(38,0,0),70)
    zt=k.bstack(2.28,-.22,.44,4,6,.30); k.vase('v',(2.86,-.22,.44),[(.06,0),(.10,.05),(.125,.16),(.10,.27),(.055,.33),(.045,.36),(.055,.385)],'cer2',.03); k.twigs((2.86,-.22,.76),5,.70,'twig','petal',.45,12)
    for i,(m,x,w,h) in enumerate((('travertin',.18,.22,.30),('walnut',.29,.20,.25),('pliš',.40,.17,.17))): o=k.box('uz',(x,-.09-i*.035,.44),(x+w,-.075-i*.035,.44+h),m,.0015); 
    k.hchair((.42 if f!='1b' else .66,-1.45,0),-62); sto(-1.75,2.35,-3.25,-2.10); minijatura(.32 if not tel else 1.02,-2.72,.74); zt=k.bstack(1.75,-2.42,.74,2,14,.26)
    popodne(4.6); ispuna(30)
    if f=='1a': q.kamera((.05,-4.75,1.72),27,(0,-.125))
    if f=='1b': q.kamera((1.22,-3.15,1.36),30,(-.17,.012),None,False,3.0,5.6)
    if f=='1T': q.kamera((1.18,-4.9,1.72),31,(0,-.205),None,True)
# ---------- 2: stolica vise nije prazna
def linija(L,do=1.,r=.0050):
    n=int(len(L)*do); k.tube('linija',L[:max(n,2)],r,'lin',6)
def lik_linija(cx,cy,do):
    P=lambda pts,n:[Vector((cx-.31+x,cy+(0 if len(a)<1 else a[0]),z)) for x,z,*a in pts]
    kon=[(1.10,.006),(1.03,.030),(.93,.075),(.835,.135),(.80,.25),(.785,.42),(.75,.555),(.67,.615),(.53,.632),(.41,.65),(.365,.74),(.378,.88),(.372,.97),(.335,1.045),(.322,1.092),(.355,1.104),(.378,1.112),(.386,1.130),(.380,1.146),(.391,1.158),(.386,1.176),(.413,1.194),(.394,1.232),(.398,1.275),(.380,1.330),(.300,1.402),(.190,1.395),(.110,1.315),(.098,1.205),(.120,1.110),(.165,1.072),(.150,1.040),(.095,.985),(.062,.87),(.058,.72),(.070,.56),(.135,.478),(.30,.470),(.50,.468),(.625,.455),(.668,.36),(.690,.20),(.700,.07),(.735,.012),(.90,.008),(1.10,.006)]
    kosa=[(.380,1.330),(.330,1.318),(.283,1.262),(.268,1.180),(.240,1.115),(.165,1.072)]
    ruka=[(.215,.985),(.190,.87),(.215,.755),(.280,.735),(.40,.800),(.505,.872),(.560,.905),(.603,.897),(.606,.872),(.570,.852),(.515,.835),(.41,.752),(.33,.690)]
    tabla=[(.500,.637),(.600,.752),(.700,.867),(.790,.968),(.800,.971),(.808,.962),(.720,.857),(.620,.742),(.530,.634)]
    olo=[(.520,.952),(.580,.900),(.672,.838)]
    xd=.62; pod=[(xd-.34,-2.50,.7418),(xd-.16,-2.36,.7418),(xd-.02,-2.25,.7418),(xd+.012,-2.22,.705),(xd+.016,-2.21,.42),(xd+.025,-2.20,.09),(xd+.10,-2.15,.006),(xd+.42,-2.06,.006),(1.40,-2.02,.006),(1.80,-1.92,.006),(1.985,-1.66,.006)]
    if tel: pod[-3:]=[(1.45,-2.0,.006),(1.90,-1.86,.006),(2.06,-1.62,.006)]
    k0=Vector((cx-.31+1.10,cy,.006)); K=k.spline([Vector(p) for p in pod]+[k0],260); K+=k.spline(P(kon,0),700)[1:]
    linija(K,do); 
    if do==1.:
        linija(k.spline(P(kosa,0),120))
        linija(k.spline(P(ruka,0),160)); linija(k.spline([v+Vector((0,-.03,0)) for v in P(tabla,0)],120)); linija(k.spline([v+Vector((0,-.05,0)) for v in P(olo,0)],20),1,.0040)
def ideja2(f):
    M['lin']=emit('lin',(.93,.80,.70,1),1.15); ljuska(-3.4,3.5); cx,cy=(1.15,-1.40)
    k.hchair((cx,cy,0),0)
    k.rug(1.2,-1.35,2.5,1.7) if False else None
    sto(-1.95,.62,-3.10,-2.05); minijatura(.02,-2.60,.74)
    popodne(6.2,(1.,.42,-.30),.22); ispuna(24); q.ka(k.area('stol',(-.4,-3.0,2.8),(.5,.5),38,(1.,.78,.56),(0,0,0),60),(cx,cy,.6))
    lik_linija(cx,cy,.70 if f=='2a' else 1.)
    if tel: q.kamera((1.16,-5.6,1.45),36.5,(0,-.20),None,True)
    else: q.kamera((.45,-5.0,1.35),29,(0,-.100))
# ---------- 3: iz jedne tacke
def ideja3(f):
    import numpy as np; lik,deo=np.load(os.path.join(D,'lik.npy')); ljuska(-3.4,3.5); r=random.Random(5)
    C=Vector((.10,-5.2,1.42)) if not tel else Vector((1.05,-5.2,1.42)); X0,Z1,s=.20,2.56,.050; nx,nz,yq=37,43,-1.35; H,W=lik.shape
    for n,c in(('t0',plain('t0','#0E0A08',.45)),('t5',linen('t5','#B79C7C','#D2B897',700.)),('t6',plain('t6','#EAD3B9',.7,bump=.0003,scale=200))): M[n]=c
    ST_=[(.07,'t0'),(.13,'orah_noga'),(.21,'walnut'),(.31,'pliš'),(.46,'hrast_s'),(.66,'travertin'),(.84,'t5'),(9,'t6')]; M['hrast_s']=wood('hrast_s','#6B4A2C','#94704A','#B8936A','z'); br=0; zice=[]; LC=(.50,.97)
    for j in range(nz):
        for i in range(nx):
            a=lik[int(j/nz*H):int((j+1)/nz*H),int(i/nx*W):int((i+1)/nx*W)]; m=(a>=0).mean()
            if m<.5 or r.random()<max(0,(j-30)/13)**1.6: continue
            v=float(a[a>=0].mean())**1.5; lc=(deo[int((j+.5)/nz*H),int((i+.5)/nx*W)]==0); v=(max(0,min(1,(v**(1/1.5)-LC[0])/(LC[1]-LC[0])))*.86+.10 if lc else v)+r.uniform(-.02,.02); mat=next(n for g,n in ST_ if v<g)
            Q=Vector((X0+(i+.5)*s,yq,Z1-(j+.5)*s)); y=r.triangular(-3.5,-.25,-1.4); t=(y-C.y)/(yq-C.y); P=C+(Q-C)*t; w=s*t*.485; d=.006+.006*r.random()
            if not(.03<P.z<V-.05): continue
            o=k.box('pl_',(-w,-d,-w),(w,0,w),mat,min(.0012,w*.06),1,rnd=r.random()); u=(C-P).normalized(); rot=u.to_track_quat('-Y','Z').to_matrix().to_4x4(); o.matrix_world=Matrix.Translation(P)@rot
            zice.append([(P.x,P.y,P.z+w),(P.x,P.y,V)]); br+=1
    kol=bpy.data.collections.new('plocice'); bpy.context.scene.collection.children.link(kol); mm={}
    for o in [o for o in bpy.data.objects if o.name.startswith('pl_')]:
        kol.objects.link(o); m=o.data.materials[0]
        if m.name not in mm:   # mat kopija: bez odsjaja, da ton ostane ton materijala
            c=m.copy(); mm[m.name]=c
            for n in c.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED':
                    for u in('Specular IOR Level','Coat Weight'):
                        for l in list(n.inputs[u].links): c.node_tree.links.remove(l)
                        n.inputs[u].default_value=0
        o.data.materials[0]=mm[m.name]
    sl=bpy.data.lights.new('celo','SUN'); sl.energy=1.9; sl.angle=math.radians(2.5); sl.color=(1.,.86,.72); so_=bpy.data.objects.new('celo',sl); bpy.context.scene.collection.objects.link(so_); so_.rotation_euler=(Vector((X0+nx*s/2,yq,1.5))-C-Vector((-.07,0,.12))).to_track_quat('-Z','Y').to_euler(); so_.light_linking.receiver_collection=kol
    M['zica']=plain('zica','#5A4636',.4,.6); k.tube('zice',zice,.00045,'zica',1); print('PLOCICA',br)
    sto(-1.75,2.05,-3.95,-3.35) if False else None
    popodne(4.0,(1.,.34,-.30),.18); q.ka(k.area('front',(-.1,-5.3,1.95),(.7,.5),16,(1.,.86,.72),(0,0,0),80),(1.1,-1.3,1.45))
    if f=='3a': q.kamera((-.95,-3.45,1.42),25,(-.14,0),(.80,-1.7,1.46))
    elif tel: q.kamera(C,38,(0,-.19),None,True)
    else: q.kamera(C,30,(0,-.0))
bpy.ops.wm.read_factory_settings(use_empty=True); k.setup(); s=bpy.context.scene; s.view_settings.exposure=1.2; q.materijali()
M['zidt']=limewash('zidt','#33251A','#443224','#54402F')
{'1':ideja1,'2':ideja2,'3':ideja3}[KROZ[0]](KROZ)
for o in bpy.data.objects:
    if o.type=='MESH': k.setattrs(o,k.R.random())
r=s.render; r.resolution_x,r.resolution_y,r.resolution_percentage=int(A[2]),int(A[3]),100; s.cycles.samples=int(A[4]); r.filepath=os.path.abspath(A[1]); bpy.ops.render.render(write_still=True); print('SLIKA',A[1])
