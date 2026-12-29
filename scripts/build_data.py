"""Перетворює таблицю Продромусу на JSON для сайту й додає ключі таксонів GBIF."""
import csv, json, re, sys, urllib.request, urllib.parse, concurrent.futures as cf
src, out = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(src, encoding='utf-8')))
# Кириличні літери-двійники в латинських назвах (із PDF) ламають пошук і зіставлення назв.
LAT = str.maketrans('аеіоосСАЕІОРТНКМВХрху', 'aeioocCAEIOPTHKMBXpxy')
for r in rows:
    for f in ('відділ', 'клас', 'порядок', 'родина', 'вид', 'автор', 'синоніми'): r[f] = r[f].translate(LAT)
def slug(n): return re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')
def gbif(name):
    q = urllib.parse.urlencode({'name': name, 'kingdom': 'Plantae', 'strict': 'true'})
    try:
        d = json.load(urllib.request.urlopen('https://api.gbif.org/v1/species/match?' + q, timeout=30))
    except Exception:
        return None, 'error'
    if d.get('matchType') in ('EXACT', 'FUZZY') and d.get('rank') in ('SPECIES', 'SUBSPECIES', 'VARIETY'):
        return d.get('usageKey'), d.get('matchType') + ('' if d.get('status') == 'ACCEPTED' else ':' + d.get('status', ''))
    return None, d.get('matchType')
with cf.ThreadPoolExecutor(8) as ex:
    keys = list(ex.map(gbif, [r['вид'] for r in rows]))
data = []
for r, (k, mt) in zip(rows, keys):
    data.append(dict(
        slug=slug(r['вид']), name=r['вид'], author=r['автор'], uk=r['українська назва'],
        division=r['відділ'].replace('О', 'O'), cls=r['клас'], order=r['порядок'], family=r['родина'],
        synonyms=r['синоніми'], ecology=r['екологія'].rstrip('.'),
        regions=[x for x in r['регіони'].split('; ') if x], oblasts=[x for x in r['області'].split(', ') if x],
        literature=r['література'], note=r['примітка'],
        redbook=bool(re.search(r'Червон\w* книг', r['примітка'])),
        gbifKey=k, gbifMatch=mt))
json.dump(data, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
from collections import Counter
print(len(data), Counter(d['gbifMatch'] for d in data))
