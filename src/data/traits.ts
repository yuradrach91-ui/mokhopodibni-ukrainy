// Екологічні та біологічні ознаки з BET (Bryophytes of Europe Traits; van Zuijlen et al. 2023).
import raw from './traits.json';

export type Traits = Record<string, string | number>;
export const traits = raw as Record<string, Traits>;

export const BET_CITATION =
  'van Zuijlen K. et al. (2023) Bryophytes of Europe Traits (BET) data set: A fundamental tool for ecological studies. Journal of Vegetation Science 34: e13179. Дані: EnviDat, doi:10.16904/envidat.348';

// Індикаторні значення (екологічні шкали). Для S і HM шкала 0–5, для решти 1–9.
export const INDICATORS: { key: string; label: string; max: number; low: string; high: string }[] = [
  { key: 'indL', label: 'Світло', max: 9, low: 'глибока тінь', high: 'повне освітлення' },
  { key: 'indT', label: 'Температура', max: 9, low: 'холодолюбні (альпійські)', high: 'теплолюбні' },
  { key: 'indK', label: 'Континентальність', max: 9, low: 'океанічні', high: 'континентальні' },
  { key: 'indF', label: 'Вологість', max: 9, low: 'дуже сухі місця', high: 'мокрі місця' },
  { key: 'indR', label: 'Кислотність (pH) субстрату', max: 9, low: 'дуже кислі', high: 'лужні' },
  { key: 'indN', label: 'Поживні речовини', max: 9, low: 'найбідніші', high: 'найбагатші' },
  { key: 'indS', label: 'Солестійкість', max: 5, low: 'уникає засолення', high: 'найвища' },
  { key: 'indHM', label: 'Стійкість до важких металів', max: 5, low: 'уникає', high: 'лише на таких субстратах' },
];

export const LABELS: Record<string, Record<string, string>> = {
  lform: { annual: 'однорічна', cushion: 'подушка', dendroid: 'деревоподібна', mat: 'килимок', rosette: 'розетка', turf: 'дернина', weft: 'сплетення' },
  gform: { acr: 'верхоплідний мох', ple: 'бокоплідний мох', fol: 'листостебловий печіночник', sph: 'сфагнум', tha: 'слоєвищний (талломний)' },
  lstrat: { a: 'однорічні човникові', c: 'колоністи', f: 'біглеці', l: 'довгоживучі човникові', p: 'багаторічники', s: 'короткоживучі човникові' },
  sex: { M: 'однодомні', D: 'дводомні', 'M/D': 'одно- або дводомні' },
  sfreq: { '0': 'у Європі невідомі', '1': 'рідко', '2': 'час від часу', '3': 'часто' },
  vpfreq: { '1': 'рідко', '2': 'час від часу', '3': 'часто' },
  category: { LC: 'найменший ризик (LC)', NT: 'близький до загрозливого (NT)', VU: 'вразливий (VU)', EN: 'зникаючий (EN)', CR: 'на межі зникнення (CR)', DD: 'недостатньо даних (DD)', RE: 'регіонально зниклий (RE)', EX: 'зниклий (EX)' },
  endemic: { end: 'ендемік Європи', nend: 'майже ендемік Європи', non: 'не ендемік' },
  biome: { '1': 'аркто-монтанний', '2': 'бореально-арктичний монтанний', '3': 'широкобореальний', '4': 'бореально-монтанний', '5': 'бореально-помірний', '6': 'широкопомірний', '7': 'помірний', '8': 'південнопомірний', '9': 'середземноморсько-атлантичний' },
  eastlim: { '0': 'гіпероокеанічний', '1': 'океанічний', '2': 'субокеанічний', '3': 'європейський', '4': 'євросибірський', '5': 'євразійський', '6': 'циркумполярний' },
  forest: { '1': 'переважно в зімкнених лісах', '2': 'узлісся й галявини', '3': 'і в лісі, і на відкритих місцях', '4': 'переважно на відкритих місцях' },
  hem_e: { '1': 'переважно в природних місцезростаннях', '3': 'байдужий до впливу людини', '5': 'переважно в порушених людиною місцях' },
};

export const SUBSTRATES: [string, string][] = [
  ['sub_so', 'ґрунт, торф'], ['sub_ro', 'скелі, каміння'], ['sub_ba', 'кора'],
  ['sub_wo', 'мертва деревина'], ['sub_nw', 'живі нездерев’янілі рослини'], ['sub_an', 'послід, рештки тварин'],
];
export const HABITATS: [string, string][] = [
  ['hab_fo', 'ліси'], ['hab_sh', 'чагарники'], ['hab_gr', 'луки й степи'],
  ['hab_we', 'водно-болотні'], ['hab_ro', 'скелі, гори'], ['hab_ar', 'антропогенні'],
];
export const PROPAGULES: [string, string][] = [
  ['vp_gem', 'виводкові тільця'], ['vp_tub', 'бульбочки'], ['vp_bul', 'бруньки (bulbils)'],
  ['vp_lea', 'опадні листки'], ['vp_bra', 'опадні гілочки'],
];

export const label = (field: string, v: string | number | undefined) =>
  v === undefined ? undefined : LABELS[field]?.[String(v)] ?? String(v);
