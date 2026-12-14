#!/usr/bin/env bash
# Inputs for the bias-corrected tests (about 460 MB download, ~10-30 min of MPC API calls).
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p data
curl -s https://minorplanetcenter.net/iau/lists/t_tnos.html -o data/t_tnos.html
curl -s https://minorplanetcenter.net/iau/lists/t_centaurs.html -o data/t_centaurs.html
curl -s https://minorplanetcenter.net/iau/ECS/MPCAT-OBS/UnnObs.txt.gz | zcat | awk 'substr($0,13,1)=="*"' > data/disc.txt
curl -s --get "https://ssd-api.jpl.nasa.gov/sbdb_query.api" \
  --data-urlencode 'fields=full_name,pdes,prefix,a,e,q,i,om,w,ma,epoch,H,first_obs,last_obs,data_arc,n_obs_used' \
  --data-urlencode 'sb-cdata={"AND":["a|GT|30","q|GT|25"]}' --data-urlencode 'full-prec=true' -o data/sbdb_distant.json
python3 build_distant_catalog.py
python3 fetch_obs.py
