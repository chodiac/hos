# "Vasa soba" u merama sobe sa stola: 6 x 4,4 x 2,45 (ista velicina kao u filmu prelaza). Ucitava ideje.py. Kadrovi: V* racunar, T* telefon
def cigla():   # stari malter koji se ljusti sa opeke
    g=G('cigla'); x,y,z=g.xyz(g.P()); b=g.n('ShaderNodeTexBrick'); g.put(b.inputs['Vector'],g.vec(x+y,z,0.)); g.put(b.inputs['Color1'],lin('#7A4630')); g.put(b.inputs['Color2'],lin('#5C3322')); g.put(b.inputs['Mortar'],lin('#8A7867')); g.put(b.inputs['Scale'],1.); g.put(b.inputs['Mortar Size'],.007); g.put(b.inputs['Brick Width'],.25); g.put(b.inputs['Row Height'],.075)
    n=g.noise(g.P(),.62,7.,.62,.5); m=g.smooth(n+(z-1.2)*(-.05),.500,.508); kr=g.ramp(g.noise(g.P(),2.4,6.,.6),[(.3,'#85735F'),(.7,'#A08C76')]); c=g.mix(kr,S_(g,b.outputs['Color']),m)
    return g.done(g.bsdf(Base_Color=c,Roughness=.9,Specular_IOR_Level=.2,Normal=g.bump((1-m)*1.+g.noise(g.P(),60.,4.,.6)*.08,.012,.8)))
def blok():   # sirov zid od giter bloka
    g=G('blok'); x,y,z=g.xyz(g.P()); b=g.n('ShaderNodeTexBrick'); g.put(b.inputs['Vector'],g.vec(x+y,z,0.)); g.put(b.inputs['Color1'],lin('#80604C')); g.put(b.inputs['Color2'],lin('#6B4E3D')); g.put(b.inputs['Mortar'],lin('#8F8172')); g.put(b.inputs['Scale'],1.); g.put(b.inputs['Mortar Size'],.012); g.put(b.inputs['Brick Width'],.38); g.put(b.inputs['Row Height'],.25)
    n=g.noise(g.P(),9.,5.,.6); return g.done(g.bsdf(Base_Color=g.mix(S_(g,b.outputs['Color']),'#2A1A12',g.smooth(n,.4,.9)*.35),Roughness=.92,Specular_IOR_Level=.15,Normal=g.bump(n,.006,.6)))
def vasa(st,tel=False,nam=False):
    M['kapa']=plain('kapa','#CDB8A4',.8); M['cigla']=cigla(); M['blok']=blok(); M['kosulj']=limewash('kosulj','#4B443D','#5F574E','#756B60'); t,F,H,HP=.2,-4.6,2.45,2.25; got=st in('dan','kraj')
    z={'prazno':'beton','gradnja':'blok','reno':'cigla'}.get(st,'malter'); pod='kosulj' if st=='gradnja' else 'braon'; bx=lambda a,b,m:k.box('sob',a,b,m,0)
    for a,b in(((-t,0,0),(6+t,t,H)),((-t,-1.15,0),(0,0,H)),((-t,F,0),(0,-3.45,H)),((-t,-3.45,0),(0,-1.15,.28)),((-t,-3.45,2.2),(0,-1.15,H)),((6,F,0),(6+t,0,H))): bx(a,b,z); bx((a[0],a[1],H),(b[0],b[1],H+.012),'kapa') if b[2]==H and tel else 0
    for y in(-3.45,-2.32,-1.19): k.box('sob',(-.13,y,.28),(-.07,y+.04,2.2),'bronze',.002)
    if not tel: bx((0,F,HP),(6,0,H),'ceil'); bx((0,F-.012,HP),(6,F,H),'kapa')
    bx((-t,F-.012,0),(0,F,H),'kapa'); bx((6,F-.012,0),(6+t,F,H),'kapa'); bx((-t,F-.012,-t),(6+t,F,0),'kapa')
    if pod=='kosulj': bx((0,F,0),(6,0,.02),pod)
    else:
        for i in range(5):
            for j in range(4): k.box('sob',(i*1.2+.004,max(F,-(j+1)*1.2)+.004,0),((i+1)*1.2-.004,-j*1.2-.004,.022),pod,.002)
    zv=set(bpy.data.objects); cx=3.15; w=1.8; lx=cx-w/2-.42; rx=cx+w/2+.42
    if got or nam:
        uzglavlje(.01 if got else cx-1.75,5.99 if got else cx+1.75,1.12); krevet(cx,w); stocic(lx,w=.48); stocic(rx,w=.48)
        if got: k.panels('obl',0,6,1.155,HP-.01,0,'x','walnut',.5); k.rug(cx,-1.95,3.6,2.3); k.vase('v',(rx+.05,-.30,.46),[(.03,0),(.05,.02),(.058,.06),(.044,.10),(.022,.13),(.026,.145)],'cer2',.02); k.vase('v2',(5.45,-.07,1.15),[(.04,0),(.07,.04),(.075,.11),(.045,.18),(.027,.21),(.032,.235)],'cer4',.02); k.bstack(lx+.10,-.36,.46,2,8,.18)
        pf=set(bpy.data.objects); so.fotelja(.98,-2.75,58,'pliš')
        for q in [q for q in bpy.data.objects if q not in pf and q.matrix_world==Matrix.Identity(4)]: q.matrix_world=Matrix.Translation((.98,-2.75,0))@Matrix.Rotation(math.radians(58),4,'Z')@Matrix.Translation((0,-.07,.36))   # obrub jastuka
        for q in [q for q in bpy.data.objects if q not in zv]: q.matrix_world=Matrix.Translation((0,0,.022))@q.matrix_world if q.name.split('.')[0]!='obl' else q.matrix_world
        n0=set(bpy.data.objects); viseca(lx,-.36,1.12,{'kraj':26}.get(st,0),r=.105); LJ_K='kraj'
        for q in bpy.data.objects:
            if q not in n0 and q.name.startswith('sajla'): bpy.data.objects.remove(q); break
        [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.name.startswith('rozeta')]; k.tube('sajla',[(lx,-.36,1.42),(lx,-.36,HP if not tel else H)],.005,'black',4)
        if st!='kraj': [q.data.materials.__setitem__(0,CM) for CM in [cilibar(.12)] for q in bpy.data.objects if q.name.startswith('staklo')]; M['sijalica']=plain('sij2','#6B4A2A',.4); [setattr(q.data.materials,'__len__',0) if 0 else q.data.materials.__setitem__(0,M['sijalica']) for q in bpy.data.objects if q.name.startswith('sij.') or q.name=='sij']
    else: k.tube('sajla',[(lx,-.36,1.75),(lx,-.36,HP if not tel else H)],.006,'black',4); k.lathe('grlo',(lx,-.36,1.68),[(.0001,.075),(.012,.074),(.016,.055),(.030,.045),(.031,.0),(.0001,0)],'bronze',32)
    if st=='kraj':
        pozadina((.30,.30,.36),.10); k.area('klizac',(3,-.07,HP-.015),(5.8,.03),6.,k.WARM,(12,0,0),130); ka(k.area('ispuna',(1.4,-8.5,3.4),(4,2),150,(1.,.82,.66)),(3.2,-.8,.7))
    else:
        pozadina((.36,.26,.19),.42); sunce((1.,.46,-.42),4.6,(1.,.70,.48)); ka(k.area('prednje',(1.5,-8.,3.6),(4,2),170,(1.,.84,.70)),(3,-.8,1.))
        if tel: k.box('zaklon',(-.3,-9,2.452),(-.2,3,9),'niche',0).visible_camera=False
    if tel: e=math.radians(33); C=Vector((3,-2.5,.9)); d=16.; kamera(tuple(C+Vector((0,-math.cos(e),math.sin(e)))*d),36*d*.86/8.1,(0,-.02),tuple(C))
    else: kamera((3,F-11,1.2),36*11/12.05,(-147/1440,-85/1440))
LJ=LJ+('sob','zaklon')
for a,tel in(('V',False),('T',True)): KADAR.update({a+'P':lambda tel=tel:vasa('prazno',tel),a+'Pi':lambda tel=tel:vasa('prazno',tel,True),a+'G':lambda tel=tel:vasa('gradnja',tel),a+'R':lambda tel=tel:vasa('reno',tel),a+'D':lambda tel=tel:vasa('dan',tel),a+'K':lambda tel=tel:vasa('kraj',tel)})
