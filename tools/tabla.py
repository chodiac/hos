# python tools/tabla.py <izlaz> <kolona> <sirina> slika... : snimci na jednoj tabli
import sys; from PIL import Image
o,k,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; h=round(w*I[0].height/I[0].width); r=-(-len(I)//k)
T=Image.new('RGB',(k*w+(k-1)*6,r*h+(r-1)*6),'#555')
for i,m in enumerate(I): T.paste(m.resize((w,h),Image.LANCZOS),((i%k)*(w+6),(i//k)*(h+6)))
T.save(o)
