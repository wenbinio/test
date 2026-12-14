"""Do Rubin's distant discoveries favour the clustered (Planet-Nine-like) model fitted to the pre-Rubin data?"""
import numpy as np, run_bias_tests as R
from bias_test import *
from scipy.stats import poisson
rng = np.random.default_rng(7)
df = R.df; ok = df.disc_date.notna() & df.disc_date.str.fullmatch(r'\d{4}-\d\d-\d\d').fillna(False)
trN, _ = R.tracers_from_discoveries(df[ok])
# 1) fit the bias-corrected cluster to well-determined, non-Rubin ETNOs (all-survey selection function)
ref = df[ok & (df.a > 250) & (df.q > 30) & (df.data_arc > 365) & (df.site != 'X05')]
H_ref = [bias_hist(o, trN, rng) for _, o in ref.iterrows()]
mu, kap, ll = fit_cluster(ref.varpi.values, H_ref)
print(f'Pre-Rubin well-determined ETNOs (N={len(ref)}): bias-corrected cluster centre varpi={mu:.0f} deg, kappa={kap:.2f}, '
      f'log-likelihood ratio vs uniform = {ll:.2f} (2*dlnL = {2*ll:.1f} for 2 extra parameters)')
# 2) Rubin's own selection function, from its detections
import json
rows, t_first = [], []
for k, row in df.iterrows():
    ob = R.load_obs(row.id)
    if not ob: continue
    x = sorted(o['obstime'] for o in ob if o['stn'] == 'X05')
    if x: rows.append(k); t_first.append(x[0])
from astropy.time import Time
sub = df.loc[rows]; lon, lat, r = R.at_time(sub, Time([t.replace('Z', '') for t in t_first], format='isot').jd)
okk = np.isfinite(lon) & sub.H.notna().values; trR = Tracers(lon[okk], lat[okk], mag(sub.H.values[okk], r[okk]))
for lab, s in [('a>250,q>30', (df.a > 250) & (df.q > 30)), ('a>150,q>30', (df.a > 150) & (df.q > 30))]:
    rub = df[(df.site == 'X05') & s]
    H_r = [bias_hist(o, trR, rng) for _, o in rub.iterrows()]
    lr = loglike(rub.varpi.values, H_r, mu, kap)
    e0, e1, n = window_counts(rub.varpi.values, H_r, mu, kap, mu - 45, mu + 45)
    print(f'\nRubin-discovered {lab} (N={len(rub)}), Rubin selection function:')
    print(f'  Bayes factor (cluster model fitted above / no clustering) = {np.exp(lr):.3g}   (ln = {lr:.2f})')
    print(f'  objects with varpi within +-45 deg of the cluster centre: observed {n}; expected {e0:.2f} with no clustering, {e1:.2f} if the cluster is real')
    print(f'  P(observe <= {n} | cluster real) = {poisson.cdf(n, e1):.3f};  P(<= {n} | no cluster) = {poisson.cdf(n, e0):.3f}')
    # how much could Rubin have seen? fraction of Rubin-selected orbits in the cluster window
    print(f'  Rubin bias: mean fraction of detectable orientations with varpi in the cluster window = {e0/len(rub):.3f}')
