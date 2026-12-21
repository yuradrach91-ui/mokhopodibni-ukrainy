"""Літературні знахідки (Darwin Core TSV) → src/data/literature.json, згруповані за видами сайту.
Назву зіставляємо так: повна назва з підвидом/різновидом → біноміал → синонім із Продромусу."""
import csv, json, re, sys, glob
from collections import Counter
species = json.load(open('src/data/species.json', encoding='utf-8'))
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
    return by_name.get(full) or by_name.get(bi) or syn.get(bi)
out, stats, unmatched = {}, Counter(), Counter()
for path in sorted(glob.glob('data/literature/*.tsv')):
    for x in csv.DictReader(open(path, encoding='utf-8-sig'), delimiter='\t'):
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
            'hab': x['habitat'], 'rem': x['occurrenceRemarks'], 'who': x['recordedBy'],
            'src': x['bibliographicCitation'], 'name': x['verbatimIdentification'],
            'checked': x['georeferenceVerificationStatus'] not in ('requires verification', ''),
        })
json.dump(out, open('src/data/literature.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(dict(stats), 'видів:', len(out), 'не зіставлено записів:', sum(unmatched.values()))
for n, c in unmatched.most_common(): print(f'  {n}: {c}')
