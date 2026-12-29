# Skica sekcije Proces: papir na radnom stolu. Soba je u pravoj velicini, sto i papir su 20x veci, da materijali ostanu isti kao na sajtu.
# blender -b --factory-startup -P sto.py -- <korak 1-5> <s|t> <izlaz.png> w h spp
import bpy,bmesh,sys,os,math,random
from mathutils import Vector,Matrix
D=os.path.dirname(os.path.abspath(__file__)); S=os.path.dirname(D); sys.path[:0]=[D,S,os.path.join(S,'materijali')]
import kuca as k, soba as so
from mats import *
from crtez import PAP,FOT
A=sys.argv[sys.argv.index('--')+1:]; N=int(A[0]); R=A[1]; M=k.M
def papir(im):
    g=G('papir'+str(im)); x,y,z=g.xyz(g.P()); v=g.noise(g.P(),1.1,6.,.6)*.5+g.noise(g.vec(x*9,y*2.2,z),3.,5.,.7)*.5; c=g.ramp(v,[(.3,'#2A1C12'),(.7,'#38271A')])
    if im:
        t=g.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(D,im)); t.extension='CLIP'; x0,y0,x1,y1=PAP[R]; g.link(g.vec((x-x0)/(x1-x0),(y-y0)/(y1-y0),0.),t.inputs[0]); m=S_(g,t.outputs['Alpha']); c=g.mix(c,'#EADBCF',m)
    return g.done(g.bsdf(Base_Color=c,Roughness=.86,Specular_IOR_Level=.25,Normal=g.bump(v,.010,.35)))
from mats import S as S_
def veliko(o,s,loc=(0,0,0),rz=0): o.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Scale(s,4); return o
def sto():
    x0,y0,x1,y1=PAP[R]; M['papir']=papir(f'crtez_{R}_{1 if N==1 else 2}.png'); M['papir0']=papir(None)
    M['stod']=wood('stod','#23160D','#3A2616','#4B3220','x',ring=.0022,rough=.46,figure=.5)
    for i in range(-2,3): veliko(k.box('sto',(-1.6,i*.36-.18,-.05),(1.6,i*.36+.1795,0),'stod',.0006),20,(1,2,-.035))
    k.box('list',(x0,y0,-.03),(x1,y1,0),'papir',.004,2)
def olovka(loc,rz,ry=0):
    M['grafit']=plain('grafit','#1A1512',.35); M['lak']=plain('lak','#14100C',.28,coat=.4); M['drvo']=plain('drvo','#B98A5A',.7,var=.2)
    q=[k.lathe('ol',(0,0,0),[(.0001,0),(.0012,.004),(.0001,.0041)],'grafit',24),k.lathe('ol',(0,0,0),[(.0010,.0035),(.0036,.018),(.0001,.0181)],'drvo',6),k.lathe('ol',(0,0,0),[(.0037,.0178),(.0038,.150),(.0036,.1502),(.0001,.1503)],'lak',6),k.lathe('ol',(0,0,0),[(.0001,.1500),(.0039,.1501),(.0039,.158),(.0001,.1585)],'bronza',32)]
    for o in q: o.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(math.radians(90-ry),4,'Y')@Matrix.Scale(20,4)
def lenjir(loc,rz):
    o=k.box('len',(0,0,0),(.32,.030,.0022),'bronze',.0004); L=[o]+[k.box('len',(.01+i*.005,.030-(.009 if i%10==0 else .006 if i%5==0 else .0038),.0022),(.0103+i*.005,.030,.00228),'grafit2',0) for i in range(61)]; o=k.join(L,'len'); veliko(o,20,loc,rz)
def uzorak(mat,w,h,t,loc,rz):
    if mat=='pliš':
        import mathutils; o=k.pad('uzt',(w/6,h/6,t/6),.02,.004,mat,2)
        o.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Scale(6,4); return
    o=k.box('uz',(-w/12,-t/6,-h/12),(w/12,0,h/12),mat,.0014,2); o.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(math.radians(-90),4,'X')@Matrix.Scale(6,4)
def zidovi():
    t,h=.2,2.45; kapa='kapa'; M['kapa']=plain('kapa','#CDB8A4',.8); L=[((-t,4.4),(6+t,4.4+t)),((-t,3.25),(0,4.4)),((-t,-t),(0,.95))]
    for (a,b),(c,d) in L: k.box('zid',(a,b,0),(c,d,h),'papir0',.002); k.box('kapa',(a,b,h),(c,d,h+.012),kapa,.002)
    k.box('zid',(-t,.95,0),(0,3.25,.28),'papir0',.002); k.box('zid',(-t,.95,2.2),(0,3.25,h),'papir0',.002); k.box('kapa',(-t,.95,h),(0,3.25,h+.012),kapa,.002)
    for y in(.95,2.08,3.21): k.box('ram',(-.13,y,.28),(-.07,y+.04,2.2),'bronze',.002)
def soba():
    pun=N==5; zidovi()
    # zid od izabranog oraha; u 4. koraku jos putuje
    k.panels('obl',.0,6. if pun else 3.42,.0,2.42,4.4,'x','walnut',.57)
    # pod
    for i in range(5):
        for j in range(4):
            if pun or i+j*.9<3.4: k.box('pod',(i*1.2+.004,max(0,j*1.2)+.004,.0),(min(6,(i+1)*1.2)-.004,min(4.4,(j+1)*1.2)-.004,.022),'braon',.002)
    k.box('klupa',(0,3.84,.2),(2,4.37,.44),'travertin',.004)
    k.box('klupa',(2.002,3.84,.2),(4,4.37,.44),'travertin',.004)
    if not pun: return
    k.box('klupa',(4.002,3.84,.2),(6,4.37,.44),'travertin',.004); k.box('kd',(0,4.1,.02),(6,4.37,.2),'niche',0)
    k.area('kla',(3,4.02,.19),(5.8,.03),7,k.WARM); k.area('klizac',(3,4.25,2.42),(5.8,.04),13,k.WARM,(14,0,0),130)
    k.rug(3,1.65,4.5,2.2)
    for x,y,a in FOT: so.fotelja(x,y,a,'pliš')
    k.box('st',(2.83,1.38,.02),(3.17,1.72,.46),'travertin',.004,3); k.vase('vz',(3,1.55,.46),[(.03,0),(.065,.03),(.085,.08),(.074,.135),(.035,.17),(.023,.19),(.028,.206)],'cer2',.03); k.twigs((3,1.55,.62),4,.46,'twig','petal',.42,5)
    zt=k.bstack(.9,4.1,.44,3,-8,.30); k.vase('vk',(1.5,4.1,.44),[(.05,0),(.10,.05),(.12,.13),(.10,.22),(.05,.27),(.04,.29),(.05,.315)],'cer4',.03)
    k.lamp(5.35,3.2); [setattr(o,'location',o.location+Vector((0,0,.024))) for o in bpy.data.objects if o.name.startswith('l_')]; bpy.data.objects['l_p'].data.energy=230
def svetlo():
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(.36,.26,.19,1); b.inputs[1].default_value=.34 if N<5 else .22
    s=bpy.data.lights.new('sunce','SUN'); s.energy=4.3 if N<5 else 1.6; s.angle=math.radians(1.2); s.color=(1.,.80,.58) if N<5 else (1.,.66,.40); o=bpy.data.objects.new('sunce',s); bpy.context.scene.collection.objects.link(o); o.rotation_euler=Vector((.88,.44,-.60) if R=='s' else (.80,.50,-.66)).to_track_quat('-Z','Y').to_euler()
    if N==5: k.area('unutra',(3,-1.5,6),(4,2),150,(1.,.74,.50)).rotation_euler=(Vector((3,2.4,0))-Vector((3,-1.5,6))).to_track_quat('-Z','Y').to_euler()
    # prozor radne sobe: tamni okvir baca senke preko stola
    M['crno']=plain('crno','#000000',1.)
    for a,b in((-90,-31.),(-22.2,-21.8),(-9.4,-9.0),(-1.6,40)): q=k.box('okvir',(-.05,a,-30),(.05,b,60),'crno',0); q.location=(-34,8,0); q.visible_camera=False
    k.area('ispuna',(-9,-9,15),(9,9),620 if N<5 else 380,(1.,.86,.72)).rotation_euler=(Vector((2,2,0))-Vector((-9,-9,15))).to_track_quat('-Z','Y').to_euler()
def kamera():
    c=bpy.data.cameras.new('c'); c.sensor_width=36; c.sensor_fit='HORIZONTAL'; o=bpy.data.objects.new('c',c); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o
    (cx,cy),d,mm,el={'s':{4:((.35,1.75),22.6,50,50),5:((.45,1.85),21.8,50,46)}.get(N,((-.1,1.45),22.8,50,57)),'t':{4:((3.05,-.9),20.,85,54),5:((3.05,-.9),20.,85,50)}.get(N,((3.05,-.6),20.5,85,62))}[R]; c.lens=mm; e=math.radians(el); T=Vector((cx,cy,0)); o.location=T+Vector((0,-math.cos(e),math.sin(e)))*d; o.rotation_euler=(T-o.location).to_track_quat('-Z','Y').to_euler(); c.clip_end=300
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); k.setup(); s=bpy.context.scene; s.view_settings.exposure=1.2; so.materijali(); M['grafit2']=plain('grafit2','#120D09',.5); sto(); svetlo(); kamera()
    if N==1: olovka((6.02,-.02,.03) if R=='s' else (6.02,-.02,.03),-38,24)
    else: olovka((-5.4,6.75,.08) if R=='s' else (1.0,-2.1,.08),4 if R=='s' else -7)
    if N==3: uzorak('walnut',1.5,2.2,.13,(1.75,2.95,.0),12); uzorak('travertin',2.0,1.5,.16,(3.15,2.55,.0),-8); uzorak('pliš',1.2,1.2,.16,(4.45,3.0,.12),18)
    if N>3: soba()
    for o in bpy.data.objects:
        if o.type=='MESH': k.setattrs(o,k.R.random())
    s.render.resolution_x,s.render.resolution_y=int(A[3]),int(A[4]); s.render.resolution_percentage=100; s.cycles.samples=int(A[5]); s.render.filepath=os.path.abspath(A[2]); bpy.ops.render.render(write_still=True); print('SLIKA',A[2])
