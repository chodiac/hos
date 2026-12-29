# tri ideje; ucitava soba.py
LJ=('pod','podloga','zz','pl','dz','iza','lz','pr','presek','linija','mreza','obl','rozeta')
def pozadina(boja,jac,vidi='#1E140D'):   # svetlost jedno, ono sto kamera vidi drugo
    nebo(boja,jac); t=bpy.context.scene.world.node_tree; b=t.nodes['Background']; o=t.nodes.get('World Output'); c=t.nodes.new('ShaderNodeBackground'); c.inputs[0].default_value=lin(vidi); c.inputs[1].default_value=1.25; lp=t.nodes.new('ShaderNodeLightPath'); m=t.nodes.new('ShaderNodeMixShader'); t.links.new(lp.outputs['Is Camera Ray'],m.inputs[0]); t.links.new(b.outputs[0],m.inputs[1]); t.links.new(c.outputs[0],m.inputs[2]); t.links.new(m.outputs[0],o.inputs[0])
# ---------- 2: vasa soba (presek)
def presek(faza,tel,samo=False):
    x0,x1,xl=(-1.95,1.55,2.6) if not tel else (-1.02,.98,1.56); yp=-3.4; M['kapa']=plain('kapa','#CDB8A4',.8); M['lin']=emit('lin',(.93,.80,.70,1),1.15); M['tops']=emit('tops',(1.,.72,.42,1),2.6)
    kraj=faza=='kraj'; X=xl if kraj else x1; t=.09; zm='zz_m'
    zid='malter' if kraj else 'beton'
    k.box('zz',(x0,0,0),(X,.1,2.7),zid,0); k.box('dz',(x0-t,yp,0),(x0,.1,.55),zid,0); k.box('dz',(x0-t,yp,2.35),(x0,.1,2.7),zid,0); k.box('dz',(x0-t,yp,.55),(x0,-2.9,2.35),zid,0); k.box('dz',(x0-t,-1.2,.55),(x0,.1,2.35),zid,0); k.box('pl',(x0,yp,2.7),(X,.1,2.7+t),'ceil',0)
    if kraj: k.box('dz',(X,yp,0),(X+t,.1,2.7),zid,0)
    n=0
    for i in range(6):
        for j in range(4):
            a=x0+i*.875
            if a<X-.01: k.box('pod',(a+.001,max(yp,-(j+1)*.875)+.001,-.02),(min(a+.875,X)-.001,-j*.875-.001,0),'braon' if kraj else 'beton',.0006)
    # presek: svetla ivica zidova, poda i plafona
    k.box('presek',(x0-t,yp-.012,-t),(X+(t if kraj else 0),yp,0),'kapa',0); k.box('presek',(x0-t,yp-.012,2.7),(X+(t if kraj else 0),yp,2.7+t),'kapa',0); k.box('presek',(x0-t,yp-.012,0),(x0,yp,2.7),'kapa',0); k.box('podloga',(x0-t,yp,-t),(X,.1,-.021),'niche',0)
    if kraj: k.box('presek',(X,yp-.012,0),(X+t,yp,2.7),'kapa',0)
    else:
        r=.0055; P=lambda *q:k.tube('linija',[Vector(a) for a in q],r,'lin',4)
        P((x1,0,0),(xl,0,0)); P((x1,0,2.7),(xl,0,2.7)); P((xl,0,0),(xl,0,2.7)); P((x1,yp,0),(xl,yp,0)); P((x1,yp,2.7),(xl,yp,2.7)); P((xl,0,0),(xl,yp,0)); P((xl,0,2.7),(xl,yp,2.7)); k.tube('linija',[Vector((xl,yp,0)),Vector((xl,yp,2.7))],.011,'tops',4)
        a=x0+.875
        while a<xl-.05:
            if a>x1+.02: k.tube('mreza',[Vector((a,0,0)),Vector((a,yp,0))],.0028,'lin',3)
            a+=.875
        for j in(1,2,3): k.tube('mreza',[Vector((x1,-j*.875,0)),Vector((xl,-j*.875,0))],.0028,'lin',3)
    cx,w=(.42,1.7) if not tel else (.30,1.36)
    if kraj or samo:
        if kraj: k.panels('obl',x0,X,1.215,2.69,0,'x','walnut',.5)
        uzglavlje(x0+.01 if kraj else cx-w/2-.12,X-.01 if kraj else cx+w/2+.12); krevet(cx,w); lx=cx-w/2-.38; stocic(lx,w=.46); viseca(lx,-.36,1.13,15 if kraj else 0)
        if kraj: k.rug(cx,-1.8,2.7,2.0); k.vase('v',(lx-.08,-.30,.46),[(.03,0),(.05,.02),(.058,.06),(.044,.10),(.022,.13),(.026,.145)],'cer2',.02); k.vase('v2',(X-.35,-.07,1.21),[(.03,0),(.05,.03),(.055,.08),(.035,.13),(.02,.155),(.024,.17)],'cer4',.02); zt=k.bstack(lx+.08,-.36,.46,2,8,.18)
    if kraj: pozadina((.30,.30,.36),.10); k.area('klizac',((x0+X)/2,-.06,2.675),(X-x0-.2,.03),3.2,k.WARM,(12,0,0),130); ka(k.area('ispuna',(-1.5,-7,3.2),(3,2),110,(1.,.82,.66)),(.4,-.8,.7))
    else: pozadina((.42,.36,.36),.42); sunce((1.,.46,-.42),4.6,(1.,.70,.48)); ka(k.area('ispuna',(-1,-7.5,3.4),(3,2),90,(1.,.84,.70)),(.2,-1,1))
    if tel: kamera((.2,-12,1.55),36*8.6/6.72,((.27-.2)/6.72,(-.62-1.55)/6.72+.0),None,True)   # 121 px/m
    else: kamera((.2,-12,1.45),36*8.6/8.75,((-.613-.2)/8.75,(.925-1.45)/8.75))
KADAR.update({'A1':lambda:recenica('mid',False),'A2':lambda:recenica('kraj',False),'AT':lambda:recenica('kraj',True),'AT1':lambda:recenica('mid',True)})
KADAR.update({'B1':lambda:presek('mid',False),'B1i':lambda:presek('mid',False,True),'B2':lambda:presek('kraj',False),'BT':lambda:presek('mid',True),'BTi':lambda:presek('mid',True,True),'BT2':lambda:presek('kraj',True)})
# ---------- 3: nocni stocic
KR=[1.3]
def T4(x,y,z,rz=0): return Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Scale(KR[0] if abs(z-.46)<.04 else 1,4)
def stavi(L,m):
    for o in L: o.matrix_world=m@o.matrix_world
Z=.46
def kljuc(x,y,rz,natpis):
    L=[]; r=.0045
    L.append(k.tube('kl',[Vector((.019*math.cos(a),.019*math.sin(a)*.8,.006)) for a in [2*math.pi*i/48 for i in range(49)]],.0028,'mesing',6)); L.append(k.tube('kl',[Vector((.019,0,.006)),Vector((.078,0,.006))],.0034,'mesing',8))
    for a,b in((.060,.0065),(.068,.0095),(.0745,.0075)): L.append(k.box('kl',(a,-.0025-b,.0042),(a+.0045,.0,.0078),'mesing',.0006))
    L.append(k.tube('kl',[Vector((-.026+.014*math.cos(a),.014*math.sin(a),.0068+.002*math.sin(a))) for a in [2*math.pi*i/40 for i in range(41)]],.0011,'mesing',5))
    q=k.box('priv',(-.112,-.0165,.001),(-.034,.0165,.0052),'koza',.0016,3); tx=tekst(natpis,.0185,'krema'); tx.matrix_world=Matrix.Translation((-.076,0,.0055)); g=[q,tx]; stavi(g,Matrix.Translation((-.036,0,0))@Matrix.Rotation(math.radians(-24),4,'Z')@Matrix.Translation((.036,0,0))); L+=g; stavi(L,T4(x,y,Z,rz))
def metar(x,y,rz,do=.36):
    L=[]; q=k.lathe('met',(0,0,0),[(.0001,.0),(.031,.0),(.034,.003),(.034,.019),(.031,.022),(.0001,.022)],'koza',96); q2=k.lathe('met',(0,0,.0218),[(.0001,0),(.0125,0),(.0135,.0008),(.0125,.0018),(.0001,.0022)],'mesing',64); L+=[q,q2]
    # traka stoji na ivici izlaza pa lezi
    L.append(k.box('traka',(.020,-.0345,.0015),(do+.012,-.0145,.0024),'krema',0)); L.append(k.box('traka',(do+.012,-.0350,.0008),(do+.0155,-.0140,.0040),'mesing',.0004))
    n=85; ko=(do-.047)/85
    for i in range(n+1):
        a=.045+i*ko; d=.0085 if i%10==0 else .006 if i%5==0 else .0036; L.append(k.box('crt',(a-.00022,-.0345,.0024),(a+.00022,-.0345+d,.00252),'tinta',0))
        if i%(20 if do<.28 else 10)==0 and i: tx=tekst(str(i),.0112,'tinta',.00008); tx.matrix_world=Matrix.Translation((a,-.0212,.00256)); L.append(tx)
    stavi(L,T4(x,y,Z,rz))
def olovka(x,y,rz):
    q=[k.lathe('ol',(0,0,0),[(.0001,0),(.0012,.004),(.0001,.0041)],'grafit',24),k.lathe('ol',(0,0,0),[(.0010,.0035),(.0036,.018),(.0001,.0181)],'drvo',6),k.lathe('ol',(0,0,0),[(.0037,.0178),(.0038,.150),(.0036,.1502),(.0001,.1503)],'lak',6),k.lathe('ol',(0,0,0),[(.0001,.1500),(.0039,.1501),(.0039,.158),(.0001,.1585)],'mesing',32)]
    for o in q: o.matrix_world=T4(x,y,Z+.0040,rz)@Matrix.Rotation(math.radians(90),4,'Y')
def visak(x,y,rz):
    o=k.lathe('vis',(0,0,0),[(.0001,0),(.0016,.004),(.0135,.040),(.0145,.046),(.0145,.052),(.0100,.056),(.0060,.058),(.0060,.064),(.0045,.066),(.0001,.066)],'mesing',72); m=T4(x,y,Z+.0145,rz); o.matrix_world=m@Matrix.Rotation(math.radians(90),4,'Y')
    P=k.spline([(.066,0,0),(.078,.004,-.012),(.095,.020,-.0100),(.120,.018,-.0100),(.128,-.006,-.0100),(.105,-.020,-.0100),(.090,-.004,-.0092),(.112,.010,-.0084),(.150,.004,-.0100)],70); t=k.tube('kan',[m@v for v in P],.0009,'krema',4)
def cetka(x,y,rz):
    m=T4(x,y,Z,rz); L=[k.box('cet',(-.052,-.021,.002),(-.008,.021,.012),'krema',.003,3),k.box('cet',(-.012,-.022,.001),(.012,.022,.0135),'mesing',.0015,3)]
    for i in range(26): L.append(k.box('cet',(-.056-.004*random.Random(i).random(),-.0205+i*.00158,.003),(-.01,-.0205+i*.00158+.0011,.0115),'krema',0))
    L.append(k.prism('cet',k.rpoly([(.010,-.016,.004),(.034,-.010,.02),(.110,-.0085,.006),(.110,.0085,.006),(.034,.010,.02),(.010,.016,.004)],8),.010,'hrast_x',.0030,4,Matrix.Rotation(math.radians(-90),4,'X'))); L[-1].matrix_world=Matrix.Translation((0,0,.0068)); stavi(L,m)
def uzorci3(x,y,rz,s=1.):
    for i,(m,dx,dy,r,w,h,t) in enumerate((('walnut',0,0,8,.072,.098,.007),('travertin',.050,-.014,-7,.076,.060,.009),('pliš',.096,.010,14,.056,.056,.012))):
        if m=='pliš': o=k.pad('uzt',(w,h,t),.0045,.0015,m,2,wr=.0003); o.matrix_world=T4(x,y,Z,rz)@T4(dx*s,dy*s,.0068+i*.0072,r); continue
        o=k.box('uz1',(-w/2,-h/2,0),(w/2,h/2,t),m,.0008,2); o.matrix_world=T4(x,y,Z,rz)@T4(dx*s,dy*s,.0004+i*.0072,r)
def kartica(x,y,rz,red=()):
    L=[k.box('kar',(-.066,-.043,.0003),(.066,.043,.0014),'krema',.0003)]
    for i,(t,v) in enumerate(red): q=tekst(t,v,'tinta',.00003,'LEFT'); q.matrix_world=Matrix.Translation((-.054,.022-i*.022,.00148)); L.append(q); L.append(k.box('crt',(-.054,.0125-i*.022,.0014),(.054,.0128-i*.022,.00147),'koza',0))
    stavi(L,T4(x,y,Z,rz))
def posluzavnik(x,y,w,d):
    M['tac']=plain('tac','#5A3D24',.62,1.,bump=.00003,scale=300); k.box('tac',(x-w/2,y-d/2,.46),(x+w/2,y+d/2,.4615),'tac',.0006)
    b=k.tube('tacr',[Vector((x+sx,y+sy,Z+.0045)) for sx,sy in k.rpoly([(-w/2,-d/2,.02),(w/2,-d/2,.02),(w/2,d/2,.02),(-w/2,d/2,.02)],8)],.0026,'mesing',6); b.data.splines[0].use_cyclic_u=True
def stocicBliz(faza,tel):
    uzglavlje(-1.6,1.6,1.18); k.box('zz',(-2.4,0,0),(2.4,.2,2.7),'malter',0); k.panels('obl',-2.4,2.4,1.215,2.69,0,'x','walnut',.54)
    M['ploca']=wood('ploca','#120A06','#2A1A10','#432C1C','x',ring=.0032,rough=.40,figure=.7); k.box('ploca',(-.95,-.86,.425),(.62,-.12,.46),'ploca',.006,4); k.box('pod',(-3,-3,-.02),(3,0,0),'braon',0); k.box('dusek',(.70,-2.2,.1),(2.2,-.1,.50),'carsav',.05,6)
    r=k.pad('rub',(1.5,1.7,.10),.045,.02,'posteljina',3.3,wr=.010); r.matrix_world=Matrix.Translation((1.46,-1.05,.55)); c=k.cushion('jas',(.72,.52,.17),'carsav',5.,seed=2.,sub=26,shrink=-.09); k.place(c,(1.12,-.27,.78),(60,0,-4))
    if tel: KR[0]=1.0
    if faza=='kraj': global Z; Z=.4622
    lx,ly,lz=(.287,-.19,.595) if not tel else (.115,-.17,.615); viseca(lx,ly,lz,(2.0 if faza=='kraj' else 2.4)*(1 if not tel else .8),.050)
    if faza=='mid':
        if tel: kljuc(-.075,-.30,14,'Stan'); metar(-.15,-.475,5,.315); olovka(-.03,-.225,8); uzorci3(.045,-.345,4)
        else: kljuc(-.07,-.27,12,'Stan'); metar(-.215,-.465,4,.335); olovka(.04,-.17,4); visak(.05,-.24,4); cetka(.12,-.335,6); uzorci3(.245,-.335,-10)
    else:
        posluzavnik(.075,-.385,.64,.41) if not tel else posluzavnik(0,-.375,.38,.36)
        if tel: kljuc(-.075,-.265,12,'Stan'); metar(-.145,-.375,0,.20); cetka(.06,-.245,8); uzorci3(.085,-.355,0,.8); kartica(-.07,-.485,-3,(('Upit',.018),))
        else: kljuc(-.105,-.25,12,'Stan'); metar(-.18,-.385,2,.255); cetka(.07,-.255,8); uzorci3(.205,-.33,-6); kartica(-.01,-.505,-4,(('Upit',.022),))
    nebo((.40,.36,.40),.16 if faza=='mid' else .06); ka(k.area('ispuna',(-.7,-1.6,1.9),(.7,.5),13. if faza=='mid' else 9.,(1.,.82,.64)),(.1,-.36,.46))
    if tel: kamera((0,-1.24,1.40),41,(0,-.17),(0,-.33,.52),True,1.22,11)
    else: kamera((-.11,-1.27,1.27),38,(0,0),(-.11,-.33,.53),False,1.17,11)
KADAR.update({'C1':lambda:stocicBliz('mid',False),'C2':lambda:stocicBliz('kraj',False),'CT':lambda:stocicBliz('mid',True),'CT2':lambda:stocicBliz('kraj',True)})
def prazna():   # dolazak u Kontakt: prazna soba, jos nista nije izabrano
    presek('mid',False); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.split('.')[0] in('linija','mreza')]
    k.box('dz',(1.55,-3.4,0),(1.64,.1,2.7),'beton',0); k.box('presek',(1.55,-3.412,-.09),(1.64,-3.4,2.79),'kapa',0); k.box('pl',(1.55,-3.4,2.7),(1.64,.1,2.79),'kapa',0)
KADAR['B0']=prazna
exec(open(os.path.join(D,'vasa.py'),encoding='utf8').read())
