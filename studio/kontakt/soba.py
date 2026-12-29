# Skica sekcije Kontakt: spavaca soba, vece. Postojeci .blend fajlovi se ne diraju.
# blender -b --factory-startup -P soba.py -- <kadar> <izlaz.png> w h spp   (kadrovi: KADAR dole)
import bpy,bmesh,sys,os,math,random,json
from mathutils import Vector,Matrix,noise as mn
D=os.path.dirname(os.path.abspath(__file__)); ST=os.path.dirname(D); sys.path[:0]=[ST,os.path.join(ST,'materijali')]
import kuca as k, soba as so
from mats import *
from mats import S as S_
M=k.M; AMB=(1.,.66,.36); FONT=os.path.join(ST,'font','marcellus','Marcellus-Regular.ttf')
def cilibar(pr=.72,boja=(1.,.45,.09,1),st=(1.,.58,.20,1)):
    g=G('cilibar'); gl=g.n('ShaderNodeBsdfGlass'); g.put(gl.inputs[0],st); g.put(gl.inputs['Roughness'],.04); g.put(gl.inputs['IOR'],1.35)
    lw=g.n('ShaderNodeLayerWeight'); g.put(lw.inputs[0],.45); f=S_(g,lw.outputs['Facing']); tl=g.n('ShaderNodeEmission'); g.put(tl.inputs[0],g.mix((1.,.44,.07,1),(.85,.20,.015,1),f)); g.put(tl.inputs[1],(1-f)*.26+.08); m=g.n('ShaderNodeMixShader'); g.put(m.inputs[0],pr); g.link(gl.outputs[0],m.inputs[1]); g.link(tl.outputs[0],m.inputs[2])
    tr=g.n('ShaderNodeBsdfTransparent'); g.put(tr.inputs[0],(1.,.74,.42,1)); lp=g.n('ShaderNodeLightPath'); m2=g.n('ShaderNodeMixShader'); g.link(lp.outputs['Is Shadow Ray'],m2.inputs[0]); g.link(m.outputs[0],m2.inputs[1]); g.link(tr.outputs[0],m2.inputs[2]); return g.done(m2.outputs[0])
def materijali():
    so.materijali(); M['cilibar']=cilibar(); M['posteljina']=linen('posteljina','#A08D78','#CDBCA6',620.); M['carsav']=linen('carsav','#B7A690','#DDCFBD',800.); M['sijalica']=emit('sijalica',(1.,.56,.19,1),2.2)
    M['hrast_x']=wood('hrast_x','#1C110A','#3A2618','#5A3F2A','x',rough=.45); M['beton']=limewash('beton','#4A3E34','#62544A','#7A6B5F'); M['krema']=plain('krema','#D9C7B0',.7,bump=.0002,scale=300); M['tinta']=plain('tinta','#1A100A',.7); M['koza']=leather('koza','#5A3118',.5); M['mesing']=plain('mesing','#7A5630',.30,1.,bump=.00004,scale=500); M['lak']=plain('lak','#14100C',.28,coat=.4); M['grafit']=plain('grafit','#1A1512',.35); M['drvo']=plain('drvo','#B98A5A',.7,var=.2)
W0,YZ,YB,V=2.9,0.,-5.6,2.7
def ljuska(x0,x1,zidmat='malter',podmat='braon'):
    n=int((x1-x0)/1.2)+2; obs=[]
    for i in range(n):
        for j in range(6):
            a,b=x0+i*1.2,-(j+1)*1.2
            if a<x1: obs.append(k.box('pod',(a+.0012,b+.0012,-.02),(min(a+1.2,x1)-.0012,b+1.1988,0),podmat,.0006))
    k.box('podloga',(x0-.2,-7.4,-.1),(x1+.2,.2,-.021),'niche',0); k.box('zz',(x0-.2,0,0),(x1+.2,.2,V),zidmat,0); k.box('pl',(x0-.2,-7.4,V),(x1+.2,.2,V+.1),'ceil',0)
    k.box('dz',(x1,-7.4,0),(x1+.15,.2,V),zidmat,0); k.box('iza',(x0-.2,-7.5,0),(x1+.2,-7.3,V),zidmat,0)
def prozor(x0,y0=-3.6,y1=-.9):
    k.box('lz',(x0-.15,y1,0),(x0,.2,V),'malter',0); k.box('lz',(x0-.15,-7.4,0),(x0,y0,V),'malter',0); k.box('lz',(x0-.15,y0,2.6),(x0,y1,V),'malter',0)
    for y in(y0,(y0+y1)/2,y1-.04): k.box('pr',(x0-.12,y,0),(x0-.06,y+.04,2.6),'black',.002)
def uzglavlje(x0,x1,h=1.18,mat='pliš',s=.135):
    n=round((x1-x0)/s); s=(x1-x0)/n; k.join([k.box('uz',(x0+i*s+.0008,-.095,.0),(x0+(i+1)*s-.0008,-.02,h),mat,.034,6) for i in range(n)],'uz')
    k.box('polica',(x0-.02,-.135,h+.002),(x1+.02,0,h+.030),'mermer',.002)
def krevet(cx,w=1.76,l=2.08,jorgan='posteljina',jast='pliš',prebac='throw'):
    x0,x1=cx-w/2,cx+w/2; y1=-.10; y0=y1-l
    k.box('postolje',(x0+.12,y0+.16,.0),(x1-.12,y1,.12),'black',.004); k.box('ram',(x0-.03,y0-.03,.12),(x1+.03,y1,.30),'hrast_x',.012,3)
    k.box('dusek',(x0,y0,.30),(x1,y1,.545),'carsav',.05,6)
    def napravi():
        cl=[k.box('t1',(x0-.028,y0-.028,.10),(x1+.028,y1,.548),'niche',.05,5),k.box('t2',(cx-3,y0-2,-.05),(cx+3,.2,.004),'niche',0)]
        for o in cl: o.modifiers.new('col','COLLISION'); o.collision.thickness_outer=.012; o.collision.cloth_friction=30
        bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=130,y_segments=112,size=.5); ww,ll=w+.74,1.72
        for v in bm.verts: q=v.co.copy(); v.co=Vector((cx+q.x*ww,y0-.27+ll*(q.y+.5),.62+.05*mn.noise(Vector((q.x*3,q.y*3,2)))+.02*mn.noise(Vector((q.x*9,q.y*9,5)))))
        o=k.finish(bm,'jorgan',jorgan,smooth=0); k.cloth(o,70,0,-.045,stiff=7.,bend=.9,grav=1.,coll=True,mass=.45); me=o.data
        for q in [o]+cl: bpy.data.objects.remove(q)
        return me
    o=k.wrap(k.cached(('jorgan',round(w,2),l,4),napravi),'jorgan',jorgan)
    if abs(cx-o.data.vertices[0].co.x)>9: pass
    so_=o.modifiers.new('t','SOLIDIFY'); so_.thickness=.035; so_.offset=1; u=o.modifiers.new('s','SUBSURF'); u.levels=u.render_levels=1
    # presavijen gornji rub
    r=k.pad('rub',(w+.10,.40,.075),.036,.012,'carsav',3.3,wr=.006); r.matrix_world=Matrix.Translation((cx,y0-.27+1.72-.13,.605))
    for i,(x,y,z,rx,rz,sw,sh,m) in enumerate(((-.43,-.235,.80,68,2,.76,.56,'posteljina'),(.43,-.235,.80,68,-3,.76,.56,'posteljina'),(-.41,-.42,.70,48,-2,.68,.46,'carsav'),(.42,-.42,.70,48,3,.68,.46,'carsav'),(.03,-.58,.71,56,3,.54,.34,jast))):
        c=k.cushion('jas',(sw,sh,.17),m,5.,seed=i+2.,sub=26,shrink=-.09); k.place(c,(cx+x,y,z),(rx,0,rz))
    # prebacivac u dnu
    def napravi2():
        cl=[k.box('t1',(x0-.075,y0-.075,.10),(x1+.075,y1,.600),'niche',.06,5),k.box('t2',(cx-3,y0-2,-.05),(cx+3,.2,.004),'niche',0)]
        for q in cl: q.modifiers.new('col','COLLISION'); q.collision.thickness_outer=.008; q.collision.cloth_friction=60
        bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=130,y_segments=44,size=.5); m4=Matrix.Translation((cx+.10,y0+.42,.68))@Matrix.Rotation(math.radians(5),4,'Z')
        for v in bm.verts: q=v.co.copy(); v.co=m4@Vector((q.x*(w+.95),q.y*.62,.03*mn.noise(Vector((q.x*5,q.y*4,7)))))
        o=k.finish(bm,'prebac',prebac,smooth=0); k.cloth(o,60,0,-.03,stiff=8.,bend=.25,grav=1.,coll=True,mass=.35); me=o.data
        for q in [o]+cl: bpy.data.objects.remove(q)
        return me
    o=k.wrap(k.cached(('prebac',round(w,2),l,3),napravi2),'prebac',prebac); q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.008; q.offset=1; u=o.modifiers.new('s','SUBSURF'); u.levels=u.render_levels=1
def stocic(x,y=-.33,w=.50,d=.42,h=.46):
    k.box('st',(x-w/2,y-d/2,.10),(x+w/2,y+d/2,h-.032),'hrast_x',.004,3); k.box('st',(x-w/2+.03,y-d/2+.03,0),(x+w/2-.03,y+d/2,.10),'black',.002); k.box('stp',(x-w/2-.006,y-d/2-.006,h-.030),(x+w/2+.006,y+d/2+.004,h),'travertin',.004,3)
    k.box('fuga',(x-w/2-.0005,y-d/2-.0005,.262),(x+w/2+.0005,y-d/2+.004,.266),'black',0)
def viseca(x,y,z,p=16.,r=.085):
    q0=r/.085
    pr=[(.022*q0,.20),(.05*q0,.175),(r*.92,.115),(r,.055),(r*.86,.008),(r*.55,-.016),(.0001,-.022)]; o=k.lathe('staklo',(x,y,z),[(a.x,a.y) for a in k.spline([(q,w*q0,0) for q,w in pr],40)],'cilibar',96); s=o.modifiers.new('t','SOLIDIFY'); s.thickness=.0035
    k.lathe('grlo',(x,y,z+.185*q0),[(a*q0,b*q0) for a,b in((.0001,.075),(.010,.074),(.013,.055),(.026,.045),(.027,.0),(.0001,0))],'bronze',64); k.tube('sajla',[(x,y,z+.25*q0),(x,y,V)],.0022,'black',4); k.lathe('rozeta',(x,y,V-.022),[(.0001,0),(.045,0),(.048,.004),(.048,.022)],'bronze',64)
    k.lathe('sij',(x,y,z+.045*q0),[(a*q0,b*q0) for a,b in((.0001,0),(.013,.003),(.021,.018),(.021,.032),(.012,.058),(.010,.08),(.0001,.081))],'sijalica',40)
    if p: l=bpy.data.lights.new('lampa','POINT'); l.energy=p; l.color=AMB; l.shadow_soft_size=.035; o=bpy.data.objects.new('lampa',l); bpy.context.scene.collection.objects.link(o); o.location=(x,y,z+.06)
def tekst(t,vel,mat='tinta',ex=.0002,poravnaj='CENTER'):
    c=bpy.data.curves.new('tx','FONT'); c.body=t; c.size=vel; c.font=bpy.data.fonts.load(FONT,check_existing=True); c.align_x=poravnaj; c.align_y='CENTER'; c.extrude=ex; o=bpy.data.objects.new('tx',c); bpy.context.scene.collection.objects.link(o); c.materials.append(M[mat]); return o
def nebo(boja,jac):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); o=w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0],o.inputs[0]); b.inputs[0].default_value=(*boja,1); b.inputs[1].default_value=jac
def sunce(v,e,c):
    s=bpy.data.lights.new('sunce','SUN'); s.energy=e; s.angle=math.radians(1.1); s.color=c; o=bpy.data.objects.new('sunce',s); bpy.context.scene.collection.objects.link(o); o.rotation_euler=Vector(v).to_track_quat('-Z','Y').to_euler()
def ka(o,loc): o.rotation_euler=(Vector(loc)-o.location).to_track_quat('-Z','Y').to_euler(); return o
KAM=None
def kamera(loc,mm,sh=(0,0),na=None,tel=False,dof=None,f=4):
    c=bpy.data.cameras.new('c'); c.lens=mm; c.sensor_width=36; c.shift_x,c.shift_y=sh; c.clip_start=.02
    if tel: c.sensor_fit='VERTICAL'; c.sensor_height=36
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=f
    o=bpy.data.objects.new('c',c); s=bpy.context.scene; s.collection.objects.link(o); o.location=loc; o.rotation_euler=(math.pi/2,0,0) if na is None else (Vector(na)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.camera=o
# ---------- 1: jedna recenica
def recenica(faza,tel):
    ljuska(-3.0,3.3); prozor(-3.0); k.curtain('zavesa',-2.86,-3.75,-.75,.012,2.69,'sheer',seed=3)
    cx=1.95; uzglavlje(.60,3.3); k.panels('obl',.60,3.3,1.215,2.69,0,'x','walnut',.54); k.box('ivica',(.585,-.03,0),(.60,0,2.69),'bronze',.001)
    krevet(cx); stocic(.80); viseca(.80,-.36,1.13,{'mid':10,'kraj':17}[faza])
    k.rug(1.9,-1.75,3.0,2.2)
    zt=k.bstack(.90,-.36,.46,2,8,.20); k.vase('v',(.67,-.27,.46),[(.03,0),(.05,.02),(.058,.06),(.044,.10),(.022,.13),(.026,.145)],'cer2',.02)
    k.vase('v2',(2.92,-.07,1.21),[(.03,0),(.05,.03),(.055,.08),(.035,.13),(.02,.155),(.024,.17)],'cer4',.02)
    k.box('ks',(1.10,-.10,1.21),(1.38,-.076,1.60),'frame',.002); k.box('ks2',(1.115,-.104,1.225),(1.365,-.099,1.585),'paint',.0)
    if faza=='mid':
        nebo((.42,.36,.42),.55); sunce((1.,.62,-.34),3.4,(1.,.66,.45)); k.area('klizac',(1.95,-.06,2.675),(2.6,.03),9,k.WARM,(12,0,0),130)
    else: nebo((.30,.30,.36),.16); ka(k.area('ispuna',(-1.6,-4.6,2.3),(2.,1.4),14.,(1.,.78,.60)),(.6,-.5,.6))
    kamera(*(((.98,-5.0,1.34),33,(0,-.25),None,True) if tel else ((.05,-4.95,1.32),27,(0,.002))))
KADAR={}
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:]; kad=A[0]; bpy.ops.wm.read_factory_settings(use_empty=True); k.setup(); s=bpy.context.scene; s.view_settings.exposure=1.2; materijali()
    exec(open(os.path.join(D,'ideje.py'),encoding='utf8').read())
    KADAR[kad]()
    for o in bpy.data.objects:
        if o.type=='MESH': k.setattrs(o,k.R.random())
    ivice=len(A)>5 and A[5]=='ivice'
    if ivice:   # samo namestaj, za crtez linijom
        m=bpy.data.materials.new('iv'); t=(setattr(m,'use_nodes',True),m.node_tree)[1]; t.nodes.clear(); N=t.nodes.new; g=N('ShaderNodeNewGeometry'); a=N('ShaderNodeSeparateXYZ'); b=N('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Normal'],a.inputs[0]); t.links.new(g.outputs['Position'],b.inputs[0]); co=N('ShaderNodeCombineXYZ')
        for i,(src,q,o) in enumerate(((a.outputs[0],.4,.5),(a.outputs[2],.4,.5),(b.outputs[1],.18,1.))): x=N('ShaderNodeMath'); x.operation='MULTIPLY_ADD'; x.inputs[1].default_value=q; x.inputs[2].default_value=o; t.links.new(src,x.inputs[0]); t.links.new(x.outputs[0],co.inputs[i])
        e=N('ShaderNodeEmission'); u=N('ShaderNodeOutputMaterial'); t.links.new(co.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],u.inputs[0]); bpy.context.view_layer.material_override=m; s.world.node_tree.nodes['Background'].inputs[1].default_value=0
        for o in bpy.data.objects:
            if o.type=='LIGHT' or o.name.split('.')[0] in LJ: o.hide_render=True
        s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; s.cycles.use_denoising=False
    r=s.render; r.resolution_x,r.resolution_y,r.resolution_percentage=int(A[2]),int(A[3]),100; s.cycles.samples=int(A[4]); r.filepath=os.path.abspath(A[1]); bpy.ops.render.render(write_still=True); print('SLIKA',A[1])
