"""Регіонально рідкісні види за Бойко (2010, Чорноморськ. бот. ж. 6(3): 294–315), таблиці 2, 4, 6, 8, 10, 12.
Текст статті (pdftotext -layout) → src/data/rarity.json: {slug: [зони]}. Назви зводимо до назв Продромусу:
точна назва → синонім Продромусу → прийнята назва GBIF."""
import json, re, sys, urllib.request, urllib.parse
txt = open(sys.argv[1], encoding='utf-8').read().split('\n')
ZONES = {2: 'Мішанолісова зона', 4: 'Неморальна зона', 6: 'Лісостепова зона', 8: 'Степова зона',
         10: 'Українські Карпати', 12: 'Гірський Крим'}
HOM = str.maketrans('аеорсухіАВЕКМНОРСТХІ', 'aeopcyxiABEKMHOPCTXI')
lists, table = {}, None
for line in txt:
    m = re.search(r'Таблиця (\d+)', line)
    if m:
        n = int(m.group(1)); table = n if n in ZONES else None; continue
    if table is None: continue
    if re.search(r'Рідкісні мохоподібні|Умовні позначення|^\s*\d+\s*$', line):
        if 'Рідкісні мохоподібні' in line: table = None
        continue
    for cell in re.split(r'\s{2,}', line.strip()):
        cell = re.sub(r'\s*\(.*?\)\s*', ' ', cell).strip()   # синоніми в дужках
        flat_crimea = bool(re.search(r'\sрК\*?$', cell))        # «рК» — рівнинний Крим (табл. 8)
        cell = re.sub(r'\sрК\*?$', '', cell).translate(HOM)
        m = re.match(r'^([A-Z][a-z]+(?:-[a-z]+)?) ([a-z-]+)(?: (var\.|subsp\.) ([a-z-]+))?$', cell)
        if m: lists.setdefault(ZONES[table], []).append((cell, flat_crimea))
species = json.load(open('src/data/species.json', encoding='utf-8'))
by_name = {s['name']: s for s in species}
syn = {}
for s in species:
    genus = None
    for part in re.split(r',\s*', s['synonyms']):
        m = re.match(r'^([A-Z][a-z]+|[A-Z]\.)\s+([a-z-]+)', part.strip())
        if not m: continue
        g = genus if m.group(1).endswith('.') else m.group(1)
        genus = g
        if g: syn.setdefault(f'{g} {m.group(2)}', s)
FIX = {'Sciurohypnum': 'Sciuro-hypnum', 'Riciocarpos': 'Ricciocarpos', 'Physcomytrella': 'Physcomitrella',
       'Pseudolescea': 'Pseudoleskea', 'Ptulidium': 'Ptilidium', 'Odonthoschigma': 'Odontoschisma',
       'Orthotecium': 'Orthothecium', 'Poprella': 'Porella', 'Pseudoephemerum': 'Pseudephemerum'}
EPI = {'girgensonii': 'girgensohnii', 'convervoides': 'confervoides', 'flotovianum': 'flotowianum',
       'schwartzii': 'schwarzii', 'lindbergiana': 'lindenbergiana',
       'exectiformis': 'exsectiformis', 'cordeana': 'cordaeana'}
# Chiloscyphus rivularis у Продромусі входить до C. polyanthos.
MANUAL = {'Chiloscyphus rivularis': 'Chiloscyphus polyanthos'}
def gbif_accepted(name):
    q = urllib.parse.urlencode({'name': name, 'kingdom': 'Plantae', 'strict': 'true'})
    d = json.load(urllib.request.urlopen('https://api.gbif.org/v1/species/match?' + q, timeout=30))
    return d.get('acceptedUsageKey') or d.get('usageKey')
acc = {}
def match(name):
    name = MANUAL.get(name, name)
    g, e = name.split(' ', 1); name = f'{FIX.get(g, g)} {EPI.get(e, e)}'
    if name in by_name: return by_name[name]
    if name in syn: return syn[name]
    k = gbif_accepted(name)
    if not acc:
        for s in species:
            if s['gbifKey']: acc.setdefault(gbif_accepted(s['name']), s)
    return acc.get(k) if k else None
out, missing = {}, []
for zone, names in lists.items():
    for n, flat in names:
        s = match(n)
        z = zone + (' з рівнинним Кримом' if flat else '')
        if not s: missing.append(f'{zone}: {n}'); continue
        zs = out.setdefault(s['slug'], [])
        if z not in zs: zs.append(z)
json.dump(out, open('src/data/rarity.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print({z: len(v) for z, v in lists.items()}, 'видів сайту:', len(out), 'не зіставлено:', len(missing))
print('\n'.join(missing))
