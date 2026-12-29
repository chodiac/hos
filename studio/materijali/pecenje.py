# Biblioteka materijala za sajt. Raspored: s = sirok ekran, t = uspravan (fotelja blize nisi, bez stubica).
# blender -b --factory-startup -P pecenje.py -- prep s|t                       -> pek/<r>/pek.blend + soba.glb
# blender -b pek/<r>/pek.blend -P pecenje.py -- bake s|t <grupa[:materijal]> <alb|dan> <rez> <spp> [; jos poslova]
import sys,os,time
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.path.insert(0,os.path.dirname(H))
ARG=sys.argv[sys.argv.index('--')+1:]
from soba import *
import numpy as np
RAS=ARG[1]; P=os.path.join(H,'pek',RAS); os.makedirs(P,exist_ok=True); sc=bpy.context.scene
KAM={'s':((0,4.75,1.42),27,0,-.052),'t':((1.12,5.15,1.42),36,0,-.085)}[RAS]
OCI=[(0,4.75,1.42),(1.12,5.15,1.42),(-1.6,6.4,1.6),(1.8,7,1.5),(-.2,6.2,1.2),(.9,6.3,1.1),(2.6,6.8,1.5)]
ZIDOVI={'orah':'orah','malter':'malter','hrast':'hrast'}; KAMEN={'travertin':'travertin','braon':'braon3','mermer':'mermer'}; TEK={'plis':'pliš','bukle':'bukle2','lan':'lan'}
LIM={'vz':1800,'v':1800,'vk':1800,'prsten':1800,'grlic':600,'rolna':700,'lisce':7000,'grana':5000,'stopa':900,'tekstil':9000,'tekstil_pasp':5000}
X0,X1,Z1=-3.4,1.5,2.69
def grupa(n):
    if n=='zid': return 'zid'
    if n=='kamen': return 'kamen'
    if n.startswith('tekstil'): return 'tekstil'
    if n=='stub': return 'uzorci'
    if n in('n_led','kl'): return 'svetla'
    if n in('L','Rr','B','plafon','sina','pr'): return 'ljuska'
    if n in('podloga','iza','ispod'): return 'nevidljivo'
    if n=='pod': return 'pod_pravi'
    return 'stvari'
def spoji(L,ime):
    dg=bpy.context.evaluated_depsgraph_get(); parts=[]
    for o in L:
        if o.type=='CURVE': o.data.bevel_resolution=min(o.data.bevel_resolution,2)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    for o in L:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world); q=bpy.data.objects.new('_p',me); sc.collection.objects.link(q)
        if 'rnd' not in me.attributes: me.attributes.new('rnd','FLOAT','POINT').data.foreach_set('value',[.4]*len(me.vertices))
        v=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); s=v[:,0]+v[:,1]; c=float(s.min()+s.max())/2
        a=me.attributes.get('cen') or me.attributes.new('cen','FLOAT','POINT')
        if o.name.split('.')[0]!='zid': a.data.foreach_set('value',[c]*len(v))
        l=LIM.get(o.name.split('.')[0],0); t=sum(len(p.vertices)-2 for p in me.polygons)
        if l and t>l: m=q.modifiers.new('d','DECIMATE'); m.ratio=l/t
        parts.append(q)
    bpy.ops.object.select_all(action='DESELECT')
    for q in parts: q.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.convert(target='MESH')
    if len(parts)>1: bpy.ops.object.join()
    q=bpy.context.object
    for o in L: bpy.data.objects.remove(o)
    if ime in bpy.data.objects: bpy.data.objects[ime].name=ime+'_staro'
    q.name=ime; q.data.name=ime; assert q.name==ime,q.name
    return q
def materijal(o,m): o.data.materials.clear(); o.data.materials.append(M[m]); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
def uv(o):
    me=o.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='LM'); k=len(me.polygons); N=np.empty(k*3); C=np.empty(k*3); me.polygons.foreach_get('normal',N); me.polygons.foreach_get('center',C); N=N.reshape(-1,3); C=C.reshape(-1,3); vis=np.zeros(k,bool)
    for c in OCI: D=np.array(c)-C; D/=np.linalg.norm(D,axis=1)[:,None]; vis|=(D*N).sum(1)>-.08
    if o.name=='kamen': vis&=~((N[:,2]<-.5)|((C[:,1]>Y-.02)&(C[:,2]<.43)&(N[:,2]<.5)))
    a=me.attributes.new('vid','BOOLEAN','FACE'); a.data.foreach_set('value',vis)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; me.polygons.foreach_set('select',vis); me.update(); bpy.context.tool_settings.mesh_select_mode=(False,False,True); bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0,area_weight=.0,correct_aspect=False,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True,rotate_method='AXIS_ALIGNED' if o.name=='kamen' else 'ANY',margin_method='FRACTION',margin=.002,shape_method='CONCAVE' if k<30000 else 'AABB'); bpy.ops.object.mode_set(mode='OBJECT'); print('GRUPA',o.name,k,int(vis.sum()),flush=True)
def prep():
    bpy.ops.wm.read_factory_settings(use_empty=True); global sc; sc=bpy.context.scene; k.setup(); materijali(); soba('orah','travertin','pliš',RAS=='t')
    for o in bpy.data.objects:
        if o.type=='MESH': k.setattrs(o,k.R.random())
    g={}
    for o in list(bpy.data.objects):
        if o.type in('MESH','CURVE'): g.setdefault(grupa(o.name.split('.')[0]),[]).append(o)
    out={n:spoji(L,n) for n,L in g.items() if n!='pod_pravi'}; g['pod_pravi'][0].name='pod_pravi'; out['zid'].name='zid_orah'
    for v in('malter','hrast'):
        zid(v); L=[o for o in bpy.data.objects if o.name.split('.')[0]=='zid']
        for o in L: k.setattrs(o,k.R.random())
        q=spoji(L,'zid_'+v); q.hide_render=True
        if v=='hrast': # zadnja ploca samo u zlebovima, inace pri pecenju prelazi preko rebara
            import bmesh as B
            b=B.new(); b.from_mesh(q.data); B.ops.delete(b,geom=[f for f in b.faces if max(x.co.x for x in f.verts)-min(x.co.x for x in f.verts)>1 or f.calc_center_median().y>Y-.0035],context='FACES'); b.normal_update(); B.ops.reverse_faces(b,faces=[f for f in b.faces if f.normal.y>1e-4]); w=.046; n=round((X1-X0)/w); w=(X1-X0)/n
            for i in range(n+1):
                l,r=max(X0,X0+(i-.5)*w+.42*w),min(X1,X0+(i+.5)*w-.42*w); e=Y-.0045; f=b.faces.new([b.verts.new(c) for c in((l,e,.02),(r,e,.02),(r,e,2.69),(l,e,2.69))]); f.normal_update()
                if f.normal.y>0: f.normal_flip()
            b.to_mesh(q.data); b.free()
    # zid: ravna projekcija, pa se tri materijala slazu tacka na tacku
    for v in ZIDOVI:
        me=bpy.data.objects['zid_'+v].data
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        l=me.uv_layers.new(name='LM').data
        for p in me.polygons:
            for i in p.loop_indices: c=me.vertices[me.loops[i].vertex_index].co; l[i].uv=((c.x-X0)/(X1-X0),c.z/Z1) if p.normal.y<.05 else (-1,-1)
    for n in('kamen','tekstil','ljuska','stvari','uzorci'): uv(out[n])
    gg=G('kamen_prosek'); m=gg.done(gg.bsdf(Base_Color=(.204,.118,.066,1),Roughness=.36))
    q=bpy.data.meshes.new('podsv'); q.from_pydata([(-3.4,4.4,0),(3.6,4.4,0),(3.6,10.6,0),(-3.4,10.6,0)],[],[(0,1,2,3)]); l=q.uv_layers.new(name='LM')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): l.data[i].uv=c
    q.materials.append(m); o=bpy.data.objects.new('podsv',q); sc.collection.objects.link(o); o.hide_render=True
    c=bpy.data.cameras.new('c'); c.sensor_width=36; c.lens=KAM[1]; c.shift_y=KAM[3]; o=bpy.data.objects.new('stanica',c); sc.collection.objects.link(o); o.location=KAM[0]; o.rotation_euler=(math.pi/2,0,0); sc.camera=o
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P,'pek.blend'),compress=True)
    # izvoz
    import bmesh as B
    for n in('kamen','tekstil','ljuska','stvari','uzorci'):
        me=bpy.data.objects[n].data; b=B.new(); b.from_mesh(me); l=b.faces.layers.bool.get('vid'); B.ops.delete(b,geom=[f for f in b.faces if not f[l]],context='FACES'); b.to_mesh(me); b.free()
    pod=k.ploce(0,zmin=4.4,ime='pod',ravno=True); q=bpy.data.meshes.new('zid'); y=Y-.021; q.from_pydata([(X0,y,0),(X1,y,0),(X1,y,Z1),(X0,y,Z1)],[],[(0,1,2,3)]); l=q.uv_layers.new(name='LM')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): l.data[i].uv=c
    z=bpy.data.objects.new('zid',q); sc.collection.objects.link(z); L=[pod,z]+[bpy.data.objects[n] for n in('kamen','tekstil','ljuska','stvari','uzorci','svetla')]
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:
        o.select_set(True); o.data.materials.clear()
        for a in[a.name for a in o.data.attributes if a.name in('rnd','cen','vid')]: o.data.attributes.remove(o.data.attributes[a])
    bpy.ops.export_scene.gltf(filepath=os.path.join(P,'soba.glb'),use_selection=True,export_materials='NONE',export_yup=True,export_apply=True,export_attributes=False); print('GLB',os.path.getsize(os.path.join(P,'soba.glb')))
def pek(posao):
    gm,sta,r,spp=posao; r=int(r); g,_,mt=gm.partition(':'); ime=gm.replace(':','_'); D=os.path.join(P,os.environ.get('PROBA','')); os.makedirs(D,exist_ok=True); f=os.path.join(D,f'{ime}_{sta}.npy')
    if os.path.exists(f): return
    t0=time.time(); O=bpy.data.objects
    for v in ZIDOVI: O['zid_'+v].hide_render=v!=(mt if g=='zid' else 'orah')
    for n in M0: M[n]=M0[n]
    materijal(O['kamen'],KAMEN[mt] if g=='kamen' else 'travertin'); materijal(O['tekstil'],TEK[mt] if g=='tekstil' else 'pliš')
    O['podsv'].hide_render=g!='podsv'; O['pod_pravi'].hide_render=g=='podsv'
    o=O['zid_'+mt] if g=='zid' else O[g]; me=o.data; me.uv_layers.active=me.uv_layers['LM']; sc.cycles.samples=int(spp); sc.cycles.use_adaptive_sampling=False
    im=bpy.data.images.new('b',r,r,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'
    for m in {m for m in me.materials if m}:
        t=m.node_tree; n=t.nodes.get('CILJ') or t.nodes.new('ShaderNodeTexImage'); n.name='CILJ'; n.image=im; t.nodes.active=n
        for q in t.nodes: q.select=q==n
    bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active=o; b=sc.render.bake; b.margin=max(4,r//256); b.margin_type='EXTEND'
    if sta=='alb': bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_clear=True)
    else: b.view_from='ACTIVE_CAMERA'; bpy.ops.object.bake(type='COMBINED',pass_filter={'DIRECT','INDIRECT','DIFFUSE','GLOSSY','TRANSMISSION','EMIT'},use_clear=True)
    a=np.empty(r*r*4,'f'); im.pixels.foreach_get(a); a=a.reshape(r,r,4)[::-1]
    if g=='podsv': a=a.copy(); a[...,:3]/=np.array([.204,.118,.066],'f4')
    np.save(f,a.astype('f2')); bpy.data.images.remove(im); print('PEK',RAS,ime,sta,r,round(time.time()-t0),'s max',round(float(a.max()),2),flush=True)
if ARG[0]=='prep': prep()
else:
    # spajanje je napravilo novi objekat: svetlo za uzorke ponovo vezati samo za njega, inace obasja celu sobu
    c=bpy.data.collections['uzorci_svetlo']; c.objects.link(bpy.data.objects['uzorci']); assert [o.name for o in c.objects]==['uzorci'] and bpy.data.objects['n_uz'].light_linking.receiver_collection==c
    M0={m.name:m for m in bpy.data.materials}; M.clear(); 
    for a,b in(('pliš','plis'),): 
        if b in M0: M0[a]=M0[b]
    M0={**{n:M0[n] for n in M0}}
    for j in ' '.join(ARG[2:]).split(';'): pek(j.split())
