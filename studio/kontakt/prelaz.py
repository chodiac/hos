# medjukadrovi prelaza Proces -> Kontakt. Koristi studio/proces/sto.py, nista tamo ne menja.
# blender -b --factory-startup -P prelaz.py -- <1a|1b|2a|2b|3a|3b> <izlaz.png> w h spp
import sys,os,math
V=sys.argv[sys.argv.index('--')+1:]; HK=os.path.dirname(os.path.abspath(__file__)); PR=os.path.join(os.path.dirname(HK),'proces'); f=V[0]
sys.argv=['x','--','5' if f[0]=='1' else '2','s',V[1],*V[2:]]; sys.path.insert(0,PR)
import sto as T
from sto import *
bpy.ops.wm.read_factory_settings(use_empty=True); k.setup(); s=bpy.context.scene; s.view_settings.exposure=1.2; so.materijali(); M['grafit2']=plain('grafit2','#120D09',.5)
M['papir']=papir('crtez_s_2.png' if f in('2a','2b','3b') else None); M['papir0']=papir(None); M['stod']=wood('stod','#23160D','#3A2616','#4B3220','x',ring=.0022,rough=.46,figure=.5)
if f in('2a','2b'): k.box('list',(-16,-12,-.03),(20,18,0),'papir',.004,2)
else: T.sto() if f!='3a' else None
if f=='3a':
    x0,y0,x1,y1=PAP['s']
    for i in range(-2,3): veliko(k.box('sto',(-1.6,i*.36-.18,-.05),(1.6,i*.36+.1795,0),'stod',.0006),20,(1,2,-.035))
    k.box('list',(x0,y0,-.03),(x1,y1,0),'papir0',.004,2)
if f[0]=='1' or f in('3a','3b'):
    if f[0]=='1' : M['papir']=M['papir0']
svetlo()
t=s.world.node_tree; b=next(n for n in t.nodes if n.type=='BACKGROUND'); o=next(n for n in t.nodes if n.type=='OUTPUT_WORLD'); c=t.nodes.new('ShaderNodeBackground'); c.inputs[0].default_value=lin('#1E140D'); c.inputs[1].default_value=1.; lp=t.nodes.new('ShaderNodeLightPath'); mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); t.links.new(b.outputs[0],mx.inputs[1]); t.links.new(c.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
if f[0]!='1': [setattr(o.data,'energy',o.data.energy*.45) for o in bpy.data.objects if o.type=='LIGHT']   # vece je vec palo
def cam(cilj,d,mm,el,orto=0,sh=(0,0)):
    c=bpy.data.cameras.new('c'); c.sensor_width=36; c.lens=mm; c.clip_end=300; c.shift_x,c.shift_y=sh
    if orto: c.type='ORTHO'; c.ortho_scale=orto
    o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; e=math.radians(el); q=Vector(cilj); o.location=q+Vector((0,-math.cos(e),math.sin(e)))*d; o.rotation_euler=(q-o.location).to_track_quat('-Z','Y').to_euler() if el<89 else (0,0,0)
if f=='1a': T.soba(); cam((.75,1.9,.7),21.6,50,24)
if f=='1b':
    T.zidovi(); k.box('dzz',(6,-.2,0),(6.2,4.4,2.45),'papir0',.002); k.box('kapa',(6,-.2,2.45),(6.2,4.6,2.462),'kapa',.002)
    for i in range(5):
        for j in range(4): k.box('pod',(i*1.2+.004,j*1.2+.004,0),((i+1)*1.2-.004,min(4.4,(j+1)*1.2)-.004,.022),'braon',.002)
    k.lamp(5.35,3.2); bpy.data.objects['l_p'].data.energy=300; cam((.9,2,.9),20,46,5)
if f=='2a': cam((2.281,2.6,0),20,50,90,15.206)
if f=='2b': cam((2.281,7.08,0),20,50,90,15.206); olovka((6.2,9.22,.05),-32,24)
if f=='3a': cam((-.1,1.45,0),22.8,50,57); olovka((.0,4.4,.03),-38,24)
if f=='3b':
    cam((-.1,1.45,0),22.8,50,57); M['t']=emit('t',(1.,.78,.52,1),1.6); M['l']=emit('l',(.93,.80,.70,1),.9)
    for a,b,m,r in(((6.2,-.2),(7.4,-.2),'l',.014),((6.2,4.6),(7.4,4.6),'l',.014),((7.4,-.2),(7.4,4.6),'t',.030)): k.tube('l',[Vector((*a,.02)),Vector((*b,.02))],r,m,4)
for o in bpy.data.objects:
    if o.type=='MESH': k.setattrs(o,k.R.random())
s.render.resolution_x,s.render.resolution_y=int(V[2]),int(V[3]); s.render.resolution_percentage=100; s.cycles.samples=int(V[4]); s.render.filepath=os.path.join(HK,V[1]); bpy.ops.render.render(write_still=True); print('SLIKA',V[1])
