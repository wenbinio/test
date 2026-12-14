"""Fetches MPC observations (ADES) of every distant object observed since 2024 into data/obs/ (one API call per object)."""
import json, subprocess, os, pandas as pd
from concurrent.futures import ThreadPoolExecutor
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data'); os.makedirs(f'{D}/obs', exist_ok=True)
df = pd.read_pickle(f'{D}/sbdb_distant.pkl'); df = df[df.last_obs >= '2024-01-01']
ids = [n if num else p for p, n, num in zip(df.prov, df.pdes, df.numbered)]
def get(d):
    fn = f"{D}/obs/{d.replace(' ', '_')}.json"
    if os.path.exists(fn): return
    for _ in range(4):
        r = subprocess.run(['curl', '-s', '-m', '120', '-X', 'GET', 'https://data.minorplanetcenter.net/api/get-obs', '-H', 'Content-Type: application/json',
                            '-d', json.dumps({"desigs": [d], "output_format": ["ADES_DF"]})], capture_output=True, text=True).stdout
        try:
            j = json.loads(r)[0]['ADES_DF']
            json.dump([{k: o.get(k) for k in ['stn', 'obstime', 'ra', 'dec', 'mag', 'band', 'disc', 'provid', 'permid']} for o in j], open(fn, 'w')); return
        except Exception: pass
    print('failed', d)
with ThreadPoolExecutor(4) as ex: list(ex.map(get, ids))
