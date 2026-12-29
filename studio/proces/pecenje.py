# Radni sto (Proces) za sajt. Dva svetla: dan = 4. korak (soba napola podignuta), led = 5. korak (vece, sve upaljeno).
# blender -b --factory-startup -P pecenje.py -- prep                      -> pek/pek.blend + soba.glb
# blender -b pek/pek.blend -P pecenje.py -- bake <grupa[:materijal]> <alb|dan|led> <rez> <spp> [; jos poslova]
# blender -b pek/pek.blend -P pecenje.py -- sto <s|t> <A|B|C> <sirina> <spp>  -> pek/sto_<r>_<stanje>.npy : sto i papir odozgo (A prazan, B pola sobe, C vece)
import sys,os,math,time,faulthandler; faulthandler.dump_traceback_later(45,repeat=True,file=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"gde.log"),"w")) if "prep" in sys.argv else None
D=os.path.dirname(os.path.abspath(__file__)); ARG=sys.argv[sys.argv.index('--')+1:]
sys.argv=sys.argv[:sys.argv.index('--')+1]+['5','s','x','16','9','1']; sys.path.insert(0,D)
import sto as T
from sto import *
import numpy as np
P=os.path.join(D,'pek'); os.makedirs(P,exist_ok=True); sc=bpy.context.scene
ZID={'orah':'walnut','malter':'malter','hrast':'hrast'}; KAM={'travertin':'travertin','braon':'braon3','mermer':'mermer'}; TEK={'plis':'pliš','bukle':'bukle2','lan':'lan'}; SVE={**ZID,**KAM,**TEK}
OBL={'s':(-14.,-7.,15.,15.),'t':(-7.,-12.,13.,19.)} # x0,y0,x1,y1 onoga sto kamera moze da vidi; isto je u src/lib/kadar.ts (STO)
X1,Z1=6.,2.42; KAMERE={}
def kam(N,R): T.N=N; T.R=R; T.kamera(); o=bpy.data.objects['c']; o.name=f'kam_{R}{N}'; o.data.name=o.name; return o
def grupa(n):
    if n in('zid','kapa','ram','kd'): return 'ljuska'
    return {'obl':'zid','pod':'pod','klupa_a':'klupa_a','klupa_b':'klupa_b','st':'klupa_b','tekstil':'fotelje','tekstil_pasp':'fotelje','sto':'stodno','list':'stodno','uz0':'uz0','uz1':'uz1','uz2':'uz2','ol':'olovka','okvir':'okvir'}.get(n,'stvari')
LIM={'uz2':1600,'lisce':3500,'grana':2500,'vz':1500,'vk':1500,'tekstil':7000,'l_stopa':900,'l_glava':1500,'stopa':500,'tepih':400}
def spoji(L,ime):
    for o in L:
        if o.type=='CURVE': o.data.bevel_resolution=min(o.data.bevel_resolution,1)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); parts=[]
    for o in L:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world); q=bpy.data.objects.new('_p',me); sc.collection.objects.link(q)
        if 'rnd' not in me.attributes: me.attributes.new('rnd','FLOAT','POINT').data.foreach_set('value',[.4]*len(me.vertices))
        l=next((v for k_,v in LIM.items() if o.name.startswith(k_)),0); t=sum(len(p.vertices)-2 for p in me.polygons)
        if l and t>l: m=q.modifiers.new('d','DECIMATE'); m.ratio=l/t
        parts.append(q)
    bpy.ops.object.select_all(action='DESELECT')
    for q in parts: q.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.convert(target='MESH')
    if len(parts)>1: bpy.ops.object.join()
    q=bpy.context.object
    for o in L: bpy.data.objects.remove(o)
    if ime in bpy.data.objects: bpy.data.objects[ime].name=ime+'_staro'
    q.name=ime; q.data.name=ime; return q
def uv(o,sve=False):
    t00=time.time(); print('UV',o.name,len(o.data.polygons),flush=True)
    me=o.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='LM'); n=len(me.polygons); N=np.empty(n*3); C=np.empty(n*3); me.polygons.foreach_get('normal',N); me.polygons.foreach_get('center',C); N=N.reshape(-1,3); C=C.reshape(-1,3); vis=np.zeros(n,bool)
    for c in KAMERE.values():
        for dx in(-1.5,0,1.5): d=np.array(c)+(dx,0,0)-C; d/=np.linalg.norm(d,axis=1)[:,None]; vis|=(d*N).sum(1)>-.06
    if sve: vis[:]=True
    if o.name in('pod','klupa_a','klupa_b'): vis&=N[:,2]>-.5
    me.attributes.new('vid','BOOLEAN','FACE').data.foreach_set('value',vis)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; me.polygons.foreach_set('select',vis); me.update(); bpy.context.tool_settings.mesh_select_mode=(False,False,True); bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0,area_weight=.0,correct_aspect=False,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL' if o.name in('stvari','olovka') else 'AXIS_ALIGNED' if o.name in('pod','ljuska','klupa_a') else 'ANY',margin_method='FRACTION',margin=.003,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); print('GRUPA',o.name,n,int(vis.sum()),round(time.time()-t00),flush=True)
def obloga(v):
    if v=='orah': return k.panels('zid_'+v,0,X1,0,Z1,4.4,'x','walnut',.57)
    if v=='malter': return k.box('zid_'+v,(0,4.378,0),(X1,4.4,Z1),'malter',.001)
    s=.075; n=round(X1/s); s=X1/n; obs=[]
    for i in range(n):
        c=(i+.5)*s; q=s*.42; bm=bmesh.new(); L=[(c+q*math.cos(math.pi*j/8),4.394-.030*math.sin(math.pi*j/8)**.8) for j in range(9)]; a=[bm.verts.new((x,y,0)) for x,y in L]; b=[bm.verts.new((x,y,Z1)) for x,y in L]
        for j in range(8): bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
        l,r=max(0,c-s+q),c-q; bm.faces.new([bm.verts.new(x) for x in((l,4.392,0),(r,4.392,0),(r,4.392,Z1),(l,4.392,Z1))]); obs.append(k.finish(bm,'zid_'+v,'hrast',smooth=60))
    return k.join(obs,'zid_'+v)
def tepih(cx,cy,w,d): # bez dlaka: na ovoj daljini se ne vide
    from mathutils import noise as mn
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=16,y_segments=10,size=.5)
    for v in bm.verts: x,y=v.co.x,v.co.y; v.co=Vector((cx+x*w+.006*mn.noise(Vector((y*9,1,0))),cy+y*d+.006*mn.noise(Vector((x*9,5,0))),.036))
    k.finish(bm,'tepih','creamrug')
UZ=[(1.5,2.2,.13,(1.75,2.95,.0),12),(2.0,1.5,.16,(3.15,2.55,.0),-8),(1.2,1.2,.16,(4.45,3.0,.12),18)]
def prep():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; k.setup(); so.materijali(); M['grafit2']=plain('grafit2','#120D09',.5); T.N=5; T.R='s'
    for R in 'st':
        for N in(3,4,5): KAMERE[R+str(N)]=tuple(kam(N,R).location)
    k.rug=tepih; T.sto(); print('sto',flush=True); T.soba(); print('soba',flush=True); bpy.data.objects.remove(next(o for o in bpy.data.objects if o.name.startswith('obl')))
    # klupa: treci deo i stocic stizu tek u 5. koraku
    for o in list(bpy.data.objects):
        if o.name.startswith('klupa'): o.name=('klupa_b' if o.data.vertices[0].co.x+o.location.x>3.99 else 'klupa_a')
    for i,(w,h,d,loc,rz) in enumerate(UZ):
        ime='uz' if i<2 else 'uzt'; pre=set(bpy.data.objects); T.uzorak(['walnut','travertin','pliš'][i],w,h,d,loc,rz)
        for o in set(bpy.data.objects)-pre: o.name=f'uz{i}'
    T.olovka((-5.4,6.75,.08),4)
    g={}
    for o in list(bpy.data.objects):
        if o.type in('MESH','CURVE'):
            if o.type=='MESH' and not o.name.startswith('okvir'): k.setattrs(o,k.R.random())
            g.setdefault(grupa(o.name.split('.')[0]),[]).append(o)
    print('GRUPE',flush=True); print({n:sorted({o.name.split('.')[0] for o in L}) for n,L in g.items()})
    out={n:spoji(L,n) for n,L in g.items() if n not in('okvir','stodno')}
    for v in ZID: o=obloga(v); k.setattrs(o,.4); o.name=o.data.name='zid_'+v
    for v in ZID:
        me=bpy.data.objects['zid_'+v].data
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        l=me.uv_layers.new(name='LM').data
        for p in me.polygons:
            for i in p.loop_indices: c=me.vertices[me.loops[i].vertex_index].co; l[i].uv=(c.x/X1,c.z/Z1) if p.normal.y<.05 and abs(p.normal.z)<.5 else (-1,-1)
    for n in('ljuska','pod','klupa_a','klupa_b','fotelje','stvari'): uv(out[n])
    for n in('uz0','uz1','uz2','olovka'): uv(out[n],True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P,'pek.blend'),compress=True)
    import bmesh as B
    L=[]
    for n in('ljuska','pod','klupa_a','klupa_b','fotelje','stvari','uz0','uz1','uz2','olovka'):
        o=bpy.data.objects[n]; b=B.new(); b.from_mesh(o.data); l=b.faces.layers.bool.get('vid'); B.ops.delete(b,geom=[f for f in b.faces if not f[l]],context='FACES'); b.to_mesh(o.data); b.free(); L.append(o)
    q=bpy.data.meshes.new('zid'); y=4.376; q.from_pydata([(0,y,0),(X1,y,0),(X1,y,Z1),(0,y,Z1)],[],[(0,1,2,3)]); l=q.uv_layers.new(name='LM')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): l.data[i].uv=c
    z=bpy.data.objects.new('zid',q); sc.collection.objects.link(z); L.append(z)
    # uzorci i olovka se krecu: nula im je u sredini, odnosno u vrhu
    for i,u in enumerate(UZ): bpy.data.objects[f'uz{i}'].data.transform((Matrix.Translation(u[3])@Matrix.Rotation(math.radians(u[4]),4,'Z')).inverted())
    bpy.data.objects['olovka'].data.transform((Matrix.Translation((-5.4,6.75,.08))@Matrix.Rotation(math.radians(4),4,'Z')).inverted())
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:
        o.select_set(True); o.data.materials.clear()
        for a in[a.name for a in o.data.attributes if a.name in('rnd','cen','vid')]: o.data.attributes.remove(o.data.attributes[a])
    f=os.path.join(P,'soba.glb'); bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_materials='NONE',export_yup=True,export_apply=True,export_attributes=False); print('GLB',os.path.getsize(f)//1024,'KB',{o.name:len(o.data.polygons) for o in L})
VECE=('klupa_b','fotelje','stvari')
def stanje(st,cilj=None):
    """A = prazan papir, U = papir sa uzorcima, B = 4. korak, C = 5. korak"""
    for o in list(bpy.data.objects):
        if o.type=='LIGHT' and not o.name.startswith(('kla','klizac','l_p')) or o.name.startswith('okvir'): bpy.data.objects.remove(o)
    T.N=5 if st=='C' else 4 if st=='B' else 3; T.R='s'; T.svetlo()
    for o in bpy.data.objects:
        n=o.name.split('.')[0]
        if o.type=='LIGHT' and n in('kla','klizac','l_p'): o.hide_render=st!='C'
        if o.type=='MESH' and n!='okvir':
            o.hide_render={'A':n not in('sto','list'),'U':n not in('sto','list','uz0','uz1','uz2','olovka'),'B':n in(*VECE,'uz0','uz1','uz2','zid_malter','zid_hrast','olovka'),'C':n in('uz0','uz1','uz2','zid_malter','zid_hrast','olovka')}[st]
            if n in('sto','list') and 'papir0' in M:
                for s in o.material_slots:
                    if s.material and s.material.name.startswith('papir'): s.material=M['papir0']
def mat(o,m): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
def pek(gm,sta,r,spp):
    r=int(r); g,_,mt=gm.partition(':'); ime=gm.replace(':','_'); f=os.path.join(P,f'{ime}_{sta}.npy')
    if os.path.exists(f): return
    t0=time.time(); O=bpy.data.objects; o=O['zid_'+mt] if g=='zid' else O[g]; stanje('U' if g[:2] in('uz','ol') else 'C' if sta=='led' else 'B')
    if g in('zid','ljuska'): O['zid_orah'].hide_render=True # zid iza obloge se vidi dok ona ne stigne
    if g[:2]=='uz' and sta=='led': # uzorak sam, dok jos pada ili odlazi
        for q in('uz0','uz1','uz2','olovka'): O[q].hide_render=True
    o.hide_render=False
    if mt and g!='zid': mat(o,M[SVE[mt]])
    if g=='fotelje' and mt: pass
    me=o.data; me.uv_layers.active=me.uv_layers['LM']; sc.camera=O['kam_s5' if sta=='led' and g[:2]!='uz' else 'kam_s4']; sc.cycles.samples=int(spp); sc.cycles.use_adaptive_sampling=False
    im=bpy.data.images.new('b',r,r,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'
    for m in {m for m in me.materials if m}:
        t=m.node_tree; n=t.nodes.get('CILJ') or t.nodes.new('ShaderNodeTexImage'); n.name='CILJ'; n.image=im; t.nodes.active=n
        for q in t.nodes: q.select=q==n
    bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active=o; b=sc.render.bake; b.margin=max(4,r//200); b.margin_type='EXTEND'
    if sta=='alb': bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_clear=True)
    else: b.view_from='ACTIVE_CAMERA'; bpy.ops.object.bake(type='COMBINED',pass_filter={'DIRECT','INDIRECT','DIFFUSE','GLOSSY','TRANSMISSION','EMIT'},use_clear=True)
    a=np.empty(r*r*4,'f'); im.pixels.foreach_get(a); np.save(f,a.reshape(r,r,4)[::-1].astype('f2')); bpy.data.images.remove(im); print('PEK',ime,sta,r,round(time.time()-t0),'s max',round(float(a.max()),2),flush=True)
def odozgo(R,st,w,spp):
    f=os.path.join(P,f'sto_{R}_{st}.npy')
    if os.path.exists(f): return
    import OpenImageIO as oiio
    t0=time.time(); w=int(w); stanje('A' if st=='K' else st); x0,y0,x1,y1=OBL[R]
    # cist papir u obliku tog rasporeda (u pek.blend je list iz skice, sa crtezom)
    for o in [o for o in bpy.data.objects if o.name.split('.')[0]=='list']: bpy.data.objects.remove(o)
    k.M['papir0']=bpy.data.materials['papirNone']; q=PAP[R]; k.box('list',(q[0],q[1],-.03),(q[2],q[3],0),'papir0',.004,2)
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name.split('.')[0] not in('sto','list'): o.visible_camera=False
    if st in 'BC': # papir se vidi dok ploce, obloga i tepih ne stignu, pa ispod njih ne sme da bude mrak
        for n in('pod','zid_orah'): bpy.data.objects[n].hide_render=True
        if st=='C':
            import bmesh; me=bpy.data.objects['stvari'].data; b=bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b,geom=[f_ for f_ in b.faces if all(.025<v.co.z<.045 for v in f_.verts)],context='FACES'); b.to_mesh(me); b.free()
    c=bpy.data.cameras.new('od'); c.type='ORTHO'; c.ortho_scale=max(x1-x0,y1-y0); c.clip_end=200; c.sensor_fit='AUTO'; o=bpy.data.objects.new('od',c); sc.collection.objects.link(o); o.location=((x0+x1)/2,(y0+y1)/2,60); sc.camera=o
    s=sc.render; s.use_file_extension=True; s.resolution_x=w; s.resolution_y=round(w*(y1-y0)/(x1-x0)); s.resolution_percentage=100; sc.cycles.samples=int(spp); sc.view_layers[0].use_pass_diffuse_color=True; e=os.path.join(P,f'_sto_{R}_{st}.exr')
    i=s.image_settings
    if hasattr(i,'media_type'): i.media_type='MULTI_LAYER_IMAGE'
    i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; s.filepath=e; bpy.ops.render.render(write_still=True)
    q=oiio.ImageInput.open(e); K={}; i=0 # svaki prolaz je zaseban deo fajla
    while q.seek_subimage(i,0):
        sp=q.spec(); d=np.asarray(q.read_image(i,0,0,sp.nchannels,'float')).reshape(sp.height,sp.width,-1); K.update({c:d[...,n] for n,c in enumerate(sp.channelnames)}); i+=1
    q.close(); print(list(K)); ix=lambda t:np.stack([next(v for c,v in K.items() if t in c and c.endswith('.'+h)) for h in 'RGB'],-1)
    np.savez(f[:-4]+'.npz',l=ix('Combined').astype('f4'),a=ix('Diffuse Color' if any('Diffuse Color' in c for c in K) else 'DiffCol').astype('f4')); open(f,'w').write('ok'); print('STO',R,st,w,round(time.time()-t0),'s',flush=True)
if ARG[0]=='prep': prep()
else:
    for m in bpy.data.materials: M[m.name]=m
    M['pliš']=M.get('pliš') or M['plis']; from crtez import PAP
    if ARG[0]=='bake': [pek(*j.split()) for j in ' '.join(ARG[1:]).split(';')]
    else: odozgo(*ARG[1:])
