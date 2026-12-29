# python list.py <folder> out.png : sve .npy mape na jednom listu
import sys,glob,os,numpy as np
from PIL import Image,ImageDraw
F=sorted(glob.glob(sys.argv[1]+'/*.npy')); S=330; C=6; R=-(-len(F)//C); o=Image.new('RGB',(C*S,R*S)); d=ImageDraw.Draw(o)
for i,f in enumerate(F):
    a=np.load(f).astype('f4'); k=max(1,a.shape[0]//S); r=a[::k,::k,:3]; r=np.clip(r,0,None); 
    if f.endswith('dan.npy'): r=r/(r+.6)
    im=Image.fromarray((np.clip(r,0,1)**(1/2.2)*255).astype('u1')).resize((S,S)); o.paste(im,(i%C*S,i//C*S)); d.text((i%C*S+4,i//C*S+4),f'{os.path.basename(f)[:-4]} {a[...,:3].max():.2f} a{(a[...,3]>.5).mean():.2f}',fill=(255,60,60))
o.save(sys.argv[2])
