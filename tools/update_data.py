"""Fetch today's catalogue, rebuild data/objects.csv and the SGP4 reference the test uses, and refuse anything that looks wrong.
usage: python3 tools/update_data.py <raw data dir> [--no-download]   (needs pillow, numpy, sgp4 and Node)
GitHub runs this once a week (.github/workflows/pages.yml). Nothing in the project changes unless every check here passes."""
import csv, glob, json, os, random, re, shutil, subprocess, sys, tempfile, time, urllib.request
from datetime import datetime, timedelta, timezone
from http.client import IncompleteRead
from sgp4.api import Satrec, jday
from sgp4 import omm

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
raw = sys.argv[1]; os.makedirs(raw, exist_ok=True)
GP = 'https://celestrak.org/NORAD/elements/gp.php?{}&FORMAT=csv'
GROUPS = ['active', 'cosmos-1408-debris', 'cosmos-2251-debris', 'fengyun-1c-debris', 'iridium-33-debris', 'visual', 'last-30-days']
FILES = {f'gp_{g}.csv': GP.format('GROUP=' + g) for g in GROUPS}
FILES |= {f'gp_{s.lower()}.csv': GP.format('SPECIAL=' + s) for s in ('GPZ-PLUS', 'DECAYING')}
FILES |= {'satcat_full.csv': 'https://celestrak.org/pub/satcat.csv',
          'gcat_satcat.tsv': 'https://planet4589.org/space/gcat/tsv/cat/satcat.tsv',
          'gcat_satcat100k.tsv': 'https://planet4589.org/space/gcat/tsv/cat/satcat100k.tsv',
          'land.json': 'https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/land-110m.json'}

def fetch(name, url):
    for wait in (20, 60, None):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'space-junk-scale data build'}), timeout=120) as r, open(f'{raw}/{name}', 'wb') as f:
                f.write(r.read())   # unlike copyfileobj, this raises IncompleteRead if the connection drops partway
            break
        except (OSError, IncompleteRead) as e:
            if wait is None: sys.exit(f'{name}: {e}')
            time.sleep(wait)
    with open(f'{raw}/{name}', 'rb') as f: first = f.read(200)
    # a debris cloud that has all come down gets the second reply. It reads as a list with no rows, and the totals below still catch it if the main list is empty
    if name.startswith('gp_') and not first.startswith((b'OBJECT_NAME', b'No GP data found')): sys.exit(f'{name} is not an orbit list: {first[:120]!r}')

if '--no-download' not in sys.argv:
    for name, url in FILES.items(): fetch(name, url); time.sleep(1)   # one at a time, to go easy on free services

def load(path):
    with open(path, newline='') as f: rows = list(csv.DictReader(f))
    with open(path) as f: day = re.search(r'epoch=([\d-]+)', f.readline())
    area = sum(float(r['bw']) * float(r['bh']) + float(r['pl']) * float(r['pw']) for r in rows)
    return dict(rows=rows, day=day and day[1], objects=len(rows), published=sum(r['known'] == '1' for r in rows), area=area)

live, tmp = f'{ROOT}/data/objects.csv', tempfile.mkdtemp()
today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
subprocess.run([sys.executable, '-I', f'{HERE}/build_data.py', raw, tmp, today], check=True)
old, new = load(live), load(f'{tmp}/objects.csv')

# a week changes the totals by a percent or so; a missing or badly cut-off download changes them a lot
weeks = max(1, (datetime.fromisoformat(today) - datetime.fromisoformat(old['day'])).days / 7)
for what in ('objects', 'published', 'area'):
    change = new[what] / old[what] - 1
    print(f'{what}: {old[what]:,.0f} -> {new[what]:,.0f} ({change:+.1%})')
    if abs(change) > min(.3, .05 * weeks ** .5): sys.exit(f'{what} changed too much, so the old data stays')

# where SGP4 puts 60 objects 20 hours later. The page has no air drag, so very low orbits are left out
gp = {}
for p in glob.glob(raw + '/gp_*.csv'):
    with open(p, newline='') as f:
        for r in csv.DictReader(f):
            k = int(r['NORAD_CAT_ID'])
            if k not in gp or r['EPOCH'] > gp[k]['EPOCH']: gp[k] = r
t0 = datetime.fromisoformat(today)
def usable(r):
    e = gp.get(int(r['id']))
    return e and r['known'] == '1' and float(r['a_km']) * (1 - float(r['ecc'])) - 6378 > 350 and abs(t0 - datetime.fromisoformat(e['EPOCH'])) < timedelta(3)
ok = [int(r['id']) for r in new['rows'] if usable(r)]
ref_path = f'{ROOT}/tests/sgp4_reference.json'
with open(ref_path) as f: before = [int(k) for k in json.load(f)['km']]
have = set(ok); keep = [k for k in before if k in have]; taken = set(keep)
keep += random.Random(today).sample([k for k in ok if k not in taken], 60 - len(keep))
seconds = 72000; when = t0 + timedelta(seconds=seconds); km = {}
for k in keep:
    s = Satrec(); omm.initialize(s, gp[k])
    err, pos, _ = s.sgp4(*jday(when.year, when.month, when.day, when.hour, when.minute, when.second))
    if err: sys.exit(f'SGP4 failed for {k}: {err}')
    km[k] = [round(v, 2) for v in pos]
with open(f'{tmp}/ref.json', 'w') as f:
    json.dump({'about': 'SGP4 positions (TEME, km) at the epoch, 00:00 UTC, + seconds, from CelesTrak elements', 'epoch': today, 'seconds': seconds, 'km': km}, f, separators=(',', ':'))

# try it with the page's own code, and put the old files back unless that passes, also if Node is missing or the run is stopped
saved = {p: open(p, 'rb').read() for p in (live, ref_path)}; passed = False
try:
    shutil.copyfile(f'{tmp}/objects.csv', live); shutil.copyfile(f'{tmp}/ref.json', ref_path); shutil.rmtree(tmp)
    passed = subprocess.run(['node', f'{ROOT}/tests/check.mjs']).returncode == 0
finally:
    if not passed:
        for p, b in saved.items():
            with open(p, 'wb') as f: f.write(b)
if not passed: sys.exit('The new data failed the check, so the old data stays')
print('Updated to', today)
