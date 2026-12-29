# pek/<r>/web/svetlo.json -> src/data/svetlobib.json (posle paralelnog assets.mjs bib)
import json,os
H=os.path.dirname(os.path.abspath(__file__)); f=H+'/../../src/data/svetlobib.json'; s=json.load(open(f))
for r in 'st':
    p=f'{H}/pek/{r}/web/svetlo.json'
    if os.path.exists(p): s.update({f'{r}_{k}':{'dan':v['dan']} for k,v in json.load(open(p)).items()})
json.dump(s,open(f,'w'),separators=(',',':')); print(len(s))
