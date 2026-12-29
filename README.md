# Мохоподібні України

Статичний сайт (Astro) про мохоподібні України з картосхемами поширення.

- `data/prodromus.csv` — таблиця, розібрана з Продромусу (2022).
- `npm run data` — перебудувати `src/data/species.json` (з ключами GBIF).
- `npm run gbif` — оновити `data/gbif/occurrences.tsv`, усі знахідки GBIF для загальної карти (під час публікації оновлюється саме).
- `bash scripts/build-oblasts.sh <ne_10m_admin_1_states_provinces.shp>` — межі областей з Natural Earth.
- `npm run dev` — локальний перегляд, `npm run build` — збірка в `dist/`.
