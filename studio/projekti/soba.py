# blender -b ../kuca.blend -P soba.py -- <kadar> <sloj dan|led|SLIKA.png> <out> w h spp   : slojevi svetla za skicu sekcije Projekti (kuca.blend se ne snima)
import bpy,sys,os,math
A=sys.argv[sys.argv.index('--')+1:]; kad,sloj,out,w,h,spp=A[:6]; sc=bpy.context.scene
KAD={'sirok':((-.42,6.25,1.46),0,27,(.0,-.015)),'telefon':((-.95,5.35,1.45),0,36,(0,-.15))}
p,yaw,mm,sh=KAD[kad]; c=bpy.data.cameras.new('pr'); c.lens=mm; c.sensor_width=36; c.shift_x,c.shift_y=sh; c.clip_start=.05
if kad=='telefon': c.sensor_fit='VERTICAL'; c.sensor_height=36
o=bpy.data.objects.new('pr',c); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(math.pi/2,0,math.radians(yaw)); sc.camera=o
for l in bpy.data.objects:
    if l.type=='LIGHT':
        sun=l.name=='sunce' or l.name.startswith('portal'); l.hide_render= sloj not in('dan','led') or (sloj=='dan')!=sun
if sloj!='dan': sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
if sloj!='led':
    for m in('led','bulb'):
        for n in bpy.data.materials[m].node_tree.nodes:
            if n.type=='EMISSION': n.inputs[1].default_value=0
s=[x for x in bpy.data.objects if x.name.startswith('slika')][0]; m=bpy.data.materials.new('platno'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.02,.018,.016,1); b.inputs['Roughness'].default_value=.6
if sloj not in('dan','led'):
    im=t.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath(sloj)); im.extension='EXTEND'; g=t.nodes.new('ShaderNodeNewGeometry'); mp=t.nodes.new('ShaderNodeMapping'); mp.vector_type='TEXTURE'; mp.inputs['Location'].default_value=(-1.938,1.032,0); mp.inputs['Scale'].default_value=(1.976,1.356,1)
    sx=t.nodes.new('ShaderNodeSeparateXYZ'); cx=t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(g.outputs['Position'],sx.inputs[0]); t.links.new(sx.outputs[0],cx.inputs[0]); t.links.new(sx.outputs[2],cx.inputs[1]); t.links.new(cx.outputs[0],mp.inputs[0]); t.links.new(mp.outputs[0],im.inputs[0]); t.links.new(im.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.
s.data.materials.clear(); s.data.materials.append(m)
r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=int(w),int(h),100; sc.cycles.samples=int(spp); q=r.image_settings; q.file_format='OPEN_EXR'; q.color_depth='16'; r.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True); print('SLOJ',out)
