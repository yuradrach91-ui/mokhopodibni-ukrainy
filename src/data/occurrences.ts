// Усі точкові знахідки (література + GBIF + iNaturalist через GBIF) для загальної карти:
// зіставлення з видами сайту й визначення області для кожної точки. Виконується під час збірки.
import fs from 'node:fs';
import { species } from './species';
import { OBLASTS } from './geo';
import literature from './literature.json';

const INAT_GBIF_DATASET = '50c9509d-22c7-4a22-a47d-8c48425ef4a7';
export const SRC = { lit: 0, gbif: 1, inat: 2 } as const;
/** [індекс виду, дата, ключ GBIF (0 для літератури), 1 = область визначено надійно] */
export type Rec = [number, string, number, 0 | 1];
/** [джерело, широта, довгота, код області ('' — поза межами), місцезнаходження, знахідки] */
export type Place = [number, number, number, string, string, Rec[]];

type Ring = [number, number][];
const KM_LAT = 111.2;
const geo = JSON.parse(fs.readFileSync('public/data/ukraine-oblasts.geojson', 'utf-8'));
const polys: { code: string; rings: Ring[] }[] = geo.features.flatMap((f: any) =>
  (f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates).map((rings: Ring[]) => ({ code: f.properties.code, rings })));

const inside = (x: number, y: number, rings: Ring[]) => {
  let c = false;
  for (const r of rings) for (let i = 0, j = r.length - 1; i < r.length; j = i++) {
    const [xi, yi] = r[i], [xj, yj] = r[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
};
/** Відстань (км) від точки до найближчої межі многокутника. */
const edgeKm = (x: number, y: number, rings: Ring[]) => {
  const kx = KM_LAT * Math.cos((y * Math.PI) / 180);
  let best = Infinity;
  for (const r of rings) for (let i = 1; i < r.length; i++) {
    const ax = (r[i - 1][0] - x) * kx, ay = (r[i - 1][1] - y) * KM_LAT;
    const dx = (r[i][0] - x) * kx - ax, dy = (r[i][1] - y) * KM_LAT - ay;
    const t = Math.max(0, Math.min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy || 1)));
    best = Math.min(best, Math.hypot(ax + t * dx, ay + t * dy));
  }
  return best;
};
const cache = new Map<string, { code: string; margin: number }>();
/** Область точки й відстань до межі з іншою областю. Межі узагальнені, тож точки до 5 км за контуром беремо до найближчої області. */
export function locate(lat: number, lon: number) {
  const k = `${lat},${lon}`;
  let v = cache.get(k);
  if (!v) {
    const hit = polys.find((p) => inside(lon, lat, p.rings));
    const others = polys.filter((p) => p.code !== hit?.code).map((p) => ({ code: p.code, km: edgeKm(lon, lat, p.rings) })).sort((a, b) => a.km - b.km);
    v = hit ? { code: hit.code, margin: others[0].km } : { code: others[0].km <= 5 ? others[0].code : '', margin: 0 };
    cache.set(k, v);
  }
  return v;
}
/** Похибка контурів областей і точок без зазначеної точності, км. */
const BORDER_KM = 3;

// Назви областей у літературних записах («Закарпатська обл.») надійніші за контур.
const byLabel = Object.entries(OBLASTS).map(([code, n]) => [n + ' обл', code] as const);
const oblastFromText = (loc: string) => {
  const found = byLabel.filter(([n]) => loc.includes(n)).map(([, c]) => c);
  return found.length === 1 ? found[0] : '';
};

const places = new Map<string, Place>();
const add = (src: number, lat: number, lon: number, code: string, loc: string, rec: Rec) => {
  const k = `${src}|${lat}|${lon}|${code}|${loc}`;
  if (!places.has(k)) places.set(k, [src, lat, lon, code, loc, []]);
  places.get(k)![5].push(rec);
};

const bySlug = new Map(species.map((s, i) => [s.slug, i]));
const check = { same: 0, diff: 0 };
for (const [slug, recs] of Object.entries(literature as unknown as Record<string, any[]>)) {
  for (const r of recs) {
    const text = oblastFromText(r.loc), p = locate(r.lat, r.lon);
    if (text) text === p.code ? check.same++ : check.diff++;
    const sure = text || p.margin > Math.max((r.unc ?? 0) / 1000, BORDER_KM);
    add(SRC.lit, r.lat, r.lon, text || p.code, r.loc, [bySlug.get(slug)!, r.date, 0, sure ? 1 : 0]);
  }
}

// GBIF: за ключем таксона (як на сторінці виду), а якщо не збігся — за назвою чи синонімом із Продромусу.
const byKey = new Map<string, number>(), byName = new Map<string, number>(), bySyn = new Map<string, number>();
species.forEach((s, i) => {
  if (s.gbifKey) byKey.set(String(s.gbifKey), i);
  byName.set(s.name, i);
  for (const x of s.synonyms.split(/,\s*/)) {
    const m = x.match(/^([A-Z][a-z]+)\s+([a-z-]+)/);
    if (m && !bySyn.has(`${m[1]} ${m[2]}`)) bySyn.set(`${m[1]} ${m[2]}`, i);
  }
});
const path = 'data/gbif/occurrences.tsv';
const lines = fs.existsSync(path) ? fs.readFileSync(path, 'utf-8').trimEnd().split('\n') : [];
export const gbifDate = lines[0]?.slice(2) ?? '';
const head = lines[1]?.split('\t') ?? [];
export const gbifStats = { used: 0, unmatched: 0 };
for (const line of lines.slice(2)) {
  const v = line.split('\t');
  const g = (c: string) => v[head.indexOf(c)] ?? '';
  const sci = g('acceptedScientificName').split(' ');
  const i = byKey.get(g('taxonKey')) ?? byKey.get(g('acceptedTaxonKey')) ?? byKey.get(g('speciesKey'))
    ?? byName.get(sci.slice(0, 4).join(' ')) ?? byName.get(sci.slice(0, 2).join(' ')) ?? bySyn.get(sci.slice(0, 2).join(' '));
  if (i === undefined) { if (!['GENUS', 'FAMILY'].includes(g('taxonRank'))) gbifStats.unmatched++; continue; }
  gbifStats.used++;
  const lat = +(+g('decimalLatitude')).toFixed(5), lon = +(+g('decimalLongitude')).toFixed(5);
  const p = locate(lat, lon);
  const sure = p.margin > Math.max(+g('coordinateUncertaintyInMeters') / 1000, BORDER_KM);
  add(g('datasetKey') === INAT_GBIF_DATASET ? SRC.inat : SRC.gbif, lat, lon, p.code, '',
    [i, g('eventDate').slice(0, 10) || g('year'), +g('key'), sure ? 1 : 0]);
}
export const allPlaces = [...places.values()];
export const recordCount = (src: number) => allPlaces.reduce((n, p) => n + (p[0] === src ? p[5].length : 0), 0);
console.log(`Загальна карта: ${allPlaces.length} місць; література ${recordCount(0)}, GBIF ${recordCount(1)}, iNaturalist ${recordCount(2)};`,
  `не зіставлено з GBIF: ${gbifStats.unmatched}; область літературних точок за контуром збігається з текстом: ${check.same}, ні: ${check.diff}`);
