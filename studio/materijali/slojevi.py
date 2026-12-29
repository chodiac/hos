# „Vasa paleta“ u tri sloja (kamen, zid, tekstil), svaki sa svojom senkom: sl_<materijal>.png. Preskace gotovo.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv+=['--','x'] if '--' not in sys.argv else []; from soba import *; from uzorci import scena,nov,kom
S={'travertin':('travertin',0),'braon':('braon',0),'mermer':('mermer',0),'orah':('walnut',1),'malter':('malter',1),'hrast':('hrast',1),'plis':('pliš',2),'bukle':('bukle2',2),'lan':('lan',2)}
P=[(.17,.22,.014,-.075,.0,0,4),(.085,.27,.012,.045,.005,.0145,-7),(.13,.13,.0,.115,-.055,.034,9)]
for i,(m,j) in S.items():
    f=H+f'/sl_{i}.png'
    if os.path.exists(f): continue
    nov(); scena(640,440,.46,96); s=bpy.context.scene; s.render.film_transparent=True; bpy.ops.mesh.primitive_plane_add(size=3); bpy.context.object.is_shadow_catcher=True; k.setattrs(bpy.context.object,.5); kom(m,*P[j])
    r=s.render; r.image_settings.color_mode='RGBA'; r.filepath=f; bpy.ops.render.render(write_still=True); print('SLOJ',i,flush=True)
