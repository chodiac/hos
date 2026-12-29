# table za izbor: python studio/onama/table.py (iz D:/CLAUDE/HOS)
from PIL import Image,ImageDraw,ImageFont
D='docs/onama/'; F=lambda n:ImageFont.truetype('studio/font/marcellus/Marcellus-Regular.ttf',n)
T=[('ideja-1-podignite-pogled','1. Podignite pogled',['1-pogled','1-milano'],'1-telefon',['Pogled se podigne sa stola: preko puta je portret','Skrol polako prilazi portretu']),
('ideja-2-stolica-vise-nije-prazna','2. Stolica više nije prazna',['2-linija-crta','2-stolica'],'2-telefon',['Linija siđe sa papira i crta','Autor sedi u stolici sa početka sajta']),
('ideja-3-iz-jedne-tacke','3. Iz jedne tačke',['3-rasuto','3-iz-jedne-tacke'],'3-telefon',['Sa strane: rasuti uzorci materijala','Sa pravog mesta: portret'])]
for ime,nas,K,tel,opis in T:
    m,g=48,28; th=810; tw=round(375*th/812); W=m*2+1440*2+tw+g*2; I=Image.new('RGB',(W,810+m*2+130),'#120B07'); d=ImageDraw.Draw(I); d.text((m,34),nas,font=F(52),fill='#F9F4F1'); y=m+72; x=m
    for f,o in zip(K+[tel],opis+['Telefon']):
        im=Image.open(D+f+'.png').convert('RGB'); w=tw if f==tel else 1440; I.paste(im.resize((w,810),Image.LANCZOS),(x,y)); d.text((x,y+810+14),o,font=F(30),fill='#E0CDC3'); x+=w+g
    I.save(D+ime+'.png'); print(ime,I.size)
