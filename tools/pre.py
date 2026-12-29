# python tools/pre.py <izlaz> <pre.png> <posle.png> x,y,w,h ... : isti isecci pre (levo) i posle (desno), 1:1
import sys; from PIL import Image
o,a,b=sys.argv[1:4]; A,B=[Image.open(f).convert('RGB') for f in(a,b)]; R=[tuple(map(int,r.split(','))) for r in sys.argv[4:]]
T=Image.new('RGB',(2*max(r[2] for r in R)+8,sum(r[3]+8 for r in R)),'#777'); y=0
for x0,y0,w,h in R:
    for I,x in((A,0),(B,max(r[2] for r in R)+8)): T.paste(I.crop((x0,y0,x0+w,y0+h)),(x,y))
    y+=h+8
T.save(o)
