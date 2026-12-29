"""Усі знахідки мохоподібних України з координатами з GBIF → data/gbif/occurrences.tsv
(для загальної карти). Якщо GBIF недоступний, лишається попередній збережений файл."""
import csv, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
OUT = sys.argv[1]
UA = {'User-Agent': 'BryophyteSiteBuilder/1.0 (static site build script)'}
PHYLA = (35, 9, 13)  # мохи, печіночники, антоцероти
FIELDS = ['key', 'taxonKey', 'acceptedTaxonKey', 'speciesKey', 'acceptedScientificName', 'taxonRank',
          'decimalLatitude', 'decimalLongitude', 'coordinateUncertaintyInMeters', 'eventDate', 'year', 'basisOfRecord', 'datasetKey']

def query(**extra):
    q = urllib.parse.urlencode({'country': 'UA', 'hasCoordinate': 'true', 'hasGeospatialIssue': 'false', **extra}, doseq=True)
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(
                'https://api.gbif.org/v1/occurrence/search?' + q, headers=UA), timeout=20))
        except Exception:
            if attempt == 3: raise
            time.sleep(2 * (attempt + 1))

try:
    # Далекі сторінки великих запитів GBIF віддає дуже повільно, тому завантажуємо по родинах.
    # Записи, визначені лише до класу чи порядку (без родини), для карти видів не потрібні.
    facet = query(taxonKey=PHYLA, limit=0, facet='familyKey', facetLimit=1000)
    counts = {x['name']: x['count'] for x in facet['facets'][0]['counts']}
    jobs = [(f, o) for f, n in counts.items() for o in range(0, n, 300)]
    with ThreadPoolExecutor(6) as pool:  # помірно, щоб не перевантажувати GBIF
        pages = list(pool.map(lambda j: query(taxonKey=j[0], limit=300, offset=j[1]), jobs))
except Exception as e:
    print('GBIF недоступний, лишаємо попередні дані:', e); sys.exit(0)
rows = {r['key']: r for d in pages for r in d['results'] if r.get('basisOfRecord') != 'FOSSIL_SPECIMEN'}
if len(rows) < 0.95 * sum(counts.values()):
    print('Отримано не всі записи, лишаємо попередні дані:', len(rows), 'з', sum(counts.values())); sys.exit(0)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8', newline='') as f:
    f.write(f'# {time.strftime("%Y-%m-%d")}\n')
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(FIELDS)
    for k in sorted(rows):
        w.writerow([' '.join(str(rows[k].get(c, '')).split()) for c in FIELDS])
print('записів:', len(rows), 'з', sum(counts.values()))
