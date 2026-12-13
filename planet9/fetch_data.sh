#!/usr/bin/env bash
# Downloads the real inputs used by the analyses into ./data
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p data
# Brown & Batygin (2021) Planet Nine reference population + ZTF flag (Caltech Data, DOI 10.22002/D1.2098)
curl -sL "https://data.caltech.edu/records/w8rjd-z2291/files/reference_population.csv?download=1" -o data/reference_population.csv
# Every known object with a>150 au and q>30 au from JPL's Small-Body Database
curl -s --get "https://ssd-api.jpl.nasa.gov/sbdb_query.api" \
  --data-urlencode 'fields=full_name,a,e,q,i,om,w,data_arc,n_obs_used,condition_code' \
  --data-urlencode 'sb-cdata={"AND":["a|GT|150","q|GT|30"]}' --data-urlencode 'full-prec=true' -o data/etno.json
