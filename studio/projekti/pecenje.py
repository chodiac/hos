# blender -b ../pek/pek_v2.blend -P pecenje.py -- sofa            : nova, gusca sofa sa svim stranama vidljivim sa stanice Projekti -> pek.blend + kuca.glb
# blender -b ../pek/pek.blend -P pecenje.py -- bake <grupa> <alb|dan|led|pla> <rez> <spp>   : pla = svetlo koje daje platno (belo, jacine 1)
import bpy,sys,os
ST=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ARG=sys.argv[sys.argv.index('--')+1:]
src=open(os.path.join(ST,'pek.py'),encoding='utf8').read(); src=src[:src.index("if A[0]=='prep'")]; __file__=os.path.join(ST,'pek.py'); exec(compile(src,'pek','exec'),globals())
STANICE=[((-.42,6.25,1.46),0),((-.95,5.35,1.45),0),((.12,5.5,1.44),3),((.72,5.0,1.41),6),((1.42,2.9,1.45),-3),((.1,5.0,1.4),12)]
if ARG[0]=='sofa':
    bpy.data.objects.remove(bpy.data.objects['sofa']); lim={**LIM,'jastuk':14000,'prekrivac':14000,'sofa_sediste':9000,'sofa_naslon':8000,'sofa_traka':9000}
    with bpy.data.libraries.load(os.path.join(ST,'kuca.blend')) as (a,b): b.objects=[n for n in a.objects if n.startswith(('sofa','jastuk','prekrivac'))]
    L=[o for o in b.objects if o and o.type in('MESH','CURVE')]
    for o in L: sc.collection.objects.link(o)
    for o in L:
        if o.type=='CURVE': o.data.bevel_resolution=min(o.data.bevel_resolution,4)
        for m in list(o.modifiers):
            if m.type=='PARTICLE_SYSTEM': o.modifiers.remove(m)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); parts=[]
    for o in L:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); q=bpy.data.objects.new('_p',me); sc.collection.objects.link(q); q.matrix_world=o.matrix_world.copy()
        for a in('rnd','cen'):
            if a not in me.attributes: t=me.attributes.new(a,'FLOAT','POINT'); t.data.foreach_set('value',[.4]*len(me.vertices))
        tr=sum(len(p.vertices)-2 for p in me.polygons); l=lim.get(o.name.split('.')[0],0); print('DEO',o.name,tr,l)
        if l and tr>l: m=q.modifiers.new('d','DECIMATE'); m.ratio=l/tr
        parts.append(q)
    bpy.ops.object.select_all(action='DESELECT')
    for q in parts: q.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); q=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); q.name=q.data.name='sofa'
    for o in L: bpy.data.objects.remove(o)
    me=q.data; k=len(me.polygons); N=np.empty(k*3); C=np.empty(k*3); me.polygons.foreach_get('normal',N); me.polygons.foreach_get('center',C); N=N.reshape(-1,3); C=C.reshape(-1,3); vis=np.zeros(k,bool)
    for c,_ in STANICE+CAMS: D=np.array(c)-C; D/=np.linalg.norm(D,axis=1)[:,None]; vis|=(D*N).sum(1)>-.12
    a=me.attributes.get('vid') or me.attributes.new('vid','BOOLEAN','FACE'); a.data.foreach_set('value',vis)
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='LM'); info=json.load(open(os.path.join(P,'info.json'))); info['sofa']=[k,int(vis.sum()),0]; json.dump(info,open(os.path.join(P,'info.json'),'w'),indent=1); print('SOFA',info['sofa'])
    bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active=q; me.polygons.foreach_set('select',vis); me.update(); bpy.context.tool_settings.mesh_select_mode=(False,False,True); bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0,area_weight=.0,correct_aspect=False,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',margin_method='FRACTION',margin=.0015,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    u=np.empty(len(me.loops)*2,'f'); me.uv_layers['LM'].data.foreach_get('uv',u); print('UV',u.min(),u.max())
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P,'pek.blend')); izv={x.name.split('.')[0]:x for x in bpy.data.objects if x.type=='MESH' and x.name not in('podsv','pod2sv','pod_pravi')}; izvoz(izv,info)
else:
    _,g,w,r,s=ARG; c=bpy.data.objects.new('stanica',bpy.data.cameras.new('stanica')); sc.collection.objects.link(c); c.location=STANICE[0][0]; c.rotation_euler=(math.pi/2,0,0); bpy.context.view_layer.update()
    bpy.data.objects['dnevni'].name='dnevni_stari'; c.name='dnevni'; stara=lights
    def lights(mode):
        if mode!='pla': return stara(mode)
        for o in bpy.data.objects:
            if o.type=='LIGHT': o.hide_render=True
        sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
        for m in('led','bulb'):
            for n in bpy.data.materials[m].node_tree.nodes:
                if n.type=='EMISSION': n.inputs[1].default_value=0
        t=bpy.data.materials['paint'].node_tree; e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,1,1,1); e.inputs[1].default_value=1; u=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output][0]; t.links.new(e.outputs[0],u.inputs[0])
    if w=='pla': # bez samog sjaja platna: ono je posebna povrs na sajtu
        src2=src[src.index('def bake('):src.index('def lut()')].replace(",'EMIT'}","}"); exec(compile(src2,'bake','exec'),globals())
    bake(g,w,int(r),int(s))
