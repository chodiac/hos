# python studio/predlozi/raspored_table.py : table pre/posle od snimaka iz raspored.mjs (pre = .snimci/up_*, tools/upit.mjs)
from PIL import Image, ImageDraw, ImageFont
D='docs/kontakt/raspored/'; F=lambda n:ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',n)
IME={'pre':'Pre','A':'A   Jedan blok','B':'B   Sve pod sobom','C':'C   Uspravna kota'}
def tabla(w,redovi,izlaz,sir):
    red=[]
    for r in redovi:
        I=[Image.open(f'{D}pre/up_{w}_{k}.png' if r=='pre' else f'.snimci/up_{w}_{k}.png' if r=='sad' else f'{D}{r}_{w}_{n}.png').convert('RGB') for k,n in (('1b',1),('2p',2))]
        red.append((IME.get(r,'Posle'),[x.resize((sir,round(x.height*sir/x.width)),Image.LANCZOS) for x in I]))
    h=red[0][1][0].height; T=Image.new('RGB',(2*sir+72,len(red)*(h+74)+24),'#0d0805'); d=ImageDraw.Draw(T)
    for i,(t,I) in enumerate(red):
        y=24+i*(h+74); d.text((24,y),t,font=F(34),fill='#F9F4F1')
        for j,x in enumerate(I): T.paste(x,(24+j*(sir+24),y+50))
    T.save(D+izlaz)
import sys
if 'ugradnja' in sys.argv:
    for w,s in ((1759,1000),(1440,1100),(375,560)): tabla(w,['pre','sad'],f'ugradnja-{w}.png',s)
else:
    tabla(1440,['pre','A','B','C'],'tabla-1440.png',1100); tabla(1759,['pre','A','B','C'],'tabla-tvoj-prozor.png',1000); tabla(375,['pre','T'],'tabla-telefon.png',560)
