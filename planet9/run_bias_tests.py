"""Runs the bias-corrected clustering tests. Inputs (see fetch_rubin_data.sh):
data/sbdb_distant.pkl  - JPL SBDB orbits of all objects with a>30, q>25 au, with MPC discovery site/date
data/obs/*.json        - MPC observations (ADES) of every such object observed since 2024
"""
import sys, os, glob, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__)); from bias_test import *
D = os.path.join(os.path.dirname(__file__), 'data')
df = pd.read_pickle(f'{D}/sbdb_distant.pkl')
df['varpi'] = (df.om + df.w) % 360
df['name'] = df.full_name.str.strip()
df['id'] = [n if num else p for p, n, num in zip(df.prov, df.pdes, df.numbered)]
from astropy.time import Time

# discovery site/date from MPC API observations where the bulk lists lack them
obsdir = f'{D}/obs'
def load_obs(i):
    fn = f"{obsdir}/{i.replace(' ', '_')}.json"
    return json.load(open(fn)) if os.path.exists(fn) else None
for k in df.index[df.site.isna()]:
    ob = load_obs(df.at[k, 'id'])
    if ob:
        d = [o for o in ob if o.get('disc') == '*']
        if d: df.at[k, 'site'] = d[0]['stn']; df.at[k, 'disc_date'] = d[0]['obstime'][:10]

def at_time(rows, jd):
    """Heliocentric ecliptic lon, lat, r of rows at Julian dates jd (Keplerian from SBDB osculating epoch)."""
    n = np.degrees(K) * rows.a.values ** -1.5
    M = rows.ma.values + n * (jd - rows.epoch.values)
    return helio_ecl(rows.a.values, rows.e.values, rows.i.values, rows.om.values, rows.w.values, M)

def tracers_from_discoveries(rows):
    rows = rows[rows.disc_date.notna() & rows.H.notna()]
    rows = rows[rows.disc_date.str.fullmatch(r'\d{4}-\d\d-\d\d')]
    jd = Time(list(rows.disc_date.str.replace(' ', '-'))).jd
    lon, lat, r = at_time(rows, jd)
    ok = np.isfinite(lon) & np.isfinite(lat) & np.isfinite(r)
    if (~ok).sum(): print(f'  (dropped {(~ok).sum()} tracers with non-finite positions)')
    return Tracers(lon[ok], lat[ok], mag(rows.H.values[ok], r[ok])), int(ok.sum())

def run(label, sample, tr, ntr):
    res = clustering_test(sample, tr)
    print(f'\n### {label}\n  N objects = {res["N"]}, tracers = {ntr}')
    print(f'  observed mean varpi = {res["obs_mean_varpi"]:.0f} deg; bias-only expected mean varpi = {res["null_mean_varpi"]:.0f} deg')
    for k in ['joint (varpi+pole)', 'varpi only', 'pole only']:
        print(f'  {k:20s} p = {res[k]["p"]:.4f}')
    return res

if __name__ == '__main__':
    out = {}
    # ---- 1. Validation: reproduce Brown & Batygin (2019), all surveys, objects and tracers known by end of 2018
    pre = df[df.disc_date.notna() & df.disc_date.str.fullmatch(r'\d{4}-\d\d-\d\d').fillna(False) & (df.disc_date < '2019-01-01')]
    trA, nA = tracers_from_discoveries(pre)
    bb = pre[(pre.a > 230) & (pre.q > 42) & (pre.data_arc > 365)]
    print('BB19-style sample:', ', '.join(bb.name))
    out['validation_BB19'] = run('VALIDATION: a>230, q>42, discovered <=2018, all-survey discovery tracers <=2018', bb, trA, nA)

    # ---- 2. Rubin-only: Rubin's selection function from its own detections of every distant object
    rows, t_first, t_all = [], [], []
    for k, row in df.iterrows():
        ob = load_obs(row.id)
        if not ob: continue
        x = sorted(o['obstime'] for o in ob if o['stn'] == 'X05')
        if not x: continue
        rows.append(k); t_first.append(x[0])
        t_all += [(k, t) for t in sorted({t[:7]: t for t in x}.values())]   # one detection per object per month
    def tr_at(idx, times):
        sub = df.loc[idx]; lon, lat, r = at_time(sub, Time([t.replace('Z', '') for t in times], format='isot').jd)
        ok = np.isfinite(lon) & np.isfinite(lat) & sub.H.notna().values
        return Tracers(lon[ok], lat[ok], mag(sub.H.values[ok], r[ok])), int(ok.sum())
    trR, nR = tr_at(rows, t_first)
    trRm, nRm = tr_at([k for k, _ in t_all], [t for _, t in t_all])
    rub = df[df.site == 'X05']
    for lab, s in [('a>250, q>30', (rub.a > 250) & (rub.q > 30)), ('a>230, q>42', (rub.a > 230) & (rub.q > 42)),
                   ('a>150, q>30', (rub.a > 150) & (rub.q > 30)), ('a>250, q>30, arc>=60 d', (rub.a > 250) & (rub.q > 30) & (rub.data_arc >= 60)),
                   ('a>150, q>30, arc>=60 d', (rub.a > 150) & (rub.q > 30) & (rub.data_arc >= 60))]:
        smp = rub[s]
        out['rubin ' + lab] = run(f'RUBIN-ONLY: Rubin-discovered {lab}; tracers = first Rubin detection of each distant object', smp, trR, nR)
        if lab == 'a>250, q>30':
            out['rubin ' + lab + ' (monthly tracers)'] = run(f'RUBIN-ONLY (effort-weighted: one tracer per object per month) {lab}', smp, trRm, nRm)
            print('  per object: name, a, q, i, varpi, Omega, arc(d), P(varpi within 45 deg of observed | bias only), bias mean varpi')
            for (_, o), inf in zip(smp.iterrows(), out['rubin ' + lab]['per_object']):
                print(f'    {o['name']:14s} a={o.a:6.0f} q={o.q:5.1f} i={o.i:5.1f} varpi={o.varpi:6.1f} Om={o.om:6.1f} arc={o.data_arc:5.0f}  P45={inf["frac_within45"]:.2f}  biasmean={inf["bias_mean_varpi"]:5.0f}')

    # ---- 3. All surveys, today's catalogue (tracers = every discovery through 2026, Rubin included)
    ok = df.disc_date.notna() & df.disc_date.str.fullmatch(r'\d{4}-\d\d-\d\d').fillna(False)
    trN, nN = tracers_from_discoveries(df[ok])
    allc = df[ok]
    for lab, s in [('a>230, q>42', (allc.a > 230) & (allc.q > 42)), ('a>250, q>30', (allc.a > 250) & (allc.q > 30)),
                   ('a>230, q>42, arc>365 d', (allc.a > 230) & (allc.q > 42) & (allc.data_arc > 365)),
                   ('a>250, q>30, arc>365 d', (allc.a > 250) & (allc.q > 30) & (allc.data_arc > 365)),
                   ('a>250, q>30, NOT Rubin', (allc.a > 250) & (allc.q > 30) & (allc.site != 'X05'))]:
        out['all ' + lab] = run(f'ALL SURVEYS, catalogue of Dec 2026: {lab}; tracers = all discoveries', allc[s], trN, nN)
    json.dump(out, open(os.path.join(os.path.dirname(__file__), 'bias_results.json'), 'w'), indent=1, default=float)
