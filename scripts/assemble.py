import json
S=json.load(open('seasons.json')); H=json.load(open('heads_index.json'))
for y,s in S.items():
    for p in s['players']:
        for k in ['g']: pass
    if y=='2027': s['partial']=True; s['asof']='through Dec 12, 2026'
json.dump({'seasons':S,'heads':H},open('data.json','w'),separators=(',',':'))
