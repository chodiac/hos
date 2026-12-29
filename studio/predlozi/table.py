from PIL import Image, ImageDraw, ImageFont
F=lambda v: ImageFont.truetype('public/fontovi/marcellus.woff',v)
T={'P':('stranica-projekta',['1. Platno sa kotama','2. Pola crtež, pola prostor (preporuka)','3. Slojevi']),'K':('kartice',['1. Fascikle','2. Špil koji se crta (preporuka)','3. Listovi na stolu']),'U':('kontakt',['1. Velike reči','2. Crtane pločice (preporuka)','3. Soba preko cele širine'])}
w,h=1140,849
for g,(ime,N) in T.items():
  W=Image.new('RGB',(3*30+2*w+30+392,30+3*(h+92)),'#0d0805'); d=ImageDraw.Draw(W)
  for i,n in enumerate(N):
    y=30+i*(h+92); d.text((30,y),n,font=F(38),fill='#F9F4F1')
    for k in (0,1): W.paste(Image.open(f'docs/predlozi/kadrovi/{g}{"ABC"[i]}{k+1}.png').convert('RGB').resize((w,h),Image.LANCZOS),(30+k*(w+30),y+58))
    if i==1: W.paste(Image.open(f'docs/predlozi/kadrovi/{g}BT.png').convert('RGB').resize((392,849),Image.LANCZOS),(90+2*w,y+58))
  W.save(f'docs/predlozi/{ime}.png')
