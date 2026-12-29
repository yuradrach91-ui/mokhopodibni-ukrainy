// Дані загальної карти: види й усі знахідки, згруповані за місцями.
import { species } from '../data/species';
import { allPlaces } from '../data/occurrences';

export function GET() {
  const rows = species.map((s) => [s.slug, s.name, s.uk, s.division, s.family, s.redbook ? 1 : 0, s.oblasts.join('|')]);
  return new Response(JSON.stringify({ species: rows, places: allPlaces }), { headers: { 'Content-Type': 'application/json' } });
}
