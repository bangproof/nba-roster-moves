import json
S = json.load(open('seasons.json')); H = json.load(open('heads_index.json')); HI = json.load(open('hist.json'))
S['2027']['partial'] = True; S['2027']['asof'] = 'through Dec 12, 2026'
json.dump({'seasons': S, 'heads': {'nid': H['nid']}, 'hist': HI}, open('data.json', 'w'), separators=(',', ':'))
