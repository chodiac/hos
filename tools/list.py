# python tools/list.py izlaz.png kolona sirina fajlovi...
import sys; from PIL import Image
o,k,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; I=[i.resize((w,round(i.height*w/i.width))) for i in I]; h=max(i.height for i in I)
s=Image.new('RGB',(k*w,h*-(-len(I)//k)))
for n,i in enumerate(I): s.paste(i,(n%k*w,n//k*h))
s.save(o)
