# blender -b pek/<r>/pek.blend -P crtez.py -- s|t : biblioteka kako se vidi kroz platno sa stanice Projekti, za crtez pre ulaska -> crtez_<r>.png
import bpy,sys,os
r=sys.argv[-1]; H=os.path.dirname(os.path.abspath(__file__)); sc=bpy.context.scene
p,c={'s':((1.13,.15,.96),(.6,4.262,1.21)),'t':((1.12,-.75,.95),(1.12,4.262,1.21))}[r]; W=1.976; d=c[1]-p[1]
q=sc.camera; q.location=p; q.data.lens=36*d/W; q.data.shift_x=(c[0]-p[0])/W; q.data.shift_y=(c[2]-p[2])/W; q.data.clip_start=d
m=bpy.data.materials.new('iv'); t=m.node_tree if m.node_tree else (setattr(m,'use_nodes',True) or m.node_tree); t.nodes.clear(); N=t.nodes.new
g=N('ShaderNodeNewGeometry'); a=N('ShaderNodeSeparateXYZ'); b=N('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Normal'],a.inputs[0]); t.links.new(g.outputs['Position'],b.inputs[0]); co=N('ShaderNodeCombineXYZ')
for i,(src,k,o) in enumerate(((a.outputs[0],.5,.5),(a.outputs[2],.5,.5),(b.outputs[1],.3,-1.95))): x=N('ShaderNodeMath'); x.operation='MULTIPLY_ADD'; x.inputs[1].default_value=k; x.inputs[2].default_value=o; t.links.new(src,x.inputs[0]); t.links.new(x.outputs[0],co.inputs[i])
e=N('ShaderNodeEmission'); u=N('ShaderNodeOutputMaterial'); t.links.new(co.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],u.inputs[0]); bpy.context.view_layer.material_override=m
for o in bpy.data.objects:
    if o.type=='LIGHT' or o.name in('podsv','zid_malter','zid_hrast'): o.hide_render=True
sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.view_settings.exposure=0; sc.cycles.use_denoising=False; sc.cycles.samples=16; s=sc.render; s.resolution_x,s.resolution_y,s.resolution_percentage=2100,1441,100; s.image_settings.file_format='PNG'; s.image_settings.color_depth='16'; s.filepath=os.path.join(H,f'ivice_{r}.png'); bpy.ops.render.render(write_still=True)
