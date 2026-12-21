"""Зіставляє види сайту з BET (Bryophytes of Europe Traits, van Zuijlen et al. 2023)
і зберігає вибрані ознаки в src/data/traits.json. Спершу за назвою, потім за синонімами Продромусу."""
import openpyxl, json, re, sys
bet_path, species_path, out_path = sys.argv[1:4]
rows = list(openpyxl.load_workbook(bet_path, read_only=True)['BET'].iter_rows(values_only=True))
H = rows[0]
bet = {r[0].strip(): dict(zip(H, r)) for r in rows[1:] if r[0]}
KEEP = ['category', 'endemic', 'size', 'lstrat', 'lform', 'gform', 'sex', 'sfreq', 'sseas', 'smeand',
        'vp', 'vp_gem', 'vp_tub', 'vp_bul', 'vp_lea', 'vp_bra', 'vpfreq',
        'indL', 'indT', 'indK', 'indF', 'indR', 'indN', 'indS', 'indHM',
        'biome', 'eastlim', 'lim_low', 'lim_up',
        'sub_so', 'sub_ro', 'sub_ba', 'sub_wo', 'sub_nw', 'sub_an', 'epiphyte', 'aquatic',
        'hab_we', 'hab_fo', 'hab_sh', 'hab_gr', 'hab_ro', 'hab_ar', 'forest', 'hem_e']
def clean(v):
    if v is None: return None
    v = str(v).strip()
    if v in ('NA', 'n/a', ''): return None
    try:
        f = float(v); return int(f) if f.is_integer() else f
    except ValueError:
        return v
def synonyms(text):
    out, genus = [], None
    for part in re.split(r',\s*', text):
        m = re.match(r'^([A-Z][a-z]+|[A-Z]\.)\s+([a-z-]+)', part.strip())
        if not m: continue
        g = m.group(1)
        if g.endswith('.'): g = genus
        else: genus = g
        if g: out.append(f'{g} {m.group(2)}')
    return out
species = json.load(open(species_path, encoding='utf-8'))
res, stats = {}, {'exact': 0, 'synonym': 0, 'missing': []}
for s in species:
    name = s['name'] if s['name'] in bet else next((x for x in synonyms(s['synonyms']) if x in bet), None)
    if not name:
        stats['missing'].append(s['name']); continue
    stats['exact' if name == s['name'] else 'synonym'] += 1
    rec = {k: clean(bet[name][k]) for k in KEEP}
    rec['betName'] = name
    res[s['slug']] = {k: v for k, v in rec.items() if v is not None}
json.dump(res, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(stats)
