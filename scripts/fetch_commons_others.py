"""Які види без фото Hermann Schachner мають на Commons вільні фото інших авторів
→ data/commons/others.tsv (slug, кількість фото). Логіка та сама, що й на сторінці виду
(CommonsPhotos.astro): категорія за назвою виду, далі за синонімами; лише jpeg/png/webp з вільною ліцензією.
Запускається в GitHub Actions після fetch_commons_index.py."""
import json, os, re, sys, time, urllib.request, urllib.parse
schachner, out = sys.argv[1], sys.argv[2]
UA = {'User-Agent': 'BryophyteSiteBuilder/1.0 (static site build script)'}
FREE = re.compile(r'^(CC0|CC BY|CC-BY|Public domain|PD)', re.I)
species = json.load(open('src/data/species.json', encoding='utf-8')) + json.load(open('src/data/extra-species.json', encoding='utf-8'))
if not os.path.exists(schachner):
    print('Немає списку фото Schachner, пропускаю'); sys.exit(0)

def binom(x):
    m = re.match(r'^([A-Z][a-z]+(?:-[a-z]+)?) ([a-z-]+)', x.replace('_', ' ').strip())
    return m and f'{m.group(1)} {m.group(2)}'
have = {binom(t) for t in open(schachner, encoding='utf-8').read().split('\n') if t}
def names(s):
    syn = [binom(x) for x in re.split(r',\s*', s['synonyms']) if x.strip()]
    return [s['name']] + [x for x in syn if x]
todo = {s['slug']: names(s)[:3] for s in species if not any(n in have for n in names(s))}
print('видів без фото Schachner:', len(todo), flush=True)

def api(q):
    for attempt in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(
                'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'format': 'json', **q}), headers=UA), timeout=60))
        except Exception:
            time.sleep(10 + attempt * 10)
    raise RuntimeError('API Commons недоступний')

try:
    # 1) Скільки файлів у кожній категорії (по 50 назв за запит).
    cats = sorted({n for ns in todo.values() for n in ns})
    files = {}
    for i in range(0, len(cats), 50):
        d = api({'action': 'query', 'prop': 'categoryinfo', 'titles': '|'.join('Category:' + c for c in cats[i:i + 50])})
        for p in d['query']['pages'].values():
            files[p['title'][9:]] = p.get('categoryinfo', {}).get('files', 0)
        time.sleep(1)
    # 2) Для непорожніх категорій рахуємо фото з вільною ліцензією.
    def free_count(cat):
        n, cont = 0, {}
        for _ in range(6):
            d = api({'action': 'query', 'generator': 'categorymembers', 'gcmtitle': 'Category:' + cat, 'gcmtype': 'file',
                     'gcmlimit': '100', 'prop': 'imageinfo', 'iiprop': 'mime|extmetadata',
                     'iiextmetadatafilter': 'LicenseShortName', **cont})
            for p in d.get('query', {}).get('pages', {}).values():
                ii = (p.get('imageinfo') or [{}])[0]
                lic = ii.get('extmetadata', {}).get('LicenseShortName', {}).get('value', '')
                if re.match(r'^image/(jpeg|png|webp)', ii.get('mime', '')) and FREE.match(lic): n += 1
            time.sleep(1)
            if 'continue' not in d: break
            cont = d['continue']
        return n
    res = {}
    for slug, ns in todo.items():
        for c in ns:
            if files.get(c):
                k = free_count(c)
                if k: res[slug] = k; break
except RuntimeError as e:
    print(e, '- список не оновлено'); sys.exit(0)
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'w', encoding='utf-8').write(''.join(f'{k}\t{v}\n' for k, v in sorted(res.items())))
print('видів із фото інших авторів:', len(res))
