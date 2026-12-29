# blender -b --factory-startup -P privremeno.py -- <alter|boys|porodicni|stan|spavaca> <slika|ivice> out w h spp : PRIVREMENE slike za platno (nisu realizovani projekti)
import bpy,sys,math,os
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; koji,vrsta,out,w,h,spp=A; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(x): return tuple(((int(x[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5))+(1,)
def mat(c,r=.6,m=0.,e=0.):
    q=bpy.data.materials.new('m'); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(c); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=lin(c); b.inputs['Emission Strength'].default_value=e
    return q
def box(a,b,m,bev=.008,rot=0):
    c=[(x+y)/2 for x,y in zip(a,b)]; bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=(0,0,math.radians(rot))); o=bpy.context.object; o.scale=[abs(y-x) for x,y in zip(a,b)]; bpy.ops.object.transform_apply(location=False,rotation=False)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3
    o.data.materials.append(m); return o
def cyl(x,y,z0,z1,r,m): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=z1-z0,location=(x,y,(z0+z1)/2),vertices=48); o=bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.7); return o
def lampa(p,s,e,c,rot=(0,0,0)): l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=s; l.energy=e; l.color=c; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=p; o.rotation_euler=[math.radians(q) for q in rot]
def uzmi(pref,o0,na,rot=0,zam=None,raz=1.):
    """predmeti iz kuca.blend (pref), preneti sa tacke o0 na tacku na, okrenuti za rot"""
    from mathutils import Matrix
    with bpy.data.libraries.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','kuca.blend')) as (x,y): y.objects=[n for n in x.objects if n.split('.')[0] in pref or n in pref or '='+n in pref]
    T=Matrix.Translation(na)@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Scale(raz,4)@Matrix.Translation([-q for q in o0]); L=[]
    for o in y.objects:
        if not o: continue
        sc.collection.objects.link(o); L.append(o)
        for m in list(o.modifiers):
            if m.type=='PARTICLE_SYSTEM': o.modifiers.remove(m)
    bpy.context.view_layer.update()
    for o in L:
        o.matrix_world=T@o.matrix_world
        if zam:
            for sl in o.material_slots:
                if sl.material and sl.material.name.split('.')[0] in zam: z=zam[sl.material.name.split('.')[0]]; sl.link='OBJECT'; sl.material=z
    return L
def km(n):
    with bpy.data.libraries.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','kuca.blend')) as (x,y): y.materials=[n]
    return y.materials[0]
def staklo(c):
    q=mat(c,.08); b=q.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value=.85; b.inputs['Emission Color'].default_value=lin(c); b.inputs['Emission Strength'].default_value=.5; return q
def sunce(smer,j,c): l=bpy.data.lights.new('s','SUN'); l.energy=j; l.color=c; l.angle=.02; o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); o.rotation_euler=Vector(smer).to_track_quat('-Z','Y').to_euler()
def lopta(p,r,m,sz=1.): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=64,ring_count=32); o=bpy.context.object; o.scale.z=sz; o.data.shade_smooth(); o.data.materials.append(m); return o
W=sc.world=bpy.data.worlds.new('w'); W.use_nodes=True; bg=W.node_tree.nodes['Background'].inputs
if koji=='alter':
    zid,pod,pl,cr,og,led=mat('#2B343D',.75),mat('#B9B6B0',.28),mat('#171B20',.8),mat('#0D0E10',.35),mat('#C8D2DA',.03,1),mat('#F4F6FF',.5,0,9)
    box((-2.6,-1,-.1),(2.6,8,0),pod,0); box((-2.6,-1,3),(2.6,8,3.1),pl,0); box((-2.7,-1,0),(-2.6,8,3),zid,0); box((2.6,-1,0),(2.7,8,3),zid,0); box((-2.6,8,0),(2.6,8.1,3),zid,0)
    for i in range(4): # trapezni okviri na plafonu
        y=.9+i*1.9; P=[(-1.7,y),(1.7,y+.35),(1.25,y+1.45),(-1.25,y+1.1)]
        for a,b in zip(P,P[1:]+P[:1]):
            d=Vector((b[0]-a[0],b[1]-a[1],0)); o=box((-.5,-.03,2.93),(.5,.03,2.985),led,0); o.location=((a[0]+b[0])/2,(a[1]+b[1])/2,2.955); o.scale=(d.length+.05,1,1); o.rotation_euler=(0,0,math.atan2(d.y,d.x))
        lampa((0,y+.7,2.9),(2.2,.8),38,(.86,.92,1.))
    for i in range(4):
        y=1.55+i*1.6
        box((2.56,y-.42,.75),(2.59,y+.42,2.55),og,.004); box((2.2,y-.5,.70),(2.6,y+.5,.75),cr); box((2.592,y-.45,.75),(2.6,y+.45,2.58),led,0)
        x=1.35; cyl(x,y,0,.03,.29,cr); cyl(x,y,.03,.45,.045,og); box((x-.28,y-.28,.45),(x+.28,y+.28,.60),cr,.05); q=box((x-.42,y-.27,.58),(x-.28,y+.27,1.15),cr,.05); q.rotation_euler=(0,-.16,0); box((x-.46,y-.12,1.17),(x-.36,y+.12,1.34),cr,.04)
        for s in(-1,1): box((x-.25,y+s*.32-.035,.74),(x+.25,y+s*.32+.035,.79),cr,.02)
    box((-2.6,3,0),(-2.1,6.4,.46),cr,.03); box((-2.6,3,.46),(-2.42,6.4,.95),cr,.04); cam=((-1.15,-.8,1.5),(.35,6,1.42),25); bg[0].default_value=(.3,.4,.5,1); bg[1].default_value=.05; ex=.2
elif koji=='boys':
    zid,pod,pl,drvo,pla,siva,led,bel=mat('#A9BFCC',.85),mat('#B79C7C',.45),mat('#E4E3DE',.9),mat('#C9AE8C',.5),mat('#7E9DB2',.8),mat('#8C9296',.9),mat('#FFE2B8',.5,0,7),mat('#E9E6DF',.8)
    box((-2,-1,-.1),(2,4,0),pod,0); box((-2,-1,2.7),(2,4,2.8),pl,0); box((-2.1,-1,0),(-2,4,2.7),zid,0); box((2,-1,0),(2.1,4,2.7),zid,0); box((-2,4,0),(2,4.1,2.7),zid,0)
    n=27 # rebrasti panel u luku, sa skrivenim svetlom
    for i in range(n):
        x=-.95+1.9*(i+.5)/n; z=1.35+math.sqrt(max(0,.95**2-x*x)); box((x-.027+.35,3.93,0),(x+.027+.35,3.99,z),drvo,.012)
    for i in range(40):
        a=math.pi*i/39; o=box((-.045,-.012,-.012),(.045,.012,.012),led,0); o.location=(.35+.985*math.cos(a),3.975,1.35+.985*math.sin(a)); o.rotation_euler=(0,-(a+math.pi/2),0)
    for z in(.32,1.52): # krevet na sprat, levo
        box((-2,1.5,z-.12),(-1.0,3.7,z),drvo); box((-1.96,1.55,z),(-1.05,3.65,z+.17),bel,.06); box((-1.97,1.54,z+.10),(-1.03,2.85,z+.22),pla,.05); box((-1.9,3.1,z+.17),(-1.15,3.55,z+.30),siva,.06)
    for x,y in((-1.03,1.5),(-1.03,3.66)): box((x-.03,y,0),(x+.03,y+.06,2.05),drvo)
    box((-1.05,2.1,1.62),(-1.0,3.7,1.85),drvo)
    for i in range(5): box((-1.0,1.53,.35+i*.27),(-.72,1.57,.39+i*.27),drvo,.01)
    box((-.76,1.52,0),(-.71,1.58,2.05),drvo)
    box((1.4,1.3,.72),(2,3.7,.76),drvo); box((1.45,2.45,0),(1.98,2.5,.72),bel)
    for z in(1.35,1.75): box((1.72,1.3,z),(2,3.7,z+.03),drvo)
    for i in range(9): box((1.76,1.45+i*.07,1.38),(1.96,1.50+i*.07,1.60+.03*(i%3)),(pla,bel,siva,drvo)[i%4],.003)
    for y in(1.85,3.1): cyl(1.05,y,.0,.02,.2,bel); cyl(1.05,y,.02,.44,.025,siva); cyl(1.05,y,.44,.49,.2,pla)
    box((-.75,.6,0),(1.1,2.9,.015),siva,.005); cam=((.1,-.85,1.4),(.08,4,1.3),25); bg[0].default_value=(.7,.82,.95,1); bg[1].default_value=.35; ex=.1; lampa((0,-.9,1.9),(3,1.4),70,(.86,.93,1.),(75,0,0)); lampa((.35,3.7,1.4),(1.4,1.4),10,(1,.8,.55),(-90,0,0)); lampa((0,1.5,2.65),(2,2),22,(1,.95,.88))
elif koji=='porodicni':
    zid,pod,pl,krem,crna,drvo,sator,bel,tk,led=mat('#CFC4B4',.85),mat('#A98F70',.4),mat('#E6E0D6',.9),mat('#DDD2C1',.6),mat('#191715',.45),mat('#8A6A4A',.5),mat('#E9E1D4',.95),mat('#EFE9DF',.8),mat('#D9CDBB',.95),mat('#FFE0B4',.5,0,6)
    box((-3.2,-1.5,-.1),(3.6,8,0),pod,0); box((-3.2,-1.5,2.7),(3.6,8,2.8),pl,0); box((3.6,-1.5,0),(3.7,8,2.7),zid,0); box((-3.2,7.6,0),(3.6,7.7,2.7),zid,0)
    box((-3.3,-1.5,0),(-3.2,.2,2.7),zid,0); box((-3.3,4.6,0),(-3.2,8,2.7),zid,0); box((-3.3,.2,2.5),(-3.2,4.6,2.7),zid,0)
    for y in(.2,1.66,3.12,4.56): box((-3.27,y,0),(-3.2,y+.05,2.5),crna,.004)
    for i in range(46): x=.0+i*.0; box((-3.13+.03*math.sin(i*1.9),-.1+i*.026,.02),(-3.09+.03*math.sin(i*1.9),-.1+i*.026+.02,2.68),sator,.008)
    # kuhinja: visoki elementi, nisa sa svetlom, ostrvo
    for i in range(4): box((.55+i*.62,7.0,.08),(1.16+i*.62,7.6,2.45),krem,.004)
    for i in range(4): box((-2.0+i*.63,7.0,.08),(-1.38+i*.63,7.6,.88),krem,.004); box((-2.0+i*.63,7.25,1.5),(-1.38+i*.63,7.6,2.45),drvo,.004)
    box((-2.02,6.97,.88),(.54,7.6,.92),crna,.004); box((-2.0,7.55,.92),(.54,7.6,1.5),bel,0); box((-2.0,7.4,1.485),(.52,7.42,1.497),led,0)
    box((-1.7,5.2,0),(.5,6.0,.88),krem,.006); box((-1.75,5.12,.88),(.55,6.05,.92),crna,.006)
    for x in(-1.2,-.6,.0): cyl(x,4.85,0,.02,.19,crna); cyl(x,4.85,.02,.62,.02,crna); cyl(x,4.85,.62,.68,.18,tk)
    for x in(-1.1,-.1): cyl(x,5.6,1.75,2.7,.006,crna); cyl(x,5.6,1.62,1.78,.09,crna); cyl(x,5.6,1.612,1.62,.075,led)
    # trpezarija desno
    box((1.35,3.7,.71),(2.35,5.7,.75),drvo,.01); 
    for y in(4.1,5.3): box((1.6,y-.04,0),(2.1,y+.04,.71),crna,.01)
    for y in(4.05,4.7,5.35):
        for x,d in((1.12,1),(2.58,-1)): box((x-.23,y-.23,.40),(x+.23,y+.23,.47),tk,.03); box((x-d*.23-.025,y-.23,.47),(x-d*.23+.025,y+.23,.84),tk,.025); [cyl(x+a,y+b,0,.40,.013,crna) for a in(-.19,.19) for b in(-.19,.19)]
    cyl(1.85,4.7,1.7,2.7,.006,crna); lopta((1.85,4.7,1.62),.2,mat('#FFF1DC',.5,0,1.6),.55)
    # dnevni deo
    box((-2.6,1.0,0),(1.0,3.9,.02),tk,.01); uzmi(('sofa_baza','sofa_naslon','sofa_naslon_pasp','sofa_postolje','sofa_sediste','sofa_sediste_pasp','sofa_traka','jastuk','prekrivac'),(-.95,9.42,0),(-2.35,2.4,0),90,{'cognac':mat('#D8CCBA',.95),'pil3':mat('#5B4A3C',.95)}); uzmi(('sto_bubanj','sto_kapa','sto_staklo','v','knjiga.013','knjiga.014','cinija','grana','grana.001','grana.002','lisce'),(-.55,7.75,0),(-.75,2.35,.02))
    cam=((1.15,-1.1,1.42),(-.75,5.2,1.18),24); bg[0].default_value=(1.,.93,.84,1); bg[1].default_value=1.5; ex=-.55; sunce((.75,.42,-.50),7,(1,.86,.68)); lampa((-3.6,2.4,1.5),(4,2.4),200,(1,.90,.78),(0,-90,0)); lampa((.5,-1.3,2.2),(4,1),30,(1,.93,.85),(70,0,0)); lampa((-.7,7.2,1.47),(2.4,.1),6,(1,.8,.55)); lampa((1,5.5,2.66),(4,3),40,(1,.92,.82))
elif koji=='stan':
    zid,pl,crna,led=mat('#8F7B66',.9),mat('#A3917D',.9),mat('#15110E',.5),mat('#FFD9A6',.5,0,9); orah,kam=km('walnut'),km('stone'); pod=mat('#4A3524',.32)
    box((-3,-1.5,-.1),(3,5,0),pod,0); box((-3,-1.5,2.7),(3,5,2.8),pl,0); box((-3.1,-1.5,0),(-3,1.1,2.7),zid,0); box((-3.1,3.0,0),(-3,5,2.7),zid,0); box((-3.1,1.1,2.4),(-3,3.0,2.7),zid,0)
    for y in(1.1,1.72,2.36,2.96): box((-3.08,y,0),(-3.02,y+.04,2.4),crna,.002)
    for i in range(3):
        for z in(0,1.35): box((-3+i*1.2,5,z),(-3+(i+1)*1.2-.004,5.1,z+1.346),kam,.002)
    for i in range(4): box((1.32+i*.45,4.98,0),(1.32+(i+1)*.45-.004,5.1,2.7),orah,.002)
    for i in range(12): box((3,-1.5+i*.55,0),(3.1,-1.5+(i+1)*.55-.004,2.7),orah,.002)
    box((.6,5.3,0),(1.32,5.34,2.7),mat('#2A2019',.8),0); box((.58,4.98,0),(.62,5.34,2.7),crna,.002); box((1.30,4.98,0),(1.34,5.34,2.7),crna,.002)
    for z in(.42,.92,1.42,1.90,2.32): box((.62,4.99,z),(1.30,5.32,z+.02),crna,.002)
    for z in(.90,1.40,1.88,2.30,2.66): box((.64,5.27,z-.012),(1.28,5.28,z),led,0); lampa((.96,5.2,z-.03),(.6,.1),2.4,(1,.72,.42))
    uzmi(('nd_nista','v4','v5','v7','v6','prsten.001','knjiga.016','knjiga.017','knjiga.018','knjiga.019','knjiga.020','knjiga.021','knjiga.022','knjiga.023','knjiga.024','knjiga.025','knjiga.026','knjiga.027'),(1.58,10.4,0),(.94,4.99,0))
    uzmi(('slika','ram'),(-.95,10.4,0),(-1.2,5.0,.0)); box((-2.5,4.55,.28),(.3,4.98,.42),orah,.004); uzmi(('v8','grana.003','grana.004','grana.005','lisce.001','knjiga.028','knjiga.029'),(2.9,10.2,.4),(-2.0,4.77,.42))
    box((-2.4,1.4,0),(1.5,4.0,.018),mat('#B5A48E',1.),.008); uzmi(('f_lat','f_noga','f_pletivo','f_pop','f_ram','f_sediste','f_sediste_pasp','f_zadnja'),(1.52,7.35,0),(.55,2.55,.018),-28); cyl(-.75,2.7,.018,.40,.30,kam); cyl(-.75,2.7,.40,.43,.33,kam); uzmi(('cinija',),(-.4,7.65,.44),(-.72,2.66,.43))
    cam=((-.9,-1.0,1.4),(-.28,5,1.32),25); bg[0].default_value=(1,.85,.68,1); bg[1].default_value=.12; ex=.35; sunce((.72,.46,-.36),9,(1,.80,.58)); lampa((-2.95,2.05,1.3),(1.8,2.2),45,(.95,.93,.95),(0,-90,0)); lampa((-1.2,3.6,2.65),(1.6,.3),14,(1,.80,.58),(18,0,0)); lampa((0,-1.2,2.4),(4,1),16,(1,.93,.86),(70,0,0))
elif koji=='spavaca':
    zid,pod,pl,pan,hrast,mermer,lan,tam,crna=mat('#7C6B5B',.9),mat('#6E5439',.42),mat('#9A8A78',.9),mat('#A38F79',.95),mat('#A07F58',.5),mat('#D9D3CA',.18),mat('#D8CCBC',.95),mat('#5A4535',.95),mat('#1A1512',.4)
    box((-2.6,-1.5,-.1),(2.6,4.2,0),pod,0); box((-2.6,-1.5,2.7),(2.6,4.2,2.8),pl,0); box((-2.7,-1.5,0),(-2.6,4.2,2.7),zid,0); box((2.6,-1.5,0),(2.7,4.2,2.7),zid,0); box((-2.6,4.2,0),(2.6,4.3,2.7),zid,0)
    for i in range(14): box((-2.1+i*.3,4.08,.02),(-2.1+(i+1)*.3-.006,4.2,1.72),pan,.045)
    box((-2.6,4.06,1.72),(2.6,4.2,1.755),mermer,.004); box((-2.6,4.185,1.755),(2.6,4.2,1.765),mat('#FFCE94',.5,0,7),0)
    for i in range(8): box((2.56,-1.5+i*.7,0),(2.6,-1.5+(i+1)*.7-.005,2.7),hrast,.003)
    box((-1.02,1.85,.06),(1.02,4.06,.28),hrast,.02); box((-.96,1.9,.28),(.96,4.02,.50),lan,.07); box((-1.0,1.86,.36),(1.0,3.15,.565),lan,.09); box((-1.03,1.95,.42),(1.03,2.55,.60),tam,.06)
    for x in(-.48,.48): q=box((x-.36,3.62,.52),(x+.36,3.80,.98),lan,.085); q.rotation_euler=(-.30,0,0)
    uzmi(('=jastuk',),(-1.92,9.4,.42),(-.30,3.44,.53),-8); uzmi(('=jastuk.002',),(-.33,9.4,.39),(.34,3.42,.53),6)
    for s in(-1,1): box((s*1.5-.27,3.62,.14),(s*1.5+.27,4.06,.42),hrast,.008); box((s*1.5-.29,3.60,.42),(s*1.5+.29,4.07,.445),mermer,.004)
    amb=staklo('#E39A2A')
    for x,z in((-1.5,1.28),(1.5,1.28)): cyl(x,3.8,z+.12,2.7,.005,crna); lopta((x,3.8,z),.125,amb,1.15); lopta((x,3.8,z),.035,mat('#FFD08A',.5,0,40)); cyl(x,3.8,z+.13,z+.19,.028,crna); l=bpy.data.lights.new('p','POINT'); l.energy=16; l.color=(1,.60,.25); l.shadow_soft_size=.14; o=bpy.data.objects.new('p',l); sc.collection.objects.link(o); o.location=(x,3.8,z-.18)
    uzmi(('v5',),(1.74,10.56,.92),(1.38,3.78,.445)); uzmi(('knjiga.028','knjiga.029'),(2.75,10.2,.4),(-1.55,3.83,.445)); box((-1.7,1.2,0),(1.7,3.2,.02),mat('#B8A88F',1.),.01)
    for i in range(40): box((-2.52+.03*math.sin(i*1.9),-.6+i*.05,.02),(-2.48+.03*math.sin(i*1.9),-.6+i*.05+.04,2.68),mat('#C9BBA7',.95) if i==0 else bpy.data.materials[-1],.012)
    cam=((-.55,-1.15,1.38),(.10,4.2,1.12),25); bg[0].default_value=(.75,.72,.8,1); bg[1].default_value=.16; ex=.75; lampa((0,4.0,1.85),(4.6,.1),16,(1,.80,.58),(160,0,0)); lampa((-2.4,.6,1.6),(2.2,2),90,(.86,.88,1.),(0,-90,0)); lampa((.2,1.8,2.66),(2.4,1.6),10,(1,.88,.74))
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=cam[0]; c.lens=cam[2]; c.clip_start=.03; d=Vector(cam[1])-Vector(cam[0]); o.rotation_euler=(math.pi/2,0,math.atan2(-d.x,d.y)); sc.camera=o
r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=int(w),int(h); sc.cycles.samples=int(spp); q=r.image_settings
if vrsta=='slika': sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=ex; q.file_format='PNG'
else: # normala + slucajna boja predmeta -> ivice
    m=bpy.data.materials.new('n'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); g=t.nodes.new('ShaderNodeNewGeometry'); a=t.nodes.new('ShaderNodeObjectInfo'); v=t.nodes.new('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=(.35,)*3; z=t.nodes.new('ShaderNodeVectorMath'); z.operation='SCALE'; z.inputs[0].default_value=(1,.7,.4); e=t.nodes.new('ShaderNodeEmission'); u=t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(g.outputs['Normal'],v.inputs[0]); t.links.new(a.outputs['Random'],z.inputs['Scale']); t.links.new(z.outputs[0],v.inputs[2]); t.links.new(v.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],u.inputs[0])
    for x in bpy.data.objects:
        if x.type in('MESH','CURVE'):
            for sl in x.material_slots: sl.link='DATA'
            x.data.materials.clear(); x.data.materials.append(m); [setattr(k,'width',.0005) for k in x.modifiers if k.type=='BEVEL']
    sc.cycles.use_denoising=False; sc.view_settings.view_transform='Raw'; q.file_format='PNG'; q.color_depth='16'
r.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True); print('SLIKA',out)
