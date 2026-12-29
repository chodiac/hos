# devet uzoraka (kvadrat) i slozena paleta sa providnom pozadinom
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from soba import *
def scena(w,h,sc_,spp=64):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=sc_; o=bpy.data.objects.new('c',c); s.collection.objects.link(o); o.location=(0,0,2); s.camera=o; s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=spp; s.view_settings.exposure=.35
    k.area('sv',(-.9,.7,.9),(.7,.7),17,(1.,.90,.78)).rotation_euler=(Vector((0,0,0))-Vector((-.9,.7,.9))).to_track_quat('-Z','Y').to_euler()
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.24,.18,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.45
def nov(): bpy.ops.wm.read_factory_settings(use_empty=True); k.setup(); M.clear(); materijali()
def kom(m,w,h,t,x=0,y=0,z=0,rot=0,oseb=None):
    if m=='hrast':
        n=round(w/.022); obs=[k.box('q',(-w/2,-h/2,0),(w/2,h/2,t*.5),m,0)]
        for i in range(n): obs.append(k.box('q',(-w/2+i*w/n+.001,-h/2,0),(-w/2+(i+1)*w/n-.001,h/2,t),m,.006,5))
        o=k.join(obs,'q')
    elif m in('pliš','bukle2','lan'):
        bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=120,y_segments=120,size=.5)
        for v in bm.verts: X,Y_=v.co.x,v.co.y; v.co=Vector((X*w+.002*mn.noise(Vector((Y_*30,1,0))),Y_*h+.002*mn.noise(Vector((X*30,4,0))),t+.010*mn.noise(Vector((X*2.4+Y_*1.6,Y_*1.1,2)))+.0015*mn.noise(Vector((X*9,Y_*9,2)))))
        o=k.finish(bm,'q',m,smooth=0); o.data.shade_smooth(); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.004
    else: o=k.box('q',(-w/2,-h/2,0),(w/2,h/2,t),m,.0015)
    # drvo ide godovima po dugoj strani: tekstura prati lokalno z, pa se koordinate okrecu
    if m in('walnut','hrast','travertin','malter','mermer'):
        o.data.transform(Matrix.Rotation(math.pi/2,4,'X')); B=Matrix.Rotation(-math.pi/2,4,'X')
    else: B=Matrix()
    o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rot),4,'Z')@B; return o
if __name__=='__main__':
    Z=['walnut','malter','hrast','travertin','braon','mermer','pliš','bukle2','lan']; I=['orah','malter','hrast','travertin','braon','mermer','plis','bukle','lan']; s=lambda:bpy.context.scene
    for m,i in (zip(Z,I) if 'sve' in A else ()):
        nov(); scena(240,240,.15,48); kom(m,.2,.2,.012); s().view_settings.exposure+=.9 if m in('pliš','lan') else 0; s().render.filepath=H+f'/u_{i}.png'; bpy.ops.render.render(write_still=True)
    for n,(a,b,c) in [q for q in dict(A=('walnut','travertin','pliš'),B=('hrast','travertin','pliš'),C=('malter','mermer','lan'),E=('malter','travertin','pliš')).items() if 'sve' in A or q[0] in A]:
        nov(); scena(640,440,.46,96); s().render.film_transparent=True; bpy.ops.mesh.primitive_plane_add(size=3); bpy.context.object.is_shadow_catcher=True; k.setattrs(bpy.context.object,.5)
        kom(b,.17,.22,.014,-.075,.0,0,4); kom(a,.085,.27,.012,.045,.005,.0145,-7); kom(c,.13,.13,.0,.115,-.055,.034,9)
        r=s().render; r.image_settings.color_mode='RGBA'; r.filepath=H+f'/paleta_{n}.png'; bpy.ops.render.render(write_still=True)
    print('SLIKA uzorci')
