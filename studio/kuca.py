# HOS kuca: ulaz + dnevni boravak. Mere u metrima, Z gore.
# blender -b --factory-startup -P kuca.py -- build            -> kuca.blend
# blender -b kuca.blend -P kuca.py -- render ulaz out.png 960 540 64
import bpy, bmesh, sys, math, os, random
from mathutils import Vector, Matrix, noise as mn
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mats import *
HERE=os.path.dirname(os.path.abspath(__file__))
R=random.Random(7); M={}
SUN=Vector((.60,1.0,-.315)).normalized()

def mats():
    M['walnut']=wood('walnut','#2E1D12','#614530','#8B6A4C','z')
    M['walnut_x']=wood('walnut_x','#2E1D12','#614530','#8B6A4C','x')
    M['walnut_y']=wood('walnut_y','#2E1D12','#614530','#8B6A4C','y')
    M['oakdark']=wood('oakdark','#150B06','#2C1A10','#46301F','z',ring=.005)
    M['floor']=travertine('floor','#66523F','#907A62','#B9A58C','x',rough=.32,pores=.95,vein=7.)
    g=G('kamen'); t=g.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(HERE,'pek','kamen.png'),check_existing=True); um=g.n('ShaderNodeUVMap',uv_map='kamen'); g.link(um.outputs[0],t.inputs[0])
    M['kamen']=g.done(g.bsdf(Base_Color=S(g,t.outputs[0]),Roughness=g.noise(g.P(),14.,5.,.6)*.14+.30,Specular_IOR_Level=.5,Normal=g.bump(g.noise(g.P(),380.,3.,.6),.00018,.5)))
    M['stone']=travertine('stone','#7C6650','#9C866C','#BBA58A','z',rough=.45)
    M['ledge']=travertine('ledge','#7C6650','#A28C72','#C4AF95','z',rough=.34,pores=.8)
    M['wall']=limewash('wall','#4D3A2B','#665040','#7D6652')
    M['wall2']=limewash('wall2','#8A7058','#A58B70','#BBA287')
    M['ceil']=limewash('ceil','#7B6550','#8C7560','#9C8570',amp=.4)
    M['niche']=plain('niche','#1C130D',.55,var=.3,bump=.0004,scale=90)
    M['black']=plain('black','#0C0A09',.38,.0,bump=.0002,scale=300,spec=.5)
    M['blackwood']=plain('blackwood','#0D0A08',.42,bump=.0004,scale=120)
    M['bronze']=plain('bronze','#3A2A1C',.36,1.,bump=.0001,scale=200)
    M['steel']=plain('steel','#15120F',.33,1.)
    M['cream']=boucle('cream','#BBA992','#D0C1AD',420.,.0026)
    M['bukle']=bukle('bukle','#A3876E','#BDA188','#D3BCA5'); M['orah_noga']=wood('orah_noga','#150B06','#38210F','#54341C','z',ring=.0085,figure=1.5,rough=.6,spec=.06); M['bronza']=plain('bronza','#3E2917',.36,1.,bump=.00004,scale=500)
    M['creamrug']=plain('creamrug','#CDBDA6',.95,var=.12,scale=20)
    M['cognac']=velvet('cognac','#5A3A1E','#9A6B3C',.7)
    M['pil1']=linen('pil1','#8C7760','#B9A68D'); M['pil2']=boucle('pil2','#86705A','#9C856C',340.); M['pil3']=velvet('pil3','#3A1D10','#7B4424')
    M['throw']=linen('throw','#8D7860','#CDBBA2',620.)
    M['cer1']=plain('cer1','#CFC0AE',.7,bump=.0012,scale=45,var=.18); M['cer2']=plain('cer2','#17110D',.6,bump=.0016,scale=60)
    M['cer3']=plain('cer3','#6E3D22',.5,bump=.0010,scale=50,var=.5); M['cer4']=plain('cer4','#9A8468',.8,bump=.0020,scale=70,var=.3)
    M['smoke']=glass('smoke',(.20,.155,.12,1)); M['amber']=glass('amber',(.86,.42,.10,1))
    M['pages']=plain('pages','#A39279',.9,bump=.0008,scale=400)
    for i,c in enumerate(['#2A1B12','#6B4F39','#8A3F1E','#B59E82','#12100E','#4C3A2C','#D3C5B2','#3D2417']): M['bk%d'%i]=plain('bk%d'%i,c,.6,bump=.0002,scale=500,var=.15)
    M['cane']=plain('cane','#B48A55',.5,var=.35,bump=.0003,scale=90)
    M['led']=emit('led',(1.,.68,.38,1),34.); M['bulb']=emit('bulb',(1.,.62,.32,1),40.)
    M['sheer']=sheer('sheer'); M['paint']=painting('paint',0.); M['twig']=plain('twig','#4A3220',.8,bump=.001,scale=90)
    M['petal']=plain('petal','#C7AE8B',.85,var=.3,scale=40); M['plaster']=plain('plaster','#D9CFC2',.6)
    M['ground']=plain('ground','#7A6A55',.95); M['frame']=plain('frame','#140F0B',.4,.6)

def finish(bm,name,mat,rnd=None,smooth=35,cen=None):
    me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    for m in ([mat] if isinstance(mat,str) else mat): me.materials.append(M[m])
    setattrs(ob,R.random() if rnd is None else rnd,cen); return ob
def setattrs(ob,rnd,cen=None):
    me=ob.data
    if 'rnd' in me.attributes: return
    a=me.attributes.new('rnd','FLOAT','POINT'); a.data.foreach_set('value',[rnd]*len(me.vertices))
    if cen is None:
        cen=0.
        if me.vertices:
            v=[p.co for p in me.vertices]; cen=(min(p.x+p.y for p in v)+max(p.x+p.y for p in v))/2
    a=me.attributes.new('cen','FLOAT','POINT'); a.data.foreach_set('value',[cen]*len(me.vertices))

KUTIJE=[]
def box(name,a,b,mat,bev=.002,seg=2,rnd=None,cen=None):
    KUTIJE.append((name,[round(q,4) for q in a],[round(q,4) for q in b]))
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.)
    a,b=Vector(a),Vector(b)
    for v in bm.verts: v.co=Vector(((a[i]+b[i])/2+v.co[i]*(b[i]-a[i])) for i in range(3))
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.6,affect='EDGES')
    return finish(bm,name,mat,rnd,cen=cen)

def join(obs,name):
    obs=[o for o in obs if o]
    c=bpy.context; 
    for o in c.selected_objects: o.select_set(False)
    for o in obs: o.select_set(True)
    c.view_layer.objects.active=obs[0]; bpy.ops.object.join(); obs[0].name=name; return obs[0]

def lathe(name,c,prof,mat,n=72,wob=0.,seed=0,smooth=50):
    bm=bmesh.new(); rings=[]
    for r,z in prof:
        ring=[]
        for i in range(n):
            a=2*math.pi*i/n; p=Vector((r*math.cos(a),r*math.sin(a),z))
            if wob: p.xy*=1+wob*mn.noise(Vector((p.x*9+seed,p.y*9,p.z*11)))
            ring.append(bm.verts.new(p+Vector(c)))
        rings.append(ring)
    for A,B in zip(rings,rings[1:]):
        for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
    if prof[0][0]>.0005: bm.faces.new(rings[0])
    if prof[-1][0]>.0005: bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5)
    return finish(bm,name,mat,smooth=smooth)
def spline(pts,n=40):
    out=[]; P=[Vector(p) for p in pts]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; k=len(P)-3
    for i in range(n+1):
        t=i/n*k; j=min(int(t),k-1); t-=j; a,b,c,d=P[j:j+4]
        out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out
def vase(name,c,pts,mat,wob=.03,thick=.006,n=72):
    p=[(v.x,v.y) for v in spline([Vector((r,z,0)) for r,z in pts],44)]
    inner=[(max(r-thick,.001),z) for r,z in reversed(p) if z>pts[0][1]+.03]
    return lathe(name,c,[(.0001,p[0][1])]+p+inner,mat,n,wob,R.random()*50)

def tube(name,pts,rad,mat,res=6,taper=None):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=res; cu.use_fill_caps=True
    for line in (pts if isinstance(pts[0][0],(tuple,list,Vector)) else [pts]):
        s=cu.splines.new('POLY'); s.points.add(len(line)-1)
        for i,(q,p) in enumerate(zip(s.points,line)): q.co=(*p,1); q.radius=1 if not taper else 1+(taper-1)*i/(len(line)-1)
        s.use_smooth=True
    ob=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(ob); cu.materials.append(M[mat]); return ob

def prism(name,poly,w,mat,bev=.006,seg=4,M4=None,smooth=40):
    """poly u (x,z), izvlaci se po y za w, centrirano"""
    bm=bmesh.new(); A=[bm.verts.new((x,-w/2,z)) for x,z in poly]; B=[bm.verts.new((x,w/2,z)) for x,z in poly]
    fa=bm.faces.new(A); fb=bm.faces.new(B[::-1]); k=len(poly)
    for i in range(k): bm.faces.new((A[i],B[i],B[(i+1)%k],A[(i+1)%k]))
    e=set(fa.edges)|set(fb.edges); bmesh.ops.bevel(bm,geom=list(e),offset=bev,segments=seg,profile=.5,affect='EDGES')
    if M4: bm.transform(M4)
    return finish(bm,name,mat,smooth=smooth)
def rpoly(pts,n=10):
    """poligon sa radijusom po temenu: (x,z,r)"""
    out=[]; k=len(pts)
    for i,(x,z,r) in enumerate(pts):
        p=Vector((x,z)); a=(Vector(pts[i-1][:2])-p); b=(Vector(pts[(i+1)%k][:2])-p)
        if r<=0: out.append((x,z)); continue
        a.normalize(); b.normalize(); ang=a.angle(b); d=r/math.tan(ang/2); s=p+a*d; e=p+b*d
        c=p+(a+b).normalized()*(r/math.sin(ang/2)); a0=math.atan2(s.y-c.y,s.x-c.x); a1=math.atan2(e.y-c.y,e.x-c.x)
        da=(a1-a0+math.pi)%(2*math.pi)-math.pi
        out+= [(c.x+r*math.cos(a0+da*j/n),c.y+r*math.sin(a0+da*j/n)) for j in range(n+1)]
    return out

def cloth(ob,frames=45,pressure=0,shrink=0.,stiff=8.,bend=.5,grav=1.,coll=False,mass=.3):
    m=ob.modifiers.new('c','CLOTH'); s=m.settings; s.quality=8; s.mass=mass
    s.tension_stiffness=s.compression_stiffness=stiff; s.shear_stiffness=stiff*.5; s.bending_stiffness=bend
    s.effector_weights.gravity=grav; s.shrink_min=shrink
    if pressure: s.use_pressure=True; s.uniform_pressure_force=pressure
    m.collision_settings.use_collision=coll; m.collision_settings.use_self_collision=coll; m.collision_settings.distance_min=.004; m.collision_settings.self_distance_min=.004
    m.point_cache.frame_end=frames; sc=bpy.context.scene
    for f in range(1,frames+1): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); ob.data=me; sc.frame_set(1)
import pickle, hashlib
CACHE=os.path.join(HERE,'kes'); os.makedirs(CACHE,exist_ok=True)
def cached(key,make):
    f=os.path.join(CACHE,hashlib.md5(repr(key).encode()).hexdigest()+'.pkl')
    if os.path.exists(f):
        v,p=pickle.load(open(f,'rb')); me=bpy.data.meshes.new('c'); me.from_pydata(v,[],p); return me
    me=make(); pickle.dump(([tuple(x.co) for x in me.vertices],[tuple(q.vertices) for q in me.polygons]),open(f,'wb')); return me
def wrap(me,name,mat):
    me.materials.clear(); me.materials.append(M[mat]); me.shade_smooth(); ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); setattrs(ob,R.random()); return ob
def pad(name,size,r,crown,mat,seed=0,sag=.0,pipe=None,wr=.0022):
    '''tapaciran jastuk: zaobljena kutija, ispupceno lice, sitni nabori ka uglovima, paspul'''
    w,d,t=size; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2.); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=46,use_grid_fill=True)
    ib=Vector((w/2-r,d/2-r,t/2-r)); hz=Vector((w/2,d/2,t/2)); s3=Vector((seed*7.3,0,0))
    for v in bm.verts:
        c=v.co.copy(); p=Vector([math.copysign(abs(c[i])**.8,c[i])*hz[i] for i in range(3)]); q=Vector([max(-ib[i],min(ib[i],p[i])) for i in range(3)]); e=p-q
        p=q+e.normalized()*r if e.length>1e-9 else p
        u,vv=2*p.x/w,2*p.y/d; f=max(0,1-u**4)*max(0,1-vv**4)
        p.z+=math.copysign(1,c.z)*crown*f*(1 if c.z>0 else .3)-(sag*math.exp(-((u-.15)**2*3+(vv+.1)**2*3)) if c.z>0 else 0)
        p.y+=.35*crown*max(0,1-u*u)*vv**9; p.x+=.35*crown*max(0,1-vv*vv)*u**9
        edge=max(abs(u),abs(vv))**6; rad=mn.noise(Vector((math.atan2(vv,u)*9,seed,0)))
        p+=Vector((0,0,1))*wr*2*rad*edge*abs(p.z)/t*2+Vector((mn.noise(p*7+s3),mn.noise(p*7+s3*2),mn.noise(p*5+s3*3)))*wr
        v.co=p
    ob=finish(bm,name,mat,smooth=0); ob.data.shade_smooth(); obs=[ob]
    if pipe:
        for zz in (1,-1):
            L=[]; rr=r*.72
            for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
                for i in range(9):
                    a=math.radians(a0+90*i/8); L.append((sx*(w/2-r)+(r-.004)*math.cos(a)*1.,sy*(d/2-r)+(r-.004)*math.sin(a),zz*(t/2-r*.42)))
            P=[]; 
            for a,b in zip(L,L[1:]+L[:1]):
                n=max(1,int((Vector(a)-Vector(b)).length/.05)); P+=[Vector(a).lerp(Vector(b),i/n) for i in range(n)]
            for q in P:
                u,vv=2*q.x/w,2*q.y/d; q.y+=.35*crown*max(0,1-u*u)*vv**9*1.0; q.x+=.35*crown*max(0,1-vv*vv)*u**9
                e=Vector((q.x,q.y,0)).normalized()*.0015; q+=e
            c=tube(name+'_pasp',P+[P[0]],.0038,pipe,4); c.parent=ob
    return ob
def cushion(name,size,mat,puff=6.,seed=0,sub=26,shrink=-.12,round_=.25):
    """jastuk: dve ploce sasivene po ivici, naduvane simulacijom tkanine -> pravi nabori kod savova"""
    def make():
        w,h,t=size; nx,ny=int(sub*max(1,w/h)),int(sub*max(1,h/w)); bm=bmesh.new()
        bmesh.ops.create_grid(bm,x_segments=nx,y_segments=ny,size=.5)
        for v in bm.verts:
            x,y=v.co.x,v.co.y; f=(1-abs(2*x)**6)*(1-abs(2*y)**6); k=1-round_*.12*(abs(2*x)**8)*(abs(2*y)**8)
            v.co=Vector((x*w*k,y*h*k,t*.5*max(f,0)**.5))
        r=bmesh.ops.duplicate(bm,geom=bm.faces[:])
        for v in [g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]: v.co.z*=-1
        bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-4)
        for v in bm.verts: v.co+=Vector((mn.noise(v.co*9+Vector((seed,0,0))),mn.noise(v.co*9+Vector((0,seed,0))),mn.noise(v.co*7+Vector((0,0,seed)))))*.004
        ob=finish(bm,name,mat,smooth=0); cloth(ob,34,puff,shrink,stiff=12.,bend=.35,grav=0.); me=ob.data; bpy.data.objects.remove(ob); return me
    ob=wrap(cached((name,size,puff,seed,sub,shrink,round_),make),name,mat)
    m=ob.modifiers.new('s','SUBSURF'); m.levels=1; m.render_levels=1; return ob
def place(ob,loc,rot=(0,0,0)):
    ob.matrix_world=Matrix.Translation(loc)@Matrix.LocRotScale(None,__import__('mathutils').Euler([math.radians(a) for a in rot]),None); return ob
def area(name,loc,size,power,color,rot=(0,0,0),spread=180,portal=False):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=power; l.color=color; l.spread=math.radians(spread)
    if portal: l.cycles.is_portal=True
    o=bpy.data.objects.new(name,l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; return o
WARM=(1.,.70,.44)

# ---------- arhitektura
def panels(prefix,x0,x1,z0,z1,plane,axis,mat,w=.60,t=.022,gap=.004,mats2=None):
    """zidna obloga od zasebnih ploca. axis 'x': zid duz x, na y=plane (lice ka -y). 'y+': zid duz y, x=plane, lice ka +x"""
    n=max(1,round((x1-x0)/w)); s=(x1-x0)/n; obs=[]
    for i in range(n):
        a,b=x0+i*s+gap/2,x0+(i+1)*s-gap/2
        if axis=='x': obs.append(box(prefix,(a,plane-t,z0),(b,plane,z1),mat,.0012,2))
        elif axis=='y+': obs.append(box(prefix,(plane,a,z0),(plane+t,b,z1),mat,.0012,2))
        else: obs.append(box(prefix,(plane-t,a,z0),(plane,b,z1),mat,.0012,2))
    return join(obs,prefix)
def niche(prefix,x0,x1,y,depth,z0,z1,shelves):
    """tamna nisa sa policama i skrivenim LED-om ispred zadnje ivice svake police"""
    box(prefix+'_back',(x0,y+depth-.02,z0),(x1,y+depth,z1),'niche',0)
    for a,b in ((x0-.018,x0),(x1,x1+.018)): box(prefix+'_side',(a,y-.004,z0),(b,y+depth,z1),'niche',.001)
    box(prefix+'_top',(x0,y,z1-.02),(x1,y+depth,z1),'niche',.001)
    zs=[z0]+shelves+[z1-.02]
    for i,z in enumerate(zs):
        if i<len(zs)-1: box(prefix+'_shelf',(x0,y+.004,z-.022),(x1,y+depth-.02,z),'niche',.0015)
        if i:
            box(prefix+'_led',(x0+.015,y+depth-.034,z-.034),(x1-.015,y+depth-.028,z-.0245),'led',0)
            area(prefix+'_la',((x0+x1)/2,y+depth-.045,z-.036),(x1-x0-.03,.012),1.5,WARM,(-14,0,0))

PL,PX,PY=1.2,-.62,-.44   # korak i pocetak mreze ploca
def ploce(fuga,zmin=-99,zmax=99,ime='pod',mat='kamen',ravno=False):
    q=random.Random(41); bm=bmesh.new(); uv=bm.loops.layers.uv.new('kamen')
    for i in range(-3,5):
        for j in range(-3,11):
            ou,ov,fu,fv=q.uniform(.01,.555),q.uniform(.01,.555),q.random()<.5,q.random()<.5   # .43 table = 1.2 m
            x0,y0=PX+i*PL,PY+j*PL; a,b=max(x0+fuga/2,-3.5),max(y0+fuga/2,-2.7); c,d=min(x0+PL-fuga/2,3.6),min(y0+PL-fuga/2,10.75)
            for e,f in ((max(b,zmin),min(d,zmax)),):
                if c-a<.02 or f-e<.001 or (f<4.2 and (c<-2.1 or a>2.1)): continue
                if not ravno: KUTIJE.append(('t',[round(a,4),round(e,4),-.02],[round(c,4),round(f,4),0.]))
                v=[bm.verts.new((X,Y,Z)) for X,Y,Z in ((a,e,0),(c,e,0),(c,f,0),(a,f,0))]; fc=[bm.faces.new(v)]
                if not ravno: w=[bm.verts.new((p.co.x,p.co.y,-.012)) for p in v]; fc+=[bm.faces.new((v[n],w[n],w[(n+1)%4],v[(n+1)%4])) for n in range(4)]
                for F in fc:
                    for l in F.loops:
                        U,W=(l.vert.co.x-x0)/2.8,(l.vert.co.y-y0)/2.8; U=PL/2.8-U if fu else U; W=PL/2.8-W if fv else W; l[uv].uv=(ou+U,ov+W)
    me=bpy.data.meshes.new(ime); bm.normal_update(); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(ime,me); bpy.context.scene.collection.objects.link(o); me.materials.append(M[mat]); setattrs(o,.4); return o
def shell():
    # pod: ploce kamena 1.2 x 1.2 m; svaka uzima drugi isecak table 2.8 m (UV 'kamen'). Fuga se crta na sajtu, ovde je pravi razmak.
    s=.90
    for i in range(-5,6):
        for j in range(-4,14):
            x,y=i*s-.35,j*s-.2
            if x+s<-3.3 or x>3.5 or y>10.8 or (y+s<4.2 and (x+s<-2.1 or x>2.1)): continue
            R.uniform(0,1); R.random()
    ploce(.0024); box('podloga',(-3.7,-3,-.12),(3.9,11,-.004),'niche',0)
    # ULAZ
    box('L1',(-2.3,-2.7,0),(-2.,-.0,2.7),'wall',0); box('L2',(-2.3,1.8,0),(-2.02,4.25,2.7),'wall',0); box('L3',(-2.3,0,2.56),(-2.,1.8,2.7),'wall',0)
    panels('obloga_ulaz',1.8,4.2,.03,2.68,-2.022,'y+','walnut',.60)
    box('Rz',(2.,-2.7,0),(2.3,4.25,2.7),'wall',0); box('Bz',(-2.3,-3.,0),(2.3,-2.7,2.7),'wall',0)
    # pregrada: krec | nisa | dovratak | prolaz
    box('P1',(-2.02,4.2,.015),(.60,4.6,2.70),'wall',.0015)
    box('P1b',(-3.5,4.25,0),(-2.02,4.6,2.7),'wall2',0); box('P2',(2.,4.2,0),(3.7,4.6,2.7),'wall2',0)
    niche('nu',.622,1.02,4.2,.33,.42,2.68,[.86,1.33,1.80,2.24]); box('nu_iza',(.60,4.53,0),(1.04,4.6,2.7),'walnut',0)
    box('nu_dole',(.604,4.2,.015),(1.038,4.53,.395),'walnut_x',.0015)
    box('dovr',(1.042,4.185,0),(1.085,4.615,2.7),'walnut',.0015); box('dovrD',(1.957,4.185,0),(2.0,4.615,2.7),'walnut',.0015)
    box('dovrG',(1.085,4.185,2.655),(1.957,4.615,2.7),'walnut_x',.0015)
    # okvir prozora u ulazu
    for y in (0.,.88,1.76): box('pr',(-2.2,y,0),(-2.14,y+.04,2.56),'black',.002)
    box('pr',(-2.2,0,0),(-2.14,1.8,.05),'black',.002); box('pr',(-2.2,0,2.5),(-2.14,1.8,2.56),'black',.002)
    # DNEVNI BORAVAK
    box('W1',(-3.5,4.6,0),(-3.2,5.4,2.7),'wall2',0); box('W2',(-3.5,9.8,0),(-3.2,10.7,2.7),'wall2',0); box('W3',(-3.5,5.4,2.60),(-3.2,9.8,2.7),'wall2',0)
    for y in (5.4,6.85,8.3,9.74): box('pr',(-3.42,y,0),(-3.35,y+.06,2.6),'black',.002)
    for z in (0,2.54): box('pr',(-3.42,5.4,z),(-3.35,9.8,z+.06),'black',.002)
    box('Zad',(-3.5,10.4,.015),(1.28,10.7,2.7),'wall2',.0015)
    niche('nd',1.30,1.86,10.4,.34,.44,2.68,[.92,1.42,1.90,2.32]); box('nd_iza',(1.28,10.74,0),(3.6,10.8,2.7),'niche',0)
    box('nd_z',(1.88,10.42,0),(3.6,10.74,2.7),'niche',0)
    panels('obloga_db',1.882,3.4,.42,2.69,10.42,'x','walnut',.50)
    box('brtva',(-3.5,10.43,-.02),(1.28,10.7,.05),'niche',0); box('brtva',(-2.,4.23,-.02),(.6,4.57,.05),'niche',0)
    # kamena klupa ispod nise i obloge, lebdi, svetlo ispod
    for a,b in ((1.29,2.345),(2.347,3.4)): box('klupa',(a,9.98,.20),(b,10.42,.40),'ledge',.003,3)
    box('klupa_dno',(1.3,10.12,0),(3.4,10.42,.20),'niche',0); box('klupa_led',(1.32,10.085,.186),(3.38,10.095,.196),'led',0)
    area('klupa_l',(2.35,10.07,.185),(2.05,.02),7,WARM)
    # skriveno svetlo koje klizi niz orah u ulazu
    area('klizac',(-1.972,3.0,2.66),(.03,2.3),7,WARM,(0,-6,0),120); box('klizac_u',(-1.998,1.8,2.683),(-1.945,4.19,2.6995),'black',0)
    # desni zid: kamen u velikim plocama
    n=4; y0=4.6; w=(10.4-y0)/n
    for i in range(n):
        for z0,z1 in ((.015,1.349),(1.352,2.69)): box('kamen',(3.40,y0+i*w+.0015,z0),(3.7,y0+(i+1)*w-.0015,z1),'stone',.0015)
    # plafon: spusten, sa senkom uz zid i sinom
    box('plafon_u',(-2.3,-3,2.7),(2.3,4.4,2.9),'ceil',0); box('plafon_d',(-3.5,4.4,2.7),(3.7,10.8,2.9),'ceil',0)
    box('sina_u',(-.02+.25,.2,2.682),(.015+.25,3.9,2.70),'black',.001); box('sina_d',(-2.6,8.3,2.682),(3.0,8.335,2.70),'black',.001)
    def spot(x,y,tilt,az,pw):
        o=lathe('spot',(0,0,0),[(.0001,.0),(.024,.0),(.026,.002),(.026,.105),(.0245,.107),(.022,.107),(.020,.085),(.0001,.085)],'black',40)
        e=lathe('spot_s',(0,0,0),[(.0001,.0865),(.0185,.0865)],'bulb',24); m=Matrix.Translation((x,y,2.60))@Matrix.Rotation(math.radians(az),4,'Z')@Matrix.Rotation(math.radians(180-tilt),4,'X')
        o.matrix_world=m; e.matrix_world=m; box('spot_n',(x-.006,y-.006,2.60),(x+.006,y+.006,2.685),'black',.001)
        l=bpy.data.lights.new('spotl','SPOT'); l.energy=pw; l.color=(1.,.70,.44); l.spot_size=math.radians(44); l.spot_blend=.8; l.shadow_soft_size=.018
        q=bpy.data.objects.new('spotl',l); bpy.context.scene.collection.objects.link(q); q.matrix_world=m@Matrix.Translation((0,0,.11))@Matrix.Rotation(math.pi,4,'X')
    spot(-1.75,8.318,32,0,30); spot(-.20,8.318,32,0,30); spot(2.6,8.318,30,0,60); spot(.247,2.7,30,0,10); spot(.247,2.35,30,0,0.01)
    # prekidac i uticnica
    box('prek',(1.14-.60,4.192,1.02),(1.14-.60+.0,4.2,1.10),'black',0) if False else None
    box('prek',(.40,4.191,1.03),(.485,4.2,1.115),'black',.0025,3); box('prek2',(.408,4.1885,1.038),(.477,4.192,1.107),'black',.001)
    # napolju
    box('teren',(-60,-60,-.6),(60,60,-.35),'ground',0)

# ---------- predmeti
def hchair(loc,rot):
    """Stolica iz slova H: naslon, sediste i prednja noga su jedna linija; kratak stub je zadnja noga, a prekid drzi bronzani spoj."""
    for _ in range(3): R.random()   # isti redosled slucajnih brojeva kao ranije, da se ostatak sobe ne promeni
    D,Hh=.620,.920; t=.072; s=.044; zs=.450; H=.24
    T0=[(0,zs-s,.058),(D-t,zs-s,.040),(D-t,0,.004),(D,0,.022),(D,zs,.058),(t,zs,.050),(t,Hh,.006),(0,Hh,.030)]
    def uvuci(pts,d):
        """ista linija, uvucena za d: temena na preseku pomerenih stranica, ispupceni radijus opada, udubljeni raste"""
        k=len(pts); V=[Vector(p[:2]) for p in pts]; ar=sum(V[i].x*V[(i+1)%k].y-V[(i+1)%k].x*V[i].y for i in range(k)); sg=1 if ar>0 else -1; out=[]
        for i in range(k):
            e0=(V[i]-V[i-1]).normalized(); e1=(V[(i+1)%k]-V[i]).normalized(); n0=Vector((-e0.y,e0.x))*sg; n1=Vector((-e1.y,e1.x))*sg; cr=(e0.x*e1.y-e0.y*e1.x)*sg
            p=V[i]+(n0+n1)*(d/(1+n0.dot(n1))); out.append((p.x,p.y,max(pts[i][2]-d,.0006) if cr>0 else pts[i][2]+d))
        return out
    lean=lambda p:[(x-max(0,z-zs)*.10,z) for x,z in p]
    m=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Translation((-D/2,0,.0012))
    r=.011; prof=[(r*(1-math.cos(q)),H-r+r*math.sin(q)) for q in [math.radians(90*i/8) for i in range(9)]]
    prof=[(0,H-r-.012)]+prof+[(.0118,H-.0004),(.0126,H-.0024),(.0136,H-.0031),(.0146,H-.0024),(.0154,H-.0002),(.0172,H+.0006)]
    kol=[(d,-y) for d,y in reversed(prof)]+[(0,-H*.33),(0,H*.33)]+prof
    bm=bmesh.new(); prst=[]
    for d,y in kol: prst.append([bm.verts.new((x,y,z)) for x,z in lean(rpoly(uvuci(T0,d),12))])
    for A,B in zip(prst,prst[1:]):
        for i in range(len(A)): bm.faces.new((A[i],B[i],B[(i+1)%len(A)],A[(i+1)%len(A)]))
    bm.faces.new(prst[0]); bm.faces.new(prst[-1][::-1]); bm.transform(m); finish(bm,'stolica_linija','bukle',.4,smooth=0).data.shade_smooth()
    post=rpoly([(0,.0,.016),(t,.0,.004),(t,zs-s-.055,.026),(0,zs-s-.055,.004)],10)
    for i,y in enumerate((-.205,.205)):
        st=R.getstate(); prism('stolica_stub',post,.07,'orah_noga',.004,4,m@Matrix.Translation((0,y,0)),smooth=40); R.setstate(st)
        z0=zs-s-.055; c=t*.46
        # spoj: ploca na nozi, stub sa zlebom, ploca pod sedistem
        pr=([(.0001,0),(.0268,0),(.0275,.0006),(.0275,.0026),(.0268,.0032),(.0162,.0032),(.0158,.0036),(.0158,.0262),(.0146,.0266),(.0146,.0286),(.0158,.0290),(.0158,.0520),(.0162,.0524),(.0268,.0524),(.0275,.0530),(.0275,.0550),(.0268,.0556),(.0001,.0556)])
        st=R.getstate(); o=lathe('stolica_spoj',(0,0,0),pr,'bronza',64,smooth=30); R.setstate(st); o.data.transform(m@Matrix.Translation((c,y,z0)))

def book(w,d,h,mat):
    a=[box('k',(0,0,0),(w,d,.0028),mat,.0007),box('k',(0,0,h-.0028),(w,d,h),mat,.0007),box('k',(-.0005,0,0),(.003,d,h),mat,.0010),box('k',(.004,.004,.0028),(w-.004,d-.004,h-.0028),'pages',0)]
    return join(a,'knjiga')
def bstack(x,y,z,n,rot=0,maxw=.25):
    for i in range(n):
        w=maxw*R.uniform(.82,1.); h=R.uniform(.016,.034); o=book(w,w*R.uniform(1.15,1.32),h,'bk%d'%R.randrange(8))
        o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rot+R.uniform(-9,9)),4,'Z')@Matrix.Translation((-w/2,-w*.62,0)); z+=h+.0004
    return z
def brow(x0,x1,y,z,maxh=.27):
    x=x0
    while x<x1:
        t=R.uniform(.014,.036); h=maxh*R.uniform(.74,1.); d=h*.74; o=book(d,h,t,'bk%d'%R.randrange(8))
        # hrbat ka kameri (-y): lokalno x=dubina, y=visina, z=debljina
        o.matrix_world=Matrix.Translation((x+t,y+R.uniform(0,.012),z+.0005))@Matrix(((0,0,-1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))); x+=t+.0012
def ring_vase(c,mat,s=1.):
    bm=bmesh.new(); 
    n,k=80,28; Rr,rr=.062*s,.030*s; vs=[]
    for i in range(n):
        a=2*math.pi*i/n; row=[]
        for j in range(k):
            b=2*math.pi*j/k; q=rr*(1+.10*math.sin(a)); r=Rr+q*math.cos(b); p=Vector((r*math.cos(a),q*1.1*math.sin(b),r*math.sin(a)*1.18+Rr*1.18+rr*.92)); p+=Vector((1,1,1))*mn.noise(p*30)*.002; row.append(bm.verts.new(p+Vector(c)))
        vs.append(row)
    for i in range(n):
        for j in range(k): bm.faces.new((vs[i][j],vs[(i+1)%n][j],vs[(i+1)%n][(j+1)%k],vs[i][(j+1)%k]))
    o=finish(bm,'prsten',mat,smooth=60); nz=c[2]+2*Rr*1.18+rr*1.8
    lathe('grlic',(c[0],c[1],nz-.02),[(.020*s,0),(.015*s,.018),(.014*s,.036),(.018*s,.046),(.015*s,.046),(.011*s,.03)],mat,36)
def twigs(c,n,h,mat='twig',leaf=None,spread=.35,seed=1):
    r=random.Random(seed); lines=[]; tips=[]
    def grow(p,d,l,depth):
        pts=[p.copy()]; k=10
        for i in range(k):
            d=(d+Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.4,.7)))*.13).normalized(); p=p+d*l/k; pts.append(p.copy())
            if depth<2 and i>2 and r.random()<.42: grow(p,(d+Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.1,.8)))*.75).normalized(),l*(1-i/k)*.62+.03,depth+1)
            if i>4 or depth: tips.append((p.copy(),d.copy()))
        lines.append((pts,depth))
    for i in range(n): grow(Vector(c),Vector((r.uniform(-spread,spread),r.uniform(-spread,spread),1)).normalized(),h*r.uniform(.75,1.),0)
    for dep in (0,1,2):
        L=[p for p,d in lines if d==dep]
        if L: tube('grana',L,(.0034,.0020,.0012)[dep],mat,3,.35)
    if leaf:
        bm=bmesh.new()
        for p,d in tips:
            if r.random()<.62:
                for _ in range(2):
                    q=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.6,.9))).normalized(); s=q.cross(d); s=s.normalized() if s.length>.01 else Vector((1,0,0)); L=r.uniform(.022,.042); W=L*.36; up=q.cross(s)*L*.10
                    a=[p,p+q*L*.35+s*W*.8+up,p+q*L*.7+s*W*.7+up,p+q*L,p+q*L*.7-s*W*.7+up,p+q*L*.35-s*W*.8+up]; mid=[p+q*L*.35,p+q*L*.7]
                    v=[bm.verts.new(x) for x in a]; mm=[bm.verts.new(x) for x in mid]
                    for f in ((v[0],v[1],mm[0]),(v[1],v[2],mm[1],mm[0]),(v[2],v[3],mm[1]),(v[3],v[4],mm[1]),(v[4],v[5],mm[0],mm[1]),(v[5],v[0],mm[0])): bm.faces.new(f)
        finish(bm,'lisce',leaf,smooth=0).data.shade_smooth()

def sofa(cx,cy):
    """Niska sofa: jedna obla traka obuhvata sedista; dimenzije 268 x 100 x 72"""
    W,Dp,Hb=2.68,1.0,.70; T=.20
    def stad(w,d,r,n=18):
        p=[]; 
        for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
            for i in range(n+1):
                a=math.radians(a0+90*i/n); p.append((sx*(w/2-r)+r*math.cos(a),sy*(d/2-r)+r*math.sin(a)))
        return p
    # baza
    def slab(name,w,d,r,z0,z1,mat,bev,yo=0,M4=None):
        bm=bmesh.new(); A=[bm.verts.new((cx+x,cy+yo+y,z0)) for x,y in stad(w,d,r)]; f=bm.faces.new(A); e=bmesh.ops.extrude_face_region(bm,geom=[f])
        for v in e['geom']:
            if isinstance(v,bmesh.types.BMVert): v.co.z=z1
        ed=[x for x in bm.edges if abs(x.verts[0].co.z-x.verts[1].co.z)<1e-6]; bmesh.ops.bevel(bm,geom=ed,offset=bev,segments=5,profile=.5,affect='EDGES'); return finish(bm,name,mat)
    slab('sofa_postolje',W-.24,Dp-.20,.30,.0,.07,'black',.004); slab('sofa_baza',W-.10,Dp-.08,.36,.07,.25,'cognac',.03)
    # traka: naslon + ruke, putanja u obliku U, presek zaobljen; visina pada ka prednjem kraju ruku
    path=[]; w,d,r=W-T,Dp-T*.5,.40
    pts=[(-w/2,-d/2+.10),(-w/2,-.02)]; 
    for i in range(15): a=math.pi-math.pi/2*i/14; pts.append((-w/2+r+r*math.cos(a),d/2-r+r*math.sin(a)))
    for i in range(1,24): pts.append((-w/2+r+(w-2*r)*i/24,d/2))
    for i in range(15): a=math.pi/2-math.pi/2*i/14; pts.append((w/2-r+r*math.cos(a),d/2-r+r*math.sin(a)))
    pts+=[(w/2,-.02),(w/2,-d/2+.10)]
    # ravnomerno
    P=[Vector((x,y,0)) for x,y in pts]; L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+(b-a).length)
    N=170; Q=[]
    for i in range(N+1):
        s=L[-1]*i/N; j=max(k for k in range(len(L)) if L[k]<=s+1e-9); j=min(j,len(P)-2); Q.append(P[j].lerp(P[j+1],(s-L[j])/max(L[j+1]-L[j],1e-9)))
    bm=bmesh.new(); rings=[]; K=44
    for i,p in enumerate(Q):
        t=(Q[min(i+1,N)]-Q[max(i-1,0)]).normalized(); nrm=Vector((t.y,-t.x,0)); s=i/N; e=min(s,1-s)*L[-1]
        cap=min(1,e/.10); cap=math.sqrt(max(0,1-(1-cap)**2)); cap=max(cap,.02)
        side=max(0,min(1,(p.y+d/2-.1)/.85)); H=.075+(.47+.155*(side*side*(3-2*side)))
        ring=[]
        for k in range(K):
            a=2*math.pi*k/K; ca,sa=math.cos(a),math.sin(a); n_=.42
            u=math.copysign(abs(ca)**n_,ca)*T/2; v=math.copysign(abs(sa)**n_,sa)
            zc=(.075+H)/2; hz=(H-.075)/2
            q=Vector((cx,cy,zc))+p+nrm*u*cap*(1+.10*v)+Vector((0,0,v*hz*(.80+.20*cap)))
            q+=nrm*.010*mn.noise(q*3.1)+Vector((0,0,1))*.007*mn.noise(q*2.3+Vector((9,0,0)))*(v>0)
            ring.append(bm.verts.new(q))
        rings.append(ring)
    for A,B in zip(rings,rings[1:]):
        for k in range(K): bm.faces.new((A[k],A[(k+1)%K],B[(k+1)%K],B[k]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); o=finish(bm,'sofa_traka','cognac',smooth=70)
    # vertikalni savovi na traci
    # sedista
    for s in (-1,1):
        o=pad('sofa_sediste',(1.10,.76,.19),.055,.030,'cognac',s*1.7,sag=.012,pipe='cognac'); place(o,(cx+s*.552,cy-.085,.340),(0,0,R.uniform(-.5,.5)))
    for i,x in enumerate((-.735,.0,.735)):
        o=pad('sofa_naslon',(.725,.42,.17),.06,.032,'cognac',i*2.3+5,pipe='cognac',wr=.004); place(o,(cx+x,cy+.235,.625),(74,0,R.uniform(-1.5,1.5)))
    for (x,y,z,a,b,c,sz,m,sd) in ((-.97,-.03,.665,64,0,28,.48,'pil1',1.),(-.66,-.10,.625,60,8,8,.40,'pil2',4.),(.62,-.02,.645,62,-5,-10,.44,'pil3',8.)):
        o=cushion('jastuk',(sz,sz*.98,.12),m,4.5,seed=sd,sub=30,shrink=-.08); place(o,(cx+x,cy+y,z),(a,b,c))

def blanket(cx,cy):
    """prebacen preko desne ruke sofe"""
    def make():
        cols=[bpy.data.objects[n] for n in bpy.data.objects.keys() if n.startswith(('sofa_traka','sofa_sediste','sofa_baza')) and 'pasp' not in n]
        fl=box('tmp_pod',(cx,cy-2,-.05),(cx+3,cy+2,.004),'niche',0); cols.append(fl)
        for o in cols: o.modifiers.new('col','COLLISION'); o.collision.thickness_outer=.006; o.collision.cloth_friction=80
        bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=104,y_segments=52,size=.5)
        M4=Matrix.Translation((cx+1.00,cy-.17,.78))@Matrix.Rotation(math.radians(-6),4,'Z')
        for v in bm.verts: v.co=M4@Vector((v.co.x*1.30,v.co.y*.56,.012*mn.noise(v.co*6)))
        o=finish(bm,'prekrivac','throw',smooth=0); cloth(o,60,0,0.,stiff=9.,bend=.12,grav=1.,coll=True,mass=.35)
        for c in cols: c.modifiers.remove(c.modifiers['col'])
        me=o.data; bpy.data.objects.remove(o); bpy.data.objects.remove(fl); return me
    o=wrap(cached(('prekrivac',cx,cy,5),make),'prekrivac','throw'); zs=[v.co for v in o.data.vertices]; print('PREKRIVAC',[round(f(v[i] for v in zs),2) for i in range(3) for f in (min,max)])
    s=o.modifiers.new('t','SOLIDIFY'); s.thickness=.005; u=o.modifiers.new('s','SUBSURF'); u.levels=1; u.render_levels=1

def table(cx,cy):
    n=64; bm=bmesh.new(); r0=.30; prof=[]
    for i in range(n*8):
        a=2*math.pi*i/(n*8); ph=(i%8)/8; r=r0-.011+.011*abs(math.sin(math.pi*ph))**.55; prof.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    A=[bm.verts.new((x,y,.0)) for x,y in prof]; B=[bm.verts.new((x,y,.335)) for x,y in prof]
    for i in range(len(A)): bm.faces.new((A[i],A[(i+1)%len(A)],B[(i+1)%len(A)],B[i]))
    bm.faces.new(A); bm.faces.new(B); finish(bm,'sto_bubanj','blackwood',smooth=50)
    lathe('sto_kapa',(cx,cy,.335),[(.0001,0),(.302,0),(.306,.004),(.306,.026),(.302,.030),(.0001,.030)],'blackwood',128)
    lathe('sto_staklo',(cx,cy,.366),[(.0001,0),(.496,0),(.5,.003),(.5,.007),(.496,.010),(.0001,.010)],'smoke',160)
    z=.3765; zt=bstack(cx+.13,cy-.10,z,3,18,.27); vase('v',(cx-.13,cy+.09,z),[(.035,0),(.075,.03),(.098,.09),(.085,.155),(.040,.195),(.026,.215),(.032,.235)],'cer2',.03)
    twigs((cx-.13,cy+.09,z+.19),4,.52,'twig','petal',.42,5)
    lathe('cinija',(cx+.15,cy-.10,zt),[(.0001,.004),(.03,.0),(.034,.004),(.062,.030),(.070,.045),(.067,.046),(.058,.032),(.03,.010),(.0001,.009)],'cer3',64,.03,3)

def rug(cx,cy,w,d):
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=150,y_segments=110,size=.5)
    for v in bm.verts:
        x,y=v.co.x,v.co.y; v.co=Vector((cx+x*w+.006*mn.noise(Vector((y*9,1,0))),cy+y*d+.006*mn.noise(Vector((x*9,5,0))),.007+.0035*mn.noise(Vector((x*7,y*7,0)))))
    o=finish(bm,'tepih','creamrug'); m=o.modifiers.new('p','PARTICLE_SYSTEM'); s=o.particle_systems[0].settings
    s.type='HAIR'; s.count=1100000; s.hair_length=.012; s.hair_step=2; s.render_step=2; s.display_step=2; s.use_modifier_stack=False
    s.use_advanced_hair=True; s.normal_factor=.012; s.factor_random=.0055; s.length_random=.25; s.root_radius=1.0; s.tip_radius=.7; s.radius_scale=.001; s.display_percentage=2; s.distribution='RAND'
    vg=o.vertex_groups.new(name='gust')
    for v in o.data.vertices: vg.add([v.index],0. if (Vector((v.co.x+.55,v.co.y-7.75)).length<.315) else 1.,'REPLACE')
    o.particle_systems[0].vertex_group_density='gust'
    bpy.context.scene.cycles_curves.shape='THICK'

def lounge(loc,rot):
    """Fotelja od hrasta sa pletenim naslonom, ledjima okrenuta kameri"""
    m=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rot),4,'Z'); W=.66
    def T(pts): return [m@Vector(p) for p in pts]
    for s in (-1,1):
        x=s*W/2
        tube('f_noga',T(spline([(x,.40,.0),(x,.385,.30),(x,.35,.545),(x,.18,.600),(x,-.12,.575),(x,-.36,.545),(x*1.0,-.47,.50)],40)),.0165,'oakdark',8)
        tube('f_zadnja',T(spline([(x*.93,-.56,.0),(x*.93,-.43,.27),(x*.93,-.36,.42),(x*.93,-.46,.66),(x*.93,-.60,.88)],36)),.0165,'oakdark',8)
        tube('f_ram',T([(x*.96,.36,.335),(x*.93,-.38,.285)]),.0145,'oakdark',8)
    for y,z in ((.36,.335),(-.38,.285)): tube('f_pop',T([(-W/2,y,z),(W/2,y,z)]),.0145,'oakdark',8)
    def back(u,v):  # u -1..1, v 0..1 povrs naslona
        y=-.385-.215*v; z=.44+.44*v; return (u*W*.465,y-.045*(1-u*u),z)
    for v in (0.,1.): tube('f_lat',T([back(-1+2*i/24,v) for i in range(25)]),.0135,'oakdark',8)
    L=[]; e=.0011; nu,nv=27,20
    def ln(f,off): return T([Vector(back(*f(i/28)))+Vector((0,off+(.0009 if i%2 else -.0009),0)) for i in range(29)])
    for i in range(1,nu):
        u=-1+2*i/nu
        for o in (-.010,.010): L.append(ln(lambda t:(u+o,t),0))
    for j in range(1,nv):
        v=j/nv
        for o in (-.007,.007): L.append(ln(lambda t:(-1+2*t,v+o),.0012))
    import itertools
    k=nu
    for i in range(-nv,nu):
        for sg in (1,-1):
            pts=[]
            for q in range(nv*2+1):
                v=q/(nv*2); u=(-1+2*(i+v*nv)/nu)*sg
                if -1<=u<=1: pts.append(m@(Vector(back(u,v))+Vector((0,.0024*sg,0))))
            if len(pts)>2: L.append(pts)
    tube('f_pletivo',L,.00135,'cane',2)
    o=pad('f_sediste',(.60,.70,.11),.045,.022,'cream',11.,sag=.010,pipe='cream'); o.matrix_world=m@Matrix.Translation((0,-.02,.375))@Matrix.Rotation(math.radians(4),4,'X')

def curtain(name,x,y0,y1,z0,z1,mat,amp=.045,wl=.115,seed=0):
    bm=bmesh.new(); n=int((y1-y0)/.0055); k=26; V=[]
    for i in range(n+1):
        y=y0+(y1-y0)*i/n; row=[]
        for j in range(k+1):
            t=j/k; z=z0+(z1-z0)*t; ph=y/wl*2*math.pi+2.2*mn.noise(Vector((y*2.1,seed,t*.35)))
            a=amp*(.55+.45*(1-t))*(1+.5*mn.noise(Vector((y*3,seed+5,t))))
            row.append(bm.verts.new((x+a*math.sin(ph)+.012*mn.noise(Vector((y*8,t*3,seed))),y+.014*math.cos(ph)*(1-t*.5),z)))
        V.append(row)
    for i in range(n):
        for j in range(k): bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
    finish(bm,name,mat,smooth=0).data.shade_smooth()

def picture(x0,x1,z0,z1,y):
    box('slika',(x0+.012,y-.038,z0+.012),(x1-.012,y-.006,z1-.012),'paint',.002)
    for a,b in (((x0,z0),(x1,z0+.006)),((x0,z1-.006),(x1,z1)),((x0,z0),(x0+.006,z1)),((x1-.006,z0),(x1,z1))): box('ram',(a[0],y-.046,a[1]),(b[0],y,b[1]),'frame',.0008)

def lamp(x,y):
    lathe('l_stopa',(x,y,0),[(.0001,0),(.145,0),(.15,.004),(.15,.016),(.146,.02),(.0001,.02)],'bronze',96)
    tube('l_stub',[(x,y,.01),(x,y,1.46)],.0085,'bronze',8)
    lathe('l_glava',(x,y,1.40),[(.0001,.115),(.05,.112),(.115,.090),(.158,.045),(.170,.0),(.167,.0),(.154,.043),(.112,.086),(.05,.106),(.0001,.109)],'bronze',96)
    lathe('l_kugla',(x,y,1.415),[(.0001,0),(.02,.003),(.035,.02),(.035,.035),(.02,.05),(.0001,.053)],'bulb',32)
    l=bpy.data.lights.new('l_p','POINT'); l.energy=9; l.color=WARM; l.shadow_soft_size=.04; o=bpy.data.objects.new('l_p',l); bpy.context.scene.collection.objects.link(o); o.location=(x,y,1.38)

def items():
    hchair((-.50,3.38,0),5)
    # nisa u ulazu
    y=4.36
    vase('v1',(.81,y,.42),[(.05,0),(.085,.04),(.105,.13),(.090,.23),(.050,.29),(.036,.32),(.046,.35)],'cer4',.04)
    bstack(.80,y-.02,.86,4,6,.23); lathe('ci',(.80,y-.02,.985),[(.0001,.003),(.03,0),(.05,.012),(.072,.04),(.069,.042),(.045,.016),(.0001,.010)],'cer3',48,.03,1)
    ring_vase((.82,y,1.33),'cer1',1.25)
    brow(.655,.86,y-.06,1.80,.25); vase('v2',(.945,y,1.80),[(.03,0),(.045,.03),(.05,.08),(.035,.13),(.016,.155),(.02,.17)],'cer2',.02)
    vase('v3',(.82,y,2.24),[(.06,0),(.09,.03),(.10,.09),(.075,.15),(.06,.17),(.066,.185)],'cer3',.03)
    # dnevni boravak
    sofa(-.95,9.42); blanket(-.95,9.42); rug(-.45,7.75,3.4,2.5); table(-.55,7.75); lounge((1.45,7.35,0),62)
    lamp(-2.72,9.65); picture(-1.95,.05,1.02,2.40,10.4)
    curtain('zavesa1',-3.05,5.25,6.55,.012,2.69,'sheer',seed=1); curtain('zavesa2',-3.05,7.30,9.95,.012,2.69,'sheer',seed=2)
    y=10.56
    vase('v4',(1.58,y,.44),[(.06,0),(.10,.05),(.125,.16),(.10,.27),(.055,.33),(.045,.36),(.055,.385)],'cer4',.04); 
    brow(1.34,1.60,y-.08,.92,.29); vase('v5',(1.74,y,.92),[(.04,0),(.06,.04),(.066,.10),(.045,.17),(.02,.20),(.026,.22)],'cer1',.02)
    ring_vase((1.58,y,1.42),'cer1',1.45); bstack(1.50,y-.02,1.90,3,4,.25); vase('v6',(1.75,y,1.90),[(.03,0),(.05,.03),(.052,.09),(.03,.15),(.014,.18),(.018,.20)],'cer2',.02)
    vase('v7',(1.56,y,2.32),[(.07,0),(.10,.03),(.11,.09),(.085,.15),(.07,.17),(.076,.185)],'cer3',.03)
    # na kamenoj klupi
    zt=bstack(2.75,10.20,.40,2,-7,.30); vase('v8',(3.08,10.22,.40),[(.06,0),(.12,.05),(.15,.15),(.12,.26),(.06,.32),(.045,.345),(.058,.375)],'cer4',.03); twigs((3.08,10.22,.70),5,.85,'twig','petal',.5,12)

def world():
    w=bpy.data.worlds.new('nebo'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background'] if 'Background' in t.nodes else t.nodes.new('ShaderNodeBackground')
    sk=t.nodes.new('ShaderNodeTexSky'); types=[e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items]; print('SKY',types)
    sk.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in types else types[-1]
    sk.sun_disc=False; sk.sun_elevation=math.radians(15); sk.sun_rotation=math.radians(210)
    t.links.new(sk.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.55
    s=bpy.data.lights.new('sunce','SUN'); s.energy=11.; s.angle=math.radians(.8); s.color=(1.,.80,.58); o=bpy.data.objects.new('sunce',s); bpy.context.scene.collection.objects.link(o); o.rotation_euler=SUN.to_track_quat('-Z','Y').to_euler()
    area('portal_u',(-2.05,.9,1.28),(1.8,2.5),1,(1,1,1),(0,-90,0),portal=True).data.size=2.5
    bpy.data.objects['portal_u'].data.size_y=1.8
    p=area('portal_d',(-3.25,7.6,1.3),(2.6,4.4),1,(1,1,1),(0,-90,0),portal=True)

def cam(name,loc,look,mm,shift=(0,0),dof=None,f=5.6):
    c=bpy.data.cameras.new(name); c.lens=mm; c.sensor_width=36; c.shift_x,c.shift_y=shift; o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o)
    o.location=loc; d=Vector(look)-Vector(loc); d.z=0; o.rotation_euler=(math.pi/2,0,math.atan2(-d.x,d.y)); c.clip_start=.05
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=f
    return o
def setup():
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'
    c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.max_bounces=12; c.diffuse_bounces=6; c.glossy_bounces=5; c.transmission_bounces=8; c.transparent_max_bounces=24; c.sample_clamp_indirect=6; c.blur_glossy=.6; c.caustics_reflective=False; c.caustics_refractive=False; c.use_light_tree=True
    v=s.view_settings; v.view_transform='AgX'; v.look='AgX - Medium High Contrast'; v.exposure=1.45

if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]
    if a[0]=='build':
        bpy.ops.wm.read_factory_settings(use_empty=True); setup(); mats(); shell(); items(); world()
        for o in bpy.data.objects:
            if o.type=='MESH': setattrs(o,R.random())
        cam('ulaz',(.12,-1.25,1.45),(.12,5,1),30,(0,-.045),dof=4.7,f=5.6)
        cam('dnevni',(.30,4.70,1.40),(.12,10,1),24,(0,-.065),dof=4.4,f=6.3)
        cam('d_sofa',(-.2,6.6,1.2),(-1.2,9.4,1),40,(0,-.10),dof=3.0,f=4)
        cam('d_ruka',(.9,7.6,1.1),(.3,9.4,1),45,(0,-.12),dof=2.0,f=5.6)
        cam('u_stolica',(.12,-1.25,1.45),(-.45,3.4,1),70,(0,-.20),dof=4.7,f=5.6)
        cam('d_tepih',(.30,4.70,1.40),(.0,8,1),55,(0,-.42),dof=3.2,f=6.3)
        cam('u_pod',(.12,-1.25,1.45),(-.3,3.4,1),60,(0,-.42),dof=4.5,f=5.6)
        cam('d_nisa',(1.6,7.6,1.35),(2.1,10.4,1),40,(0,-.05),dof=2.8,f=4)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'kuca.blend')); __import__('json').dump(KUTIJE,open(os.path.join(HERE,'pek','kutije.json'),'w')); print('GOTOVO',len(bpy.data.objects))
    else:
        _,cm,out,w,h,spp=a[:6]; s=bpy.context.scene; s.camera=bpy.data.objects[cm]; s.render.resolution_x,s.render.resolution_y=int(w),int(h); s.render.resolution_percentage=100; s.cycles.samples=int(spp)
        for kv in a[6:]:
            k,v=kv.split('=',1)
            if k=='exp': s.view_settings.exposure=float(v)
            if k=='exec': exec(v)
        s.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
