# Materijali za HOS kucu. Mali DSL nad shader nodovima, sve proceduralno (bez skidanja tekstura).
import bpy

def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)

class G:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True
        s.t=s.m.node_tree; s.t.nodes.clear()
        s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s,typ,**k):
        n=s.t.nodes.new(typ)
        for a,b in k.items(): setattr(n,a,b)
        return n
    def link(s,a,b): s.t.links.new(a.s if isinstance(a,S) else a,b)
    def put(s,sock,v):
        if isinstance(v,S): s.t.links.new(v.s,sock)
        else:
            if hasattr(sock.default_value,'__len__') and not hasattr(v,'__len__'): v=[v]*len(sock.default_value)
            sock.default_value=v
    def math(s,op,a,b=0.,c=None,clamp=False):
        n=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); s.put(n.inputs[0],a); s.put(n.inputs[1],b)
        if c is not None: s.put(n.inputs[2],c)
        return S(s,n.outputs[0])
    def P(s):
        return S(s,s.n('ShaderNodeTexCoord').outputs['Object'])
    def xyz(s,v):
        n=s.n('ShaderNodeSeparateXYZ'); s.link(v,n.inputs[0]); return [S(s,o) for o in n.outputs]
    def vec(s,x,y,z):
        n=s.n('ShaderNodeCombineXYZ')
        for i,v in enumerate((x,y,z)): s.put(n.inputs[i],v)
        return S(s,n.outputs[0])
    def attr(s,name):
        n=s.n('ShaderNodeAttribute',attribute_name=name); return S(s,n.outputs['Fac'])
    def noise(s,v,scale=1.,detail=4.,rough=.5,dist=0.):
        n=s.n('ShaderNodeTexNoise'); s.link(v,n.inputs['Vector'])
        for k,x in (('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',dist)): s.put(n.inputs[k],x)
        return S(s,n.outputs[0])
    def voro(s,v,scale=1.,feature='F1',out='Distance'):
        n=s.n('ShaderNodeTexVoronoi',feature=feature); s.link(v,n.inputs['Vector']); s.put(n.inputs['Scale'],scale)
        return S(s,n.outputs[out])
    def ramp(s,f,stops,interp='LINEAR'):
        n=s.n('ShaderNodeValToRGB'); s.put(n.inputs[0],f); e=n.color_ramp.elements; n.color_ramp.interpolation=interp
        while len(e)<len(stops): e.new(.5)
        for el,(p,c) in zip(e,stops):
            el.position=p; el.color=lin(c) if isinstance(c,str) else ((c,c,c,1) if not hasattr(c,'__len__') else c)
        return S(s,n.outputs[0])
    def smooth(s,f,a,b):
        n=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.put(n.inputs[0],f); s.put(n.inputs[1],a); s.put(n.inputs[2],b)
        return S(s,n.outputs[0])
    def mix(s,a,b,f,mode='MIX'):
        n=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.put(n.inputs[0],f)
        for i,v in ((6,a),(7,b)):
            if isinstance(v,str): v=lin(v)
            s.put(n.inputs[i],v)
        return S(s,n.outputs[2])
    def bump(s,h,dist=.001,strength=1.,normal=None):
        n=s.n('ShaderNodeBump'); s.put(n.inputs['Height'],h); s.put(n.inputs['Distance'],dist); s.put(n.inputs['Strength'],strength)
        if normal is not None: s.link(normal,n.inputs['Normal'])
        return S(s,n.outputs[0])
    def bsdf(s,**k):
        n=s.n('ShaderNodeBsdfPrincipled')
        for a,v in k.items():
            a=a.replace('_',' ')
            if isinstance(v,str): v=lin(v)
            if a in ('Normal',): s.link(v,n.inputs[a])
            else: s.put(n.inputs[a],v)
        return n.outputs[0]
    def done(s,sh):
        s.link(sh,s.out.inputs[0]); return s.m

class S:
    def __init__(s,g,sock): s.g=g; s.s=sock
    def __add__(s,o): return s.g.math('ADD',s,o)
    __radd__=__add__
    def __sub__(s,o): return s.g.math('SUBTRACT',s,o)
    def __rsub__(s,o): return s.g.math('SUBTRACT',o,s)
    def __mul__(s,o): return s.g.math('MULTIPLY',s,o)
    __rmul__=__mul__
    def __truediv__(s,o): return s.g.math('DIVIDE',s,o)
    def __pow__(s,o): return s.g.math('POWER',s,o)
    def fract(s): return s.g.math('FRACT',s)
    def sin(s): return s.g.math('SINE',s)
    def sqrt(s): return s.g.math('SQRT',s)
    def absv(s): return s.g.math('ABSOLUTE',s)

def wood(name,dark,mid,light,axis='z',ring=.0065,rough=.42,coat=.0,figure=1.,spec=.45):
    """Drvo secano iz zamisljenog debla: godovi su prstenovi, pa se 'katedrale' javljaju same."""
    g=G(name); x,y,z=g.xyz(g.P()); r=g.attr('rnd')
    if axis=='z': u,l=x+y,z
    elif axis=='x': u,l=y+z,x
    else: u,l=x+z,y
    l=l+r*37.; uu=u+r*13.
    wob=g.noise(g.vec(uu*2.2,r*50.,l*.55),1.,3.,.5)-.5
    fine=g.noise(g.vec(uu*22.,r*50.,l*1.6),1.,3.,.55)-.5
    # srce daske: slucajan pomak po dasci (atribut c = lokalna sredina)
    off=g.attr('cen')
    ul=u-off+(r-.5)*.12+(wob*.11*figure)
    d=(l*.021).sin()*.10+.075+wob*.09*figure+fine*.007
    rad=(ul*ul+d*d).sqrt()
    f=(rad/ring).fract()
    late=g.ramp(f,[(0,.15),(.55,.35),(.86,.95),(.94,1.),(1.,.12)])
    pores=g.noise(g.vec(uu*420.,r*9.,l*9.),1.,2.,.6)
    pore=g.smooth(pores,.60,.72)
    fib=g.noise(g.vec(uu*160.,r*9.,l*3.),1.,3.,.6)
    big=g.noise(g.vec(uu*3.,r*70.,l*.5),1.,4.,.6)
    t=late*.42+fib*.30+big*.45-.12+(r-.5)*.20
    col=g.ramp(t,[(.18,light),(.48,mid),(.80,dark)])
    col=g.mix(col,dark,pore*.55)
    h=(1-pore)*.6+fib*.4-late*.15
    return g.done(g.bsdf(Base_Color=col,Roughness=(fib*.16)+(rough-.08)+pore*.12,Normal=g.bump(h,.00035,.55),
        Coat_Weight=coat,Coat_Roughness=.35,Specular_IOR_Level=spec))

def travertine(name,c0,c1,c2,band='z',rough=.36,pores=1.,vein=9.):
    """Travertin: talozni slojevi + izduzene pore koje prate slojeve."""
    g=G(name); x,y,z=g.xyz(g.P()); r=g.attr('rnd'); o=r*41.
    a,b,l={'z':(x,y,z),'x':(y,z,x),'y':(x,z,y)}[band]
    warp=(g.noise(g.vec(a*1.3+o,b*1.3,l*1.6),1.,5.,.6)-.5)*.22
    ll=l+warp+o
    lay=g.noise(g.vec(a*1.5+o,b*1.5,ll*vein),1.,6.,.66)
    lay2=g.noise(g.vec(a*7.+o,b*7.,ll*48.),1.,5.,.65)
    cloud=g.noise(g.vec(a*3.2+o,b*3.2,ll*4.5),1.,8.,.68)
    t=lay*.40+lay2*.20+cloud*.52-.06+(r-.5)*.07
    col=g.ramp(t,[(.30,c0),(.50,c1),(.68,c2)])
    p1=g.noise(g.vec(a*22.+o,b*22.,ll*95.),1.,3.,.55)
    p2=g.noise(g.vec(a*70.+o,b*70.,ll*190.),1.,2.,.5)
    zone=g.smooth(lay,.44,.60)
    pit=g.math('MAXIMUM',g.smooth(p1,.655,.70)*zone,g.smooth(p2,.70,.75)*.7)*pores
    col=g.mix(col,c0,pit*.75); col=g.mix(col,(.05,.035,.022,1),pit*.45)
    micro=g.noise(g.P(),260.,3.,.6)
    h=(1-pit)+micro*.03
    return g.done(g.bsdf(Base_Color=col,Roughness=(cloud*.18)+(rough-.09)+pit*.4,Normal=g.bump(h,.0016,.7),Specular_IOR_Level=.5))

def limewash(name,c0,c1,c2,rough=.86,amp=1.):
    """Krecni premaz nanosen cetkom: oblaci, ukrsteni potezi, sitno zrno."""
    g=G(name); P=g.P(); x,y,z=g.xyz(P); u=x+y
    big=g.noise(P,.9,6.,.62,.6); mid=g.noise(P,3.6,6.,.65,1.2)
    s1=g.noise(g.vec(u*9.+z*8.,0.,(u-z)*1.7),1.,4.,.6); s2=g.noise(g.vec((u-z)*9.,4.,(u+z)*1.6),1.,4.,.6)
    t=big*.55+mid*.33+s1*.16+s2*.16-.10
    col=g.ramp(t,[(.32,c0),(.5,c1),(.70,c2)])
    grain=g.noise(P,420.,3.,.6); tro=g.noise(P,26.,5.,.6)
    h=s1*.5+s2*.5+tro*.5+grain*.10
    return g.done(g.bsdf(Base_Color=col,Roughness=rough,Normal=g.bump(h,.0035*amp,.55),Specular_IOR_Level=.3))

def velvet(name,c,c2,sheen=1.):
    g=G(name); P=g.P()
    nap=g.noise(P,7.,5.,.6,1.); nf=g.noise(P,900.,2.,.6); n2=g.noise(P,38.,4.,.6)
    lw=g.n('ShaderNodeLayerWeight'); g.put(lw.inputs[0],.42); face=S(g,lw.outputs['Facing'])
    col=g.mix(c,c2,g.smooth(nap*.45+n2*.12+face*.55,.30,1.05))
    col=g.mix(col,(0,0,0,1),(1-nf)*.32)
    return g.done(g.bsdf(Base_Color=col,Roughness=.82,Sheen_Weight=sheen,Sheen_Roughness=.32,Sheen_Tint=c2,
        Specular_IOR_Level=.15,Normal=g.bump(nap*.5+n2*.35+nf*.15,.0022,.5)))

def boucle(name,c0,c1,scale=260.,dist=.0022,sheen=.35):
    g=G(name); P=g.P()
    w=g.noise(P,60.,3.,.6)
    v=g.voro(P,scale); v2=g.voro(P,scale*.53)
    h=(1-v)*.6+(1-v2)*.55+w*.3
    col=g.mix(c0,c1,g.smooth(h,.45,1.05))
    return g.done(g.bsdf(Base_Color=col,Roughness=.95,Sheen_Weight=sheen,Sheen_Roughness=.5,Specular_IOR_Level=.12,Normal=g.bump(h,dist,.9)))

def bukle(name,duboko,srednje,vrh):
    """Bukle: uvijene petlje 5-8 mm iz iskrivljenih celija, sa vlaknom preko njih. Udubljenja su tamnija, vrhovi mat."""
    g=G(name); P=g.P(); x,y,z=g.xyz(P)
    k=[g.noise(g.vec(x+i*3.1,y+i*1.7,z),110.,3.,.6)-.5 for i in range(3)]; q=g.vec(x+k[0]*.018,y+k[1]*.018,z+k[2]*.018)
    # petlje prediva: grebeni iskrivljenog suma (meke niti), ne celije; preko njih sitno vlakno
    n1=1-(g.noise(q,92.,2.,.5)-.5).absv()*5.; n2=1-(g.noise(g.vec(x+k[1]*.02+7.,y+k[2]*.02,z+k[0]*.02),150.,2.,.5)-.5).absv()*5.; vl=g.noise(q,620.,3.,.65); ob=g.noise(P,9.,4.,.55)
    h=g.math('MAXIMUM',n1,n2*.86,clamp=True)*.72+(vl-.5)*.46+.10
    col=g.ramp(h+(ob-.5)*.12,[(.12,duboko),(.48,srednje),(.86,vrh)])
    return g.done(g.bsdf(Base_Color=col,Roughness=1.,Sheen_Weight=.10,Sheen_Roughness=.6,Sheen_Tint=srednje,Specular_IOR_Level=.0,Normal=g.bump(h,.0062,.9)))

def linen(name,c0,c1,thr=900.):
    g=G(name); P=g.P(); x,y,z=g.xyz(P)
    n=g.noise(P,55.,4.,.6)*.004
    a=((x+n)*thr).sin(); b=((y+z+n)*thr).sin()
    slub=g.noise(g.vec(x*14.,y*300.,z*300.),1.,3.,.6); slub2=g.noise(g.vec(x*300.,y*14.,z*14.),1.,3.,.6)
    h=a*b*.25+slub*.5+slub2*.5
    return g.done(g.bsdf(Base_Color=g.mix(c0,c1,g.smooth(h,.2,.8)),Roughness=.92,Sheen_Weight=.25,Sheen_Roughness=.5,Specular_IOR_Level=.15,Normal=g.bump(h,.0008,.7)))

def plain(name,c,rough=.5,metal=0.,bump=0.,scale=60.,coat=0.,var=.0,spec=.5):
    g=G(name); P=g.P(); k=dict(Base_Color=c,Roughness=rough,Metallic=metal,Coat_Weight=coat,Coat_Roughness=.12,Specular_IOR_Level=spec)
    n=g.noise(P,scale,5.,.6)
    if var: k['Base_Color']=g.mix(c,(0,0,0,1),g.smooth(g.noise(P,scale*.2,5.,.6),.35,.8)*var); k['Roughness']=n*.2+(rough-.1)
    if bump: k['Normal']=g.bump(n,bump,.7)
    return g.done(g.bsdf(**k))

def leather(name,c,rough=.42):
    g=G(name); P=g.P(); v=g.voro(P,520.,'DISTANCE_TO_EDGE'); n=g.noise(P,9.,5.,.6)
    col=g.mix(c,(0,0,0,1),(1-g.smooth(n,.25,.6))*.45)
    return g.done(g.bsdf(Base_Color=col,Roughness=n*.2+(rough-.1),Normal=g.bump(g.smooth(v,0.,.10),.00025,.6),Specular_IOR_Level=.5))

def glass(name,tint,rough=0.,ior=1.5):
    g=G(name)
    return g.done(g.bsdf(Base_Color=tint,Roughness=rough,IOR=ior,Transmission_Weight=1.))

def sheer(name,c=(.80,.74,.66,1),opac=.62):
    g=G(name); P=g.P(); x,y,z=g.xyz(P)
    w=g.noise(g.vec(y*700.,x*700.,z*24.),1.,2.,.6)*.5+g.noise(g.vec(y*24.,x*24.,z*700.),1.,2.,.6)*.5
    tr=g.n('ShaderNodeBsdfTranslucent'); g.put(tr.inputs[0],c); di=g.n('ShaderNodeBsdfDiffuse'); g.put(di.inputs[0],c)
    m=g.n('ShaderNodeMixShader'); g.put(m.inputs[0],.45); g.link(tr.outputs[0],m.inputs[1]); g.link(di.outputs[0],m.inputs[2])
    tp=g.n('ShaderNodeBsdfTransparent'); m2=g.n('ShaderNodeMixShader')
    g.put(m2.inputs[0],g.math('ADD',(w-.5)*.9,opac,clamp=True)); g.link(tp.outputs[0],m2.inputs[1]); g.link(m.outputs[0],m2.inputs[2])
    return g.done(m2.outputs[0])

def emit(name,c,s):
    g=G(name); n=g.n('ShaderNodeEmission'); g.put(n.inputs[0],lin(c) if isinstance(c,str) else c); g.put(n.inputs[1],s); return g.done(n.outputs[0])

def painting(name,seed=0.):
    """Apstraktna slika (nasa, privremena): rdja, umbra, oker, sa pastom i curenjem."""
    g=G(name); x,y,z=g.xyz(g.P()); u=x+y+seed; 
    drip=g.noise(g.vec(u*7.,seed,z*.55),1.,6.,.68,.5); cl=g.noise(g.vec(u*1.5,seed+3.,z*1.1),1.,7.,.68,1.4)
    scr=g.noise(g.vec(u*3.,seed+9.,z*70.),1.,4.,.7); fine=g.noise(g.vec(u*30.,seed,z*22.),1.,6.,.75)
    t=cl*.74+drip*.34+(scr-.5)*.09+(fine-.5)*.11-.05
    col=g.ramp(t,[(.30,'#0E0A08'),(.42,'#22160F'),(.51,'#3D2719'),(.59,'#653F28'),(.66,'#8D6A49'),(.75,'#B5A088')])
    dark=g.smooth(g.noise(g.vec(u*.9,seed+20.,z*.35),1.,5.,.6,.8),.47,.60)
    col=g.mix(col,'#140C08',dark*.86)
    h=drip*.5+scr*.35+fine*.6
    return g.done(g.bsdf(Base_Color=col,Roughness=.52,Normal=g.bump(h,.004,.8),Specular_IOR_Level=.45))
