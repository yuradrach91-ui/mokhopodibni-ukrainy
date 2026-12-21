import raw from './species.json';

export interface Species {
  slug: string; name: string; author: string; uk: string;
  division: string; cls: string; order: string; family: string;
  synonyms: string; ecology: string; regions: string[]; oblasts: string[];
  literature: string; note: string; redbook: boolean;
  gbifKey: number | null; gbifMatch: string | null;
}
export const species = raw as Species[];

export const DIVISIONS: Record<string, string> = {
  BRYOPHYTA: 'Мохи', MARCHANTIOPHYTA: 'Печіночники', ANTHOCEROTOPHYTA: 'Антоцероти',
};
