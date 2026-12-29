# Soba Kontakta za sajt: skoljka (levi i zadnji zid, desni zid, plafon, prednja ivica) i svetlo sobe kad se kamera spusti.
# Namestaj, pod i obloga su isti kao na stolu (sto.glb), ovde im se pece samo novo svetlo. studio/proces/pek/pek.blend se samo cita.
# blender -b ../proces/pek/pek.blend -P pecenje.py -- prep                              -> pek/pek.blend + skoljka.glb
# blender -b pek/pek.blend -P pecenje.py -- bake <grupa[:materijal]> <stanje> <rez> <spp> [; jos]
#   stanje: alb | alb0 (papir umesto maltera) | dan (vece na stolu, soba otvorena) | led (soba zatvorena) | tel (desni zid, bez plafona)
# blender -b pek/pek.blend -P pecenje.py -- sto <s|t> D <sirina> <spp> ; sir <sirina> <spp>
import sys,os
HK=os.path.dirname(os.path.abspath(__file__)); PR=os.path.join(os.path.dirname(HK),'proces'); V=sys.argv[sys.argv.index('--')+1:]
__file__=os.path.join(PR,'pecenje.py'); t=open(__file__,encoding='utf8').read(); t=t[:t.index("if ARG[0]=='prep'")].replace("in 'BC'","in 'BCD'").replace("if st=='C':\n            import bmesh","if st in 'CD':\n            import bmesh")
sys.argv=['x','--','nista']; exec(compile(t,__file__,'exec')); P=os.path.join(HK,'pek'); os.makedirs(P,exist_ok=True); sc=bpy.context.scene
H=2.45; HP=2.43; GR=2.25; w=.2
DELOVI=('sk_st','sk_le','sk_de','sk_pl','sk_gr','sk_dn','sk_do')
def kamere():
    for n,loc,el in(('kam_k',(3,-11.2,1.2),0),('kam_tel',(3,1.9-16*math.cos(math.radians(33)),.9+16*math.sin(math.radians(33))),33)):
        c=bpy.data.cameras.new(n); o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(math.pi/2-math.radians(el),0,0)
def prep():
    for m in bpy.data.materials: M[m.name]=m
    M['kapa']=plain('kapa','#CDB8A4',.8); M['beton']=limewash('beton','#4A3E34','#62544A','#7A6B5F'); g={n:[] for n in DELOVI}
    def b(d,m,p,q): o=k.box('q',p,q,m,0); g[d].append(o); return o
    for p,q in(((-w,4.4,0),(6+w,4.6,H)),((-w,3.25,0),(0,4.4,H)),((-w,-w,0),(0,.95,H)),((-w,.95,0),(0,3.25,.28)),((-w,.95,2.2),(0,3.25,H))): b('sk_st','beton',p,q)
    b('sk_st','kapa',(-w,-w,H),(0,4.4,H+.012)); b('sk_st','kapa',(-w,4.4,H),(6+w,4.6,H+.012))
    for y in(.95,2.08,3.21): b('sk_st','bronze',(-.13,y,.28),(-.07,y+.04,2.2))
    b('sk_le','kapa',(-w,-w-.012,0),(0,-w,H))
    b('sk_de','beton',(6,-w,0),(6+w,4.4,H)); b('sk_de','kapa',(6,-w,H),(6+w,4.4,H+.012)); b('sk_de','kapa',(6,-w-.012,0),(6+w,-w,H))
    b('sk_pl','beton',(0,-w,HP),(6,4.4,H)); b('sk_pl','kapa',(0,-w,H),(6,4.4,H+.012)); b('sk_gr','kapa',(0,-w-.012,GR),(6,-w,H))
    b('sk_dn','kapa',(-w,-w-.012,-w),(6+w,-w,0)); b('sk_dn','braon',(0,-w,-.02),(6,0,.022))
    # donje strane namestaja koje se sa stola ne vide (u sto.glb ih nema)
    for n in('fotelje','stvari','klupa_a','klupa_b'):
        o=bpy.data.objects[n].copy(); o.data=o.data.copy(); sc.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(o.data); l=bm.faces.layers.bool.get('vid'); c=Vector((3,-11.2,1.2)); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[l] or (c-f.calc_center_median()).normalized().dot(f.normal)<.02],context='FACES'); bm.to_mesh(o.data); bm.free()
        for a in[a.name for a in o.data.attributes if a.name in('vid','cen')]: o.data.attributes.remove(o.data.attributes[a])
        g['sk_do'].append(o)
    KM=[Vector((3,-11.2,1.2)),bpy.data.objects['kam_s5'].location.copy(),bpy.data.objects['kam_t5'].location.copy(),Vector((3,-11.5,9.6)),Vector((3,-9,5))]; O=[]
    for n,L in g.items():
        for o in L:
            if n!='sk_do': k.setattrs(o,.4)
        o=k.join(L,n) if len(L)>1 else L[0]; o.name=o.data.name=n; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); o.matrix_world=Matrix()
        def nev(f):
            c=f.calc_center_median(); d=f.normal
            if n=='sk_do': return False
            mt=o.data.materials[f.material_index].name.split('.')[0]
            if abs(c.z-H)<.001 and (mt=='beton' and d.z>.9 or mt=='kapa' and d.z<-.9) or mt=='beton' and abs(c.y+w)<.001 and d.y<-.9: return True   # dodir maltera i kape
            if abs(c.y-4.4)<.001 and d.y<-.9: return True      # zadnji zid je iza obloge
            if d.y>.9 or (n=='sk_de' and d.x>.9) or d.z<-.9 and c.z<.1: return True
            if n=='sk_pl' and (abs(d.x)>.9 or abs(d.y)>.9): return True
            return not any((q-c).normalized().dot(d)>-.02 for q in KM)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if nev(f)],context='FACES'); bm.to_mesh(o.data); bm.free(); me=o.data
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name='LM'); O.append(o); print('DEO',n,len(me.polygons),flush=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in O: o.select_set(True)
    bpy.context.view_layer.objects.active=O[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=0,area_weight=0,correct_aspect=False,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,rotate_method='AXIS_ALIGNED',margin_method='FRACTION',margin=.004,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    U=np.concatenate([np.array([x.uv[:] for x in o.data.uv_layers['LM'].data]) for o in O]); print('UV',U.min(0),U.max(0)); kamere()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(P,'pek.blend'),compress=True)
    for o in O:
        o.data.materials.clear()
        for a in[a.name for a in o.data.attributes if a.name in('rnd','cen','vid')]: o.data.attributes.remove(o.data.attributes[a])
    f=os.path.join(P,'skoljka.glb'); bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_materials='NONE',export_yup=True,export_apply=True,export_attributes=False); print('GLB',os.path.getsize(f)//1024,'KB',flush=True)
stanje0=stanje
def stanje(st,cilj=None):
    stanje0('C'); O=bpy.data.objects; O['zid_orah'].hide_render=False
    for n in DELOVI: O[n].hide_render=st=='dan' and n!='sk_st' or st=='tel' and n in('sk_pl','sk_gr','sk_do') or st=='D' and n=='sk_dn' or n=='sk_do'
    O['ljuska'].hide_render=True
    for o in O:
        if o.name.split('.')[0] in('sto','list'): o.hide_render=st=='led'
    if st in('led','D'): fr=k.area('prednje',(1.5,-3.6,3.6),(4,2),95,(1.,.84,.70)); fr.rotation_euler=(Vector((3,3.6,1.))-fr.location).to_track_quat('-Z','Y').to_euler()
def slika(r):
    im=bpy.data.images.new('b',r,r,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'; return im
def peci1(o,im,alb,mar):
    for m in {m for m in o.data.materials if m}:
        t=m.node_tree; n=t.nodes.get('CILJ') or t.nodes.new('ShaderNodeTexImage'); n.name='CILJ'; n.image=im; t.nodes.active=n
        for q in t.nodes: q.select=q==n
    o.data.uv_layers.active=o.data.uv_layers['LM']; bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active=o; b=sc.render.bake; b.margin=mar; b.margin_type='EXTEND'
    if alb: bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_clear=True)
    else: b.view_from='ACTIVE_CAMERA'; bpy.ops.object.bake(type='COMBINED',pass_filter={'DIRECT','INDIRECT','DIFFUSE','GLOSSY','TRANSMISSION','EMIT'},use_clear=True)
    r=im.size[0]; a=np.empty(r*r*4,'f'); im.pixels.foreach_get(a); return a.reshape(r,r,4)[::-1].copy()
def pek(gm,sta,r,spp):
    r=int(r); g,_,mt=gm.partition(':'); ime=gm.replace(':','_'); f=os.path.join(P,f'{ime}_{sta}.npy')
    if os.path.exists(f): return
    t0=time.time(); O=bpy.data.objects; sc.cycles.samples=int(spp); sc.cycles.use_adaptive_sampling=False; alb=sta[:3]=='alb'; stanje('led' if alb else sta); sc.camera=O['kam_s5' if sta=='dan' else 'kam_tel' if sta=='tel' else 'kam_k']; im=slika(r)
    if g=='skolj':
        a=np.zeros((r,r,4),'f')
        for n in DELOVI:
            if O[n].hide_render and n!='sk_do' or n=='sk_do' and sta in('dan','tel'): continue
            o=O[n]; o.hide_render=False
            stari=list(o.data.materials)
            if sta=='alb0':
                for i,m in enumerate(o.data.materials):
                    if m and m.name.startswith('beton'): o.data.materials[i]=bpy.data.materials.get('papir0') or bpy.data.materials['papirNone']
            if n=='sk_do': [setattr(O[x],'hide_render',True) for x in('fotelje','stvari','klupa_a','klupa_b')]
            q=peci1(o,im,alb,0)
            for i,m in enumerate(stari): o.data.materials[i]=m   # papir samo za ovu mapu; inace i svetlo posle nje ispadne tamno
            u=q[...,3]>.5; a[u]=q[u]; print('  ',n,round(float(u.mean()),3),round(time.time()-t0),flush=True)
    else:
        o=O['zid_'+mt] if g=='zid' else O[g]
        if g=='zid': O['zid_orah'].hide_render=True
        o.hide_render=False
        if mt and g!='zid': mat(o,M[SVE[mt]])
        a=peci1(o,im,alb,max(4,r//200))
    np.save(f,a.astype('f2')); bpy.data.images.remove(im); print('PEK',ime,sta,r,round(time.time()-t0),'s',flush=True)
def sir(w_,spp):
    global OBL
    f=os.path.join(P,'sto_sir_D.npz')
    if os.path.exists(f): return
    OBL={'sir':(-31.,-16.,33.,20.)}; PAP['sir']=(0,0,.01,.01); odozgo('sir','D',w_,spp)
if V[0]=='prep': prep()
else:
    for m in bpy.data.materials: M[m.name]=m
    M['pliš']=M.get('pliš') or M['plis']; from crtez import PAP
    if V[0]=='bake': [pek(*j.split()) for j in ' '.join(V[1:]).split(';')]
    elif V[0]=='sto': odozgo(*V[1:])
    else: sir(*V[1:])
