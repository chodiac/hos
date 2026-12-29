# uzorak oraha za dugme: ravna daska pod mekim svetlom
import bpy,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kuca as k
bpy.ops.wm.read_factory_settings(use_empty=True); k.setup(); k.mats()
k.box('d',(-.3,0,-.1),(.3,.02,.1),'walnut_x',0,rnd=.37,cen=0.)
k.area('s',(-.6,-1.2,.9),(1,1),14,(1,.9,.78)).rotation_euler=(.95,0,-.45)
c=k.cam('c',(0,-1,0),(0,1,0),90); s=bpy.context.scene; s.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=.34; s.render.resolution_x=640; s.render.resolution_y=160; s.cycles.samples=32; s.view_settings.exposure=.2
s.render.filepath=sys.argv[-1]; bpy.ops.render.render(write_still=True)
