# probni film prelaza "Kamera se spusti": soba sa dve fotelje ostaje useljena i postaje Kontakt (Davidova odluka 28. 12. 2026.).
# Umesto broja kadra moze i stanje: K dolazak, V vece, D dan, R renoviranje, G gradnja, i crtez namestaja; TV, TD... telefon.
# Koristi studio/proces/sto.py, nista tamo ne menja. Preskace gotove kadrove (moze da se prekine i nastavi).
# blender -b --factory-startup -P film.py -- <folder> w h spp <ukupno> [kadar,kadar...]
import sys,os,math
V=sys.argv[sys.argv.index('--')+1:]; HK=os.path.dirname(os.path.abspath(__file__)); PR=os.path.join(os.path.dirname(HK),'proces')
sys.argv=['x','--','5','s','x',*V[1:4]]; sys.path.insert(0,PR)
import sto as T
from sto import *
bpy.ops.wm.read_factory_settings(use_empty=True); k.setup(); s=bpy.context.scene; s.view_settings.exposure=1.2; so.materijali(); M['grafit2']=plain('grafit2','#120D09',.5); M['kapa']=plain('kapa','#CDB8A4',.8); M['beton']=limewash('beton','#4A3E34','#62544A','#7A6B5F')
T.zidovi=lambda:None; T.sto(); olovka((-5.4,6.75,.08),4); STO=[o for o in bpy.data.objects]; pre=set(bpy.data.objects); T.soba(); N0=[o for o in bpy.data.objects if o not in pre]
for o in [o for o in N0 if o.name.split('.')[0]=='pod']: N0.remove(o); bpy.data.objects.remove(o)
bpy.context.view_layer.update(); OB=[o for o in N0 if o.type=='MESH' and (lambda c:abs(c.x)<.12 and abs(c.y)<.12)(sum((o.matrix_world@Vector(q) for q in o.bound_box),Vector())/8)]; print('obrubi',[o.name for o in OB])
for o,(x,y,a) in zip(sorted(OB,key=lambda o:o.name),FOT): o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Translation((0,-.07,.36))   # obrub jastuka ostane u uglu ako se ne pomeri
bpy.context.view_layer.update(); pre=set(bpy.data.objects); svetlo()
QL=[o for o in N0 if o.type=='LIGHT']; E0={o:o.data.energy for o in QL}; TON=[]
for o in N0:
    if o.type=='LIGHT': continue
    n=o.name.split('.')[0]; c=sum((o.matrix_world@Vector(q) for q in o.bound_box),Vector())/8; f=[i for i,(x,y,_) in enumerate(FOT) if math.hypot(c.x-x,c.y-y)<.62]
    d,a=(2.6,.16) if n.startswith('obl') else (2.2,.10) if n.startswith('l_') else (1.1,.02+.05*f[0]) if f else (.75,.14) if n in('klupa','kd') or c.y>3.7 else (.06,.10) if c.z<.04 else (1.1,.05)
    TON.append((o,o.matrix_world.copy(),d,a))
t=.2; H=2.45; HP=2.43; GR=2.25   # soba se NE menja: iste mere od papira do Kontakta (Davidova odluka 28. 12. 2026.)
BAZ={}; K=[]   # materijal, polazne mere, zavrsne mere, faza; pomera se samo ono sto izrasta (desni zid, plafon, ivica preseka)
def kut(m,a,b,c=None,d=None,f=''): o=k.box('sob',a,b,m,0); BAZ[o.name]=a+b; K.append((o,a+b,(c or a)+(d or b),f))
for a,b in(((-t,4.4,0),(6+t,4.6,H)),((-t,3.25,0),(0,4.4,H)),((-t,-t,0),(0,.95,H)),((-t,.95,0),(0,3.25,.28)),((-t,.95,2.2),(0,3.25,H))): kut('beton',a,b)
kut('kapa',(-t,-t,H),(0,4.4,H+.012)); kut('kapa',(-t,4.4,H),(6+t,4.6,H+.012))
kut('beton',(6,-t,-2.446),(6+t,4.4,.004),(6,-t,0),(6+t,4.4,H),'desni'); kut('kapa',(6,-t,-.008),(6+t,4.4,.006),(6,-t,H),(6+t,4.4,H+.012),'desni')
kut('beton',(0,4.39,HP),(6,4.4,H),(0,-t,HP),(6,4.4,H),'plafon'); kut('kapa',(0,4.39,H),(6,4.4,H+.012),(0,-t,H),(6,4.4,H+.012),'plafon'); kut('kapa',(0,4.385,H-.006),(6,4.39,H),(0,-t-.012,GR),(6,-t,H),'plafon')
kut('kapa',(-t,-t-.012,-.01),(0,-t,0),(-t,-t-.012,0),(0,-t,H),'desni'); kut('kapa',(6,-t-.012,-.01),(6+t,-t,0),(6,-t-.012,0),(6+t,-t,H),'desni')
DNO=k.box('sob',(-t,-t-.012,-t),(6+t,-t,0),'kapa',0); PRAG=k.box('sob',(0,-t,-t),(6,0,.022),'braon',0)
PL=[]
for i in range(5):
    for j in range(4): a,b=(i*1.2+.004,j*1.2+.004,0),(i*1.2+1.196,j*1.2+1.196,.022); o=k.box('sob',a,b,'braon',.002); BAZ[o.name]=a+b; PL.append((o,i*1.2,j*1.2))
g=M['papir'].node_tree; al=next(l for l in g.links if l.from_socket.name=='Alpha'); BR=g.nodes.new('ShaderNodeMath'); BR.operation='MULTIPLY'; a,b=al.from_socket,al.to_socket; g.links.new(a,BR.inputs[0]); g.links.new(BR.outputs[0],b)
s2=bpy.data.lights.new('sunce2','SUN'); s2.angle=math.radians(1.1); s2.color=(1.,.70,.48); o2=bpy.data.objects.new('sunce2',s2); s.collection.objects.link(o2); o2.rotation_euler=Vector((1.,.46,-.42)).to_track_quat('-Z','Y').to_euler()
fr=k.area('prednje',(1.5,-3.6,3.6),(4,2),0,(1.,.84,.70)); fr.rotation_euler=(Vector((3,3.6,1.))-fr.location).to_track_quat('-Z','Y').to_euler()
isp=bpy.data.objects['ispuna']; un=bpy.data.objects['unutra']; su=bpy.data.objects['sunce']; ei,eu,es=isp.data.energy,un.data.energy,su.data.energy
w=s.world.node_tree; b=next(n for n in w.nodes if n.type=='BACKGROUND'); o=next(n for n in w.nodes if n.type=='OUTPUT_WORLD'); c=w.nodes.new('ShaderNodeBackground'); c.inputs[0].default_value=lin('#1E140D'); lp=w.nodes.new('ShaderNodeLightPath'); mx=w.nodes.new('ShaderNodeMixShader'); w.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); w.links.new(b.outputs[0],mx.inputs[1]); w.links.new(c.outputs[0],mx.inputs[2]); w.links.new(mx.outputs[0],o.inputs[0])
for o in bpy.data.objects:
    if o.type=='MESH': k.setattrs(o,k.R.random())
cd=bpy.data.cameras.new('c'); cd.sensor_width=36; cd.sensor_fit='HORIZONTAL'; cd.clip_end=300; cam=bpy.data.objects.new('c',cd); s.collection.objects.link(cam); s.camera=cam
def f(u,a,b): x=min(1,max(0,(u-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
L=lambda a,b,x:a+(b-a)*x
def mere(o,m): x0,y0,z0,x1,y1,z1=m; a,b,c,d,e,h=BAZ[o.name]; o.matrix_world=Matrix.Translation((x0,y0,z0))@Matrix.Diagonal(((x1-x0)/(d-a),(y1-y0)/(e-b),(z1-z0)/(h-c),1))@Matrix.Translation((-a,-b,-c))
def kadar(u):
    v=f(u,0,.84); v=.5*v+.5*(lambda x:x*x*(3-2*x))(min(1,u/.84)); T0=Vector((.45,1.85,0)); T1=Vector((3,2.,1.2)); C=T0.lerp(T1,v); el=math.radians(L(46,0,v)); d=L(21.8,13.2,v)
    cam.location=C+Vector((0,-math.cos(el),math.sin(el)))*d; cam.rotation_euler=(math.pi/2-el,0,0); cd.lens=L(50,36*11/12.05,v); cd.shift_x=L(0,-147/1440,v); cd.shift_y=L(0,-85/1440,v)
    for o,m,dz,a in TON: g=0; o.matrix_world=Matrix.Translation((0,0,-dz*g))@m; o.hide_render=g>=1
    diz,pf=f(u,.26,.60),f(u,.44,.80); BR.inputs[1].default_value=1-f(u,.40,.62)
    for o,A,B,ph in K: x=pf if ph=='plafon' else diz if ph=='desni' else 0; ph and mere(o,[L(a,b,x) for a,b in zip(A,B)]); o.hide_render=ph=='plafon' and pf<=0
    kraj=u>=1; DNO.hide_render=PRAG.hide_render=not kraj
    for o in STO: o.hide_render=kraj
    for o in QL: o.data.energy=E0[o]
    fr.data.energy=95*pf; s2.energy=0
def stanje(z):
    tel=z[0]=='T' and len(z)>1; z=z[-1]; kadar(1); pl=[o for o,_,_,ph in K if ph=='plafon']; NAM=[a[0] for a in TON]
    if tel:
        for o in pl: o.hide_render=True
        e=math.radians(33); C=Vector((3,1.9,.9)); d=16.; cam.location=C+Vector((0,-math.cos(e),math.sin(e)))*d; cam.rotation_euler=(math.pi/2-e,0,0); cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=36*d*.86/8.1; cd.shift_x=0; cd.shift_y=-.02
    if z=='V': fr.data.energy=78; su.data.energy=0; isp.data.energy*=.3; un.data.energy*=.12 if tel else .3; b.inputs[1].default_value=.09
    if z in 'DRG':
        for o in QL: o.hide_render=True
        for o in bpy.data.objects:
            if o.name.startswith('okvir'): o.hide_render=True
        su.data.energy=0; un.data.energy*=.0 if tel else .3; isp.data.energy*=.5; s2.energy=4.6; b.inputs[1].default_value=.42; fr.data.energy=250
        if tel: q=k.box('zaklon',(-.3,-5,2.452),(-.2,8,9),'niche',0); q.visible_camera=False
    if z in 'RG':
        for o in NAM: o.hide_render=True
        ns={**globals()}; t=open(os.path.join(HK,'vasa.py'),encoding='utf8').read(); exec(t[:t.index('def vasa')],ns); m=ns['cigla' if z=='R' else 'blok'](); M['kosulj']=limewash('kosulj','#4B443D','#5F574E','#756B60')
        for o,_,_,ph in K:
            if o.data.materials[0].name.startswith('beton') and ph!='plafon': o.data.materials[0]=m
        if z=='G':
            for o,_,_ in PL: o.data.materials[0]=M['kosulj']
            PRAG.data.materials[0]=M['kosulj']
    if z=='i':
        t=open(os.path.join(HK,'soba.py'),encoding='utf8').read(); i=t.index("        m=bpy.data.materials.new('iv')"); j=t.index("        for o in bpy.data.objects:",i); import textwrap; w.nodes.clear(); w.nodes.new('ShaderNodeBackground').name='Background'; exec(textwrap.dedent(t[i:j]),globals())
        for o in bpy.data.objects: o.hide_render=o.type!='CAMERA' and (o not in NAM or o.name.startswith(('obl','l_p','rug','tep')))
        q=k.box('ravan',(.75,.55,.02),(5.25,2.75,.05),'beton',.01); q.data.materials.clear()
        s.view_settings.view_transform='Raw'; s.view_settings.look='None'; s.view_settings.exposure=0; s.cycles.use_denoising=False
if __name__=='__main__':
    n=int(V[4]); F=[int(x) if x.isdigit() else x for x in V[5].split(',')] if len(V)>5 else range(n); s.render.resolution_x,s.render.resolution_y=int(V[1]),int(V[2]); s.render.resolution_percentage=100; s.cycles.samples=int(V[3])
    for i in F:
        p=os.path.join(HK,V[0],f'{i:03d}.png' if type(i)==int else f'{i}.png')
        if os.path.exists(p): continue
        kadar(i/(n-1)) if type(i)==int else stanje(i); s.render.filepath=p+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.png',p); print('SLIKA',i,flush=True)
