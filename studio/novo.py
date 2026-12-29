# blender -b pek/pek_v1.blend -P novo.py : u postojecu, vec ispecenu kucu ubacuje novu stolicu i nov pod; ostalo se ne dira
import bpy,sys,os,json,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.argv=['x','--','nista']
s=open(os.path.join(HERE,'pek.py'),encoding='utf8').read(); s=s[:s.index("if A[0]=='prep'")]; exec(compile(s,'pek','exec'),globals())
import kuca
for n in('stolica','pod'): bpy.data.objects.remove(bpy.data.objects.get(n) or bpy.data.objects[n+'.001'])
with bpy.data.libraries.load(os.path.join(HERE,'kuca.blend')) as (a,b): b.objects=[n for n in a.objects if n.startswith('stolica') or n=='pod']
L=[o for o in b.objects if o]; col=sc.collection
for o in L: col.objects.link(o)
pod=[o for o in L if o.name.startswith('pod')][0]; pod.name='pod_pravi'; st=[o for o in L if o is not pod]
bpy.ops.object.select_all(action='DESELECT')
for o in st: o.select_set(True)
bpy.context.view_layer.objects.active=st[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=o.data.name='stolica'; me=o.data
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='LM'); a=me.attributes.new('vid','BOOLEAN','FACE'); a.data.foreach_set('value',[True]*len(me.polygons))
info=json.load(open(os.path.join(P,'info.json'))); info.pop('pod',None); info['stolica']=[len(me.polygons)]*2+[0]; json.dump(info,open(os.path.join(P,'info.json'),'w'))
# ravne ploce za sajt: samo UV kamena; svetlo se uzima po polozaju u prostoru
kuca.M['kamen']=bpy.data.materials.new('prazno')
A1=kuca.ploce(0,zmax=4.4,ime='pod',ravno=True); A2=kuca.ploce(0,zmin=4.4,ime='pod2',ravno=True)
for q in(A1,A2): q.hide_render=True
# ravni za pecenje svetla (prosecna boja kamena)
import mats; g=mats.G('kamen_prosek'); m=g.done(g.bsdf(Base_Color=(.204,.118,.066,1),Roughness=.36))
for n,(x0,y0,x1,y1) in dict(podsv=(-2.1,-.2,2.1,4.4),pod2sv=(-3.4,4.4,3.6,10.6)).items():
    q=bpy.data.meshes.new(n); q.from_pydata([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[],[(0,1,2,3)]); uv=q.uv_layers.new(name='LM')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    q.materials.append(m); w=bpy.data.objects.new(n,q); col.objects.link(w); w.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P,'pek.blend')); 
# izvoz ide bez pomocnih ravni
popravi_izvoz=izvoz
def izvoz(out,info): popravi_izvoz({k:v for k,v in out.items() if k not in('podsv','pod2sv','pod_pravi')},info)
popravi('stolica')
