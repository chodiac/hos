import sys; from PIL import Image
o=sys.argv[1]; F=sys.argv[3:]; n=int(sys.argv[2]); I=[Image.open(f).convert('RGB') for f in F]; w,h=I[0].size; r=-(-len(I)//n); T=Image.new('RGB',(n*w+(n-1)*8,r*h+(r-1)*8))
for i,m in enumerate(I): T.paste(m,(i%n*(w+8),i//n*(h+8)))
T.save(o)
