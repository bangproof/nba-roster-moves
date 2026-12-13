import json, re, os, unicodedata, subprocess, sys, io
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
SP = '.'
os.makedirs(f'{SP}/heads', exist_ok=True)
src = open(f'{SP}/nbaapi_data.py').read()
block = src[src.find('players = ['):src.find('wnba_players')]
def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(jr|sr|ii|iii|iv)\b', '', s)
    return re.sub(r'[^a-z]', '', s)
ids = {}
for m in re.finditer(r'\[(\d+), "([^"]*)", "([^"]*)", "([^"]*)", (True|False)\]', block):
    k = norm(m.group(4))
    if k not in ids or m.group(5) == 'True': ids[k] = int(m.group(1))
ALIAS = {'jrsmith': 2747, 'ronholland': 1641842}
ids.update(ALIAS)
S = json.load(open(f'{SP}/seasons.json'))
players = {}
for y in S.values():
    for p in y['players']: players[p['id']] = p['n']
UA = 'Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/120 Safari/537.36'
def get(pid, name):
    f = f'{SP}/heads/{pid}.png'
    if os.path.exists(f) and os.path.getsize(f) > 500: return pid, 'cached'
    nid = ids.get(norm(name))
    urls = []
    if nid: urls.append(f'https://cdn.nba.com/headshots/nba/latest/260x190/{nid}.png')
    for u in urls:
        r = subprocess.run(['curl', '-s', '-m', '30', '-A', UA, '-o', f, '-w', '%{http_code}', u], capture_output=True, text=True)
        if r.stdout == '200' and os.path.getsize(f) > 500: return pid, 'ok'
    if os.path.exists(f): os.remove(f)
    return pid, 'miss'
with ThreadPoolExecutor(8) as ex:
    res = list(ex.map(lambda kv: get(*kv), players.items()))
miss = [players[p] for p, s in res if s == 'miss']
print(len(players), 'missing', len(miss), miss[:40], file=sys.stderr)
# atlases: 64x47 tiles (keeps 260x190 aspect), 16 cols x 16 rows per sheet
TW, TH, C = 80, 58, 16
have = sorted(p for p, s in res if s != 'miss')
index = {}
for a in range(0, len(have), C * C):
    chunk = have[a:a + C * C]
    rows = (len(chunk) + C - 1) // C
    sheet = Image.new('RGBA', (TW * C, TH * rows), (0, 0, 0, 0))
    for i, pid in enumerate(chunk):
        try:
            im = Image.open(f'{SP}/heads/{pid}.png').convert('RGBA').resize((TW, TH), Image.LANCZOS)
        except Exception as e:
            print('bad', pid, e, file=sys.stderr); continue
        sheet.paste(im, ((i % C) * TW, (i // C) * TH))
        index[pid] = [a // (C * C), i % C, i // C]
    sheet.save(f'{SP}/site/heads{a // (C * C)}.webp', 'WEBP', quality=82, method=6)
json.dump({'nid': {pid: ids.get(norm(n)) for pid, n in players.items()}, 'tw': TW, 'th': TH, 'sheets': (len(have) + C * C - 1) // (C * C), 'idx': index}, open(f'{SP}/heads_index.json', 'w'))
