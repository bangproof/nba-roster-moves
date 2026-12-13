import re, json, os, html, sys, unicodedata
RAW = './raw'
TEAMS = "ATL BOS BRK CHO CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHO POR SAC SAS TOR UTA WAS".split()
MPG_MIN = 18.0

def cells(row):
    d = {}
    for m in re.finditer(r'<t[hd][^>]*data-stat="([^"]+)"[^>]*>(.*?)</t[hd]>', row, re.S):
        d[m.group(1)] = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
    m = re.search(r'data-append-csv="([^"]+)"', row) or re.search(r"/players/\w/(\w+)\.html", row)
    d['id'] = m.group(1) if m else None
    return d

def league(y):
    f = f'{RAW}/league_{y}.html'
    if not os.path.exists(f): return None
    s = open(f, encoding='utf-8', errors='ignore').read()
    i = s.find('<tbody'); j = s.find('</tbody>', i)
    rows = re.findall(r'<tr[^>]*>(.*?)</tr>', s[i:j], re.S)
    P = {}
    for r in rows:
        d = cells(r)
        if not d.get('id') or 'name_display' not in d: continue
        t = d.get('team_name_abbr', '')
        p = P.setdefault(d['id'], {'id': d['id'], 'name': d['name_display'], 'pos': d.get('pos', ''), 'teams': [], 'g': 0, 'mpg': 0})
        if re.match(r'\dTM|TOT', t):
            p['g'] = int(d.get('games') or 0); p['mpg'] = float(d.get('mp_per_g') or 0); p['multi'] = True
        else:
            p['teams'].append(t)
            if not p.get('multi'):
                p['g'] = int(d.get('games') or 0); p['mpg'] = float(d.get('mp_per_g') or 0)
    return P

def roster(t, y):
    f = f'{RAW}/{t}_{y}.html'
    if not os.path.exists(f): return {}
    s = open(f, encoding='utf-8', errors='ignore').read()
    i = s.find('id="roster"')
    if i < 0: return {}
    i = s.find('<tbody', i); j = s.find('</tbody>', i)
    R = {}
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', s[i:j], re.S):
        d = cells(r)
        if d.get('id') and 'years_experience' in d and d['id'] not in R: R[d['id']] = {'num': d.get('number', ''), 'pos': d.get('pos', ''), 'exp': d.get('years_experience', '')}
    return R

years = [y for y in range(2015, 2028) if os.path.exists(f'{RAW}/league_{y}.html')]
L = {y: league(y) for y in years}
seen = set()
out = {}
for y in years:
    P = L[y]
    maxg = max(p['g'] for p in P.values())
    gmin = max(3, round(maxg * 0.35))
    rost = {t: roster(t, y) for t in TEAMS}
    prev = L.get(y - 1)
    players = []
    for p in P.values():
        if p['mpg'] < MPG_MIN or p['g'] < gmin or not p['teams']: continue
        team = p['teams'][-1]
        r = rost.get(team, {}).get(p['id'], {})
        if prev is not None and p['id'] in prev and prev[p['id']]['teams']:
            pt = prev[p['id']]['teams'][-1]; status = 'same' if pt == team else 'moved'
        elif r.get('exp') == 'R':
            pt = None; status = 'rookie'
        elif prev is None:
            pt = None; status = 'unknown'
        else:
            pt = None; status = 'nogames'
        players.append({'id': p['id'], 'n': p['name'], 'pos': r.get('pos') or p['pos'], 'num': r.get('num', ''),
                        't': team, 'pt': pt, 's': status, 'g': p['g'], 'mpg': p['mpg'],
                        'via': p['teams'] if len(p['teams']) > 1 else None})
    players.sort(key=lambda x: (x['t'], -x['mpg']))
    cnt = {}
    players = [x for x in players if cnt.setdefault(x['t'], [0]) and (cnt[x['t']].__setitem__(0, cnt[x['t']][0] + 1) or cnt[x['t']][0] <= 10)]
    if y > 2015:
        out[y] = {'season': f'{y-1}-{str(y)[2:]}', 'maxg': maxg, 'gmin': gmin, 'players': players}
    print(y, len(players), 'moved', sum(p['s'] == 'moved' for p in players), 'nonum', sum(not p['num'] for p in players), file=sys.stderr)
json.dump(out, open('./seasons.json', 'w'))
# team history for every player shown: one entry per season (2015..2027), teams joined by '>' for mid-season moves
ids = {p['id'] for s in out.values() for p in s['players']}
hist = {i: [('>'.join(L[y][i]['teams']) if i in L[y] else '') for y in years] for i in ids}
json.dump({'first': years[0], 'h': hist}, open('./hist.json', 'w'), separators=(',', ':'))
