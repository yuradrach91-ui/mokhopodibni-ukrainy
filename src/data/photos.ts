// Які види мають фото Hermann Schachner на Commons: за назвами файлів зі списку,
// який збирається під час збірки на GitHub (scripts/fetch_commons_index.py).
import fs from 'node:fs';
import { species } from './species';

const path = 'data/commons/hermannschachner.txt';
const titles = fs.existsSync(path) ? fs.readFileSync(path, 'utf-8').split('\n').filter(Boolean) : [];

const keyOf = (t: string) => t.replace(/_/g, ' ').match(/^([A-Z][a-z]+(?:-[a-z]+)?) ([a-z-]+)/)?.slice(1, 3).join(' ');
const counts = new Map<string, number>();
for (const t of titles) { const k = keyOf(t); if (k) counts.set(k, (counts.get(k) ?? 0) + 1); }

export const photoCount: Record<string, number> = {};
for (const s of species) {
  const names = [s.name, ...s.synonyms.split(/,\s*/).map((x) => x.match(/^([A-Z][a-z]+) ([a-z-]+)/)?.slice(1, 3).join(' ')).filter(Boolean)];
  const n = names.map((x) => counts.get(x!) ?? 0).find((c) => c > 0) ?? 0;
  if (n) photoCount[s.slug] = n;
}
// Види без фото Schachner, але з вільними фото інших авторів (scripts/fetch_commons_others.py).
const othersPath = 'data/commons/others.tsv';
export const otherPhotoCount: Record<string, number> = {};
if (fs.existsSync(othersPath))
  for (const line of fs.readFileSync(othersPath, 'utf-8').split('\n')) {
    const [slug, n] = line.split('\t');
    if (slug && !photoCount[slug]) otherPhotoCount[slug] = +n;
  }
export const photoIndexAvailable = titles.length > 0;
console.log(`Фото Commons: ${titles.length} файлів, ${Object.keys(photoCount).length} видів із фото Schachner, ${Object.keys(otherPhotoCount).length} — лише інших авторів`);
