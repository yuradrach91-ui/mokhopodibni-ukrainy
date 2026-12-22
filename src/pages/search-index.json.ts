// Компактний індекс для пошуку виду з будь-якої сторінки: [slug, назва, українська назва, синоніми].
import { species } from '../data/species';

export function GET() {
  const rows = species
    .map((s) => [s.slug, s.name, s.uk, s.synonyms.split(/,\s*/).map((x) => x.match(/^[A-Z][a-z]+(?:\.)? [a-z-]+/)?.[0]).filter(Boolean).join('; ')])
    .sort((a, b) => a[1].localeCompare(b[1]));
  return new Response(JSON.stringify(rows), { headers: { 'Content-Type': 'application/json' } });
}
