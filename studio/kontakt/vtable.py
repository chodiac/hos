# table pet pitanja: python vtable.py (iz korena projekta)
from PIL import Image,ImageDraw,ImageFont
import glob
F=lambda n:ImageFont.truetype('public/fontovi/marcellus.woff',n); D='docs/kontakt/pitanja/'
c=['Prostor: soba u koju je kamera stigla','Površina: zid se vuče','Faza vrati sobu u crtež i promeni zidove','Talas vrati materijale iz palete','Kontakt: padne veče, lampa svetli','Pregled pre slanja']
def tab(ime,S,w,h,kol,mar=16,vis=60):
    r=-(-len(S)//kol); I=Image.new('RGB',(kol*(w+mar)+mar,r*(h+vis)+mar),'#120C08'); d=ImageDraw.Draw(I)
    for i,(im,t) in enumerate(S): x,y=mar+(i%kol)*(w+mar),mar+(i//kol)*(h+vis); I.paste(im.convert('RGB').resize((w,h),Image.LANCZOS),(x,y)); d.text((x+4,y+h+12),t,font=F(24 if w>400 else 19),fill='#F9F4F1')
    I.save(D+ime)
V=sorted(glob.glob(D+'[1-6]-*.png')); T=sorted(glob.glob(D+'t[1-6]-*.png'))
tab('tabla-racunar.png',[(Image.open(f),f'{i+1}. {t}') for i,(f,t) in enumerate(zip(V,c))],960,540,2)
tab('tabla-telefon.png',[(Image.open(f),f'{i+1}. {t}') for i,(f,t) in enumerate(zip(T,['Prostor','Površina','Faza','Osećaj','Kontakt','Pregled']))],375,812,3)
B=(470,156,1265,502); tab('tabla-faze.png',[(Image.open(f'studio/kontakt/vk/s_{n}.png').crop(B),t) for n,t in(('VI','Ideja: samo crtež'),('VG','Gradnja: goli zidovi'),('VR','Renoviranje: stari malter i opeka'))],795,346,3)
