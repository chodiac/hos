# Table predloga naslova iz docs/naslov/kadrovi: python studio/predlozi/naslov_table.py
from PIL import Image, ImageDraw, ImageFont
K='docs/naslov/kadrovi/'; F=lambda v: ImageFont.truetype('public/fontovi/marcellus.woff',v); L=Image.LANCZOS
N={'S':'Sada','A':'A  Skica postaje naslov','B':'B  Svetlo iza slova','C':'C  Linija do detalja (preporuka)'}
def tabla(w,h,ime,red,sada):
    I=[(k,Image.open(sada if k=='S' else f'{K}{k}_{w}.png').convert('RGB').resize((red,int(red*h/w)),L)) for k in 'SABC']; H=I[0][1].height
    kol=4 if h>w else 2; W=Image.new('RGB',(30+kol*(red+30),20+(4//kol)*(H+84)),'#0d0805'); d=ImageDraw.Draw(W)
    for i,(k,im) in enumerate(I):
        x,y=30+(i%kol)*(red+30),20+(i//kol)*(H+84); d.text((x,y+6),N[k] if kol==2 else N[k].replace(' (preporuka)',''),font=F(38 if kol==2 else 30),fill='#F9F4F1'); W.paste(im,(x,y+62))
    W.save(f'docs/naslov/{ime}.png')
tabla(1759,1310,'tabla-tvoj-prozor',1200,'.snimci/n1759_0.png'); tabla(1440,810,'tabla-1440',1200,'.snimci/n1440_0.png'); tabla(375,812,'tabla-telefon',480,'.snimci/n375_0.png')
D=[('A',(80,440,2130,1000)),('B',(290,400,2120,900)),('C',(80,1700,1130,2130))]; y=20; W=Image.new('RGB',(1660,2150),'#0d0805'); d=ImageDraw.Draw(W)
for k,b in D:
    im=Image.open(f'{K}{k}_1759.png').convert('RGB').crop(b); im=im.resize((1600,int(1600*im.height/im.width)),L); d.text((30,y+6),N[k].replace(' (preporuka)','')+', uvećano',font=F(38),fill='#F9F4F1'); W.paste(im,(30,y+62)); y+=im.height+84
W.crop((0,0,1660,y)).save('docs/naslov/tabla-detalji.png')
