import sys
from PIL import Image
for g in sys.argv[1]:
  W=Image.new('RGB',(1780,1980))
  for i,k in enumerate(['A1','A2','B1','B2','C1','C2']):
    W.paste(Image.open(f'docs/predlozi/kadrovi/{g}{k}.png').convert('RGB').resize((880,655)),((i%2)*890,(i//2)*660))
  W.save(f'studio/predlozi/ulaz/_{g}.png')
T=Image.new('RGB',(1150,812))
for i,g in enumerate('PKU'): T.paste(Image.open(f'docs/predlozi/kadrovi/{g}BT.png').convert('RGB').resize((375,812)),(i*387,0))
T.save('studio/predlozi/ulaz/_T.png')
