# Stanja sobe za pet pitanja (Kontakt): sun = dan, sunce kroz prozor, lampe ugasene; gol = isto svetlo u praznoj sobi od opeke (Gradnja i Renoviranje).
# Sve ostalo je iz pecenje.py (menja se samo osvetljenje); pek/pek.blend se samo cita. Izlaz: pek_faze/*.npy (preskace gotove)
# blender -b pek/pek.blend -P faze.py -- bake <grupa[:materijal]> <sun|gol|albgol> <rez> <spp> [; jos]
# blender -b pek/pek.blend -P faze.py -- atlas <cigla|blok>     -> boja tri zida, 220 px po metru (gore zadnji, dole levi pa desni)
import sys,os,math
HF=os.path.dirname(os.path.abspath(__file__)); t=open(os.path.join(HF,'pecenje.py'),encoding='utf8').read(); t=t[:t.index("if V[0]=='prep': prep()")]
t=t.replace("sta in('dan','tel')","sta in('dan','tel','gol','albgol')").replace("stanje('led' if alb else sta)","stanje(sta if sta=='albgol' else 'led' if alb else sta)").replace("if g=='zid': O['zid_orah']","if g=='zid' and mt: O['zid_orah']")
FAZE=sys.argv[sys.argv.index('--')+1:]; __file__=os.path.join(HF,'pecenje.py'); exec(compile(t,__file__,'exec'))
P=os.path.join(HF,'pek_faze'); os.makedirs(P,exist_ok=True); V=FAZE
for m in bpy.data.materials: M[m.name]=m
M['pliš']=M.get('pliš') or M['plis']
ns={**globals()}; q=open(os.path.join(HF,'vasa.py'),encoding='utf8').read()
import mats
ns.update({k_:getattr(mats,k_) for k_ in dir(mats) if not k_.startswith('__')}); ns['S_']=mats.S; exec(q[:q.index('def vasa')],ns)
def ravan(n,A,B,C,D_,m):   # cetiri temena, uv 0..1
    me=bpy.data.meshes.new(n); me.from_pydata([A,B,C,D_],[],[(0,1,2,3)]); l=me.uv_layers.new(name='LM')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): l.data[i].uv=c
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(m); k.setattrs(o,.4); return o
pre=stanje
def stanje(st,cilj=None):
    if st not in('sun','gol','albgol'): return pre(st,cilj)
    pre('led'); O=bpy.data.objects
    for o in list(O):
        n=o.name.split('.')[0]
        if n in('kla','klizac','l_p') or n=='okvir': o.hide_render=True
    O['sunce'].data.energy=0; O['unutra'].data.energy*=.3; O['ispuna'].data.energy*=.5; O['prednje'].data.energy=250
    s2=bpy.data.lights.new('sunce2','SUN'); s2.energy=4.6; s2.angle=math.radians(1.1); s2.color=(1.,.70,.48); o2=O.new('sunce2',s2); sc.collection.objects.link(o2); o2.rotation_euler=Vector((1.,.46,-.42)).to_track_quat('-Z','Y').to_euler()
    next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND').inputs[1].default_value=.42
    if st!='sun':
        c=M.get('cigla') or ns['cigla'](); M['cigla']=c
        for n in('fotelje','stvari','klupa_a','klupa_b','zid_orah','zid_malter','zid_hrast','sk_do'): O[n].hide_render=True
        for n in('sk_st','sk_de'):
            for i,m in enumerate(O[n].data.materials):
                if m and m.name.startswith('beton'): O[n].data.materials[i]=c
        if 'zadnji' not in O: ravan('zadnji',(0,4.4,0),(6,4.4,0),(6,4.4,2.43),(0,4.4,2.43),c)
        O['zadnji'].hide_render=False
def atlas(v):
    f=os.path.join(P,f'atlas_{v}.npz')
    if os.path.exists(f): return
    m=ns[v](); L=[ravan('a0',(0,4.4,0),(6,4.4,0),(6,4.4,2.45),(0,4.4,2.45),m),ravan('a1',(0,-.2,0),(0,4.4,0),(0,4.4,2.45),(0,-.2,2.45),m),ravan('a2',(6,-.2,0),(6,4.4,0),(6,4.4,2.45),(6,-.2,2.45),m)]; im=slika(2048); sc.cycles.samples=2
    np.savez(f,*[peci1(o,im,True,0)[...,:3].astype('f2') for o in L]); print('PEK atlas',v,flush=True)
if V[0]=='bake': [pek(*j.split()) for j in ' '.join(V[1:]).split(';')]
elif V[0]=='atlas': [atlas(v) for v in V[1:]]
