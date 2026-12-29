# pek_faze: atlas zidova u jednu sliku i imena za obradi.py (sve sto je svetlo zove se *_led, boja *_alb)
import numpy as np,cv2,os,glob,shutil
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pek_faze')); os.makedirs('web',exist_ok=True); ppm=220
srgb=lambda A:np.where(A<=.0031308,A*12.92,1.055*np.maximum(A,1e-9)**(1/2.4)-.055)
for v in('cigla','blok'):
    q=np.load(f'atlas_{v}.npz'); A=np.zeros((1088,2048,3),'f')
    for n,(x,y,w,e) in enumerate(((0,0,6.,2048),(0,544,4.6,1024),(1024,544,4.6,2048))):
        W,H=round(w*ppm),round(2.45*ppm); b=cv2.resize(q[f'arr_{n}'].astype('f4'),(W,H),interpolation=cv2.INTER_AREA); A[y:y+544,x:e]=b.reshape(-1,3).mean(0); A[y:y+H,x:x+W]=b; d=min(e-x-W,24)
        A[y:y+H,x+W:x+W+d]=b[:,-1:]; A[y+H:y+544,x:x+W]=b[-1:]
    cv2.imwrite(f'web/zid_{v}.png',np.clip(srgb(A)[...,::-1]*255+.5,0,255).astype('u1'))
for f in glob.glob('*_sun.npy'):
    n=f[:-8]; a='../pek/'+n+'_alb.npy'; os.replace(f,n+'_led.npy')
    if not os.path.exists(n+'_alb.npy'): shutil.copy(a,n+'_alb.npy')
for n in('skolj','zadnji','pod'):
    if os.path.exists(n+'_gol.npy'): os.replace(n+'_gol.npy',n+'gol_led.npy'); os.replace(n+'_albgol.npy',n+'gol_alb.npy') if os.path.exists(n+'_albgol.npy') else shutil.copy('../pek/'+n+'_alb.npy',n+'gol_alb.npy')
