import raw from './species.json';
// Види, яких немає в Продромусі, але які подаємо окремо (рішення Юрія).
import extra from './extra-species.json';

export interface Species {
  slug: string; name: string; author: string; uk: string;
  division: string; cls: string; order: string; family: string;
  synonyms: string; ecology: string; regions: string[]; oblasts: string[];
  literature: string; note: string; redbook: boolean;
  gbifKey: number | null; gbifMatch: string | null; extra?: boolean;
}
export const species = [...raw, ...extra] as Species[];

export const DIVISIONS: Record<string, string> = {
  BRYOPHYTA: 'Мохи', MARCHANTIOPHYTA: 'Печіночники', ANTHOCEROTOPHYTA: 'Антоцероти',
};
