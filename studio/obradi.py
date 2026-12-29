# SLOJ=pla : samo svetlo platna, ostalo se ne dira
# blender -b --factory-startup -P obradi.py -- [grupa...] : pek/*.npy -> pek/web/*.png + svetlo.json
import bpy,sys,os,json,glob,numpy as np
P=os.environ.get('PEKOUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'pek'); W=os.path.join(P,'web'); A=sys.argv[sys.argv.index('--')+1:]
sc=bpy.context.scene; rng=np.random.default_rng(1)
def fill(a,m):
    """popuni prazno izmedju ostrva bojom najblizeg (piramida), da mipmape ne prljaju ivice"""
    lv=[(a*m[...,None],m.astype('f4'))]
    while lv[-1][1].shape[0]%2==0:
        c,w=lv[-1]; f=lambda x:(x[::2,::2]+x[1::2,::2]+x[::2,1::2]+x[1::2,1::2]); lv.append((f(c),f(w)))
    out=lv[-1][0]/np.maximum(lv[-1][1],1e-6)[...,None]
    if len(out)>1: k=lv[-1][1]>0; out[~k]=out[k].mean(0) # 3072 staje na 3 x 3
    for c,w in lv[-2::-1]:
        up=out.repeat(2,0).repeat(2,1); k=np.minimum(w,1)[...,None]; out=np.where(w[...,None]>0,c/np.maximum(w,1e-6)[...,None],up)
    return out
def down(a,n):
    if a.shape[0]*2==n*3: a=a.repeat(2,0).repeat(2,1); return a.reshape(n,3,n,3,3).mean((1,3)) # 3072 -> 2048
    while a.shape[0]>n: a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
    return a
def oidn(a):
    n=a.shape[0]; f=os.path.join(P,'_in.exr'); im=bpy.data.images.new('i',n,n,float_buffer=True,alpha=False); im.colorspace_settings.name='Linear Rec.709'; b=np.ones((n,n,4),'f'); b[...,:3]=a[::-1]; im.pixels.foreach_set(b.ravel()); im.filepath_raw=f; im.file_format='OPEN_EXR'; im.save(); bpy.data.images.remove(im)
    im=bpy.data.images.load(f)  # oznaka prostora boja je u fajlu; ne nametati
    t=bpy.data.node_groups.new('c','CompositorNodeTree'); t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); sc.compositing_node_group=t
    i=t.nodes.new('CompositorNodeImage'); i.image=im; d=t.nodes.new('CompositorNodeDenoise'); o=t.nodes.new('NodeGroupOutput'); t.links.new(i.outputs[0],d.inputs['Image']); t.links.new(d.outputs[0],o.inputs[0])
    if 'HDR' in d.inputs: d.inputs['HDR'].default_value=True
    if not sc.camera: c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c
    sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=sc.render.resolution_y=n; sc.render.resolution_percentage=100; sc.render.use_compositing=True; sc.view_settings.view_transform='Raw'
    s=sc.render.image_settings; s.file_format='OPEN_EXR'; s.color_depth='32'; g=os.path.join(P,'_out.exr'); sc.render.filepath=g; bpy.ops.render.render(write_still=True)
    r=bpy.data.images.load(g); r.colorspace_settings.name='Linear Rec.709'; b=np.empty(n*n*4,'f'); r.pixels.foreach_get(b); bpy.data.images.remove(r); bpy.data.images.remove(im); bpy.data.node_groups.remove(t); return b.reshape(n,n,4)[::-1,:,:3]
def png(name,a):
    n=a.shape[0]; im=bpy.data.images.new('o',a.shape[1],n,alpha=False); im.colorspace_settings.name='Non-Color'; b=np.ones((n,a.shape[1],4),'f'); q=np.clip(np.floor(a*255+rng.random(a.shape[:2])[...,None]),0,255)/255; b[...,:3]=q[::-1]; im.pixels.foreach_set(b.ravel()); im.filepath_raw=os.path.join(W,name+'.png'); im.file_format='PNG'; im.save(); bpy.data.images.remove(im)
# logaritamski zapis: ravnomeran korak od senke do sunca; isto dek() u sejderi.ts
kod=lambda x,M:np.clip(np.log2(np.maximum(x,0)/.004+1)/np.log2(M/.004+1),0,1)
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
J=os.path.join(W,'svetlo.json'); info=json.load(open(J)) if os.path.exists(J) else {}
for g in [x for x in A if x!='proba'] if A else sorted({os.path.basename(f)[:-8] for f in glob.glob(P+'/*_alb.npy')}):
    sv=g.startswith('pod') and not os.environ.get('PODALB'); ab=None
    # NIJANSA=1: tamne boje zadrze ton (biblioteka); ALB=1: samo mape boje
    if not sv: al=np.load(f'{P}/{g}_alb.npy').astype('f4'); m=al[...,3]>.5; m&=al[...,:3].sum(-1)>=0; ab=fill(al[...,:3],m); ab=np.maximum(ab*np.maximum(1,.03/np.maximum(ab.max(-1,keepdims=True),1e-4)),.002) if os.environ.get('NIJANSA') else np.maximum(ab,.03); os.environ.get('SLOJ') or png(g+'_alb',srgb(ab))
    if os.environ.get('ALB'): continue
    for w in([os.environ['SLOJ']] if os.environ.get('SLOJ') else ('dan','led','pla')):
        f=f'{P}/{g}_{w}.npy'
        if not os.path.exists(f): continue
        c=np.load(f).astype('f4'); n=c.shape[0]; mm=c[...,3]>.5; L=c[...,:3]
        if not sv: L=L/down(ab,n)[-n:] if ab.shape[0]>=n else L/ab.repeat(n//ab.shape[0],0).repeat(n//ab.shape[0],1)
        if g=='stolica' and w=='dan':
            # senka na skoljci: hladna svetlost neba je bojila krem u sivo; ton se delimicno greje, jacina i sunce ostaju
            y=(L*[.2126,.7152,.0722]).sum(-1,keepdims=True); k=.62*(1-np.clip((y-.6)/1.2,0,1)); L=(L*(1-k)+y*np.array([1.16,.985,.80],'f4')*k).astype('f4')
        if g=='stolica':
            # noge od oraha: AgX na jakom suncu vuce drvo u narandzasto, pa mu se spusta crvena
            o=al[...,:3]; y=(o*[.2126,.7152,.0722]).sum(-1); dr=((y>.004)&(y<.14)&(o[...,0]>o[...,2]*1.8))[...,None]; L=np.where(dr,L*np.array([.52,.66,.84],'f4'),L).astype('f4')
        L=np.minimum(L,np.percentile(L[mm],99.95)*1.5) if mm.any() else L
        L=np.maximum(oidn(fill(L,mm)),0); M=min(float(np.percentile(L[mm],99.97)),16.); png(f'{g}_{w}',kod(L,M)); info.setdefault(g,{})[w]=round(M,4); print('OBR',g,w,n,'max',round(M,3),'maska',round(float(mm.mean()),2),flush=True)
json.dump(info,open(J,'w'),indent=1)
if os.path.exists(P+'/proba.npy') and (not A or 'proba' in A):
    a=np.load(P+'/proba.npy').astype('f4')[...,:3]; M=float(np.percentile(a,99.9)); info['proba']={'dan':round(M,3)}; png('proba',kod(a,M)); json.dump(info,open(J,'w'),indent=1)
