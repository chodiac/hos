# table prelaza: python table.py (iz korena projekta)
from PIL import Image,ImageDraw,ImageFont
import glob
F=ImageFont.truetype('public/fontovi/marcellus.woff',26); D='docs/kontakt/'; P=D+'prelaz/'
T={'1-kamera-se-spusti':[('0-detalj','Kraj Procesa, kao sada'),('1-spustanje','Kamera se spušta ka papiru'),('1-prazna','Desni zid i plafon zatvore sobu'),('dolazak','Ista soba, ista veličina: prvo pitanje')],
'2-iz-osnove-raste-presek':[('0-detalj','Kraj Procesa, kao sada'),('2-osnova','Soba legne nazad u crtež'),('2-presek','Papir klizne, olovka iz osnove izvuče presek'),('dolazak','Talas pretvori crtež u sobu: prvo pitanje')],
'3-novi-list':[('0-detalj','Kraj Procesa, kao sada'),('3-prazan-papir','Crtež se obriše: papir je sada posetiočev'),('3-povrsina','Odgovori crtaju osnovu, zid se vuče'),('../2-soba-kraj','Na kraju soba izraste iz papira')]}
for n,L in T.items():
    I=Image.new('RGB',(1960,1240),'#120C08'); d=ImageDraw.Draw(I)
    for i,(f,t) in enumerate(L):
        x,y=16+(i%2)*968,16+(i//2)*612; I.paste(Image.open(P+f+'.png').convert('RGB').resize((960,540),Image.LANCZOS),(x,y)); d.text((x+4,y+552),f'{i+1}. {t}',font=F,fill='#F9F4F1')
    I.save(P+'tabla-'+n+'.png')
