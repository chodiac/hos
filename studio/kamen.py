# blender -b --factory-startup -P kamen.py -- <rez> <izlaz.png> : tabla toplog braon kamena, 2.8 x 2.8 m
import bpy,sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mats import *
def kamen():
    g=G('kamen'); x,y,z=g.xyz(g.P())
    # slojevi leze koso; sve je jedva iskrivljeno, kao talog
    a=math.radians(24); u=x*math.cos(a)+y*math.sin(a); v=y*math.cos(a)-x*math.sin(a)
    w1=g.noise(g.vec(x*1.1,y*1.1,3.),1.,5.,.55)-.5; w2=g.noise(g.vec(x*1.1,y*1.1,9.),1.,5.,.55)-.5; w3=g.noise(g.vec(x*9.,y*9.,5.),1.,4.,.6)-.5
    U=u+w1*.55+w3*.030; V=v+w2*.55+w3*.030
    sloj=g.noise(g.vec(U*.9,V*4.2,1.),1.,7.,.60); obl=g.noise(g.vec(U*2.3,V*3.4,7.),1.,8.,.62)
    zrno=g.noise(g.vec(x*170.,y*170.,1.),1.,3.,.65); kri=g.noise(g.vec(x*46.,y*46.,2.),1.,4.,.7)
    sit=g.noise(g.vec(x*620.,y*620.,6.),1.,2.,.6)
    t=(sit-.5)*.16+sloj*.50+obl*.36+(kri-.5)*.24+(zrno-.5)*.22+.07
    col=g.ramp(t,[(.33,'#54402F'),(.45,'#6A5240'),(.54,'#7C624C'),(.66,'#927660')])
    def zila(nx,ny,sd,mm,m0,m1,dist=.0):
        # rastojanje do zile u metrima: |n-.5| / nagib, pa je sirina stvarna i nema mrlja
        f=lambda du,dv:g.noise(g.vec((U+du)*nx,(V+dv)*ny,sd),1.,3.,.45,dist)
        n=f(0.,0.); h=.004; gu=(f(h,0.)-n)/h; gv=(f(0.,h)-n)/h; d=(n-.5).absv()/((gu*gu+gv*gv).sqrt()+.12)
        mk=g.smooth(g.noise(g.vec(U*1.3,V*2.2,sd+20.),1.,3.,.6),m0,m1); de=g.noise(g.vec(U*7.,V*7.,sd+9.),1.,2.,.5); ww=mk*mm*.001*(de*2.2-.1)+.0004
        return (1-g.smooth(d/ww,.25,1.15))*mk
    A=zila(.55,2.1,11.,5.6,.47,.68); B=zila(1.5,4.6,31.,2.2,.50,.68); C=zila(3.6,8.5,51.,1.6,.52,.68,.4)
    # lom: tanke zile po ivicama komada
    e=g.voro(g.vec(U*2.1,V*3.6,0.),1.,'DISTANCE_TO_EDGE'); em=g.smooth(g.noise(g.vec(x*1.7,y*1.7,40.),1.,3.,.6),.50,.66); E=(1-g.smooth(e,.001,.010))*em
    oreol=(1-g.smooth((g.noise(g.vec(U*.55,V*2.1,11.),1.,3.,.45)-.5).absv(),.0,.055))*g.smooth(sloj,.35,.6)
    col=g.mix(col,'#A3876C',oreol*.20)
    col=g.mix(col,'#C9AE90',A*.80); col=g.mix(col,'#B99C7E',B*.55); col=g.mix(col,'#3A2A1E',C*.45); col=g.mix(col,'#C2A587',E*.36)
    return g,col
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]; rez=int(a[0]); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=4
    g,col=kamen(); n=g.n('ShaderNodeEmission'); g.link(col,n.inputs[0]); m=g.done(n.outputs[0]); im=bpy.data.images.new('k',rez,rez,float_buffer=True); im.colorspace_settings.name='Non-Color'; q=g.n('ShaderNodeTexImage'); q.image=im; g.t.nodes.active=q
    bpy.ops.mesh.primitive_plane_add(size=2.8); o=bpy.context.object; o.data.materials.append(m); sc.render.bake.margin=0; bpy.ops.object.bake(type='EMIT'); b=np.empty(rez*rez*4,'f'); im.pixels.foreach_get(b); b=np.clip(b.reshape(rez,rez,4)[::-1,:,:3],0,1); s=np.where(b<=.0031308,b*12.92,1.055*np.maximum(b,1e-9)**(1/2.4)-.055)
    np.save(a[1]+'.npy',np.floor(s*255+np.random.default_rng(1).random((rez,rez,1))).clip(0,255).astype('u1')); print('KAMEN',b.mean((0,1)))
