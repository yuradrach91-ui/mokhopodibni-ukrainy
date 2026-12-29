"""Літературні знахідки (Darwin Core TSV) → src/data/literature.json, згруповані за видами сайту.
Назву зіставляємо так: повна назва з підвидом/різновидом → біноміал → синонім із Продромусу."""
import csv, json, re, sys, glob
from collections import Counter
species = json.load(open('src/data/species.json', encoding='utf-8')) + json.load(open('src/data/extra-species.json', encoding='utf-8'))
# Назви з розділів «Вилучені та сумнівні таксони» Продромусу (с. 104–108, 144) і назви, які Продромус
# подає в межах іншого виду. Рішення Юрія (2026-12-29): точки, що їх Продромус відносить до іншого виду,
# показуємо на карті того виду з приміткою; точки просто вилучених видів не показуємо.
REASSIGN = {
    'Schistidium confertum': ('Schistidium apocarpum', 'за Продромусом (с. 107), зразки S. confertum з України належать до S. apocarpum s. str.'),
    'Rhizomnium pseudopunctatum': ('Rhizomnium magnifolium', 'за Продромусом (с. 107), усі українські збори R. pseudopunctatum виявилися R. magnifolium'),
    'Grimmia fuscolutea': ('Grimmia hartmanii', 'за Продромусом (с. 105–106), зразок G. fuscolutea з г. Пєтрос належить до G. hartmanii'),
    'Campylostelium strictum': ('Campylostelium saxicola', 'за Продромусом (с. 105), вказівка C. strictum стосується C. saxicola'),
    'Riccia crystallina': ('Riccia cavernosa', 'за Продромусом (с. 144), більшість вказівок R. crystallina належить до R. cavernosa'),
    'Ulota crispula': ('Ulota crispa', 'у Продромусі U. crispula входить до Ulota crispa s. l.'),
    'Lewinskya fastigiata': ('Lewinskya affinis', 'у Продромусі Orthotrichum fastigiatum наведено як синонім Lewinskya affinis'),
}
EXCLUDED = {'Schistidium strictum', 'Encalypta longicolla', 'Metzgeria leptoneura', 'Marsupella apiculata',
            'Schljakovianthus quadrilobus', 'Tritomaria scitula'}
by_name = {s['name']: s['slug'] for s in species}
syn = {}
for s in species:
    for part in re.split(r',\s*', s['synonyms']):
        m = re.match(r'^([A-Z][a-z]+)\s+([a-z-]+)', part.strip())
        if m: syn.setdefault(f'{m.group(1)} {m.group(2)}', s['slug'])
def match(name):
    w = name.split()
    full = ' '.join(w[:4]) if len(w) >= 4 and w[2] in ('subsp.', 'var.') else None
    bi = ' '.join(w[:2])
    if bi in REASSIGN: return by_name[REASSIGN[bi][0]]
    return by_name.get(full) or by_name.get(bi) or syn.get(bi)
out, stats, unmatched = {}, Counter(), Counter()
for path in sorted(glob.glob('data/literature/*.tsv')):
    for x in csv.DictReader(open(path, encoding='utf-8-sig'), delimiter='\t'):
        bi = ' '.join(x['scientificName'].split()[:2])
        if bi in EXCLUDED:
            stats['вилучені й сумнівні (пропущено)'] += 1; continue
        slug = match(x['scientificName'])
        if not slug:
            unmatched[' '.join(x['scientificName'].split()[:4])] += 1; continue
        if not x['decimalLatitude']:
            stats['без координат'] += 1; continue
        stats['на карті'] += 1
        page = re.search(r'С\.\s*([\d–-]+)', x['bibliographicCitation'])
        out.setdefault(slug, []).append({
            'lat': round(float(x['decimalLatitude']), 5), 'lon': round(float(x['decimalLongitude']), 5),
            'unc': int(float(x['coordinateUncertaintyInMeters'])) if x['coordinateUncertaintyInMeters'] else None,
            'loc': x['verbatimLocality'] or x['locality'], 'date': x['verbatimEventDate'],
            'hab': x.get('habitat', ''), 'rem': x['occurrenceRemarks'], 'who': x['recordedBy'],
            'src': x['bibliographicCitation'], 'name': x['verbatimIdentification'],
            'checked': x['georeferenceVerificationStatus'] not in ('requires verification', ''),
            're': f"Віднесено до цього виду: {REASSIGN[bi][1]}." if bi in REASSIGN else '',
        })
json.dump(out, open('src/data/literature.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(dict(stats), 'видів:', len(out), 'не зіставлено записів:', sum(unmatched.values()))
for n, c in unmatched.most_common(): print(f'  {n}: {c}')
