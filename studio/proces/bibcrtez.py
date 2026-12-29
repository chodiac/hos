# crtez biblioteke tacno iz mesta kamere (tangens ugla: s x +-.8, y -.62..+.46; t x +-.44), za prelaz na papir
# blender -b ../materijali/pek/<r>/pek.blend -P bibcrtez.py -- <s|t>  -> bib_<r>_ivice.png ; posle: python bibcrtez.py
import sys,os
try: import bpy
except ImportError: bpy=None
X={'s':.80,'t':.44}; Y0,Y1=-.62,.46
if bpy:
    D=os.path.dirname(os.path.abspath(__file__)); r=sys.argv[-1]; s=bpy.context.scene; o=bpy.data.objects['stanica']; c=o.data; x=X[r]; W=2048 if r=='s' else 1200; H=round(W*(Y1-Y0)/(2*x))
    c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.lens=18/x; c.shift_x=0; c.shift_y=(Y0+Y1)/2/(2*x); s.camera=o
    m=bpy.data.materials.new('iv'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); n=t.nodes.new; g=n('ShaderNodeNewGeometry'); a=n('ShaderNodeAttribute'); a.attribute_name='rnd'; q=n('ShaderNodeObjectInfo'); v=n('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=(.3,.3,.3); v.inputs[2].default_value=(.35,.35,.35); w=n('ShaderNodeVectorMath'); w.operation='MULTIPLY_ADD'; w.inputs[1].default_value=(.22,.13,.3); e=n('ShaderNodeEmission'); u=n('ShaderNodeOutputMaterial')
    t.links.new(g.outputs['Normal'],v.inputs[0]); t.links.new(a.outputs['Fac'],w.inputs[0]); t.links.new(v.outputs[0],w.inputs[2]); t.links.new(w.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],u.inputs[0])
    for b in bpy.data.objects:
        if b.type=='LIGHT': b.hide_render=True
        elif b.type=='MESH': b.data.materials.clear(); b.data.materials.append(m); b.data.polygons.foreach_set('material_index',[0]*len(b.data.polygons)); b.hide_render=b.name in('zid_malter','zid_hrast','podsv')
    v=s.view_settings; v.view_transform='Raw'; v.look='None'; v.exposure=0; s.cycles.use_denoising=False; s.cycles.samples=32; s.cycles.max_bounces=0; k=s.render; k.resolution_x,k.resolution_y,k.resolution_percentage=W,H,100; k.image_settings.file_format='PNG'; k.image_settings.color_depth='16'; k.filepath=os.path.join(D,f'bib_{r}_ivice.png'); bpy.ops.render.render(write_still=True); print('SLIKA',r,W,H)
else:
    import cv2,numpy as np
    for r in 'st':
        a=cv2.imread(f'bib_{r}_ivice.png',-1)[...,:3].astype('f4')/65535; g=np.zeros(a.shape[:2],'f4')
        for c in range(3): g=np.maximum(g,np.maximum(np.abs(cv2.Sobel(a[...,c],cv2.CV_32F,1,0,scale=.25)),np.abs(cv2.Sobel(a[...,c],cv2.CV_32F,0,1,scale=.25))))
        l=np.clip((g-.02)/.06,0,1); l=np.clip(cv2.GaussianBlur(l,(0,0),.8)*1.15,0,1); cv2.imwrite(f'bib_{r}.png',(l*255).astype('u1'))
        for q,k in(('hd',1),('sd',2)): cv2.imwrite(f'../../public/3d/{q}/bib/{r}_crtez.webp',cv2.resize((l*255).astype('u1'),None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,84])
