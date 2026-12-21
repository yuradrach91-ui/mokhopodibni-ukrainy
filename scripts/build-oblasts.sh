#!/usr/bin/env bash
# Межі областей з Natural Earth (суспільне надбання) → public/data/ukraine-oblasts.geojson
# Київ приєднано до Київської обл., Севастополь до АР Крим, як у Продромусі.
set -euo pipefail
SHP="$1"
npx mapshaper -i "$SHP" encoding=utf8 \
  -filter '/^UA-/.test(iso_3166_2)' \
  -require scripts/oblasts.js alias=M \
  -each 'code = M[iso_3166_2]' \
  -dissolve code \
  -require src/data/geo-names.cjs alias=N \
  -each 'name = N[code]' \
  -simplify 12% keep-shapes \
  -o public/data/ukraine-oblasts.geojson format=geojson precision=0.001
