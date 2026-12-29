# blender -b kuca.blend -P pek.py -- prep
# blender -b pek/pek.blend -P pek.py -- bake <grupa> <alb|dan|led> <rez> <spp>
# blender -b pek/pek.blend -P pek.py -- lut | proba
import bpy,sys,os,math,json,time,numpy as np
from mathutils import Vector,Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); P=os.path.join(HERE,'pek'); A=sys.argv[sys.argv.index('--')+1:]; sc=bpy.context.scene
CAMS=[((.12,-1.25,1.45),0),((.05,-1.7,1.4),0),((.5,.9,1.46),-6),((1.4,2.9,1.45),2),((1.5,4.75,1.44),12),((1.0,5.0,1.42),16),((.3,4.75,1.4),0),((1.45,4.9,1.4),25),((-.2,.4,.12),0),((.9,5.0,.12),10),((0,3.0,.1),0)]
def group(o):
    n=o.name.split('.')[0]; y=sum((o.matrix_world@Vector(c)).y for c in o.bound_box)/8
    if n in('led','nu_led','nd_led','klupa_led','l_kugla','spot_s'): return 'svetla'
    if n in('teren','podloga','brtva','Bz') or n.startswith('nd_z'): return 'nevidljivo'
    if n=='sto_staklo': return 'staklo'
    if n=='tepih': return 'tepih'
    if n.startswith('zavesa'): return 'zavese'
    if n=='pod': return 'pod'
    if n.startswith(('stolica','paspul')): return 'stolica'
    if n.startswith(('sofa','jastuk','prekrivac')): return 'sofa'
    if n.startswith('f_'): return 'fotelja'
    if y<4.58:
        if n in('P1','prek','prek2'): return 'u_zid'
        if n in('obloga_ulaz','dovr','dovrD','dovrG','nu_dole','nu_iza','klizac_u'): return 'u_orah'
        if n in('Rz','plafon_u','L1','L2','L3','P1b','P2','pr','sina_u','spot','spot_n'): return 'u_ljuska'
        return 'u_stvari'
    if n in('Zad','slika','ram','W1','W2','W3','pr','plafon_d','sina_d','spot','spot_n'): return 'd_ljuska'
    if n in('obloga_db','kamen','klupa','klupa_dno','nd_iza'): return 'd_orah'
    return 'd_stvari'
LIM={'sofa_sediste':5000,'sofa_naslon':3600,'jastuk':3000,'prekrivac':7000,'f_sediste':4000,'sofa_traka':6500,'lisce':9000,'f_pletivo':26000,'tepih':800,'zavesa1':9000,'zavesa2':17000}
def prep():
    objs=[o for o in bpy.data.objects if o.type in('MESH','CURVE')]
    for o in objs:
        if o.type=='CURVE': o.data.bevel_resolution={'f_pletivo':0,'grana':0}.get(o.name.split('.')[0],min(o.data.bevel_resolution,3))
        for m in list(o.modifiers):
            if m.type=='PARTICLE_SYSTEM': o.modifiers.remove(m)
    g={}
    for o in objs: g.setdefault(group(o),[]).append(o)
    dg=bpy.context.evaluated_depsgraph_get(); out={}
    for n,L in g.items():
        parts=[]
        for o in L:
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=bpy.data.objects.new('_p',me); sc.collection.objects.link(q); q.matrix_world=o.matrix_world.copy()
            for a in('rnd','cen'):
                if a not in me.attributes: t=me.attributes.new(a,'FLOAT','POINT'); t.data.foreach_set('value',[.4]*len(me.vertices))
            base=o.name.split('.')[0]; lim=LIM.get(base, 1400 if n in('u_stvari','d_stvari') and base[0]in'vpgcl' else 0); tris=sum(len(p.vertices)-2 for p in me.polygons)
            if lim and tris>lim: m=q.modifiers.new('d','DECIMATE'); m.ratio=lim/tris
            parts.append(q)
        bpy.ops.object.select_all(action='DESELECT')
        for q in parts: q.select_set(True)
        bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); q=bpy.context.object; q.name=n; q.data.name=n
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); out[n]=q
    for o in objs: bpy.data.objects.remove(o)
    # vidljivost
    for n in('zavese','staklo','svetla'): out[n].hide_set(True); out[n].hide_viewport=True
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); info={}
    for n,o in out.items():
        me=o.data
        if n in('nevidljivo','svetla','staklo'): continue
        k=len(me.polygons); vis=np.zeros(k,bool); N=np.empty(k*3); C=np.empty(k*3); me.polygons.foreach_get('normal',N); me.polygons.foreach_get('center',C); N=N.reshape(-1,3); C=C.reshape(-1,3); ar=np.empty(k); me.polygons.foreach_get('area',ar)
        if n in('zavese','tepih'): vis[:]=True if n=='zavese' else N[:,2]>.5
        else:
            for c,yaw in CAMS:
                c=np.array(c); y=math.radians(yaw); f=np.array((-math.sin(y),math.cos(y),0)); D=c-C; dist=np.linalg.norm(D,axis=1)
                cand=(~vis)&((D*N).sum(1)>0)&((-D@f)/dist>.42) | ((~vis)&(ar>.05)&((D*N).sum(1)>0)&((-D@f)>-1.2))
                cv=Vector(c)
                for i in np.nonzero(cand)[0]:
                    pts=[Vector(C[i])]
                    if ar[i]>.0008:
                        V=[me.vertices[v].co for v in me.polygons[i].vertices]; pts+=[Vector(C[i]).lerp(v,.93) for v in V]
                        if ar[i]>.05: pts+=[Vector(C[i]).lerp(V[a].lerp(V[(a+1)%len(V)],t),s) for a in range(len(V)) for t in(.25,.5,.75) for s in(.4,.8,.97)]
                    nn=Vector(N[i])*.002
                    for p in pts:
                        d=p+nn-cv; L=d.length
                        h=sc.ray_cast(dg,cv,d/L,distance=L-.003)
                        if not h[0]: vis[i]=True; break
            # susedi vidljivih, da siluete nemaju rupe
            vv=np.zeros(len(me.vertices),bool)
            for i in np.nonzero(vis)[0]: vv[list(me.polygons[i].vertices)]=True
            for i in np.nonzero(~vis)[0]:
                if ar[i]<.002 and any(vv[v] for v in me.polygons[i].vertices): vis[i]=True
        a=me.attributes.new('vid','BOOLEAN','FACE'); a.data.foreach_set('value',vis); info[n]=[int(k),int(vis.sum()),round(float(ar[vis].sum()),2)]
    for n in('zavese','staklo','svetla'): out[n].hide_set(False); out[n].hide_viewport=False
    # UV
    for n,o in out.items():
        if n not in info: continue
        me=o.data
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name='LM'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        vis=np.empty(len(me.polygons),bool); me.attributes['vid'].data.foreach_get('value',vis); me.polygons.foreach_set('select',vis); me.update()
        bpy.context.tool_settings.mesh_select_mode=(False,False,True); bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0,area_weight=.2,correct_aspect=True,scale_to_bounds=False)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,rotate_method='AXIS_ALIGNED',margin_method='FRACTION',margin=.003,shape_method='CONCAVE' if len(me.polygons)<9000 else 'AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    json.dump(info,open(os.path.join(P,'info.json'),'w'),indent=1); print('INFO',json.dumps(info))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P,'pek.blend'))
    izvoz(out,info)
def izvoz(out,info):
    # GLB: samo vidljive strane, bez materijala
    import bmesh
    for n,o in out.items():
        if n=='nevidljivo': continue
        me=o.data
        if n in info:
            bm=bmesh.new(); bm.from_mesh(me); l=bm.faces.layers.bool.get('vid'); bmesh.ops.delete(bm,geom=[f for f in bm.faces if not f[l]],context='FACES'); bm.to_mesh(me); bm.free()
        me.materials.clear()
        for a in[a.name for a in me.attributes if a.name in('rnd','cen','vid')]: me.attributes.remove(me.attributes[a])
    bpy.ops.object.select_all(action='DESELECT')
    for n,o in out.items():
        if n!='nevidljivo': o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(P,'kuca.glb'),use_selection=True,export_materials='NONE',export_yup=True,export_apply=True,export_attributes=False)
    print('GLB',os.path.getsize(os.path.join(P,'kuca.glb')))
def okreni():
    """zatvorena tela sa normalama ka unutra (knjige) -> ka spolja"""
    import bmesh
    for n in('u_stvari','d_stvari'):
        me=bpy.data.objects[n].data; bm=bmesh.new(); bm.from_mesh(me); seen=set(); z=[]
        for f in bm.faces:
            if f.index in seen: continue
            st=[f]; seen.add(f.index); isl=[]
            while st:
                x=st.pop(); isl.append(x)
                for e in x.edges:
                    for y in e.link_faces:
                        if y.index not in seen: seen.add(y.index); st.append(y)
            if any(len(e.link_faces)!=2 for x in isl for e in x.edges): continue
            if sum(x.verts[0].co.dot(x.verts[i].co.cross(x.verts[i+1].co)) for x in isl for i in range(1,len(x.verts)-1))<0: z+=isl
        bmesh.ops.reverse_faces(bm,faces=z); bm.to_mesh(me); bm.free(); print('OKRENUTO',n,len(z))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P,'pek.blend'))
    izvoz({x.name.split('.')[0]:x for x in bpy.data.objects if x.type=='MESH'},json.load(open(os.path.join(P,'info.json'))))
def popravi(n):
    o=bpy.data.objects[n]; me=o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; me.uv_layers.active=me.uv_layers['LM']
    vis=np.empty(len(me.polygons),bool); me.attributes['vid'].data.foreach_get('value',vis); L=np.zeros(len(me.loops)*2,'f'); me.uv_layers['LM'].data.foreach_set('uv',L); me.polygons.foreach_set('select',vis); me.update(); bpy.context.tool_settings.mesh_select_mode=(False,False,True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0008,area_weight=.0,correct_aspect=False,scale_to_bounds=False)
    if n=='stolica': bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',margin_method='FRACTION',margin=.0025,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers['LM'].data.foreach_get('uv',L); print('UV',n,L.min(),L.max()); u=L.reshape(-1,2)
    lv=np.repeat(vis,[len(p.vertices) for p in me.polygons]); q=u[lv]; lo,hi=q.min(0),q.max(0); u[lv]=(q-lo)/(hi-lo).max()*.996+.002; u[~lv]=0
    t=np.array([[u[i] for i in p.loop_indices[:3]] for p in me.polygons if vis[p.index]]); print('POKRIVENO',float(np.abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])).sum()))
    me.uv_layers['LM'].data.foreach_set('uv',u.ravel()); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P,'pek.blend'))
    izvoz({x.name.split('.')[0]:x for x in bpy.data.objects if x.type=='MESH'},json.load(open(os.path.join(P,'info.json'))))
def knjige(grupe):
    for n in grupe:
        me=bpy.data.objects[n].data; v=me.attributes['vid'].data; k=0
        for p in me.polygons:
            if me.materials[p.material_index].name[:2] in('bk','pa'): v[p.index].value=p.normal.y<.3; k+=p.normal.y<.3
        print('KNJIGE',n,k); popravi(n)
def lights(mode):
    for o in bpy.data.objects:
        if o.type=='LIGHT':
            sun=o.name in('sunce',) or o.name.startswith('portal'); o.hide_render=(mode=='dan')!=sun
    if mode!='dan': sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
    else:
        for m in('led','bulb'):
            for n in bpy.data.materials[m].node_tree.nodes:
                if n.type=='EMISSION': n.inputs[1].default_value=0
def bake(g,what,res,spp):
    t0=time.time(); o=bpy.data.objects.get(g) or bpy.data.objects[g+'.001']; me=o.data; me.uv_layers.active=me.uv_layers['LM']; sc.cycles.samples=spp; sc.cycles.use_adaptive_sampling=False; sc.render.threads_mode='AUTO'
    if g in('podsv','pod2sv'):
        bpy.data.objects['pod_pravi'].hide_render=True
        for q in('podsv','pod2sv'): bpy.data.objects[q].hide_render=False
    sc.camera=bpy.data.objects['ulaz' if g[0]=='u' or g in('stolica',) else 'dnevni']
    img=bpy.data.images.new('b',res,res,alpha=True,float_buffer=True); img.colorspace_settings.name='Non-Color'
    for m in {m for m in me.materials if m}:
        t=m.node_tree; n=t.nodes.new('ShaderNodeTexImage'); n.image=img; t.nodes.active=n
        for q in t.nodes: q.select=q==n
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; b=sc.render.bake; b.margin=max(4,res//256); b.margin_type='EXTEND'
    if what=='alb': bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_clear=True)
    else:
        lights(what)
        if g in('pod','podsv','pod2sv'): bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},use_clear=True)
        else: b.view_from='ACTIVE_CAMERA'; bpy.ops.object.bake(type='COMBINED',pass_filter={'DIRECT','INDIRECT','DIFFUSE','GLOSSY','TRANSMISSION','EMIT'},use_clear=True)
    a=np.empty(res*res*4,'f'); img.pixels.foreach_get(a); np.save(os.path.join(os.environ.get('PEKOUT',P),f'{g}_{what}.npy'),a.reshape(res,res,4)[::-1].astype('f2')); print('PEK',g,what,res,round(time.time()-t0),'s max',float(a.max()),flush=True)
def lut():
    n=32; w=n*n; img=bpy.data.images.new('l',w,n,float_buffer=True); img.colorspace_settings.name='Linear Rec.709'; a=np.ones((n,w,4),'f'); v=lambda t:2.**(t*16.5-10)-2.**-10
    for b in range(n):
        for g in range(n):
            for r in range(n): a[g,b*n+r,:3]=(v(r/(n-1)),v(g/(n-1)),v(b/(n-1)))
    img.pixels.foreach_set(a.ravel()); s=sc.render.image_settings; s.file_format='PNG'; s.color_depth='8'; s.color_mode='RGB'; img.save_render(os.path.join(P,'lut.png'),scene=sc); print('LUT',sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure)
def proba():
    sc.camera=bpy.data.objects['dnevni']
    for n in('sto_staklo','staklo'):
        if n in bpy.data.objects: bpy.data.objects[n].hide_render=True
    c=bpy.data.cameras.new('p'); c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; o=bpy.data.objects.new('p',c); sc.collection.objects.link(o); o.location=(-.55,7.75,.72); o.rotation_euler=(math.pi/2,0,0); sc.camera=o
    sc.render.resolution_x,sc.render.resolution_y=1024,512; sc.cycles.samples=64; s=sc.render.image_settings; s.media_type='IMAGE' if hasattr(s,'media_type') else None; s.file_format='OPEN_EXR'; s.color_depth='16'; sc.render.filepath=os.path.join(P,'proba.exr'); bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath); im.colorspace_settings.name='Non-Color'; a=np.empty(1024*512*4,'f'); im.pixels.foreach_get(a); np.save(os.path.join(P,'proba.npy'),a.reshape(512,1024,4)[::-1].astype('f2'))
if A[0]=='prep': prep()
elif A[0]=='bake': bake(A[1],A[2],int(A[3]),int(A[4]))
elif A[0]=='knjige': knjige(A[1:])
elif A[0]=='okreni': okreni()
elif A[0]=='popravi': popravi(A[1])
elif A[0]=='lut': lut()
elif A[0]=='proba': proba()
