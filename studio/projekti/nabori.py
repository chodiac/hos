# 1) blender -b ../pek/pek.blend -P nabori.py    2) python nabori.py
# Nabor svetlih jastuka je prosao kroz samog sebe i u pecenju je crn: te strane dobijaju svetlo najblize osvetljene strane istog jastuka (sofa_dan/led/pla.npy).
import os,sys,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); P=H+'/../pek/'; Z=H+'/nabori.npz'
try: import bpy
except ImportError: bpy=None
if bpy:
    from mathutils.kdtree import KDTree
    me=bpy.data.objects['sofa'].data; n=len(me.polygons); g=lambda k,d,t=float:(lambda a:(me.polygons.foreach_get(k,a),a)[1])(np.empty(n*d,t))
    C=g('center',3).reshape(-1,3); mi=g('material_index',1,int); ls=g('loop_start',1,int); lt=g('loop_total',1,int); v=np.empty(n,bool); me.attributes['vid'].data.foreach_get('value',v)
    u=np.empty(len(me.loops)*2,'f'); me.uv_layers['LM'].data.foreach_get('uv',u); u=u.reshape(-1,2); cu=np.array([u[a:a+b].mean(0) for a,b in zip(ls,lt)])
    D=np.load(P+'sofa_dan.npy').astype('f4')[...,:3].max(-1); q=lambda T:T[np.clip(((1-cu[:,1])*len(T)).astype(int),0,len(T)-1),np.clip((cu[:,0]*len(T)).astype(int),0,len(T)-1)]; d=q(D); poly=[];iz=[]
    for i,m in enumerate(me.materials):
        if m.name[:4] not in('pil1','pil2'): continue
        s=np.nonzero((mi==i)&v)[0]; dobre=s[d[s]>.06]; lose=s[d[s]<=.03]; t=KDTree(len(dobre))
        for k in dobre: t.insert(C[k],int(k))
        t.balance()
        for k in lose:
            # prosek nekoliko najblizih, da se ne vidi mozaik
            poly.append(u[ls[k]:ls[k]+3].copy() if lt[k]==3 else u[[ls[k],ls[k]+1,ls[k]+2]]); iz.append(cu[[j for _,j,_ in t.find_n(C[k],6)]])
    np.savez(Z,poly=np.array(poly),iz=np.array(iz)); print('NABORI',len(poly))
else:
    import cv2; z=np.load(Z)
    for w in('dan','led','pla'):
        f=P+f'sofa_{w}.npy'; a=np.load(f).astype('f4'); n=len(a); o=a.copy()
        for p,i in zip(z['poly'],z['iz']):
            c=np.mean([a[min(n-1,int((1-y)*n)),min(n-1,int(x*n)),:3] for x,y in i],0); k=np.stack([p[:,0]*n,(1-p[:,1])*n],1); cv2.fillConvexPoly(o,np.round(k-.5).astype('i4'),tuple(float(x) for x in c)+(1.,)); 
        np.save(f,o.astype('f2')); print(w,n)
