"""Builds data/sbdb_distant.pkl: JPL SBDB orbits (a>30, q>25 au) + MPC discovery date/site.
Discovery info: MPC TNO/Centaur lists (numbered and older objects) and the '*' lines of the MPC
unnumbered-observations file (data/disc.txt). Objects still missing are filled from the API data by run_bias_tests.py."""
import re, html, json, os, pandas as pd
from pack import pack_prov
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
rows = []
for fn in ['t_tnos.html', 't_centaurs.html']:
    t = open(f'{D}/{fn}', encoding='latin-1').read()
    for tr in re.findall(r'<tr>(.*?)</tr>', t, flags=re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, flags=re.S)
        if len(tds) != 15: continue
        pk = re.search(r'display:none">([^<]*)</span>', tds[1])
        clean = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in tds]
        prov = clean[1][len(pk.group(1)):].strip() if pk else clean[1]
        m = re.match(r'(\d{4}) (\d\d) (\d\d) (\S{3})', clean[14])
        if m: rows.append(dict(prov=prov, site=m.group(4), disc_date=f'{m.group(1)}-{m.group(2)}-{m.group(3)}'))
mpc = pd.DataFrame(rows).drop_duplicates('prov').set_index('prov')
d = json.load(open(f'{D}/sbdb_distant.json')); df = pd.DataFrame(d['data'], columns=d['fields'])
for k in ['a', 'e', 'q', 'i', 'om', 'w', 'ma', 'epoch', 'H', 'data_arc']: df[k] = pd.to_numeric(df[k], errors='coerce')
df['prov'] = df.full_name.str.extract(r'\((\d{4} [A-Z]{2}\d*)\)')[0]
df.loc[df.prov.isna(), 'prov'] = df.full_name.str.strip().str.extract(r'^(\d{4} [A-Z]{2}\d*)$')[0]
df['packed'] = df.prov.map(lambda p: pack_prov(p) if isinstance(p, str) else None)
df['numbered'] = df.pdes.str.fullmatch(r'\d+')
disc = {l[5:12]: (l[15:25].replace(' ', '-'), l[77:80]) for l in open(f'{D}/disc.txt')}
df['site'] = [disc[p][1] if p in disc else (mpc.site.get(v) if isinstance(v, str) else None) for p, v in zip(df.packed, df.prov)]
df['disc_date'] = [disc[p][0] if p in disc else (mpc.disc_date.get(v) if isinstance(v, str) else None) for p, v in zip(df.packed, df.prov)]
df.to_pickle(f'{D}/sbdb_distant.pkl'); print(len(df), 'objects; discovery info for', df.site.notna().sum())
