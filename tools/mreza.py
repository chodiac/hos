# python tools/mreza.py <izlaz> <kolona> <sirina> <slike...> : vise snimaka na jednoj tabli
import sys
from PIL import Image
o,k,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; h=round(w*L[0].height/L[0].width)
W=Image.new('RGB',(k*(w+8),-(-len(L)//k)*(h+8)))
for i,a in enumerate(L): W.paste(a.resize((w,h),Image.LANCZOS),((i%k)*(w+8),i//k*(h+8)))
W.save(o)
