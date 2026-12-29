# skoljtel_led = skolj_tel, a donja prednja ivica (sk_dn) iz skolj_led: u pecenju za telefon je pokriva sto, pa je crna
import numpy as np,json,struct,os,cv2
D=os.path.dirname(os.path.abspath(__file__))+'/pek/'; b=open(D+'skoljka.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
def niz(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
    return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k)
t=np.load(D+'skolj_tel.npy'); l=np.load(D+'skolj_led.npy'); H=t.shape[0]; m=np.zeros((H,H),'u1')
for q in J['nodes']:
    if q.get('name','').startswith('sk_dn') and 'mesh' in q:
        for pr in J['meshes'][q['mesh']]['primitives']:
            uv=niz(pr['attributes']['TEXCOORD_0'])*H
            for f in niz(pr['indices']).reshape(-1,3): cv2.fillConvexPoly(m,uv[f].round().astype('i4'),1)
m=cv2.dilate(m,np.ones((3,3)))>0; print('prag',t[466:1018,966:979,:3].mean().round(4)); m[:,955:]=0  # gornja strana praga ima svoje svetlo (bez odsjaja lampe)
print('rub',m.sum(),'tel',t[m][:,:3].mean().round(4),'led',l[m][:,:3].mean().round(4)); t[m]=l[m]; np.save(D+'skoljtel_led.npy',t)
